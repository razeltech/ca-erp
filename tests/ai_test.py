import sys,json,pathlib,re
from playwright.sync_api import sync_playwright
app=pathlib.Path(sys.argv[1]).as_uri(); out=pathlib.Path(sys.argv[2]); fails=0
def ok(n,c,x=''):
    global fails
    fails+=not c; print(('PASS ' if c else 'FAIL ')+n,'' if c else x)
H={'access-control-allow-origin':'*','access-control-allow-headers':'*'}
sent=[]; mode={'m':'ok'}
MODELS={'api.openai.com':['gpt-5-mini','gpt-5.4-mini','gpt-5.4','text-embedding-3-large','gpt-5.4-mini-tts'],'generativelanguage':['models/gemini-2.5-flash','models/gemini-3-flash','models/gemini-3-pro'],'groq':['whisper-large-v3','llama-3.3-70b-versatile'],'openrouter':['a/b','openrouter/auto'],'anthropic':['claude-opus-5-6','claude-sonnet-5-6','claude-sonnet-5-5'],'local.test':['m1']}
def handle(route):
    q=route.request
    if q.method=='OPTIONS': return route.fulfill(status=200,headers=H)
    h=q.headers; key=h.get('authorization','').replace('Bearer ','') or h.get('x-api-key','')
    host=next(k for k in MODELS if k in q.url)
    if q.url.split('?')[0].endswith('/models'):
        if key=='bad': return route.fulfill(status=401,headers=H,json={'error':{'message':'nope'}})
        return route.fulfill(headers=H,json={'data':[{'id':i} for i in MODELS[host]]})
    b=json.loads(q.post_data); sent.append((host,key,b)); u=b['messages'][-1]['content']
    if mode['m']=='limit': return route.fulfill(status=429,headers=H,json={'error':{'message':'quota'}})
    if 'connection' in json.dumps(b) and u.startswith('Reply with'): t='OK'
    elif u.startswith('Rewrite'): t=u.split('\n\n',1)[1]; t='Warm hello! '+t; t=t.replace('₹12,500','₹12,000') if mode['m']=='wrong' else t
    else: t='Answer about [#1]'
    route.fulfill(headers=H,json={'content':[{'type':'text','text':t}]} if host=='anthropic' else {'choices':[{'message':{'content':t}}]})
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome'); 
    def page():
        c=b.new_context(viewport={'width':1300,'height':900}); pg=c.new_page(); pg.set_default_timeout(8000); pg.errs=[]; pg.dlg=[]
        pg.on('pageerror',lambda e:pg.errs.append(str(e))); pg.on('dialog',lambda d:(pg.dlg.append(d.message),d.accept()))
        c.route(re.compile('api.openai.com|generativelanguage|groq.com|openrouter.ai|anthropic.com|local.test'),handle); return pg
    J=lambda e:pg.evaluate(e)
    pg=page(); pg.goto(app+'?demo'); J("db.firm.pay='demo@okaxis';save();go('set')")
    def connect(p_,key,url=None):
        pg.select_option('#ap',p_)
        if url: pg.fill('#au',url)
        if key: pg.fill('#ak',key)
        pg.click('text="Connect"'); pg.wait_for_function("window.eval('aiMsg').match(/^(ok|no):/)"); return J('aiMsg')
    want={'openai':'gpt-5.4-mini','gemini':'gemini-3-flash','groq':'llama-3.3-70b-versatile','openrouter':'openrouter/auto','anthropic':'claude-sonnet-5-6'}
    for k,m in want.items():
        r=connect(k,'key-'+k); ok('connect '+k,r.startswith('ok:') and J('F().ai.model')==m and sent[-1][1]=='key-'+k,(r,J('F().ai.model'),sent[-1][:2]))
    r=connect('custom','','https://local.test/v1/chat/completions'); ok('connect custom without key',r.startswith('ok:') and J('F().ai.model')=='m1',r)
    n=len(sent); r=connect('custom','k','http://evil.test/v1'); ok('plain http refused',r.startswith('no:') and len(sent)==n,r)
    pg.select_option('#ap','openai'); ok('switching back keeps its own key',J('F().ai.key')=='key-openai')
    r=connect('openai','bad'); ok('bad key explained','did not accept' in r,r); pg.screenshot(path=str(out/'ai1.png')); r=connect('openai','key-openai')
    B=J('backupJSON()'); ok('no keys in backup','key-' not in B)
    J("db.log=[];go('out')"); k=J("queue().find(x=>x.ty=='Fee reminder').k"); J(f"db.lang['{k}']='en';rew('{k}')"); pg.wait_for_function(f"window.eval('db').msg['{k}']")
    u=sent[-1][2]['messages'][-1]['content']; ok('phone and UPI not sent','9800000000' not in json.dumps(sent[-1][2]) and 'okaxis' not in u and '[#1]' in u,u)
    m=J(f"queue().find(x=>x.k=='{k}').m"); ok('put back in the message','demo@okaxis' in m and '9800000000' in m and 'Warm hello' in m,m)
    J(f"delete db.msg['{k}'];R()"); mode['m']='wrong'; J(f"rew('{k}')"); pg.wait_for_timeout(500); ok('changed amount rejected',any('₹12,500' in d for d in pg.dlg) and not J(f"!!db.msg['{k}']"),pg.dlg); mode['m']='ok'
    J("db.leads[0].msg='call me on +91 90000 12345 or a.b@x.com, PAN ABCPS1234K GSTIN 36ABCDE1234F1Z5'"); n=len(sent)
    J("askAI('Who owes me money?')"); pg.wait_for_timeout(200); ok('facts answered offline',len(sent)==n and 'Pending fees' in pg.inner_text('#chat'))
    pg.click('text=Ask ChatGPT instead'); pg.wait_for_timeout(400); ok('ask AI instead',len(sent)==n+1)
    J("askAI('Explain why my clients pay late and suggest a polite policy')"); pg.wait_for_timeout(400); s=json.dumps(sent[-1][2],ensure_ascii=False)
    ok('open question goes to AI with context','Earlier in this chat' in s and 'Amit Traders' in s); ok('contact and tax ids hidden',not re.search(r'90000 12345|a\.b@x|ABCPS1234K|36ABCDE|okaxis',s),re.findall(r'90000 12345|a\.b@x|ABCPS1234K|36ABCDE|okaxis',s)); ok('dates and amounts intact','12500' in s and J('today()') in s)
    J("askAI('Draft a reminder for Rohit in Telugu')"); pg.wait_for_timeout(200); ok('named draft stays built in',len(sent)==n+2); pg.screenshot(path=str(out/'ai2.png'))
    mode['m']='limit'; J("askAI('Explain how GST works for a new client please')"); pg.wait_for_timeout(400); ok('limit explained','no credit' in pg.inner_text('#chat')); mode['m']='ok'
    J("cpOpen=0;cpRender();go('set')"); J("keepAI(JSON.parse(backupJSON()));R()"); ok('restore keeps this device key',J('F().ai.key')=='key-openai'); J('aiForget()'); ok('key removed',not J('hasAI()') and 'key-openai' not in J("localStorage.getItem('ca_hub_v1')")); ok('no errors ai',not pg.errs,pg.errs)
    # documents per period: fixed date 15 Nov 2026
    import datetime
    pg=page(); at=lambda y,m,d:pg.clock.set_fixed_time(datetime.datetime(y,m,d,10)); pg.clock.install(); at(2026,11,5); pg.goto(app)
    old={"firm":{"name":"Old","setup":True},"flow":1,"services":[{"n":"GST","docs":["GST login details","Sales invoices","Purchase invoices","Bank statement"]},{"n":"ITR","docs":["PAN card","Form 16"]}],"clients":[{"id":"a","name":"Shop","phone":"","email":"","svc":["GST","ITR"],"got":{"GST · GST login details":True,"GST · Sales invoices":True,"GST · Purchase invoices":True,"GST · Bank statement":True,"ITR · PAN card":True}}],"ruleOff":{"cmp08":True,"gstr9":True}}
    pg.evaluate("o=>localStorage.setItem('ca_hub_v1',JSON.stringify(o))",old); pg.reload(); J("autoWork();go('clients')")
    M=lambda:J("missNames(db.clients[0]).join('|')"); st=lambda rid:J(f"wState(db.work.filter(w=>w.rid=={rid}&&w.st!='filed')[0])")
    ok('old ticks kept for this month',M()=='Form 16 (FY 2025-26)' and st(0)=='ready',M()); ok('label shows the month','For Oct 2026' in pg.inner_text('.pg'),pg.inner_text('.cg'))
    J("db.work.filter(w=>w.rid==0)[0].st='filed';save();R()"); ok('GSTR-3B same month still ready',st(1)=='ready' and 'Sales' not in M(),M())
    J("db.work.filter(w=>w.rid==1)[0].st='filed';save();R()"); ok('next month asks again',M().startswith('Sales invoices (Nov 2026)|Purchase invoices (Nov 2026)|Bank statement (Nov 2026)') and 'login' not in M(),M())
    at(2026,12,12); pg.reload(); J("autoWork();go('clients')"); ok('waiting for new documents',st(1)=='docs')
    at(2027,1,5); pg.reload(); J("autoWork();go('clients')"); t=pg.inner_text('.cg'); ok('late month listed first','For Nov 2026 late' in t.replace('\n',' ') and 'For Dec 2026' in t,t); pg.screenshot(path=str(out/'per.png'))
    for lab in ['Sales invoices','Purchase invoices','Bank statement']: pg.click(f'label:has-text("{lab}") >> nth=0')
    ok('late month can be completed',J("wState(db.work.filter(w=>w.rid==1&&w.due=='2026-12-20')[0])")=='ready' and '(Dec 2026)' in M(),M())
    at(2027,4,2); pg.reload(); J("db.clients[0].got['ITR · Form 16 @Y2026-27']=true"); ok('yearly papers reset in April','Form 16 (FY 2026-27)' in M(),M())
    J("go('set')"); a=pg.locator('[data-svc="0"]'); ok('star shown in settings','Bank statement *' in a.input_value(),a.input_value()); a.fill('Login\nSales invoices *\nBank statement'); pg.click('text=Save services'); ok('star saved',J("db.services[0].rep.join()+'/'+db.services[0].docs.join()")=='Sales invoices/Login,Sales invoices,Bank statement'); ok('no errors docs',not pg.errs,pg.errs)
    # speed
    pg=page(); pg.goto(app+'?demo'); J("""(()=>{for(let i=0;i<500;i++)db.clients.push({id:'x'+i,name:'Client '+i,phone:'9'+String(100000000+i),email:'',svc:['GST','ITR','TDS'],got:{}});autoWork();save()})()"""); 
    T={v:J(f"(()=>{{const t=performance.now();go('{v}');return Math.round(performance.now()-t)}})()") for v in ['dash','clients','work','day']}; print('ms with 500 clients:',T); ok('fast enough',max(T.values())<1500,T); b.close()
print('failures:',fails)
