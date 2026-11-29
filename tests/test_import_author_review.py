"""Synthetic import checks; these fixtures are not human evaluation scores."""
import csv
import json
from pathlib import Path
import tempfile
import unittest

from scripts.import_author_review import import_review


class ImportAuthorReviewTests(unittest.TestCase):
    def test_preserve_blank_rationale_and_reject_edited_answer(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            rows, key = [], []
            for system in ('no_retrieval', 'with_retrieval'):
                row = dict(answer_id=system, claim='Synthetic question', reference='Synthetic reference',
                           answer='Synthetic answer', grade='1', reason='')
                rows.append(row)
                attempt = dict(case_id='fixture', system=system, repeat=0, status='complete',
                               score=dict(passed=True, failures=[]), latency_seconds=1,
                               tool_calls=0, usage=dict(estimated_cost_usd=None, model_calls=1))
                key.append(dict(row, attempt=attempt))
            key_path = root/'key.json'
            key_path.write_text(json.dumps(dict(rows=key)))
            csv_path = root/'review.csv'
            def write_rows():
                with csv_path.open('w', newline='') as output:
                    writer = csv.DictWriter(output, fieldnames=list(rows[0]))
                    writer.writeheader(); writer.writerows(rows)
            write_rows()
            result = import_review(csv_path, key_path, 'Synthetic test reviewer')
            self.assertEqual(result['missing_written_rationales'], 2)
            self.assertEqual(result['decisions'][0]['reason'], '')
            self.assertEqual(result['summary']['primary_cases'], 1)
            rows[0]['answer'] = 'Changed synthetic answer'
            write_rows()
            with self.assertRaisesRegex(ValueError, 'was edited'):
                import_review(csv_path, key_path, 'Synthetic test reviewer')
