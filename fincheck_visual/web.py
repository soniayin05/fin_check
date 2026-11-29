"""Opt-in visual routes alongside the unchanged FinCheck PDF/numeric UI."""
import json
from pathlib import Path
import secrets
from http.server import ThreadingHTTPServer
from socketserver import TCPServer

from fincheck.memo import artifact_dir
from fincheck.model import load_env
from fincheck.web import Application, HTML as CORE_HTML, MAX_BODY, handler as core_handler, multipart
from .core import GeminiVision, check_visual, extract_visual, prepare_document


class VisualApplication(Application):
    def visual_upload(self,fields):
        upload=fields.get('visual')
        if not isinstance(upload,tuple) or len(upload)!=2 or not isinstance(upload[1],bytes) or not upload[1]:
            raise ValueError('Choose an image or PDF')
        suffix=Path(upload[0]).suffix.lower()
        if suffix not in {'.png','.jpg','.jpeg','.pdf'} or len(upload[1])>(20 if suffix=='.pdf' else 10)*1024*1024:
            raise ValueError('Use PNG/JPEG up to 10 MiB or PDF up to 20 MiB')
        try:pages=[int(value.strip()) for value in fields.get('pages','1').split(',')]
        except (ValueError,AttributeError):raise ValueError('Enter page numbers such as 1 or 1,3') from None
        if not 1<=len(pages)<=3 or len(set(pages))!=len(pages) or any(not 1<=p<=10 for p in pages):
            raise ValueError('Select one to three distinct pages from 1 to 10')
        context=fields.get('context','')
        if not isinstance(context,str) or len(context)>1000:raise ValueError('Context hint is too long')
        with self.lock:
            if self.busy:raise ValueError('A task is running; wait for it to finish')
            if len(self.jobs)>=20:raise ValueError('Session limit reached; restart the application')
            identifier=secrets.token_hex(16);directory=artifact_dir(self.root,'visual-input')
            self.jobs[identifier]=dict(id=identifier,artifact=directory.name,directory=directory,
                allowed=[directory],status='extracting',message='Reading selected images with Gemini...',
                mode='visual',claims=[],issues=[],pages=[],revision=0)
            self.busy=True
        def work():
            try:
                source=directory/('uploaded'+suffix);source.write_bytes(upload[1])
                document=prepare_document(source,directory)
                if any(p>len(document['pages']) for p in pages):raise ValueError('Selected page is outside this document')
                bundle=extract_visual(directory,document,pages,GeminiVision(),context)
                previews=[dict(p,url=f'/assets/{identifier}/{directory.name}/{p["image"]}') for p in document['pages']]
                self.update(identifier,status='review',message='Compare each reading with the original image before checking.',
                            pages=previews,claims=bundle['claims'],issues=bundle['issues'],
                            model_calls=bundle['model_calls'],revision=bundle['revision'])
            except Exception as error:
                self.update(identifier,status='error',message=str(error))
            finally:
                with self.lock:self.busy=False
        self.executor.submit(work)
        return identifier

    def visual_check(self,identifier,payload):
        with self.lock:
            job=self.jobs.get(identifier)
            if not job or job.get('mode')!='visual' or job['status']!='review':raise ValueError('Open a visual review session first')
            if self.busy:raise ValueError('A task is running; wait for it to finish')
            directory=job['directory'];self.busy=True
        try:
            bundle,report=check_visual(self.root,directory,payload)
            revision=bundle['revision']
            self.update(identifier,claims=bundle['claims'],revision=revision,report=report,
                        report_url=f'/assets/{identifier}/{directory.name}/visual-report-r{revision}.html',
                        message='Selected checks saved. Unselected readings remain unverified.')
            return self.snapshot(identifier)
        finally:
            with self.lock:self.busy=False


def handler(application,port):
    base=core_handler(application,port)
    class VisualHandler(base):
        def do_GET(self):
            if self.path in {'/','/visual'}:
                if not self.host_ok():self.respond(403,{'error':'Local host required'});return
                if self.path=='/visual':
                    from .page import HTML
                    content=HTML
                else:
                    content=CORE_HTML.replace('<h2>PDF memo workflow</h2>',
                        '<section class="card"><h2>Read an image or scanned page</h2><p>Extract labeled chart and table values, review them, then check cached financial data.</p><a href="/visual">Open visual review</a></section><h2>PDF memo workflow</h2>')
                self.respond(200,content.replace('__TOKEN__',application.token),'text/html; charset=utf-8')
                return
            super().do_GET()

        def do_POST(self):
            if self.path!='/api/visual/upload' and not self.path.startswith('/api/visual/check/'):
                super().do_POST();return
            origin=self.headers.get('Origin')
            if not self.host_ok() or self.headers.get('X-Fincheck-Token')!=application.token or (origin and origin not in {f'http://127.0.0.1:{port}',f'http://localhost:{port}'}):
                self.respond(403,{'error':'Local session authentication required'});return
            try:
                size=int(self.headers.get('Content-Length','0'))
                if not 0<size<=MAX_BODY:raise ValueError('Invalid upload size')
                body=self.rfile.read(size)
                if len(body)!=size:raise ValueError('Incomplete upload')
                if self.path=='/api/visual/upload':
                    identifier=application.visual_upload(multipart(self.headers.get('Content-Type',''),body))
                    self.respond(202,dict(id=identifier))
                else:
                    self.respond(200,application.visual_check(self.path.rsplit('/',1)[1],json.loads(body)))
            except (ValueError,KeyError,TypeError,OSError) as error:self.respond(400,dict(error=str(error)))
    return VisualHandler


def serve(root,port=8766):
    if not 1024<=port<=65535:raise ValueError('Use port 1024 to 65535')
    load_env(Path(root));app=VisualApplication(root)
    class LocalServer(ThreadingHTTPServer):
        def server_bind(self):
            TCPServer.server_bind(self)
            self.server_name='localhost';self.server_port=self.server_address[1]
    server=LocalServer(('127.0.0.1',port),handler(app,port))
    print(f'FinCheck visual review: http://127.0.0.1:{port}/visual (Ctrl+C to stop)',flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close();app.executor.shutdown(wait=False,cancel_futures=True)
