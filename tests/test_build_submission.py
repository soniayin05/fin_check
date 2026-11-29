"""Packaging fixtures are synthetic test data, never evaluation/human grades."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
import zipfile

from scripts.build_submission import build


class BuildSubmissionTests(unittest.TestCase):
    def test_programmatic_core_needs_no_fake_manual_core_grades(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)/'repo';root.mkdir()
            def git(*args):
                return subprocess.check_output(['git','-c','user.name=Test fixture','-c','user.email=test@example.invalid',*args],cwd=root,stderr=subprocess.DEVNULL)
            git('init')
            for name in ['fincheck','data/facts','data/indexes','evals/heldout','evals/results/core','docs']:
                (root/name).mkdir(parents=True,exist_ok=True)
            code=root/'fincheck/__init__.py';code.write_text('# fixture\n')
            facts=root/'data/facts/observations.json';facts.write_text('{}')
            index=root/'data/indexes/passages.json';index.write_text('[]')
            cases=root/'evals/heldout/claims.jsonl';cases.write_text('fixture case file')
            (root/'evals/heldout/case-manifest.json').write_text(json.dumps(dict(reviewed_by='Test fixture',reviewed_at='fixture')))
            results=root/'evals/results/core'
            for i in range(140):(results/f'run-{i:04d}.json').write_text('{"test_fixture":true}')
            summary=dict(run_status='complete',primary_cases=25,completed_runs=140)
            (results/'summary.json').write_text(json.dumps(summary))
            metadata=dict(split='heldout',git_commit='fixture',repeats=3,repeat_ids=list('abcde'),
                          code_sha256={'__init__.py':hashlib.sha256(code.read_bytes()).hexdigest()},
                          cases_sha256=hashlib.sha256(cases.read_bytes()).hexdigest(),
                          facts_sha256=hashlib.sha256(facts.read_bytes()).hexdigest(),
                          index_sha256=hashlib.sha256(index.read_bytes()).hexdigest())
            (results/'metadata.json').write_text(json.dumps(metadata))
            manual=root/'evals/results/f1.json'
            manual.write_text(json.dumps(dict(reviewer='Synthetic test fixture, not actual review',
                decisions=[dict(grade='1',reason='Synthetic fixture only') for _ in range(60)],
                summary=dict(primary_cases=20,systems=dict(no_retrieval={},with_retrieval={}),
                             repeated_cases={str(i):[{}, {}, {}] for i in range(10)}))))
            git('add','.');git('commit','-m','Synthetic packaging fixture')
            (root/'docs/LABELING_REVIEW.md').write_text('Untracked private fixture')
            (root/'.env').write_text('Untracked configuration fixture')
            pdf=Path(directory)/'author.pdf';pdf.write_bytes(b'%PDF-test-fixture')
            out=Path(directory)/'submission.zip'
            result=build(root,results,manual,pdf,out)
            self.assertTrue(result['archive_created'])
            with zipfile.ZipFile(out) as archive:
                self.assertIn('source/data/indexes/passages.json',archive.namelist())
                self.assertIn('git-log-stat.txt',archive.namelist())
                self.assertNotIn('source/docs/LABELING_REVIEW.md',archive.namelist())
                self.assertNotIn('source/.env',archive.namelist())
            facts.write_text('{"changed":true}')
            git('add','data/facts/observations.json');git('commit','-m','Change synthetic frozen input')
            with self.assertRaisesRegex(ValueError,'Frozen data changed'):
                build(root,results,manual,pdf,Path(directory)/'blocked.zip')
