"""Single offline maintenance entry point: analyze, import-review and package.

These utilities operate on saved evidence. They do not rerun models, rescore
financial claims or modify the frozen evaluation runtime.
"""
import argparse
import copy
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import random
import re
import subprocess
import sys
import tarfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from fincheck.evaluation import summarize
from fincheck.stats import paired_bootstrap


PRICING = dict(model='gemini-3.5-flash-lite',service_tier='Standard',currency='USD',
               input_per_million=.30,cached_input_per_million=.03,output_per_million=2.50,
               checked_date='2026-11-28',source='https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite')


def text_cost(events):
    models=[e for e in events if e.get('kind')=='model']
    costs=[];missing=[]
    totals=dict(input_tokens=0,output_tokens=0,total_tokens=0,cached_tokens=0,thinking_tokens=0)
    for index,event in enumerate(models):
        reply=event.get('output') or {};usage=reply.get('usage') or {}
        if event.get('status')!='ok' or any(type(usage.get(k)) is not int or usage[k]<0 for k in ('promptTokenCount','candidatesTokenCount','totalTokenCount')):
            missing.append(index);continue
        prompt,candidate,total=(usage[k] for k in ('promptTokenCount','candidatesTokenCount','totalTokenCount'))
        cached=usage.get('cachedContentTokenCount',0);thinking=usage.get('thoughtsTokenCount',0);tool_prompt=usage.get('toolUsePromptTokenCount',0)
        if any(type(v) is not int or v<0 for v in (cached,thinking,tool_prompt)) or cached>prompt or prompt+candidate+thinking+tool_prompt!=total or reply.get('retries',0) or usage.get('serviceTier','standard') not in ('standard','unspecified'):
            missing.append(index);continue
        costs.append(((prompt-cached+tool_prompt)*.30+cached*.03+(candidate+thinking)*2.50)/1e6)
        totals['input_tokens']+=prompt+tool_prompt;totals['output_tokens']+=candidate+thinking
        totals['total_tokens']+=total;totals['cached_tokens']+=cached;totals['thinking_tokens']+=thinking
    return dict(**totals,model_calls=len(models),estimated_text_cost_usd=sum(costs) if models and not missing else None,
                known_successful_call_subtotal_usd=sum(costs),unavailable_model_events=missing)


def analyze(folder):
    artifacts=[json.loads(p.read_text()) for p in sorted(Path(folder).glob('run-*.json'))]
    if not artifacts:raise ValueError('Supply an export-eval directory with run-*.json')
    per_run=[]
    for artifact in artifacts:
        row=artifact['attempt'];events=artifact['events']
        result=dict(case_id=row['case_id'],system=row['system'],repeat=row['repeat'],**text_cost(events))
        faults=[(i,e) for i,e in enumerate(events) if e.get('kind')=='fault' and e.get('injected')]
        if faults:
            i,fault=faults[0]
            result['tool_available_after_fault']=any(e.get('kind')=='tool' and e.get('scope')=='evidence' and e.get('name')==fault.get('name') and e.get('status')=='ok' for e in events[i+1:])
            result['task_passed_after_fault']=row['score']['passed']
        per_run.append(result)
    summary={}
    for system in sorted({r['system'] for r in per_run}):
        primary=[r for r in per_run if r['system']==system and r['repeat']==0]
        values=[r['estimated_text_cost_usd'] for r in primary]
        summary[system]=dict(primary_tasks=len(primary),estimated_primary_text_cost_usd=sum(values) if all(v is not None for v in values) else None,
                             mean_estimated_text_cost_usd=sum(values)/len(primary) if primary and all(v is not None for v in values) else None,
                             unavailable_tasks=sum(v is None for v in values))
    rows={(a['attempt']['case_id'],a['attempt']['system']):a['attempt'] for a in artifacts if a['attempt']['repeat']==0}
    ids=sorted({case for case,system in rows if (case,'multi') in rows and (case,'multi_serial') in rows})
    latency=None
    if ids:
        differences=[rows[c,'multi']['latency_seconds']-rows[c,'multi_serial']['latency_seconds'] for c in ids]
        rng=random.Random(0)
        samples=sorted(sum(differences[rng.randrange(len(ids))] for _ in ids)/len(ids) for _ in range(1000))
        latency=dict(pair='multi minus multi_serial',cases=len(ids),mean_difference_seconds=sum(differences)/len(ids),ci95=[samples[25],samples[975]],resamples=1000,seed=0)
    return dict(pricing=PRICING,primary_cost_summary=summary,per_run=per_run,latency_contrast=latency,
                actual_billing='Not measured here; retain the separately attributed user billing snapshot.',
                limitations=['Secondary analysis of saved outcomes; original scores remain unchanged.',
                             'Text estimates exclude embedding and explicit cache-storage costs.',
                             'Retry charges, missing usage, unmatched token totals and nonstandard tiers remain unavailable.',
                             'Mean-latency bootstrap is supplementary and is not a production SLA.'])


