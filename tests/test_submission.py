import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
import zipfile

from fincheck.submission import package


class SubmissionTests(unittest.TestCase):
    def test_archive_and_deleted_credential_detection(self):
        with tempfile.TemporaryDirectory() as directory:
            base=Path(directory);root=base/'repo';root.mkdir()
            def git(*args):
                return subprocess.check_output(['git','-c','user.name=Test fixture','-c','user.email=test@example.invalid',*args],cwd=root,stderr=subprocess.DEVNULL)
            git('init');(root/'fincheck').mkdir();code=root/'fincheck/__init__.py';code.write_text('# fixture\n')
            git('add','.');git('commit','-m','Fixture')
            evidence=base/'evidence';evidence.mkdir();sheet=evidence/'manual-review.csv';sheet.write_text('fixture')
            metadata=dict(split='heldout',repeats=3,repeat_ids=['a','b','c','d','e'],git_commit=git('rev-parse','HEAD').decode().strip(),
                          code_sha256={'__init__.py':hashlib.sha256(code.read_bytes()).hexdigest()})
            (evidence/'metadata.json').write_text(json.dumps(metadata))
            (evidence/'summary.json').write_text(json.dumps(dict(primary_cases=25,run_status='complete')))
            (evidence/'manually-reviewed-results.json').write_text(json.dumps(dict(reviewer='Actual reviewer',decisions=[{}],review_sha256=hashlib.sha256(sheet.read_bytes()).hexdigest())))
            pdf=base/'report.pdf';pdf.write_bytes(b'%PDF-fixture')
            out=base/'submission.zip';package(root,evidence,pdf,out)
            with zipfile.ZipFile(out) as archive:self.assertIn('git-log-stat.txt',archive.namelist())
            secret=root/'deleted.txt';secret.write_text('AIza'+'X'*35)
            git('add','.');git('commit','-m','Dummy credential fixture');secret.unlink()
            git('add','-u');git('commit','-m','Delete dummy credential')
            with self.assertRaisesRegex(ValueError,'Possible credential'):
                package(root,evidence,pdf,base/'blocked.zip')
