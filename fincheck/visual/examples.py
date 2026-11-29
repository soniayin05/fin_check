"""Exact synthetic visual fixtures; no API calls or financial lookups."""
from pathlib import Path
import json
from fincheck.memo import pdf_module


def demo(target):
    """Clearly labeled synthetic development fixtures, not final eval evidence."""
    module=pdf_module()
    with module.open() as doc:
        page=doc.new_page(width=700,height=480)
        page.insert_text((35,35),'FinCheck visual development example (synthetic)',fontsize=19)
        page.insert_text((35,75),'Microsoft (MSFT) company-wide annual revenue',fontsize=17)
        page.insert_text((35,102),'USD billions; fiscal years ended June 30',fontsize=14)
        for x,height,label,value in [(140,160,'FY2023','211.9'),(370,185,'FY2024','245.1')]:
            page.draw_rect(module.Rect(x,370-height,x+100,370),color=(.15,.35,.65),fill=(.15,.35,.65))
            page.insert_text((x+12,355-height),value,fontsize=19)
            page.insert_text((x+8,402),label,fontsize=17)
        page.insert_text((35,450),'Check the printed labels. Do not infer exact values from bar heights.',fontsize=12)
        pix=page.get_pixmap(matrix=module.Matrix(1.5,1.5),alpha=False)
        image=target/'demo-chart.png';pix.save(str(image))
    with module.open() as scanned:
        page=scanned.new_page(width=700,height=480)
        page.insert_image(page.rect,filename=str(image))
        scanned.save(str(target/'demo-scanned-chart.pdf'))
    return image


def make_chart(target, filename, title, values, labeled=True):
    module=pdf_module()
    with module.open() as doc:
        page=doc.new_page(width=760,height=500)
        page.insert_text((35,36),'SYNTHETIC TEST IMAGE - NOT AN ISSUER DOCUMENT',fontsize=15,color=(.5,.15,.15))
        page.insert_text((35,78),title,fontsize=19)
        page.insert_text((35,108),'Microsoft (MSFT): company-wide annual revenue, USD billions',fontsize=15)
        page.insert_text((35,135),'Fiscal years ended June 30',fontsize=13)
        xs=[180] if len(values)==1 else [145,440]
        for x,(year,value) in zip(xs,values):
            height=175*float(value)/245.1
            page.draw_rect(module.Rect(x,395-height,x+110,395),color=(.13,.35,.63),fill=(.13,.35,.63))
            if labeled:page.insert_text((x+10,380-height),value,fontsize=22)
            page.insert_text((x+9,427),'FY'+str(year),fontsize=18)
        page.insert_text((35,470),'Read printed values only. Bar heights do not establish exact numbers.',fontsize=12)
        pix=page.get_pixmap(matrix=module.Matrix(1.5,1.5),alpha=False)
        pix.save(str(target/filename))


def make_samples(target):
    target=Path(target)
    target.mkdir(parents=True,exist_ok=True)
    definitions=[
        ('sample-correct.png','Labeled annual revenue',[(2023,'211.9'),(2024,'245.1')],True,
         'After reviewing the readings: supported for both rounded values.'),
        ('sample-incorrect.png','A revenue claim to verify',[(2024,'250.0')],True,
         'After reviewing the 250.0 reading: contradicted; cached FY2024 value is about 245.122 USD billions.'),
        ('sample-missing-year.png','A period outside the loaded numeric snapshot',[(2031,'300.0')],True,
         'After reviewing FY2031: insufficient evidence in the current snapshot, not contradicted.'),
        ('sample-unlabeled.png','Revenue bars without printed values',[(2023,'211.9'),(2024,'245.1')],False,
         'No exact numeric claim should be checked. Empty extraction or an estimate/unclear reading needing review is acceptable.'),
    ]
    manifest=[]
    for filename,title,values,labeled,expected in definitions:
        make_chart(target,filename,title,values,labeled)
        manifest.append(dict(file=filename,printed_values=[dict(year=y,value=v) for y,v in values] if labeled else [],
                             expected_behavior=expected))
    (target/'sample-guide.json').write_text(json.dumps(dict(kind='Synthetic UI examples, not held-out visual evaluation',
        model_calls_for_generation=0,samples=manifest),indent=2)+'\n')
    return target
