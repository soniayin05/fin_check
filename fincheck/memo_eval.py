"""Offline memo evaluation against explicit, separately authored reference claims.

Exact page/quote matches are deliberately conservative. No model judges are used.
Semantic equivalence and atomicity require separate human adjudication.
"""

import hashlib
import json
from pathlib import Path


def evaluate_memo(claims_path, gold_path, report_path=None):
    def read(path):
        return json.loads(Path(path).read_text())

    bundle, gold = read(claims_path), read(gold_path)
    predicted, references = bundle.get('claims'), gold.get('claims')
    if not isinstance(predicted, list) or not isinstance(references, list) or not references:
        raise ValueError('Supply extracted claims and nonempty reference claims arrays')

    def key(row):
        if not isinstance(row, dict) or type(row.get('page')) is not int or row['page'] < 1:
            raise ValueError('Every claim requires a positive page number')
        if not isinstance(row.get('quote'), str) or not row['quote'].strip():
            raise ValueError('Every claim requires a nonempty exact quotation')
        return row['page'], row['quote']

    reference_keys = [key(row) for row in references]
    if len(set(reference_keys)) != len(reference_keys):
        raise ValueError('Duplicate reference page/quote pairs are ambiguous')
    predicted_keys = [key(row) for row in predicted]
    memo_hash = bundle.get('memo_sha256')
    if gold.get('memo_sha256') and gold['memo_sha256'] != memo_hash:
        raise ValueError('Reference labels belong to a different memo')
    report = read(report_path) if report_path else None
    if report is not None:
        if not memo_hash or report.get('memo_sha256') != memo_hash:
            raise ValueError('Verification report belongs to a different memo')
        digest = hashlib.sha256(Path(claims_path).read_bytes()).hexdigest()
        if report.get('claims_sha256') != digest:
            raise ValueError('Verification report belongs to a different claims revision')
    verified = {}
    for row in report.get('rows', []) if report else []:
        k = key(row.get('claim'))
        if k in verified:
            raise ValueError('Duplicate report page/quote pairs are ambiguous')
        verified[k] = row
    found = {}
    duplicates = 0
    for k, row in zip(predicted_keys, predicted):
        if k in found:
            duplicates += 1
        else:
            found[k] = row
    rows = []
    for k, reference in zip(reference_keys, references):
        actual = found.get(k)
        checks = {}
        # Optional gold metadata must be explicitly supplied, never inferred.
        for field in ('company', 'metric', 'period', 'value', 'unit', 'claim_type'):
            if field in reference:
                checks[field] = actual is not None and actual.get(field) == reference[field]
        if 'qualifiers' in reference:
            qualifiers = reference['qualifiers']
            if not isinstance(qualifiers, list) or any(not isinstance(q, str) or not q or q not in k[1] for q in qualifiers):
                raise ValueError('Reference qualifiers must be exact substrings of the quote')
            checks['qualifiers'] = actual is not None and all(q in actual.get('qualifiers', []) for q in qualifiers)
        result = verified.get(k)
        if report is not None and 'expected_status' in reference:
            checks['status'] = result is not None and result.get('status') == reference['expected_status']
        if report is not None and 'expected_verdict' in reference:
            checks['verdict'] = (result is not None and result.get('status') == 'complete'
                                 and result.get('result', {}).get('verdict') == reference['expected_verdict'])
        if report is not None and 'verified_value' in reference:
            value = result.get('result', {}).get('verified_value') if result else None
            tolerance = reference.get('tolerance', 0)
            if not isinstance(tolerance, (int, float)) or tolerance < 0:
                raise ValueError('Correction tolerance must be nonnegative')
            checks['correction_value'] = (type(value) in (int, float)
                                          and abs(value-reference['verified_value']) <= tolerance)
        if report is not None and 'verified_unit' in reference:
            checks['correction_unit'] = result is not None and result.get('result', {}).get('verified_unit') == reference['verified_unit']
        rows.append(dict(page=k[0], quote=k[1], extracted=actual is not None, checks=checks))
    matched = sum(row['extracted'] for row in rows)
    fields = sorted({field for row in rows for field in row['checks']})
    result = dict(
        kind='memo-exact-match-evaluation', gold_note=gold.get('note', ''),
        reference_claims=len(references), extracted_claims=len(predicted), matched_claims=matched,
        extraction_recall=matched/len(references),
        extraction_precision=matched/len(predicted) if predicted else None,
        duplicate_extractions=duplicates,
        unexpected_extractions=[dict(page=k[0], quote=k[1]) for k in found if k not in reference_keys],
        checks={field: dict(passed=sum(row['checks'].get(field, False) for row in rows),
                            total=sum(field in row['checks'] for row in rows)) for field in fields},
        rows=rows, model_calls=0,
        limitations='Exact page/quote coverage only. Atomicity, semantic matches and evidence support need human adjudication. Reference provenance is supplied by the author, not certified by this tool.')
    result['input_sha256'] = {name: hashlib.sha256(Path(path).read_bytes()).hexdigest()
                              for name, path in [('claims', claims_path), ('gold', gold_path), ('report', report_path)] if path}
    return result
