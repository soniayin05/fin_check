import argparse
from pathlib import Path

from fincheck.memo import artifact_dir, pdf_module
from fincheck.model import ModelError, load_env
from .core import GeminiVision, extract_visual, prepare_document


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


def main():
    parser=argparse.ArgumentParser(description='Optional image/scanned-page review alongside the frozen FinCheck runtime')
    sub=parser.add_subparsers(dest='command',required=True)
    serve_parser=sub.add_parser('serve');serve_parser.add_argument('--port',type=int,default=8766)
    extract=sub.add_parser('extract');extract.add_argument('file',type=Path);extract.add_argument('--pages',default='1');extract.add_argument('--context',default='');extract.add_argument('--dry-run',action='store_true')
    sub.add_parser('demo')
    args=parser.parse_args();root=Path(__file__).resolve().parent.parent;load_env(root)
    try:
        if args.command=='serve':
            from .web import serve
            serve(root,args.port)
        elif args.command=='demo':
            print(demo(artifact_dir(root,'visual-demo')))
        else:
            pages=[int(p.strip()) for p in args.pages.split(',')]
            target=artifact_dir(root,'visual-input');document=prepare_document(args.file,target)
            if not 1<=len(pages)<=3 or len(set(pages))!=len(pages) or any(not 1<=p<=len(document['pages']) for p in pages):
                raise ValueError('Select one to three distinct existing pages')
            if args.dry_run:print(f'Prepared {len(document["pages"])} page(s); planned vision calls: {len(pages)}; calls made: 0')
            else:
                bundle=extract_visual(target,document,pages,GeminiVision(),args.context)
                print(f'Readings: {len(bundle["claims"])}; issues: {len(bundle["issues"])}; vision calls: {bundle["model_calls"]}')
            print(f'Artifacts: {target}')
    except (ValueError,OSError,ModelError) as error:parser.error(str(error))


if __name__=='__main__':main()
