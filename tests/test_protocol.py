from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from fincheck.protocol import validate_heldout


class ProtocolTests(unittest.TestCase):
    def test_protocol_gates_counts_repeats_provenance_and_dev_overlap(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);dev=root/'evals/dev';dev.mkdir(parents=True)
            cases=[dict(id=f'case-{i}',claim=f'Revenue was ${i}B in FY2024.') for i in range(25)]
            path=root/'cases.jsonl';path.write_text(''.join(json.dumps(c)+'\n' for c in cases))
            freeze=root/'freeze.json';freeze.write_text(json.dumps(dict(created_at='2026-11-28T01:00:00+00:00')))
            repeats=[c['id'] for c in cases[:5]]
            with self.assertRaisesRegex(ValueError,'25 distinct'):
                validate_heldout(root,path,cases[:24],freeze,None,3,repeats)
            with self.assertRaisesRegex(ValueError,'three total'):
                validate_heldout(root,path,cases,freeze,None,1,repeats)
            manifest=root/'manifest.json'
            fields=dict(author='Named author',reviewed_by='Actual reviewer',grading_method='Programmatic and manual',
                        created_at='2026-11-28T02:00:00+00:00',reviewed_at='2026-11-28T03:00:00+00:00',
                        freeze_sha256=hashlib.sha256(freeze.read_bytes()).hexdigest(),
                        cases_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),inspection_count_before_primary=0)
            manifest.write_text(json.dumps(fields))
            self.assertEqual(validate_heldout(root,path,cases,freeze,manifest,3,repeats)['author'],'Named author')
            (dev/'claims.jsonl').write_text(json.dumps(cases[0])+'\n')
            with self.assertRaisesRegex(ValueError,'previously inspected'):
                validate_heldout(root,path,cases,freeze,manifest,3,repeats)
