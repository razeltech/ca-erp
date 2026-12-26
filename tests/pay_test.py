import sys,pathlib,datetime,json
from playwright.sync_api import sync_playwright
app=pathlib.Path(sys.argv[1]).as_uri(); out=pathlib.Path(sys.argv[2]); out.mkdir(exist_ok=True); fails=0
def ok(n,c,x=''):
    global fails
    fails+=not c; print(('PASS ' if c else 'FAIL ')+n,'' if c else x)
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome')
    def page(w=1300,h=900,q='?demo'):
        c=b.new_context(viewport={'width':w,'height':h}); pg=c.new_page(); pg.set_default_timeout(6000); pg.errs=[]; pg.dlg=[]
        pg.on('pageerror',lambda e:pg.errs.append(str(e))); pg.on('dialog',lambda d:(pg.dlg.append(d.message),d.accept()))
        pg.clock.install(); pg.clock.set_fixed_time(datetime.datetime(2026,12,26,10)); pg.goto(app+q); return pg
    pg=page(); J=lambda e:pg.evaluate(e); f1="db.fees.find(f=>f.id=='f1')"; mod=lambda:pg.inner_text('#mod')
    def pay(i,**k):
        J(f"paid('{i}')")
        for a,v in k.items():
            (pg.select_option if a in('rest','mode') else pg.fill)('#m_'+a,v)
        pg.click('#mod >> text="Save"')
    def doc(js):
        with pg.context.expect_page() as e: J(js)
        w=e.value; w.wait_for_load_state(); t=w.inner_text('body'); return w,t
    J("db.firm.pay='razel@okaxis';db.clients.forEach(c=>c.lang='');save();R()")
    ok('old paid invoice reads as one payment',J("JSON.stringify([left(db.fees[2]),recd(db.fees[2]),pays(db.fees[2]).length])")=='[0,8000,1]')
    base=J("paidIn(monthStart(),iso(T0()))"); ok('old collected total',base==8000,base)
    pay('f1',amt='5000',ref='UTR1'); t=mod(); ok('sheet shows balance','₹7,500 of ₹12,500 is still due' in t,t)
    ok('still pending',J(f"!{f1}.paid&&left({f1})==7500&&pend().includes({f1})")); ok('collected counts part',J("paidIn(monthStart(),iso(T0()))")==13000)
    pg.screenshot(path=str(out/'p1.png'))
    for L,w in(('en','balance after ₹5,000 received'),('formal','balance after ₹5,000 received'),('hi','₹5,000 मिलने के बाद बाकी'),('te','₹5,000 అందిన తర్వాత మిగిలినది')):
        m=J(f"mFee({f1},'{L}')"); ok('reminder '+L,w in m and '₹7,500' in m and '12,500' not in m,m); print('   ',m)
        m=J(f"mRcpt({f1},pays({f1})[0],'{L}')"); ok('receipt text '+L,'₹5,000' in m and '₹7,500' in m,m); print('   ',m)
    J("closeM();go('fees')"); t=pg.inner_text('body'); ok('fees page','of ₹12,500' in t and 'PART PAID' in t.upper() and 'Pending (₹11,000)' in t and 'Received (₹13,000)' in t,t[:900]); pg.screenshot(path=str(out/'fees.png'),full_page=True)
    w,t=doc("invoice('f1')"); ok('invoice shows balance','Balance due' in t and '7,500.00' in t and '5,000.00' in t and 'Twelve Thousand Five Hundred' in t,t); w.screenshot(path=str(out/'inv.png'))
    w,t=doc(f"invoice('f1',pays({f1})[0].id)"); ok('part receipt','RECEIPT' in t and 'PART PAID' in t and 'Rupees Five Thousand Only' in t and '-R1' in t and 'UTR1' in t,t); w.screenshot(path=str(out/'rc1.png'))
    J("payQR('f1')"); ok('QR for the balance','Pay ₹7,500' in mod()); J('closeM()')
    J("statement('c2')"); ok('statement','₹7,500' in mod() and '₹5,000' in mod(),mod()); ok('statement text','₹7,500' in J("mStmt(cl('c2'),'en')")); J('closeM()')
    J("journey('c2')"); t=mod(); ok('client page','collect ₹7,500' in t and 'Received ₹5,000 by UPI' in t,t); J('closeM()')
    ok('dashboard',(J("go('dash')"),'₹11,000' in pg.inner_text('body'))[1]); ok('assistant',('₹7,500' in J("local('who owes me money?')") and 'part paid' in J("local('who owes me money?')")),J("local('who owes me money?')"))
    n=len(pg.dlg); pay('f1',amt='8000'); ok('too much refused',len(pg.dlg)==n+1 and 'Only ₹7,500 is due' in pg.dlg[-1] and J(f"pays({f1}).length")==1,pg.dlg); J('closeM()')
    n=len(pg.dlg); pay('f1',amt=''); ok('blank refused','What is the amount' in pg.dlg[-1],pg.dlg); J('closeM()')
    n=len(pg.dlg); pay('f1',amt='-5'); ok('negative refused','negative' in pg.dlg[-1],pg.dlg); J('closeM()')
    pay('f1',tds='1250'); ok('TDS on top explained','without the TDS' in pg.dlg[-1],pg.dlg[-1]); J('closeM()')
    pay('f1',amt='6250',tds='1250',mode='Bank transfer'); ok('TDS settles',J(f"{f1}.paid&&left({f1})==0&&recd({f1})==11250&&tdsOf({f1})==1250"),J(f"JSON.stringify({f1})"))
    ok('TDS not counted as cash',J("paidIn(monthStart(),iso(T0()))")==19250); J("closeM();go('fees')"); t=pg.inner_text('body'); ok('TDS total for the year','TDS deducted by clients this financial year: ₹1,250' in t); pg.screenshot(path=str(out/'fees2.png'),full_page=True)
    w,t=doc(f"invoice('f1',pays({f1})[1].id)"); ok('final receipt','PAID' in t and 'PART PAID' not in t and 'TDS deducted' in t and '-R2' in t and 'Received earlier' in t and 'Six Thousand Two Hundred' in t,t); w.screenshot(path=str(out/'rc2.png'))
    J("statement('c2')"); ok('statement clears','TDS deducted' in mod() and J("ledger('c2').bal")==0,mod()); J('closeM()')
    csv=J("(()=>{let t='';const o=URL.createObjectURL;const B=window.Blob;window.Blob=function(a,b){t=a.join('');return new B(a,b)};try{csv('fees')}finally{window.Blob=B}return t})()"); ok('export columns','"Received","TDS","Discount","Balance"' in csv and '"11250","1250","0","0"' in csv,csv)
    s=J("JSON.stringify(dayStats(iso(T0())))"); ok('day by mode',json.loads(s)['by']=={'UPI':5000,'Bank transfer':6250},s[:300])
    J(f"unpaid('f1',pays({f1})[0].id)"); ok('undo first of two',J(f"!{f1}.paid&&left({f1})==5000&&!{f1}.paidOn"),J(f"JSON.stringify({f1})"))
    J("editFee('f1')"); pg.fill('#m_amt','7000'); pg.click('#mod >> text="Save"'); ok('amount below received refused','already recorded' in pg.dlg[-1],pg.dlg[-1]); pg.fill('#m_amt','7500'); pg.click('#mod >> text="Save"'); ok('edit down to received closes it',J(f"{f1}.paid&&{f1}.mode=='Bank transfer'"))
    J(f"unpaid('f1',pays({f1})[0].id)"); ok('undo last leaves a clean invoice',J(f"!{f1}.paid&&!{f1}.pays&&left({f1})==7500"))
    J("unpaid('f3',pays(db.fees[2])[0].id)"); ok('undo an old payment',J("!db.fees[2].paid&&left(db.fees[2])==8000&&pend().length==3"))
    pay('f1',amt='7000',rest='off'); ok('give up rest',J(f"{f1}.paid&&recd({f1})==7000") and '₹500 given up' in mod(),mod()); J('closeM()')
    pay('f3',amt='0',rest='off'); ok('write off whole',J("db.fees[2].paid&&recd(db.fees[2])==0") and 'receipt' not in mod().lower(),mod()); J("closeM();go('fees')")
    pg.reload(); ok('kept after reload',J(f"{f1}.paid&&pays({f1})[0].off==500"))
    J("db.fees.push({id:'g',cid:'c1',desc:'x',amt:100.1,due:iso(T0()),on:iso(T0()),paid:false,inv:'g'});save()")
    for a in('33.37','33.37','33.36'): pay('g',amt=a); J('closeM()')
    ok('paise add up',J("db.fees.at(-1).paid&&left(db.fees.at(-1))==0"),J("JSON.stringify(db.fees.at(-1))"))
    pay('f2',amt='1000'); J('closeM()'); J("rm('fees','f2')"); ok('delete warns','₹1,000 was received' in pg.dlg[-1],pg.dlg[-1]); ok('no page errors',not pg.errs,pg.errs)
    # typed
    pg=page(); C=lambda q:pg.evaluate("q=>window.eval('parseCmd')(q)",q)
    for q,a,t in(('Amit Traders paid 5000',5000,None),('Amit Traders paid 11250 tds 1250',11250,1250),('Amit Traders paid 11,250 and 1,250 TDS by bank',11250,1250),('Amit Traders paid 11250, TDS of ₹1,250 deducted',11250,1250),('Amit Traders paid 3500 for TDS filing',3500,None)):
        r=C(q); v=(r or {}).get('v',{}); ok(q,v.get('fid')=='f1' and v.get('amt')==a and v.get('tds')==t,r)
    def say(q): J("askAI("+json.dumps(q)+")"); pg.wait_for_timeout(300); return pg.inner_text('#chat')
    t=say('Amit Traders paid 5000'); ok('card says part','₹7,500 of this invoice will still be due' in t,t[-300:]); pg.screenshot(path=str(out/'chat.png')); pg.click('.acard >> text="Save"'); ok('typed part saved',J(f"left({f1})")==7500 and '₹7,500' in mod(),mod()); J('closeM()')
    J("actUndo(1,0)"); ok('typed undo',J(f"left({f1})==12500&&!{f1}.pays"))
    t=say('Amit Traders paid 99000'); ok('typed too much',"Only ₹12,500 is due" in t,t[-300:])
    r=pg.evaluate("window.eval('normAct')({type:'payment',client:'Amit Traders',amount:5000,tds:500})"); ok('AI payment',r['v']['amt']==5000 and r['v']['tds']==500 and r['v']['fid']=='f1',r)
    r=pg.evaluate("window.eval('normAct')({type:'payment',client:'Amit Traders'})"); ok('AI no amount means full',pg.evaluate("v=>window.eval('ACT').paid.bad(v)",r['v'])=='',r)
    J("closeM();cpOpen=1;cpRender();paid('f1')"); pg.wait_for_timeout(200); ok('cursor stays in the form',J("document.activeElement.id")=='m_amt',J("document.activeElement.id"))
    J('closeM()')
    ok('no page errors 2',not pg.errs,pg.errs)
    pg=page(390,800,'?demo=repair'); pay('f1',amt='5000'); pg.screenshot(path=str(out/'m1.png')); J("closeM();go('fees')"); pg.screenshot(path=str(out/'m2.png')); ok('phone no side scroll',J("document.documentElement.scrollWidth<=innerWidth+1")); J("paid('f1')"); pg.screenshot(path=str(out/'m3.png')); ok('no page errors 3',not pg.errs,pg.errs)
    b.close()
print('FAILS',fails)
