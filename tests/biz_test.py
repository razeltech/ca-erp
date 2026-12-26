import sys,re,pathlib
from playwright.sync_api import sync_playwright
app=pathlib.Path(sys.argv[1]).as_uri(); out=pathlib.Path(sys.argv[2]); fails=0
def ok(n,c,x=''):
    global fails
    fails+=not c; print(('PASS ' if c else 'FAIL ')+n,'' if c else x)
BAN=re.compile(r"\b(filing|filings|filed|ITR|TDS|ROC|GSTR\S*|documents?|Form 16|compliance|ARN|SRN|SAC|PAN|CBDT|chartered|CA|firm)\b",re.I)
def ban(s): return sorted({m.group(0) for m in BAN.finditer(s)})
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome')
    def page(w=1300,h=900):
        c=b.new_context(viewport={'width':w,'height':h}); pg=c.new_page(); pg.set_default_timeout(8000); pg.errs=[]; pg.dlg=[]
        pg.on('pageerror',lambda e:pg.errs.append(str(e))); pg.on('dialog',lambda d:(pg.dlg.append(d.message),d.accept())); return pg
    J=lambda e:pg.evaluate(e); T=lambda:pg.inner_text('#app'); mod=lambda:pg.inner_text('#mod')
    H=lambda:J("[...document.querySelectorAll('#app,#mod,#drw')].map(e=>e.innerText+' '+[...e.querySelectorAll('[placeholder],[title]')].map(x=>(x.placeholder||'')+' '+(x.title||'')).join(' ')).join(' ')")
    pg=page(); pg.goto(app); pg.click('text=Freelancer or agency'); pg.screenshot(path=str(out/'k1.png')); pg.click('text=Set up my business')
    pg.fill('#w_n','Pixel Studio'); pg.select_option('#w_g','18'); pg.click('.wzf >> text=Next'); ok('registered needs GSTIN',any('GSTIN' in d for d in pg.dlg) and J('wz')==1)
    pg.select_option('#w_g','0'); ok('wizard words',not ban(T()),ban(T())); pg.click('.wzf >> text=Next'); ok('freelance services','Website' in T() and not ban(T()),ban(T())); pg.click('.wzf >> text=Next'); pg.click('.wzf >> text=Continue'); ok('last step words',not ban(T()),ban(T())); pg.click('text=Skip for now')
    J("go('leads')"); pg.fill('#ln','Meena'); pg.fill('#lp','9000044444'); pg.fill('#lm','need a website'); pg.click('text=Add & auto-tag'); ok('tagged',J("db.leads[0].tag")=='Website')
    J("newQuote(db.leads[0].id)"); pg.fill('#m_amt','20000'); ok('quote words',not ban(mod()),ban(mod())); pg.click('#mod >> text=Create quote'); J("closeM();qAccept(db.quotes[0].id)"); pg.click('#mod >> text=Start the job')
    ok('job waits for details','collect 3 details' in mod() and J('db.work.length')==1,mod()[:200]); ok('journey words',not ban(H()),[H()[max(0,m.start()-60):m.end()+30] for m in BAN.finditer(H())])
    J("closeM()"); ok('outbox asks for details',J("queue().map(x=>x.ty).join()")=='Details needed',J("queue().map(x=>x.ty).join()"))
    for i in range(3): J(f"tog(db.clients[0].id,{i},true)")
    J("wFile(db.work[0].id)"); ok('done form words','Mark done' in mod() and not ban(mod()),mod()); pg.click('#mod >> text=Save'); pg.click('#mod >> text=Create invoice'); ok('invoice sheet words',not ban(mod()),ban(mod()))
    with pg.context.expect_page() as w: pg.click('#mod >> text=Print / PDF')
    x=w.value.inner_text('body'); ok('plain bill, no GST','BILL' in x and x.count('Not registered under GST. No GST charged.')==1 and 'GST' not in x.replace('Not registered under GST. No GST charged.','') and 'TAX INVOICE' not in x,x[:300])
    J("closeM();go('exp')"); pg.click('text=+ Add expense'); pg.fill('#m_amt','5000'); pg.click('#mod >> text=Save'); J("Object.assign(db.fees[0],{paid:true,paidOn:today(),mode:'UPI'});R()")
    ok('profit',J("cashM(ym(T0())).left")==15000 and '₹15,000' in T()); pg.click('text=Repeat'); ok('repeat prefilled',pg.input_value('#m_amt')=='5000'); pg.click('#mod >> text=Save'); ok('repeat adds',J('db.exp.length')==2)
    pg.click('text=Edit >> nth=0'); pg.fill('#m_amt','1000'); pg.click('#mod >> text=Save'); ok('edit keeps count',J('db.exp.length')==2 and J("cashM(ym(T0())).left")==14000,J("cashM(ym(T0())).left"))
    J("db.firm.gst=18;db.fees.forEach(f=>f.gst=18)"); ok('GST is not counted as profit',J("cashM(ym(T0())).got")==16949); J("db.firm.gst=0;db.fees.forEach(f=>f.gst=0)")
    J("go('dl')"); ok('no tax dates',J('DL().length')==0); pg.fill('#rt','Backup check'); pg.fill('#rd','28'); pg.click('.pane >> text="Add"'); ok('repeating work makes job',J("autoWork(),db.work.some(w=>w.t=='Backup check')"))
    ok('no errors',not pg.errs,pg.errs)
    for k in ['freelance','repair','coach','other']:
        pg=page(); pg.goto(app+'?demo='+k); bad={}
        for v in ['dash','day','out','leads','clients','work','dl','fees','exp','set']:
            J(f"go('{v}')"); s=re.sub(r'Your PAN|CA, tax or GST practice|\(SAC, optional\)|\bcode for accounting or tax\b','',H()); 
            if ban(s) or 'undefined' in s or 'NaN' in s: bad[v]=ban(s) or 'undefined/NaN'
        ok('demo '+k+' words',not bad,bad)
        m=J("Object.keys(TPL).map(L=>queue().map(o=>o.b(L)).concat([mFiled(db.clients[0],db.work[0],L)]).join(' ')).join(' ')"); ok('messages '+k,not ban(m) and 'undefined' not in m,ban(m)); 
        m=' '.join(J(f"local({q!r})") for q in ['hello','which jobs are open','summary','who has missing details','what is my profit','what should I do first today?','Rohit']); ok('assistant '+k,not ban(m) and 'profit' in m,(ban(m),m[:300])); ok('no errors '+k,not pg.errs,pg.errs)
        J("editClient('c1')"); cf=re.sub(r'TDS this client deducts from your bills|only if they deduct TDS','',mod()); ok('client form '+k,not ban(cf),ban(cf)); J('closeM()')
        if k=='freelance':
            for v in ['dash','exp','work']: J(f"go('{v}')"); pg.screenshot(path=str(out/f'k_{v}.png'))
    pg=page(); pg.goto(app+'?demo'); ok('CA demo unchanged',J("F().kind")=='ca' and 'Filings in 30 days' in T() and J('DL().length')>10); J("go('set')"); pg.select_option('#sk','repair'); pg.click('.pane >> text="Save" >> nth=0'); ok('switch keeps services when clients exist',J("F().kind")=='repair' and J("db.services[0].n")=='ITR')
    pg=page(390,800); pg.goto(app+'?demo=repair')
    for v in ['dash','exp','set','work']: J(f"go('{v}')"); ok('phone '+v,J('document.documentElement.scrollWidth<=innerWidth'),J('document.documentElement.scrollWidth'))
    J("go('exp')"); pg.screenshot(path=str(out/'k_phone.png')); b.close()
print('failures:',fails)