def import_review(csv_path, key_path, reviewer):
    if not reviewer.strip():
        raise ValueError('Name the actual human reviewer')
    with Path(csv_path).open(newline='') as source:
        rows = list(csv.DictReader(source))
    key = json.loads(Path(key_path).read_text())
    originals = {row['answer_id']: row for row in key['rows']}
    if len(rows) != len(originals) or {r['answer_id'] for r in rows} != set(originals):
        raise ValueError('Missing, duplicate, or unexpected answer IDs')
    attempts, decisions = [], []
    for row in rows:
        original = originals[row['answer_id']]
        if any(row.get(field) != original[field] for field in ('claim', 'reference', 'answer')):
            raise ValueError('Original question, evidence, or answer was edited')
        if row.get('grade') not in ('0', '1'):
            raise ValueError('Every answer needs a human grade of 0 or 1')
        attempt = copy.deepcopy(original['attempt'])
        failures = list(attempt['score']['failures'])
        if row['grade'] == '0':
            failures.append('manual_content_or_support')
        attempt['score'] = dict(passed=not failures, failures=failures)
        attempts.append(attempt)
        decisions.append(dict(row, case_id=attempt['case_id'],
                              system=attempt['system'], repeat=attempt['repeat']))
    summary = summarize(attempts)
    primary = {r['case_id']: {} for r in attempts if r['repeat'] == 0}
    for row in attempts:
        if row['repeat'] == 0:
            primary[row['case_id']][row['system']] = int(row['score']['passed'])
    summary['with_minus_without'] = paired_bootstrap(
        [r['with_retrieval'] for r in primary.values()],
        [r['no_retrieval'] for r in primary.values()])
    missing = sum(not r.get('reason', '').strip() for r in rows)
    return dict(grading_method='Actual author manual binary judgments; no model judge or imported AI grades.',
                reviewer=reviewer.strip(), imported_at=datetime.now(timezone.utc).isoformat(),
                review_sha256=hashlib.sha256(Path(csv_path).read_bytes()).hexdigest(),
                key_sha256=hashlib.sha256(Path(key_path).read_bytes()).hexdigest(),
                missing_written_rationales=missing,
                limitations=['Single project-author reviewer; no independent inter-rater agreement.',
                             f'{missing} decisions have no written rationale; blanks are preserved and no rationale was inferred.'],
                summary=summary, decisions=decisions)


