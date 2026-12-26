import sys,json,pathlib,re,datetime
from playwright.sync_api import sync_playwright
app=pathlib.Path(sys.argv[1]).as_uri(); out=pathlib.Path(sys.argv[2]); fails=0
def ok(n,c,x=''):
    global fails
    fails+=not c; print(('PASS ' if c else 'FAIL ')+n,'' if c else x)
H={'access-control-allow-origin':'*','access-control-allow-headers':'*'}; sent=[]; reply=['']
def handle(rt):
    q=rt.request
    if q.method=='OPTIONS': return rt.fulfill(status=200,headers=H)
    b=json.loads(q.post_data); sent.append((q.url,b)); t=reply[0]
    rt.fulfill(headers=H,json={'content':[{'type':'text','text':t}]} if 'anthropic' in q.url else {'choices':[{'message':{'content':t}}]})
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome')
    def page(w=1300,h=900):
        c=b.new_context(viewport={'width':w,'height':h}); pg=c.new_page(); pg.set_default_timeout(6000); pg.errs=[]; pg.dlg=[]
        pg.on('pageerror',lambda e:pg.errs.append(str(e))); pg.on('dialog',lambda d:(pg.dlg.append(d.message),d.accept())); c.route(re.compile('openai.com|anthropic.com'),handle); return pg
    J=lambda e,a=None:pg.evaluate(e,a)
    pg=page(); pg.clock.install(); pg.clock.set_fixed_time(datetime.datetime(2026,12,26,10)); pg.goto(app+'?demo')
    def C(q):
        return J("q=>{const r=window.eval('parseCmd')(q);return r&&{...r,v:r.v||{}}}",q)
    def want(q,ty,**kw):
        r=C(q); bad=not r or r.get('type')!=ty or any(r['v'].get(k)!=v for k,v in kw.items()); ok(q[:70],not bad,r)
    want('spent 500 on petrol','expense',amt=500,cat='Travel',note='Petrol')
    want('Paid ₹1,200 for internet yesterday by cash','expense',amt=1200,cat='Internet and phone',on='2026-12-25',mode='Cash')
    want('add expense 4.5k office rent','expense',amt=4500,cat='Rent')
    want('spent 250 on 5 Jan train ticket','expense',amt=250,on='2027-01-05')
    want('expense 99','expense',amt=99,cat='Other')
    want('add Ravi, GST client, ₹1,500 a month','client',name='Ravi',svc=['GST'],amt=1500,every='m')
    want('add client Ravi Kumar 98765 43299, GST, 1500 monthly','client',name='Ravi Kumar',phone='98765 43299',svc=['GST'],amt=1500,every='m')
    want('add new client lakshmi stores for GST and TDS at rs 2000 per quarter','client',name='Lakshmi Stores',svc=['GST','TDS'],amt=2000,every='q')
    want('New client Meena meena@x.com','client',name='Meena',email='meena@x.com',amt='')
    want('Rohit paid 3500 by gpay','paid',fid='f2',mode='UPI',amt=3500)
    want('received 12500 from Amit Traders in cash today','paid',fid='f1',mode='Cash',on='2026-12-26')
    want('Rohit paid','paid',fid='f2')
    want('bill Rohit 2500 for notice reply','fee',cid='c1',amt=2500,desc='Notice reply',every='')
    want('charge Amit 1500 per month for bookkeeping','fee',cid='c2',amt=1500,every='m',desc='Bookkeeping')
    want('invoice Raja Designs 8000 for AOC-4 due 10 Jan','fee',cid='c3',amt=8000,due='2027-01-10')
    want('add job revised ITR for Rohit by 5 Jan','job',cid='c1',t='Revised ITR',s='ITR',due='2027-01-05')
    want('Amit sent bank statement','docs',cid='c2'); want('received form 16 from Rohit','docs',cid='c1')
    want('new inquiry from Meena 9876543211, needs GST registration','lead',name='Meena',phone='9876543211',msg='Needs GST registration')
    want('[26/12/26, 10:05 am] Suresh: Hi, need GST filing[26/12/26, 10:06 am] Suresh: monthly please','lead',name='Suresh',msg='Hi, need GST filing monthly please')
    want('26/12/2026, 9:15 pm - +91 98765 11111: What do you charge for ITR?','lead',name='',phone='+91 98765 11111')
    r=C('[26/12/26, 10:05 am] Rohit Sharma: please file revised return'); ok('chat from a client is work',r['type']=='job' and r['v']['cid']=='c1',r)
    J("autoWork()"); r=C('GSTR-3B filed for Amit ARN AA361226000001Z'); w=J("id=>(db.work.find(w=>w.id==id)||{}).t",r['v']['wid']); ok('filed picks right filing',w=='GSTR-3B (monthly)' and r['v']['ack']=='AA361226000001Z',(w,r))
    r=C('mark GSTR 9 filed for Raja'); w=J("id=>(db.work.find(w=>w.id==id)||{}).t",r['v']['wid']); ok('GSTR 9 not GSTR-1',w=='GSTR-9 annual return',(w,r))
    r=C('Raja paid 5000'); ok('nothing unpaid is explained','no unpaid invoice' in r.get('say',''),r)
    J("db.clients.push({id:'c9',name:'Amit Verma',phone:'',email:'',svc:[],got:{}})"); r=C('Amit paid 12500'); ok('two Amits asks which',not r['v']['fid'] and 'More than one' in r['say'],r); r=C('Amit Traders paid 12500'); ok('full name decides',r['v']['fid']=='f1',r); J("db.clients.pop()")
    for q in ['Who owes me money?','How much did I collect this month?','has Amit paid?','What is not filed yet?','Draft a reminder for Rohit in Telugu','Rohit','Amit has not paid','which clients sent documents','summary','GST deadlines','What should I do first today?','explain why GSTR-1 was filed late for Amit','Rohit has not sent form 16','Rohit hasn\'t paid 3500','Rohit will pay 3500 tomorrow','Amit is yet to pay','if Rohit paid 3500 then what']:
        r=C(q); ok('not an entry: '+q,r is None,r)
    # through the screen
    say=lambda q:(pg.fill('#cq',q),pg.click('.dform >> text=Send'))
    J('askAI()'); n=J('db.exp.length'); say('spent 500 on petrol'); ok('nothing saved before confirm',J('db.exp.length')==n and 'Please check' in pg.inner_text('#chat')); pg.screenshot(path=str(out/'c1.png'))
    pg.click('.acard >> text="Save"'); ok('saved',J('db.exp.length')==n+1); pg.click('.acard >> text=Undo'); ok('undone',J('db.exp.length')==n and J('F().name')=='Demo CA Associates')
    say('spent 700 on tea'); pg.click('.acard >> text=Change'); pg.fill('#m_amt','750'); pg.click('#mod >> text=Done'); pg.wait_for_timeout(100); ok('change shows',"₹750" in pg.inner_text('#chat')); pg.click('.acard >> text="Save"'); ok('changed amount saved',J('db.exp.at(-1).amt')==750)
    J("db.leads[0].msg='edited';save()"); pg.click('.acard >> text=Undo'); ok('undo refused after other change',any('Something else' in d for d in pg.dlg) and J('db.exp.at(-1).amt')==750)
    say('Rohit paid 1000'); t=pg.inner_text('#chat'); ok('part payment explained','2,500 of this invoice will still be due' in t and pg.locator('.acard >> text="Save"').count()==1,t[-300:]); pg.click('.acard >> text="Cancel"')
    say('add client Kiran, GST, 1500 monthly'); pg.click('.acard >> text="Save"'); ok('client with retainer',J("db.clients.at(-1).name")=='Kiran' and J("db.recur.at(-1).amt")==1500 and J("db.fees.at(-1).amt")==1500 and J("db.recur.at(-1).s")=='GST')
    say('Rohit paid 3500'); pg.click('.acard >> text="Save"'); ok('receipt offered',J("db.fees.find(f=>f.id=='f2').paid") and 'Payment recorded' in pg.inner_text('#mod')); J('closeM()')
    say('add fee blah'); ok('client missing asks','Which client' in pg.inner_text('#chat')); pg.click('.acard >> text="Cancel"')
    say('create something odd'); ok('help shown','spent 500 on petrol' in pg.inner_text('#chat .m:last-of-type') or 'Type it like this' in pg.inner_text('#chat'))
    say("add client <img src=x onerror=alert(1)>, GST"); ok('text is safe',pg.locator('#chat img').count()==0); pg.click('.acard >> text="Cancel"')
    # AI
    J("Object.assign(db.firm.ai,{p:'openai',key:'k',model:'m'});save()")
    n=len(sent); say('spent 80 on tea'); ok('simple entry stays offline with AI on',len(sent)==n); pg.click('.acard >> text="Cancel"')
    reply[0]='```json\n{"reply":"Two entries.","actions":[{"type":"expense","amount":"₹1,250","category":"travel","for":"Cab to client"},{"type":"payment","client":"Amit Traders","amount":12500,"mode":"cash","date":"2030-01-01"},{"type":"hack"},{"type":"fee","client":"Nobody","work":"x","amount":5}]}\n```'
    say('Yesterday I took a cab for 1250 to meet Amit Traders who then gave me the full pending money in cash, also call 9876500001'); pg.wait_for_timeout(300); c=pg.inner_text('#chat')
    ok('AI entries need confirming','₹1,250' in c and 'Amit Traders' in c and not J("db.fees.find(f=>f.id=='f1').paid"),c[-500:]); ok('unknown client flagged','could not find a client called "Nobody"' in c); ok('future payment date dropped',J("chat.at(-1).acts[1].v.on")==''); ok('unknown action ignored',J('chat.at(-1).acts.length')==3); ok('phone hidden from AI','9876500001' not in json.dumps(sent[-1][1]))
    pg.screenshot(path=str(out/'c2.png')); pg.locator('.acard >> text="Save"').nth(1).click(); ok('AI payment saved after click',J("db.fees.find(f=>f.id=='f1').mode")=='Cash',(J('JSON.stringify(chat.at(-1).acts)'),J("JSON.stringify(db.fees)")))
    reply[0]='Send invoices early and follow up.'; say('Explain how to get clients to pay on time every single month'); pg.wait_for_timeout(300); ok('AI answers stay plain','follow up' in pg.inner_text('#chat'))
    png=out/'bill.png'; pg.locator('.dform').screenshot(path=str(png)); reply[0]='{"reply":"","actions":[{"type":"expense","amount":640,"category":"Office","for":"Stationery","date":"2026-12-24"}]}'
    for prov,u in [('openai','openai'),('anthropic','anthropic')]:
        J("p=>{window.eval('db').firm.ai.p=p}",prov); pg.set_input_files('.dform input[type=file]',str(png)); pg.wait_for_timeout(600); s=json.dumps(sent[-1][1]); ok('photo to '+prov,u in sent[-1][0] and ('data:image/jpeg;base64,' in s if prov=='openai' else '"media_type": "image/jpeg"' in s) and '₹640' in pg.inner_text('#chat'),pg.inner_text('#chat')[-300:])
    ok('photo warning shown',any('whole photo will be sent' in d for d in pg.dlg)); J("db.firm.ai.p='none';cpRender()"); pg.set_input_files('.dform input[type=file]',str(png)); pg.wait_for_timeout(200); ok('photo without AI explained',any('needs an AI connection' in d for d in pg.dlg)); ok('no errors',not pg.errs,pg.errs)
    # GST types
    pg=page(); pg.clock.install(); at=lambda y,m,d:pg.clock.set_fixed_time(datetime.datetime(y,m,d,10)); at(2026,12,26); pg.goto(app)
    G=lambda c:J("c=>window.eval('db').work.filter(w=>w.cid==c&&w.s=='GST').map(w=>w.rid).sort().join()",c)
    old={"firm":{"name":"Old","setup":True},"flow":2,"clients":[{"id":i,"name":n,"phone":"","email":"","svc":["GST"],"got":{},**x} for i,n,x in [('a','Reg',{'gt':'r'}),('q','Quart',{'gt':'q'}),('c','Comp',{'gt':'c'}),('u','Unset',{})]],"work":[{"id":"w1","key":"w:u:cmp08:2027-01-18","cid":"u","rid":"cmp08","t":"CMP-08","s":"GST","due":"2027-01-18","st":"todo"}]}
    pg.evaluate("o=>localStorage.setItem('ca_hub_v1',JSON.stringify(o))",old); pg.reload(); J("autoWork();save();go('dash')")
    ok('regular',G('a')=='0,1,gstr9',G('a')); ok('quarterly',G('q')=='gstr1q,gstr3bq,gstr9' or G('q')=='gstr1q,gstr3bq,gstr9,pmt06',G('q')); ok('composition',G('c')=='cmp08',G('c')); ok('unset loses CMP-08',G('u')=='0,1,gstr9',G('u'))
    mn=lambda c:J("c=>window.eval('missNames')(window.eval('cl')(c)).join('|')",c); ok('quarter papers named','Bank statement (Oct–Dec 2026)' in mn('q') and 'Bank statement (Oct–Dec 2026)' in mn('c'),mn('q')); ok('month papers named','Bank statement (Dec 2026)' in mn('a'),mn('a'))
    ok('dashboard asks for types','1 GST client has no filing type' in pg.inner_text('.pg')); pg.click('text=Set filing types'); pg.select_option('#m_g0','c'); pg.click('#mod >> text=Save'); ok('type set and cards follow',G('u')=='cmp08' and 'no filing type' not in pg.inner_text('.pg'),G('u'))
    J("db.work.filter(w=>w.cid=='c')[0].st='filed';save();R()"); ok('next quarter after filing','(Jan–Mar 2027)' in mn('c'),mn('c'))
    at(2027,2,1); pg.reload(); J("autoWork()"); ok('late quarter kept','(Oct–Dec 2026)' in mn('q') and '(Jan–Mar 2027)' in mn('q'),mn('q')); ok('PMT-06 in February','pmt06' in G('q'),G('q'))
    J("impText('Name\\tGSTIN\\tGST type\\nX\\t36ABCDE1234F1Z5\\tComposition\\nY\\t\\tQRMP')") if False else J("importClients();impText('Name\\tGSTIN\\tGST type\\nX\\t36ABCDE1234F1Z5\\tComposition\\nY\\t\\tQRMP')"); r=J("impRows().out.map(c=>c.gt+c.gstin).join()"); ok('import reads type',r=='c36ABCDE1234F1Z5,q',r); ok('no errors gst',not pg.errs,pg.errs)
    pg=page(390,800); pg.goto(app+'?demo=repair'); J("askAI('spent 500 on spare parts')"); pg.wait_for_timeout(350); pg.screenshot(path=str(out/'c3.png')); ok('business category',J("chat.at(-1).acts[0].v.cat")=='Materials'); r=J("parseCmd('Rohit repair done')"); ok('job done by name',bool(r['v']['wid']),r); ok('phone width',J('document.documentElement.scrollWidth<=innerWidth')); b.close()
print('failures:',fails)
