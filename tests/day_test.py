import sys, pathlib
from playwright.sync_api import sync_playwright
app=pathlib.Path(sys.argv[1]).as_uri(); out=pathlib.Path(sys.argv[2]); fails=0
def ok(n,c,x=''):
    global fails
    fails+=not c; print(('PASS ' if c else 'FAIL ')+n, '' if c else x)
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome')
    def page(w=1300,h=900,**k):
        c=b.new_context(viewport={'width':w,'height':h},accept_downloads=True,**k); pg=c.new_page(); pg.errs=[]; pg.dlg=[]; pg.dl=[]
        pg.on('pageerror',lambda e:pg.errs.append(str(e))); pg.on('dialog',lambda d:(pg.dlg.append(d.message),d.accept())); pg.on('download',lambda d:pg.dl.append(d))
        c.route('https://wa.me/**',lambda r:r.fulfill(body='x')); return pg
    pg=page(); J=lambda e:pg.evaluate(e); T=lambda:pg.inner_text('#app')
    pg.goto(app); ok('welcome first', 'Welcome to Practice Hub' in T()); pg.screenshot(path=str(out/'w1.png'))
    pg.click('text=Set up my practice'); pg.click('.wzf >> text=Next'); ok('firm name required', any('Enter your firm' in d for d in pg.dlg) and J('wz')==1)
    pg.fill('#w_n','Sri Tax <b>'); pg.fill('#w_o','Lakshmi'); pg.fill('#w_p','9000000000'); pg.click('.wzf >> text=Next')
    pg.screenshot(path=str(out/'w3.png'))
    pg.uncheck('[data-ws=ROC]'); pg.fill('#w_s','Payroll, payroll, Bookkeeping'); pg.click('.wzf >> text=Next')
    ok('services chosen', J("db.services.map(s=>s.n).join()")in('ITR,GST,TDS,Payroll,Bookkeeping','ITR,GST,TDS,Payroll,payroll,Bookkeeping'), J("db.services.map(s=>s.n).join()"))
    ok('no case duplicates', J("db.services.length")==5, J("db.services.map(s=>s.n).join()"))
    ok('ROC dates off', not J("DL().some(x=>x.s=='ROC')") and J("DL().some(x=>x.s=='GST')"))
    pg.click('text=Set a PIN'); pg.fill('#m_p1','1234'); pg.fill('#m_p2','1234'); pg.click('#mod >> text=Save'); pg.wait_for_selector('text=PIN is set'); pg.screenshot(path=str(out/'w4.png'))
    pg.click('.wzf >> text=Continue'); pg.click('text=Add one client'); ok('client form opens', 'Add client' in pg.inner_text('#mod') and J('view')=='clients'); J('closeM()')
    pg.reload(); ok('sign-in shown', 'Lakshmi' in T() and 'sign in' in T(), T()); pg.screenshot(path=str(out/'w5.png'))
    pg.fill('#pin','1111'); pg.click('text=Unlock'); pg.wait_for_selector('text=Wrong PIN'); pg.fill('#pin','1234'); pg.click('text=Unlock'); pg.wait_for_selector('.side'); ok('signed in, no wizard again', J('wz')==0)
    ok('no errors setup', not pg.errs, pg.errs)
    # a day with demo data
    pg=page(); pg.goto(app); pg.click('text=Look around'); ok('demo from welcome','Here is your day' in T())
    pg.click('text=Start my day'); ok('step payments','Did any of these' in T(), T()[:300]); pg.screenshot(path=str(out/'d1.png'))
    pg.click('text=Received >> nth=0'); pg.click('#mod >> text=Save'); pg.click('#mod >> text=Close'); ok('stays in step after payment','Did any of these' in T() and J('pend().length')==1)
    pg.click('.wzf >> text=Next'); n=J('queue().length'); ok('step messages', f'{n} messages to go' in T(), T()[:400]); pg.screenshot(path=str(out/'d2.png'))
    with pg.context.expect_page(): pg.click('.pane .wa')
    pg.wait_for_timeout(700); ok('sent moves to next', J('queue().length')==n-1 and f'{n-1} messages to go' in T())
    pg.click('text=Later'); ok('later hides but keeps', J('queue().length')==n-1 and f'{n-2} messages to go' in T())
    pg.click('text=Mark as sent'); pg.click('.pane >> text="Skip"'); ok('sent and skipped logged', J('queue().length')==n-3 and J('dayStats(today()).sent')==2, J('dayStats(today()).sent'))
    pg.reload(); ok('resumes at same step after reload', J("go('day'),db.day.step")==1)
    pg.click('.wzf >> text=Next'); ok('step invoices','Finished, but not invoiced' in T()); pg.click('.pane >> text="Raise invoice"'); pg.click('#mod >> text=Create invoice'); pg.click('#mod >> text=Close')
    pg.click('.wzf >> text=Next'); ok('step work','What will you work on' in T()); pg.click('.act input[type=checkbox] >> nth=0'); pg.click('.act input[type=checkbox] >> nth=1'); k=J('picks().length'); ok('picked jobs', k==2, k); pg.screenshot(path=str(out/'d3.png'))
    pg.click('.wzf >> text=Finish'); ok('day running', "Today's jobs" in T() and 'Close my day' in T()); J("go('dash')"); ok('dashboard has jobs and close', "Today's jobs" in T() and 'Close my day' in T()); pg.screenshot(path=str(out/'d4.png'))
    pg.click('text=Close my day'); pg.fill('#dn','Call Rohit'); ok('close page', 'Carry to tomorrow (2)' in T(), T()[:900]); pg.screenshot(path=str(out/'d5.png'),full_page=True)
    pg.click('.row >> text=Close my day'); pg.wait_for_timeout(500); ok('closed with backup', 'Done for today' in T() and len(pg.dl)==1, len(pg.dl)); pg.screenshot(path=str(out/'d6.png'))
    ok('no undefined', 'undefined' not in T() and 'NaN' not in T())
    # tomorrow
    s=J("localStorage.getItem('ca_hub_v1')"); pg.clock.install(); pg.clock.set_fixed_time(J('Date.now()+864e5')); pg.reload(); J("go('day')")
    ok('next day asks to start and shows note', 'Ready to open' in T() and 'Call Rohit' in T() and '2 carried over' in T(), T()[:900])
    pg.click('.hero >> text=Start my day'); J('db.day.step=4;R()'); ok('carried jobs marked', 'carried over' in T() and 'Call Rohit' in T() and J('db.day.note')=='')
    ok('no errors day', not pg.errs, pg.errs)
    pg=page(390,800); pg.goto(app)
    for f in ['demo()','startDay()','dayGo(1)','dayGo(1)','dayGo(1)','dayGo(1)','closing=true;R()','closeDay()']:
        J(f); ok('phone '+f, J('document.documentElement.scrollWidth<=innerWidth'), J('document.documentElement.scrollWidth'))
    pg.screenshot(path=str(out/'d7.png')); ok('no errors phone', not pg.errs, pg.errs); b.close()
print('failures:',fails)
