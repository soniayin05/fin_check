import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from fincheck.memo_eval import evaluate_memo


class MemoEvaluationTests(unittest.TestCase):
    def test_missing_and_duplicate_claims_do_not_inflate_coverage(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            claim = dict(page=1, quote='Revenue may grow.', qualifiers=[])
            (root/'claims.json').write_text(json.dumps(dict(memo_sha256='memo', claims=[claim, claim])))
            (root/'gold.json').write_text(json.dumps(dict(claims=[
                dict(claim, qualifiers=['may']), dict(page=2, quote='Costs rose.')])) )
            result = evaluate_memo(root/'claims.json', root/'gold.json')
            self.assertEqual(result['extraction_recall'], .5)
            self.assertEqual(result['extraction_precision'], .5)
            self.assertEqual(result['duplicate_extractions'], 1)
            self.assertEqual(result['checks']['qualifiers'], dict(passed=0, total=1))

    def test_rejects_report_from_another_revision(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            claim = dict(page=1, quote='Revenue rose.')
            (root/'claims.json').write_text(json.dumps(dict(memo_sha256='memo', claims=[claim])))
            (root/'gold.json').write_text(json.dumps(dict(claims=[dict(claim, expected_verdict='supported')])))
            report = dict(memo_sha256='memo', claims_sha256='stale', rows=[])
            (root/'report.json').write_text(json.dumps(report))
            with self.assertRaisesRegex(ValueError, 'revision'):
                evaluate_memo(root/'claims.json', root/'gold.json', root/'report.json')
            report['claims_sha256'] = hashlib.sha256((root/'claims.json').read_bytes()).hexdigest()
            (root/'report.json').write_text(json.dumps(report))
            result = evaluate_memo(root/'claims.json', root/'gold.json', root/'report.json')
            self.assertEqual(result['checks']['verdict'], dict(passed=0, total=1))
