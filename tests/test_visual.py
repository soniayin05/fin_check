"""Visual extension contracts on synthetic fixtures; no live scoring is mocked."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from fincheck.memo import pdf_module, write_json
from fincheck.model import ModelError
from fincheck_visual.__main__ import demo
from fincheck_visual.core import (GeminiVision, check_visual, extract_visual,
                                 prepare_document, validate_reading)
from fincheck_visual.web import VisualApplication

ROOT=Path(__file__).resolve().parent.parent


def reading(**changes):
    return dict(dict(statement='Microsoft revenue was 245.1 billion USD in FY2024.',
        visible_text='MSFT FY2024 annual revenue USD billions 245.1',company='MSFT',
        period='FY2024',metric='revenue',operation='fact',value='245.1',unit='USD_billions',
        qualifiers=[],bbox=[100,100,500,700],reading='label',notes=''),**changes)


class FakeVision:
    model='synthetic-test-only'
    def __init__(self,items=None,error=None):self.items=items if items is not None else [reading()];self.error=error;self.calls=0
    def read_image(self,image,prompt):
        self.calls+=1
        if self.error:raise self.error
        return dict(text=json.dumps(dict(claims=self.items,issues=[])),usage={'totalTokenCount':1},retries=0)


class VisualTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.source=self.root/'fixture';self.source.mkdir()
        demo(self.source)
        facts=self.root/'data/facts';facts.mkdir(parents=True)
        for name in ['observations.json','coverage.json']:(facts/name).write_bytes((ROOT/'data/facts'/name).read_bytes())

    def prepared(self,scanned=False,items=None):
        target=self.root/('scan' if scanned else 'image');target.mkdir()
        document=prepare_document(self.source/('demo-scanned-chart.pdf' if scanned else 'demo-chart.png'),target)
        model=FakeVision(items);bundle=extract_visual(target,document,[1],model)
        return target,document,bundle

    def approved(self,bundle):
        items=deepcopy(bundle['claims'])
        for item in items:item['approved']=True
        return dict(revision=bundle['revision'],claims=items)

    def test_image_and_scan_keep_original_hash_pixels_and_review_gate(self):
        for scanned in (False,True):
            with self.subTest(scanned=scanned):
                target,document,bundle=self.prepared(scanned)
                self.assertEqual(len(bundle['claims']),1)
                self.assertFalse(bundle['claims'][0]['approved'])
                self.assertEqual(bundle['model_calls'],1)
                self.assertLessEqual(max(document['pages'][0]['width'],document['pages'][0]['height']),1800)
                with self.assertRaisesRegex(ValueError,'Confirm at least'):
                    check_visual(self.root,target,dict(revision=0,claims=bundle['claims']))
                with patch('urllib.request.urlopen',side_effect=AssertionError('Verification must be offline')):
                    updated,report=check_visual(self.root,target,self.approved(bundle))
                self.assertEqual(report['rows'][0]['result']['verdict'],'supported')
                self.assertAlmostEqual(report['rows'][0]['result']['verified_value'],245.122)
                self.assertEqual(report['verification_model_calls'],0)
                self.assertEqual(updated['revision'],1)
                self.assertTrue((target/'visual-report-r1.html').exists())
                self.assertTrue((target/'visual-reviewed-r1.json').exists())
                with self.assertRaisesRegex(ValueError,'Review changed'):
                    check_visual(self.root,target,self.approved(bundle))

    def test_estimates_quarters_forecasts_and_qualifiers_remain_for_review(self):
        cases=[reading(reading='estimate'),reading(reading='unclear'),
               reading(statement='Microsoft Q4 FY2024 revenue was 245.1 billion USD.'),
               reading(statement='Microsoft expects revenue of 245.1 billion USD in FY2024.'),
               reading(qualifiers=['segment']),reading(period='Q4 FY2024'),reading(company='')]
        target,document,bundle=self.prepared(items=cases)
        updated,report=check_visual(self.root,target,self.approved(bundle))
        self.assertTrue(all(r['status']=='needs_review' and 'result' not in r for r in report['rows']))

    def test_corrected_literal_changes_check_and_source_tampering_is_rejected(self):
        target,document,bundle=self.prepared()
        payload=self.approved(bundle);item=payload['claims'][0]
        for key in ('statement','visible_text'):item[key]=item[key].replace('245.1','250')
        item['value']='250'
        updated,report=check_visual(self.root,target,payload)
        self.assertEqual(report['rows'][0]['result']['verdict'],'contradicted')
        (target/document['pages'][0]['image']).write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError,'Page image changed'):
            check_visual(self.root,target,self.approved(updated))

    def test_validation_rejects_bad_boxes_and_uncopied_values(self):
        for changes in [dict(bbox=[0,0,0,1]),dict(bbox=[False,0,1,1]),dict(bbox=[0,0,1001,1]),
                        dict(value='245100000000'),dict(qualifiers='forecast'),dict(operation='invented')]:
            with self.subTest(changes=changes),self.assertRaises(ValueError):validate_reading(reading(**changes),1,1)

    def test_image_contents_limits_page_budget_and_model_errors(self):
        invalid=self.source/'bad.png';invalid.write_bytes(b'not an image')
        with self.assertRaisesRegex(ValueError,'contents'):prepare_document(invalid,self.root/'bad')
        target,document,bundle=self.prepared()
        model=FakeVision()
        for pages in ([1,1],[2],[1,2,3,4],[True]):
            with self.assertRaises(ValueError):extract_visual(target,document,pages,model)
        self.assertEqual(model.calls,0)
        failed=extract_visual(target,document,[1],FakeVision(error=ModelError('Synthetic quota error')))
        self.assertEqual(failed['model_calls'],1)
        self.assertEqual(failed['claims'],[])
        trace=json.loads((target/'visual-trace.json').read_text())
        self.assertEqual(trace['events'][0]['status'],'error')

    def test_jpeg_and_oversized_header(self):
        module=pdf_module()
        jpg=self.source/'chart.jpg'
        jpg.write_bytes(module.Pixmap(str(self.source/'demo-chart.png')).tobytes('jpeg'))
        document=prepare_document(jpg,self.root/'jpeg')
        self.assertEqual(document['kind'],'image')
        large=bytearray((self.source/'demo-chart.png').read_bytes())
        large[16:20]=(100000).to_bytes(4,'big')
        path=self.source/'large.png';path.write_bytes(large)
        with self.assertRaisesRegex(ValueError,'20 megapixels'):
            prepare_document(path,self.root/'large')

    def test_missing_coverage_and_benign_scope_labels(self):
        target,document,bundle=self.prepared(items=[reading(qualifiers=['annual','company-wide']),
            reading(statement='Microsoft revenue was 245.1 billion USD in FY2031.',
                    visible_text='MSFT FY2031 245.1',period='FY2031')])
        updated,report=check_visual(self.root,target,self.approved(bundle))
        self.assertEqual([r['result']['verdict'] for r in report['rows']],['supported','insufficient_evidence'])

    def test_adapter_sends_real_inline_image_and_retains_usage(self):
        with patch.dict('os.environ',{'GEMINI_API_KEY':'synthetic-test-key'}):model=GeminiVision()
        reply=dict(content=dict(parts=[dict(text='{"claims":[],"issues":[]}')]),usage={'totalTokenCount':3},retries=0)
        with patch.object(model,'_post',return_value=reply) as request:
            result=model.read_image(b'synthetic-image','read')
        part=request.call_args.args[0]['contents'][0]['parts'][1]
        self.assertEqual(part['inlineData']['mimeType'],'image/png')
        self.assertTrue(part['inlineData']['data'])
        self.assertEqual(result['usage'],reply['usage'])

    def test_upload_async_and_independent_sessions(self):
        app=VisualApplication(self.root);self.addCleanup(app.executor.shutdown)
        # Executor completion is deterministic here, not a polling/sleep test.
        def immediate(task):task()
        with patch.object(app.executor,'submit',side_effect=immediate),patch('fincheck_visual.web.GeminiVision',return_value=FakeVision()):
            identifier=app.visual_upload(dict(visual=('chart.png',(self.source/'demo-chart.png').read_bytes()),pages='1'))
        state=app.snapshot(identifier)
        self.assertEqual(state['status'],'review')
        self.assertEqual(state['pages'][0]['page'],1)
        checked=app.visual_check(identifier,self.approved(state))
        self.assertEqual(checked['report']['rows'][0]['result']['verdict'],'supported')
        self.assertFalse(app.busy)
        with self.assertRaises(ValueError):app.visual_check('other',self.approved(state))
