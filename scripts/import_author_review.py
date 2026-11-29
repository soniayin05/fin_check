"""Import actual author scores without inventing omitted written rationales.

Post-evaluation analysis only. The evaluated runtime and original answers stay
unchanged. Unlike the interactive CLI, a blank reason is recorded as a reporting
limitation rather than replaced with an AI-authored human rationale.
"""
import argparse
import copy
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fincheck.evaluation import summarize
from fincheck.stats import paired_bootstrap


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


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--key', required=True, type=Path)
    parser.add_argument('--reviewer', required=True)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    result = import_review(args.csv, args.key, args.reviewer)
    with args.output.open('x') as destination:
        json.dump(result, destination, indent=2, ensure_ascii=False, allow_nan=False)
        destination.write('\n')
    print(json.dumps(dict(summary=result['summary'], missing_written_rationales=result['missing_written_rationales']), indent=2))
