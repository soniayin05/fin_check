"""Package evaluated source and evidence after F1 manual grading and author write-up.

This post-evaluation utility does not change agent/scoring runtime or require
redundant human grades for already programmatically checked numeric core cases.
"""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import zipfile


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
    if any(r.get('grade') not in ('0','1') or not r.get('reason','').strip() for r in manual['decisions']):
        raise ValueError('Every F1 answer needs an actual grade/reason')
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


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results',type=Path,default=Path('evals/results/heldout_20261128'))
    parser.add_argument('--f1-review',type=Path,required=True)
    parser.add_argument('--writeup',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--dry-run',action='store_true')
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    sys.path.insert(0,str(root))
    from fincheck.model import load_env
    load_env(root)
    try:print(json.dumps(build(root,args.results,args.f1_review,args.writeup,args.output,args.dry_run),indent=2))
    except (ValueError,OSError,KeyError,subprocess.CalledProcessError) as error:parser.error(str(error))
