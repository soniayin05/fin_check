"""Export inspectable evidence and collect genuine manual judgments, offline."""

import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random

from .evaluation import load_cases, redact, summarize


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    Path(path).write_text(redact(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False))+'\n')


def safe_result(value):
    if isinstance(value, dict):
        return {k:safe_result(v) for k,v in value.items() if k not in {'thoughtSignature', 'model_explanation'}}
    if isinstance(value, list):
        return [safe_result(v) for v in value]
    return value


def export_evaluation(directory, cases_path, output):
    directory, output = Path(directory), Path(output)
    meta = json.loads((directory/'metadata.json').read_text())
    summary = json.loads((directory/'summary.json').read_text())
    if summary.get('run_status') != 'complete':
        raise ValueError('Export only a completed comparison; preserve partial runs separately')
    if sha(cases_path) != meta.get('cases_sha256'):
        raise ValueError('Cases differ from the evaluated version')
    cases = {c['id']:c for c in load_cases(cases_path)}
    rows = [json.loads(line) for line in (directory/'results.jsonl').read_text().splitlines() if line.strip()]
    if len(rows) != summary.get('scheduled_runs'):
        raise ValueError('Completed result count differs from scheduled runs')
    artifacts, review_rows, mapping, breakdown = [], [], [], {}
    identities = set()
    for row in rows:
        identity = (row['case_id'], row['system'], row['repeat'])
        if identity in identities or row['case_id'] not in cases:
            raise ValueError('Duplicate run or unknown case')
        identities.add(identity)
        trace = Path(row['trace'])
        if not trace.is_file():
            raise ValueError('Missing original trace; export on the original machine')
        run = json.loads(trace.read_text())
        if run.get('claim') != cases[row['case_id']]['claim']:
            raise ValueError('Trace input differs from its case')
        filename=f'run-{len(artifacts)+1:04d}.json'
        artifacts.append((filename, dict(case=cases[row['case_id']], attempt={k:v for k,v in row.items() if k!='trace'},
                                       output=safe_result(run.get('result')), events=safe_result(run.get('events', [])),
                                       original_trace_sha256=sha(trace))))
        for event in run.get('events', []):
            # Model and tool spans are separate observations; never sum both as wall time.
            key=(row['system'], event.get('scope','single'), event.get('kind','other'))
            bucket=breakdown.setdefault(key,dict(calls=0,seconds=0,prompt_tokens=0,output_tokens=0,usage_missing=0))
            bucket['calls']+=1
            bucket['seconds']+=event.get('latency_seconds',0)
            if event.get('kind')=='model':
                usage=(event.get('output') or {}).get('usage')
                if not usage:bucket['usage_missing']+=1
                bucket['prompt_tokens']+=(usage or {}).get('promptTokenCount',0)
                bucket['output_tokens']+=(usage or {}).get('candidatesTokenCount',0)
        answer_id=hashlib.sha256(('|'.join(map(str,identity))+'|'+sha(trace)).encode()).hexdigest()[:20]
        answer=json.dumps(safe_result(run.get('result')),ensure_ascii=False,sort_keys=True)
        reference=json.dumps(cases[row['case_id']]['expected'],ensure_ascii=False,sort_keys=True)
        review_rows.append(dict(answer_id=answer_id,claim=run['claim'],reference=reference,answer=answer,
                                grade='',reason=''))
        mapping.append(dict(answer_id=answer_id,case_id=row['case_id'],system=row['system'],repeat=row['repeat'],
                            claim=run['claim'],reference=reference,answer=answer,attempt=row))
    # All validation precedes creating an output directory.
    output.mkdir(parents=True,exist_ok=False)
    for filename, artifact in artifacts:
        save(output/filename,artifact)
    save(output/'metadata.json',meta)
    save(output/'summary.json',summary)
    save(output/'step-breakdown.json',dict(
        groups=[dict(system=k[0],scope=k[1],kind=k[2],**v) for k,v in sorted(breakdown.items())],
        note='Span totals, not end-to-end wall time. Includes primary and repeat runs; see per-attempt files. Actual billing is unavailable.'))
    random.Random(0).shuffle(review_rows)
    with (output/'manual-review.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['answer_id','claim','reference','answer','grade','reason'])
        writer.writeheader();writer.writerows(review_rows)
    save(output/'review-key.json',dict(rows=mapping,grading_method='Manual scoring by the named project author; no model judge.'))
    (output/'REVIEW.md').write_text('''# Manual review

Read each claim, reference and original evidence in the answer. Do not copy AI
suggested scores. Fill grade 1 only when the answer resolves the core question
correctly with the right entity, period, units and supporting evidence. Reject
material factual errors, unsupported additions or wrong/missing core answers.
Equivalent wording and correct inputs for simple arithmetic are acceptable;
omitting an optional detail is not itself a failure. Grade a justified missing-
evidence answer against the bounded dataset, not against all public knowledge.
Record a reason for every judgment. Leave generated text unchanged.

System identities and existing automatic scores are absent from the CSV.
The local review-key.json restores them after review. This is author manual
review, not an external independent judge-validation experiment. Programmatic
checks still apply and cannot be overridden by a favorable manual judgment.
The exporter strips thought signatures, not all potentially private content;
inspect/redact evidence before committing or submitting it.
''')
    return dict(output=str(output),runs=len(rows),manual_answers=len(review_rows),model_calls=0)


def grade_review(path, reviewer):
    path=Path(path)
    if not reviewer.strip():raise ValueError('Name the person who actually read and graded the answers')
    key=json.loads((path.parent/'review-key.json').read_text())
    expected={r['answer_id']:r for r in key['rows']}
    with path.open(newline='') as f:rows=list(csv.DictReader(f))
    if len(rows)!=len(expected) or {r['answer_id'] for r in rows}!=set(expected):
        raise ValueError('Manual review must contain every saved answer exactly once')
    combined=[]
    for row in rows:
        original=expected[row['answer_id']]
        if any(row.get(k)!=original[k] for k in ('claim','reference','answer')):
            raise ValueError('Keep claim, reference and answer intact; edit only grade/reason')
        if row['grade'].strip() not in {'0','1'} or not row['reason'].strip():
            raise ValueError('Every answer needs grade 0/1 and a written reason')
        attempt=dict(original['attempt'])
        failures=list(attempt['score']['failures'])
        if row['grade'].strip()=='0':failures.append('manual_content_or_support')
        attempt['score']=dict(passed=not failures,failures=failures)
        combined.append(attempt)
    result=dict(grading_method='Programmatic constraints AND author manual content/evidence grading; no model judge',
                reviewer=reviewer.strip(),reviewed_at=datetime.now(timezone.utc).isoformat(),
                review_sha256=sha(path),summary=summarize(combined),decisions=rows)
    save(path.parent/'manually-reviewed-results.json',result)
    return dict(reviewer=result['reviewer'],summary=result['summary'],output=str(path.parent/'manually-reviewed-results.json'))
