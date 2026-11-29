import argparse
from pathlib import Path
from fincheck.memo import artifact_dir
from fincheck.model import ModelError, load_env
from .core import GeminiVision, extract_visual, prepare_document
from .examples import demo, make_samples


def main():
    parser=argparse.ArgumentParser(description='Optional image/scanned-page review alongside the frozen FinCheck runtime')
    sub=parser.add_subparsers(dest='command',required=True)
    serve_parser=sub.add_parser('serve');serve_parser.add_argument('--port',type=int,default=8766)
    extract=sub.add_parser('extract');extract.add_argument('file',type=Path);extract.add_argument('--pages',default='1');extract.add_argument('--context',default='');extract.add_argument('--dry-run',action='store_true')
    sub.add_parser('demo')
    args=parser.parse_args();root=Path(__file__).resolve().parents[2];load_env(root)
    try:
        if args.command=='serve':
            from .web import serve
            serve(root,args.port)
        elif args.command=='demo':
            target=artifact_dir(root,'visual-demo')
            demo(target);make_samples(target)
            print(f'Samples: {target}')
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
