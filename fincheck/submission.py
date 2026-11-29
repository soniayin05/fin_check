"""Build a source/results/write-up archive only after recorded acceptance."""

import io
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile
import zipfile


def package(root,evidence,writeup,output,dry_run=False):
    root,evidence,writeup,output=map(Path,(root,evidence,writeup,output))
    def git(*args):return subprocess.check_output(['git',*args],cwd=root)
    if git('status','--porcelain','--','fincheck','evals','README.md','requirements.txt').strip():
        raise ValueError('Commit source and evaluation changes before creating a submission archive')
    if not writeup.is_file() or not writeup.read_bytes().startswith(b'%PDF-'):
        raise ValueError('Supply the author-written PDF write-up using --report')
    metadata=json.loads((evidence/'metadata.json').read_text())
    summary=json.loads((evidence/'summary.json').read_text())
    manual=json.loads((evidence/'manually-reviewed-results.json').read_text())
    if metadata.get('split')!='heldout' or summary.get('run_status')!='complete' or summary.get('primary_cases',0)<25:
        raise ValueError('Supply a completed exported held-out evaluation with at least 25 primary cases')
    if not manual.get('reviewer') or not manual.get('decisions'):
        raise ValueError('Complete actual author manual grading before packaging')
    if metadata.get('repeats',0)<3 or len(set(metadata.get('repeat_ids',[])))<5:
        raise ValueError('Final evaluation needs at least five cases with three total runs')
    if manual.get('review_sha256')!=hashlib.sha256((evidence/'manual-review.csv').read_bytes()).hexdigest():
        raise ValueError('Manual review CSV changed after scoring')
    current={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((root/'fincheck').glob('*.py'))}
    if not current or metadata.get('code_sha256')!=current:
        raise ValueError('Runtime code differs from evaluated version; results-only commits are allowed')
    secrets=[os.environ[k].encode() for k in ('GEMINI_API_KEY','GOOGLE_API_KEY') if os.getenv(k)]
    pattern=re.compile(rb'(?:AIza[0-9A-Za-z_-]{30,}|AQ\.[0-9A-Za-z_-]{32,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})')
    def inspect(content,label):
        if pattern.search(content) or any(secret in content for secret in secrets):
            raise ValueError('Possible credential detected in '+label+'; do not submit until investigated')
    # Inspect complete reachable history, including credentials deleted from HEAD.
    objects=git('rev-list','--objects','--all').decode().splitlines()
    for line in objects:
        object_id=line.split(' ',1)[0]
        if git('cat-file','-t',object_id).strip()==b'blob':
            inspect(git('cat-file','blob',object_id),'git object '+object_id)
    source=git('archive','--format=tar','HEAD')
    files={}
    with tarfile.open(fileobj=io.BytesIO(source)) as archive:
        for member in archive.getmembers():
            if member.isfile():
                content=archive.extractfile(member).read()
                inspect(content,member.name);files['source/'+member.name]=content
    for path in evidence.rglob('*'):
        if path.is_symlink():raise ValueError('Evidence must not contain symlinks')
        if path.is_file():
            content=path.read_bytes();inspect(content,'evaluation evidence')
            files['evaluation/'+str(path.relative_to(evidence))]=content
    log=git('log','--stat');inspect(log,'git log')
    pdf=writeup.read_bytes();inspect(pdf,'write-up')
    files['git-log-stat.txt']=log;files['writeup.pdf']=pdf
    files['submission.json']=json.dumps(dict(commit=git('rev-parse','HEAD').decode().strip(),evaluation_commit=metadata['git_commit'],
        case_count=summary['primary_cases'],note='Recorded final evaluation and author review; instructor awards rubric credit.'),indent=2).encode()
    if dry_run:return dict(ready=True,files=len(files),output=str(output),archive_created=False)
    if output.suffix.lower()!='.zip':raise ValueError('Submission output must end in .zip')
    output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED) as archive:
        for name,content in files.items():archive.writestr(name,content)
    return dict(ready=True,files=len(files),output=str(output),archive_created=True)
