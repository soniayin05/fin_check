"""Preflight gates for a documented solo held-out evaluation, not a certificate."""

from datetime import datetime
import hashlib
import json
from pathlib import Path
import re


def validate_heldout(root,cases_path,cases,freeze_path,manifest_path,repeats,repeat_ids):
    if len(cases)<25:raise ValueError('Solo held-out evaluation requires at least 25 distinct cases')
    if repeats<3 or len(set(repeat_ids))<5:
        raise ValueError('Preselect at least five cases for at least three total runs per system')
    def normalize(text):return re.sub(r'\W+','',text.casefold())
    claims=[normalize(c['claim']) for c in cases]
    if len(set(claims))!=len(claims):raise ValueError('Held-out inputs must be distinct')
    dev=set()
    for path in (Path(root)/'evals/dev').glob('*.jsonl'):
        for line in path.read_text().splitlines():
            if line.strip():
                row=json.loads(line)
                if 'claim' in row:dev.add(normalize(row['claim']))
    if set(claims)&dev:raise ValueError('Held-out cases contain previously inspected development inputs')
    if not manifest_path:raise ValueError('Supply --case-manifest with authorship and actual review provenance')
    manifest=json.loads(Path(manifest_path).read_text())
    freeze=json.loads(Path(freeze_path).read_text())
    if manifest.get('freeze_sha256')!=hashlib.sha256(Path(freeze_path).read_bytes()).hexdigest():
        raise ValueError('Case manifest does not identify this freeze')
    if manifest.get('cases_sha256')!=hashlib.sha256(Path(cases_path).read_bytes()).hexdigest():
        raise ValueError('Case file changed after provenance was recorded')
    if any(not isinstance(manifest.get(k),str) or not manifest[k].strip()
           for k in ('author','reviewed_by','grading_method','created_at','reviewed_at')):
        raise ValueError('Record case author, actual reviewer, grading method and creation/review dates')
    try:
        frozen=datetime.fromisoformat(freeze['created_at'])
        created=datetime.fromisoformat(manifest['created_at'])
        reviewed=datetime.fromisoformat(manifest['reviewed_at'])
        if any(t.tzinfo is None for t in (frozen,created,reviewed)) or not frozen<=created<=reviewed:
            raise ValueError('Cases must be created and reviewed after the freeze, with timezone-aware dates')
    except (KeyError,TypeError):raise ValueError('Invalid provenance dates') from None
    if manifest.get('inspection_count_before_primary')!=0:
        raise ValueError('Previously inspected test outcomes must be treated as dev; use fresh cases')
    return manifest
