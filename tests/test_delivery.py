import csv
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from fincheck.delivery import export_evaluation,export_answer_review,grade_review


class DeliveryTests(unittest.TestCase):
    def test_answer_review_uses_saved_answers_and_leaves_ai_grades_behind(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);sheet=root/'answers.csv'
            with sheet.open('w',newline='') as f:
                writer=csv.DictWriter(f,fieldnames=['id','question','expected_answer','answer_no_retrieval','answer_with_retrieval','grade_no_retrieval','grade_with_retrieval'])
                writer.writeheader();writer.writerow(dict(id='q1',question='Question',expected_answer='Reference',answer_no_retrieval='A',answer_with_retrieval='B',grade_no_retrieval='1',grade_with_retrieval='1'))
            answers={arm:dict(text=text,seconds=1,usage={},retries=0) for arm,text in [('no_retrieval','A'),('with_retrieval','B')]}
            sheet.with_suffix('.run.json').write_text(json.dumps(dict(status='complete',config=dict(order=['q1']),answers=dict(q1=answers),pairs=dict(q1=dict(passages=[])))))
            out=root/'review';result=export_answer_review(sheet,out)
            self.assertEqual(result['manual_answers'],2)
            with (out/'manual-review.csv').open(newline='') as f:rows=list(csv.DictReader(f))
            self.assertTrue(all(row['grade']=='' for row in rows))

    def test_export_and_manual_review_preserve_machine_failures(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);run=root/'comparison';run.mkdir()
            case=dict(id='case-1',claim='Revenue was $1B.',expected=dict(verdict='supported',required_source_ids=['source']))
            cases=root/'cases.jsonl';cases.write_text(json.dumps(case)+'\n')
            (run/'metadata.json').write_text(json.dumps(dict(cases_sha256=hashlib.sha256(cases.read_bytes()).hexdigest())))
            (run/'summary.json').write_text(json.dumps(dict(run_status='complete',scheduled_runs=2)))
            attempts=[]
            for system in ['agent','baseline']:
                trace=root/(system+'.json')
                trace.write_text(json.dumps(dict(claim=case['claim'],result=dict(verdict='supported'),events=[])))
                attempts.append(dict(case_id=case['id'],system=system,repeat=0,status='complete',
                                     score=dict(passed=False,failures=['required_sources']),trace=str(trace),
                                     latency_seconds=1,tool_calls=1,usage=dict(estimated_cost_usd=None,model_calls=1)))
            (run/'results.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in attempts))
            output=root/'export';result=export_evaluation(run,cases,output)
            self.assertEqual(result['manual_answers'],2)
            sheet=output/'manual-review.csv'
            with sheet.open(newline='') as f:
                reader=csv.DictReader(f);fields=reader.fieldnames;rows=list(reader)
            self.assertNotIn('system',fields)
            with self.assertRaisesRegex(ValueError,'Every answer'):
                grade_review(sheet,'Actual reviewer')
            for row in rows:row.update(grade='1',reason='Read the answer.')
            with sheet.open('w',newline='') as f:
                writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
            result=grade_review(sheet,'Actual reviewer')
            self.assertEqual(result['summary']['systems']['agent']['passed'],0)
            self.assertEqual(result['summary']['systems']['baseline']['passed'],0)
            rows[0]['answer']='changed'
            with sheet.open('w',newline='') as f:
                writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
            with self.assertRaisesRegex(ValueError,'Keep claim'):
                grade_review(sheet,'Actual reviewer')