def build(root,results,f1_review,writeup,output,dry_run=False):
    root,results,f1_review,writeup,output=map(Path,(root,results,f1_review,writeup,output))
    def git(*args):return subprocess.check_output(['git',*args],cwd=root)
    if git('status','--porcelain','--untracked-files=no','--','fincheck','evals','scripts','docs','README.md','requirements.txt').strip():
        raise ValueError('Commit source/results/documentation before packaging')
    metadata=json.loads((results/'metadata.json').read_text());summary=json.loads((results/'summary.json').read_text())
    manifest=json.loads((root/'evals/heldout/case-manifest.json').read_text())
    code={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((root/'fincheck').glob('*.py'))}
    if metadata.get('split')!='heldout' or summary.get('run_status')!='complete' or summary.get('primary_cases',0)<25:
        raise ValueError('Need a completed 25+ case held-out evaluation')
    if metadata.get('code_sha256')!=code or not code:
        raise ValueError('Evaluated agent/scoring code has changed')
    if metadata.get('repeats',0)<3 or len(set(metadata.get('repeat_ids',[])))<5:
        raise ValueError('Need five preselected cases with three total runs')
    if not manifest.get('reviewed_by') or not manifest.get('reviewed_at'):
        raise ValueError('Reference labels have not been author-confirmed')
    if hashlib.sha256((root/'evals/heldout/claims.jsonl').read_bytes()).hexdigest()!=metadata.get('cases_sha256'):
        raise ValueError('Case inputs changed after evaluation')
    for relative,field in [('data/facts/observations.json','facts_sha256'),('data/indexes/passages.json','index_sha256')]:
        path=root/relative
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=metadata.get(field):
            raise ValueError('Frozen data changed: '+relative)
    if len(list(results.glob('run-*.json')))!=summary.get('completed_runs'):
        raise ValueError('Missing per-attempt evidence')
    manual=json.loads(f1_review.read_text())
    if not manual.get('reviewer') or len(manual.get('decisions',[]))<40:
        raise ValueError('Finish actual author F1 answer grading before submission')
    f1_summary=manual.get('summary',{})
    if f1_summary.get('primary_cases',0)<20 or not {'no_retrieval','with_retrieval'}<=set(f1_summary.get('systems',{})):
        raise ValueError('Need 20+ primary questions in both F1 conditions')
    repeated=f1_summary.get('repeated_cases',{})
    if len(repeated)<10 or any(len(group)<3 for group in repeated.values()):
        raise ValueError('Need five F1 questions with three total runs per condition')
    if any(r.get('grade') not in ('0','1') for r in manual['decisions']):
        raise ValueError('Every F1 answer needs an actual human grade')
    if not writeup.is_file() or not writeup.read_bytes().startswith(b'%PDF-'):
        raise ValueError('Supply the author-written PDF write-up')
    secrets=[os.environ[k].encode() for k in ('GEMINI_API_KEY','GOOGLE_API_KEY') if os.getenv(k)]
    pattern=re.compile(rb'(?:AIza[0-9A-Za-z_-]{30,}|AQ\.[0-9A-Za-z_-]{32,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})')
    def inspect(data,label):
        if pattern.search(data) or any(secret in data for secret in secrets):
            raise ValueError('Possible credential in '+label+'; investigate before submission')
    for line in git('rev-list','--objects','--all').decode().splitlines():
        oid=line.split(' ',1)[0]
        if git('cat-file','-t',oid).strip()==b'blob':inspect(git('cat-file','blob',oid),'history object '+oid)
    files={}
    with tarfile.open(fileobj=io.BytesIO(git('archive','--format=tar','HEAD'))) as archive:
        for item in archive.getmembers():
            if item.isfile():
                data=archive.extractfile(item).read();inspect(data,item.name);files['source/'+item.name]=data
    # Carry the documented public-data snapshots so a fresh source archive can
    # search filings without redownloading a changing index. Private PDFs stay out.
    for relative in ('data/indexes/passages.json','data/raw/manifest.json'):
        path=root/relative
        if path.is_file():
            data=path.read_bytes();inspect(data,relative);files['source/'+relative]=data
    for p in results.rglob('*'):
        if p.is_symlink():raise ValueError('Evidence symlinks are not allowed')
        if p.is_file():
            data=p.read_bytes();inspect(data,p.name);files['evaluation/'+str(p.relative_to(results))]=data
    pdf=writeup.read_bytes();inspect(pdf,'write-up');files['writeup.pdf']=pdf
    manual_bytes=f1_review.read_bytes();inspect(manual_bytes,'F1 review');files['f1-manual-results.json']=manual_bytes
    log=git('log','--stat');inspect(log,'git history');files['git-log-stat.txt']=log
    files['submission.json']=json.dumps(dict(commit=git('rev-parse','HEAD').decode().strip(),evaluation_commit=metadata['git_commit'],
        core_grading='Frozen programmatic checks; author-confirmed source labels',f1_grading='Actual author manual judgments',
        note='Instructor awards rubric credit; credential scanning cannot certify every unknown secret was detected.'),indent=2).encode()
    if dry_run:return dict(ready=True,archive_created=False,files=len(files),output=str(output))
    if output.suffix.lower()!='.zip':raise ValueError('Use a .zip output path')
    output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED) as archive:
        for name,data in files.items():archive.writestr(name,data)
    return dict(ready=True,archive_created=True,files=len(files),output=str(output))


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    analysis=sub.add_parser('analyze',help='Recompute secondary cost/latency from saved exports; no model calls')
    analysis.add_argument('directory',type=Path)
    analysis.add_argument('--output',type=Path)
    review=sub.add_parser('import-review',help='Validate and import actual human scores without inventing reasons')
    review.add_argument('csv',type=Path)
    review.add_argument('--key',type=Path,required=True)
    review.add_argument('--reviewer',required=True)
    review.add_argument('--output',type=Path,required=True)
    package=sub.add_parser('package',help='Preflight/package the evaluated source, evidence and author PDF')
    package.add_argument('--results',type=Path,default=ROOT/'evals/results/heldout_20261128')
    package.add_argument('--f1-review',type=Path,required=True)
    package.add_argument('--writeup',type=Path,required=True)
    package.add_argument('--output',type=Path,required=True)
    package.add_argument('--dry-run',action='store_true')
    args=parser.parse_args(argv)
    try:
        if args.command=='analyze':
            output=args.output or args.directory/'recomputed-analysis.json'
            output.write_text(json.dumps(analyze(args.directory),indent=2,allow_nan=False)+'\n')
            print(output)
        elif args.command=='import-review':
            result=import_review(args.csv,args.key,args.reviewer)
            with args.output.open('x') as destination:
                json.dump(result,destination,indent=2,ensure_ascii=False,allow_nan=False)
                destination.write('\n')
            print(json.dumps(dict(summary=result['summary'],missing_written_rationales=result['missing_written_rationales']),indent=2))
        else:
            from fincheck.model import load_env
            load_env(ROOT)
            print(json.dumps(build(ROOT,args.results,args.f1_review,args.writeup,args.output,args.dry_run),indent=2))
    except (ValueError,OSError,KeyError,subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__=='__main__':main()
