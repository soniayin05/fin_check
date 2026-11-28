from pathlib import Path
import unittest

from fincheck.agent import Agent
from fincheck.scope import validate_scope, checked_scope
from fincheck.retrieval import PassageStore
from fincheck.tools import FactStore
from fincheck.evaluation import score_run
from test_agent import PLAN, ScriptedModel
from test_numeric_stage import call, final
from test_workflow import Script, protocol, PLAN as SCOPED_PLAN, APPROVE, call as tool
from fincheck.workflow import Workflow

ROOT = Path(__file__).resolve().parents[1]


class ScopeTests(unittest.TestCase):
    def test_wrong_year_cannot_be_used_to_contradict_missing_year(self):
        facts = FactStore(ROOT/'data/sample/financial_facts.json')
        model = ScriptedModel([PLAN, call('250', year=2024), call('250', year=2030),
                               final('insufficient_evidence', evidence_ids=[])])
        run = Agent(facts, PassageStore(), model).run('Microsoft revenue was $250B in FY2030.')
        self.assertEqual(run['status'], 'complete')
        self.assertIn('Tool year', run['events'][3]['output']['error'])
        self.assertEqual(run['result']['checked_scope'], dict(company='MSFT', fiscal_year=2030))
        self.assertTrue(score_run(run, dict(verdict='insufficient_evidence', company='MSFT', fiscal_year=2030))['passed'])
        self.assertNotIn('verified_value', run['result'])

    def test_company_mismatch_and_ambiguous_periods(self):
        with self.assertRaises(ValueError):
            validate_scope('Apple revenue in FY2024.', dict(company='MSFT', year=2024))
        validate_scope('Revenue in FY2024 versus FY2023.', dict(company='MSFT', year=2023))
        self.assertIsNone(checked_scope([]))
        self.assertIsNone(checked_scope([dict(company='MSFT', year=2024), dict(company='MSFT', year=2023)]))

    def test_batch_reads_preserve_required_evidence_and_reduce_calls(self):
        facts, calc, draft, reads = protocol()
        ids = [r['args']['source_id'] for r in reads]
        model = Script([SCOPED_PLAN, calc, draft, tool('read_evidence_batch', source_ids=ids), APPROVE])
        run = Workflow(facts, PassageStore(), model).run('Microsoft revenue was $245.1B in FY2024.')
        self.assertEqual(run['status'], 'complete')
        self.assertEqual(run['tool_calls'], 5)
        self.assertEqual(set(run['result']['review']['original_evidence_read']), set(ids))

    def test_batch_read_does_not_allow_arbitrary_source(self):
        facts, calc, draft, reads = protocol()
        model = Script([SCOPED_PLAN, calc, draft,
                        tool('read_evidence_batch', source_ids=['unrelated']), reads, APPROVE])
        run = Workflow(facts, PassageStore(), model).run('Microsoft revenue was $245.1B in FY2024.')
        self.assertEqual(run['status'], 'complete')
        self.assertTrue(any('draft dependencies' in e.get('output', {}).get('error', '') for e in run['events']))
