import sys, shutil, pathlib, threading, http.server, functools, time
from playwright.sync_api import sync_playwright
src=pathlib.Path(sys.argv[1]); d=pathlib.Path(sys.argv[2])/'site'; shutil.rmtree(d,ignore_errors=True); d.mkdir(parents=True)
for f in ('app.html','index.html','terms.html','sw.js','manifest.webmanifest'): shutil.copy(src/f,d)
for f in ('assets','data'): shutil.copytree(src/f,d/f)
import re; VER=re.search(r"APPV='([\d.]+)'",(src/'app.html').read_text(encoding='utf-8')).group(1)
slow=[0]
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.js':'text/javascript'}
    def end_headers(s): s.send_header('Cache-Control','max-age=600'); super().end_headers()
    def do_GET(s):
        if 'app.html' in s.path: time.sleep(slow[0])
        super().do_GET()
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('localhost',0),functools.partial(H,directory=str(d))); threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://localhost:{srv.server_port}/app.html'; fails=0
def ok(n,c,x=''):
    global fails
    fails+=not c; print(('PASS ' if c else 'FAIL ')+n,'' if c else x)
def release(v):
    t=(src/'app.html').read_text(encoding='utf-8'); (d/'app.html').write_text(t.replace(f"APPV='{VER}'",f"APPV='{v}'"),encoding='utf-8')
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome'); c=b.new_context(); pg=c.new_page(); pg.set_default_timeout(10000); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); msgs=[]; pg.on('dialog',lambda x:(msgs.append(x.message),x.accept()))
    J=lambda e:pg.evaluate(e)
    pg.goto(U+'?demo'); J('navigator.serviceWorker.ready.then(()=>1)'); pg.wait_for_timeout(2500); ok('no false update',J('APPV')==VER and not J('updReady')); n=J('db.clients.length')
    release('5'); time.sleep(1); pg.goto(U); ok('reopen loads the latest despite a 10 min cache',J('APPV')=='5',J('APPV'))
    J("go('fees')"); pg.wait_for_timeout(8200); release('6'); J("updAt=0;dispatchEvent(new Event('online'))"); pg.wait_for_selector('#upd'); ok('open window asks, does not reload',J('APPV')=='5')
    pg.click('text=Update now'); pg.wait_for_function("window.eval('APPV')=='6'"); ok('update keeps data and page',J('db.clients.length')==n and J('view')=='fees')
    c.set_offline(True); pg.reload(); ok('offline opens newest saved copy',J('APPV')=='6' and J('db.clients.length')==n); c.set_offline(False)
    release('7'); slow[0]=7; t=time.time(); pg.goto(U); dt=time.time()-t; ok('slow network falls back to saved copy',J('APPV')=='6' and dt<6.5,dt)
    slow[0]=0; pg.wait_for_timeout(5500); pg.reload(); ok('then gets the latest',J('APPV')=='7',J('APPV'))
    J("sessionStorage.removeItem('upd_at')"); c.set_offline(True); pg.reload(); release('8'); pg.wait_for_timeout(1000); c.set_offline(False); 
    try: pg.wait_for_function("window.eval('APPV')=='8'",timeout=7000); ok('just opened, reconnects: updates itself',True)
    except Exception as e: ok('just opened, reconnects: updates itself',False,str(e)[:200]+str(J('[APPV,updReady,!!$("#upd")]')))
    ok('no reload loop',(pg.wait_for_timeout(3000) or J('APPV')=='8' and not J('updReady'))); ok('no errors',not errs,errs); J("bootAt+0"); c.set_offline(True); J("updAt=0;updTry=0;checkUpdate(1)"); pg.wait_for_timeout(500); ok('offline check says so', any('Could not check' in m for m in msgs) and J('updAt')==0,msgs)
    b.close()
print('failures:',fails)
