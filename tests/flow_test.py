import sys, json, pathlib
from playwright.sync_api import sync_playwright
app = pathlib.Path(sys.argv[1]).as_uri(); out = pathlib.Path(sys.argv[2])
fails = 0
def ok(name, cond, extra=''):
    global fails
    if not cond: fails += 1
    print(('PASS ' if cond else 'FAIL ') + name, '' if cond else extra)
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    def page(w=1300, h=900):
        c = b.new_context(viewport={'width': w, 'height': h}); pg = c.new_page(); pg.errs = []; pg.dlg = []
        pg.on('pageerror', lambda e: pg.errs.append(str(e)))
        pg.on('dialog', lambda d: (pg.dlg.append(d.message), d.accept()))
        c.route('https://wa.me/**', lambda r: r.fulfill(body='x'))
        return pg
    pg = page(); pg.goto(app)
    J = lambda e: pg.evaluate(e)
    mod = lambda: pg.inner_text('#mod')
    pg.click('text=Set up my practice'); pg.fill('#w_n', 'Test Firm'); pg.fill('#w_u', 'test@okaxis'); pg.click('.wzf >> text=Next'); pg.click('.wzf >> text=Next'); pg.click('.wzf >> text=Continue'); pg.click('text=Skip for now')
    # 1. one-time job
    J("go('leads')"); pg.fill('#ln', "Ravi O'Neil"); pg.fill('#lp', '9000011111'); pg.fill('#lm', 'need itr filing'); pg.click('text=Add & auto-tag')
    ok('lead qualified', J("db.leads[0].st") == 'Qualified')
    pg.click('.card >> text="Quote"'); pg.fill('#m_amt', '3500'); pg.click('#mod >> text=Create quote')
    ok('quote sheet stays open', 'Quote ready' in mod(), mod()); ok('lead quoted', J("db.leads[0].st") == 'Quoted')
    ok('quote message has fee', '₹3,500' in mod())
    ok('outbox has quote, no inquiry reply', J("queue().map(x=>x.ty).join()") == 'Quote', J("queue().map(x=>x.ty).join()"))
    pg.click('#mod >> text=Close')
    pg.screenshot(path=str(out / 's_leads.png'))
    pg.click('.card >> text="Accepted"')
    pg.keyboard.press('Escape'); ok('cancelled accept changes nothing', J("db.clients.length") == 0 and J("db.quotes[0].st") == 'Sent')
    pg.click('.card >> text="Accepted"'); pg.click('#mod >> text=Start the job')
    ok('client created', J("db.clients.length") == 1 and J("db.leads[0].st") == 'Converted'); ok('journey opens', 'Timeline' in mod() and 'Jobs' in mod(), mod())
    ok('job carries fee', J("db.work.some(w=>w.amt==3500)"))
    ok('waiting for docs', 'collect 5 documents' in mod(), mod()[:200])
    J("closeM()");
    for i in range(5): J(f"tog(db.clients[0].id,{i},true)")
    J("journey(db.clients[0].id)"); ok('ready after docs', 'start ' in mod() , mod()[:200])
    wid = J("db.work.find(w=>w.amt==3500).id")
    J(f"wFile('{wid}')"); pg.click('#mod >> text=Save')
    ok('bill form follows filing', 'Raise invoice' in mod(), mod()); ok('amount prefilled', pg.input_value('#m_amt') == '3500')
    pg.click('#mod >> text=Not now'); ok('needs bill', J("db.work.filter(needsBill).length") == 1); ok('briefing warns', 'not invoiced' in J("brief().join()"))
    J("go('work')"); ok('board offers invoice', pg.locator('.card >> text="Raise invoice"').count() == 1)
    pg.click('.card >> text="Raise invoice"'); pg.click('#mod >> text=Create invoice')
    ok('invoice sheet', 'raised' in mod() and 'Send the invoice' in mod(), mod()); ok('fee linked', J("db.fees.length") == 1 and J("db.fees[0].wid") == wid)
    ok('nothing unbilled', J("db.work.filter(needsBill).length") == 0)
    pg.screenshot(path=str(out / 's_invoice.png'))
    J("paid(db.fees[0].id)"); pg.click('#mod >> text=Save'); ok('receipt sheet', 'Payment recorded' in mod(), mod());
    pg.click('#mod >> text=Open client'); t = mod()
    for w in ['Inquiry via', 'Quoted ₹3,500', 'Quote accepted', 'Became a client', 'Filed', 'Invoice INV', 'Received ₹3,500']: ok('timeline: ' + w, w in t, t)
    pg.screenshot(path=str(out / 's_journey.png'))
    # 2. retainer
    J("closeM();go('leads')"); pg.fill('#ln', 'Shop'); pg.fill('#lp', '9000022222'); pg.fill('#lm', 'gst filing'); pg.click('text=Add & auto-tag')
    J("newQuote(db.leads[0].id)"); pg.fill('#m_amt', '1500'); pg.select_option('#m_every', 'm'); pg.click('#mod >> text=Create quote'); J("closeM()")
    J("qAccept(db.quotes[0].id)"); pg.click('#mod >> text=Start the job')
    ok('recurring created and first invoice raised', J("db.recur.length") == 1 and J("db.fees.filter(f=>f.rec).length") == 1)
    g = J("(db.work.find(w=>w.s=='GST')||{}).id"); ok('gst cards made', bool(g))
    J(f"wFile('{g}')"); pg.click('#mod >> text=Save'); ok('retainer filing asks for no invoice', 'recurring fee' in mod() and J("db.work.filter(needsBill).length") == 0, mod())
    J("closeM();rcTog(db.recur[0].id)"); ok('pausing retainer does not flag old work', J("db.work.filter(needsBill).length") == 0)
    # 3. attach to a statutory deadline, decline, lost, duplicate phone
    J("newQuote('',db.clients[0].id)"); pg.select_option('#m_s', 'ITR'); pg.fill('#m_desc', 'Audit ITR'); pg.fill('#m_amt', '9000'); pg.click('#mod >> text=Create quote'); J("closeM()")
    J("qAccept(db.quotes[0].id)"); pg.select_option('#m_job', '6'); pg.click('#mod >> text=Start the job')
    ok('attached to deadline', J("db.work.some(w=>w.rid==6&&w.amt==9000)")); n = J("db.work.length"); J("autoWork()"); ok('no duplicate card', J("db.work.length") == n)
    J("closeM();go('leads')"); pg.fill('#ln', 'No'); pg.fill('#lp', '9000033333'); pg.fill('#lm', 'tds'); pg.click('text=Add & auto-tag'); J("newQuote(db.leads[0].id)"); pg.fill('#m_amt', '1'); pg.click('#mod >> text=Create quote'); J("closeM()")
    J("qNo(db.quotes[0].id)"); ok('declined is lost', J("db.leads[0].st") == 'Lost' and 'Lost (1)' in pg.inner_text('.pg'))
    pg.fill('#ln', 'Shop again'); pg.fill('#lp', '+91 90000 22222'); pg.fill('#lm', 'tds'); pg.click('text=Add & auto-tag'); n = J("db.clients.length"); J("conv(db.leads[0].id)")
    ok('same phone reuses client', J("db.clients.length") == n and J("cl(db.leads[0].cid).svc.join()") == 'GST,TDS')
    for L in ['en', 'formal', 'hi', 'te']:
        x = J(f"[mQuote(db.quotes[1],'{L}'),mInv(db.fees[0],'{L}'),mRcpt(db.fees[0],'{L}')].join('|')"); ok('templates ' + L, 'undefined' not in x and 'NaN' not in x, x)
    for q in ['what is not invoiced?', 'which quotes are open', 'who owes me money']: ok('assistant: ' + q, not J(f"local('{q}')").startswith('I work offline'))
    J("closeM()")
    for v in ['dash', 'day', 'out', 'leads', 'clients', 'work', 'dl', 'fees', 'set']:
        J(f"go('{v}')"); ok('view ' + v, 'undefined' not in pg.inner_text('.pg') and 'NaN' not in pg.inner_text('.pg'))
    s = J("JSON.stringify(db)"); pg.reload(); ok('survives reload', J("JSON.stringify(db)") == s and J("db.quotes.length") == 4 and J("db.work.filter(needsBill).length") == 0)
    ok('no script errors', not pg.errs, pg.errs)
    # 4. data from v4.0.1
    pg = page(); pg.goto(app); old = {"firm": {"name": "Old", "setup": True}, "clients": [{"id": "a", "name": "Old Client", "phone": "", "email": "", "svc": ["GST"], "got": {}}], "leads": [{"id": "l", "name": "X", "phone": "", "email": "", "ch": "Call", "msg": "", "tag": "General", "st": "Converted"}], "fees": [], "log": [], "work": [{"id": "w", "key": "t:1", "cid": "a", "rid": None, "t": "Old job", "s": "GST", "due": "2026-12-20", "st": "filed", "filedOn": "2026-12-20", "ack": ""}]}
    pg.evaluate("o=>localStorage.setItem('ca_hub_v1',JSON.stringify(o))", old); pg.reload()
    ok('old filed work not flagged', J("db.work.filter(needsBill).length") == 0 and J("db.clients.length") == 1)
    for v in ['dash', 'leads', 'clients', 'work']: J(f"go('{v}')")
    J("journey('a')"); ok('old data no errors', not pg.errs, pg.errs)
    # 5. demo + phone width
    pg = page(); pg.goto(app + '?demo'); ok('demo quote and unbilled job', J("db.quotes.length") == 1 and J("db.work.filter(needsBill).length") == 1); pg.screenshot(path=str(out / 's_dash.png'))
    J("go('clients')"); pg.screenshot(path=str(out / 's_clients.png')); ok('demo no errors', not pg.errs, pg.errs)
    pg = page(390, 800); pg.goto(app + '?demo'); J("journey('c3')"); pg.screenshot(path=str(out / 's_phone.png'))
    ok('phone: no sideways scroll', J("document.documentElement.scrollWidth<=innerWidth"), J("document.documentElement.scrollWidth"))
    b.close()
print('failures:', fails)
