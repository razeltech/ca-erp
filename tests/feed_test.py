import sys,pathlib,json,datetime,re
from playwright.sync_api import sync_playwright
page_=pathlib.Path(sys.argv[1]).resolve(); repo=page_.parent; app=page_.as_uri(); out=pathlib.Path(sys.argv[2]); fails=0
def ok(n,c,x=''):
    global fails
    fails+=not c; print(('PASS ' if c else 'FAIL ')+n,'' if c else x)
real=json.loads((repo/'data/due-dates.json').read_text(encoding='utf-8')); body=[{}]; hits=[]; SITE='http://localhost:9/'
def serve(rt):
    u=rt.request.url.split('?')[0]; hits.append(rt.request)
    if u.endswith('due-dates.json'):
        return rt.abort() if body[0] is None else rt.fulfill(status=200,content_type='application/json',body=body[0] if isinstance(body[0],str) else json.dumps(body[0]),headers={'access-control-allow-origin':'*'})
    f=repo/u.split('/',3)[3]
    return rt.fulfill(path=str(f),content_type={'html':'text/html','svg':'image/svg+xml','webmanifest':'application/json'}.get(f.suffix[1:])) if f.is_file() else rt.fulfill(status=404)
def feed(*c,checked='2026-12-20'): return {'format':1,'checked':checked,'changes':list(c)}
G={'rule':'gstr9','from':'2026-12-31','to':'2027-01-31','note':'CBIC No. 9/2026 <b>','link':'https://www.cbic.gov.in/x'}
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome')
    def page(url=SITE+'app.html?demo',w=1300,h=900):
        c=b.new_context(viewport={'width':w,'height':h},service_workers='block'); pg=c.new_page(); pg.set_default_timeout(6000); pg.errs=[]; pg.dlg=[]
        pg.on('pageerror',lambda e:pg.errs.append(str(e))); pg.on('dialog',lambda d:(pg.dlg.append(d.message),d.accept())); c.route(re.compile('localhost:9/|razeltech.github.io'),serve)
        pg.clock.install(); pg.clock.set_fixed_time(datetime.datetime(2026,12,26,10)); pg.goto(url); return pg
    body[0]=feed(); pg=page(); J=lambda e,a=None:pg.evaluate(e,a); T=lambda:pg.inner_text('#app')
    r=J("j=>readFeed(j)",real); ok('published file is valid',r and len(r['list'])==len(real['changes']) and (r['checked']==real['checked'] or not real['checked']),r)
    due=lambda i:J(f"iso(DL().find(x=>x.i=='{i}').d)")
    J("getFeed(1)"); pg.wait_for_timeout(200); J("autoWork()"); ok('usual date without changes',due('gstr9')=='2026-12-31')
    J("go('dl')"); ok('says nothing published','No changes to the usual dates' in T() and '20 Dec 2026' in T(),T()[-900:])
    asked=lambda:sum('due-dates.json' in h.url for h in hits); n=asked(); J("getFeed()"); pg.wait_for_timeout(150); ok('not asked again within hours',asked()==n and n>0,(n,asked()))
    body[0]=feed(G,{**G,'rule':1,'from':'2027-01-20','to':'2027-01-25','link':'javascript:alert(1)'}); J("db.feed.at=0;dispatchEvent(new Event('online'))"); pg.wait_for_timeout(400)
    ok('change applied by itself',due('gstr9')=='2027-01-31',due('gstr9')); ok('listed safely','CBIC No. 9/2026 <b>' in T() and pg.locator('a:text("Notification")').count()==1,T()[-900:]); pg.screenshot(path=str(out/'dl.png'),full_page=True)
    ok('work card follows',J("autoWork(),db.work.filter(w=>w.rid=='gstr9'&&w.st!='filed').every(w=>w.due=='2027-01-31')&&db.work.some(w=>w.rid=='gstr9')"))
    ok('one month only',J("db.feed.list.some(c=>c.k=='1|2027-01-20')") and due(1)=='2027-01-25',due(1)); ok('briefing says so','2 due dates have changed' in J("local('what should I do first today')"),J("local('what should I do first today')"))
    ok('request carries no client data',all('due-dates.json?t=' in h.url and not h.post_data for h in hits if 'due-dates' in h.url))
    J("unextend('gstr9')"); ok('user can refuse it',due('gstr9')=='2026-12-31' and 'you are using 31 Dec 2026' in T()); pg.click('text=Use this date'); ok('and take it back',due('gstr9')=='2027-01-31')
    J("extend('gstr9')"); pg.fill('#m_d','2027-02-10'); pg.click('#mod >> text="Save"'); ok('own date wins',due('gstr9')=='2027-02-10'); J("unextend('gstr9')"); ok('undo own date returns to published',due('gstr9')=='2027-01-31')
    pg.click('text=Mark as seen'); ok('seen clears briefing','changed' not in J("brief().join()"))
    body[0]=None; J("getFeed(1)"); pg.wait_for_timeout(200); ok('offline keeps the list',due('gstr9')=='2027-01-31' and any('Could not get' in d for d in pg.dlg))
    for bad in('<html>wifi login</html>',{'format':2,'changes':[]},[1]):
        body[0]=bad; J("getFeed(1)"); pg.wait_for_timeout(100)
    ok('wrong answers ignored',due('gstr9')=='2027-01-31')
    pg.reload(); ok('kept after reload',due('gstr9')=='2027-01-31'); d=pg.evaluate("j=>readFeed(j).list.length",feed({**G,'from':'2026-12-30'},{**G,'rule':'zzz'},{**G,'to':'2027-02-31'},{**G,'to':'2036-01-01'},None,5,{'rule':'gstr9'})); ok('bad lines dropped',d==0,d)
    ok('month-end dates accepted',J("j=>readFeed(j).list.length",feed({'rule':3,'from':'2027-05-31','to':'2027-06-15'},{'rule':2,'from':'2027-01-07','to':'2027-01-10'}))==2)
    body[0]=feed(); J("getFeed(1)"); pg.wait_for_timeout(200); ok('withdrawn change goes away',due('gstr9')=='2026-12-31')
    J("db.feed.checked='2026-10-01';go('dl')"); ok('old list warns','86 days ago' in T())
    J("db.feed.at=0;db.feed.list=[];editClient('c1')"); body[0]=feed(G); pg.fill('#m_name','Half typed'); J("getFeed()"); pg.wait_for_timeout(300); ok('typing not disturbed',pg.input_value('#m_name')=='Half typed' and due('gstr9')=='2027-01-31'); ok('no errors',not pg.errs,pg.errs)
    n=len([h for h in hits if 'due-dates' in h.url]); pg=page(SITE+'app.html?demo=repair'); J("getFeed(1);go('dl')"); pg.wait_for_timeout(300); ok('business profile has none','Due-date changes' not in T() and len([h for h in hits if 'due-dates' in h.url])==n)
    pg=page(app+'?demo'); n=len(hits); pg.clock.run_for(5000); ok('opened as a file: no call by itself',len(hits)==n); J("getFeed(1)"); pg.wait_for_timeout(300); ok('opened as a file: works when asked',due('gstr9')=='2027-01-31')
    pg=page(SITE+'app.html',390,800); ok('terms on welcome','terms and privacy note' in T()); pg.screenshot(path=str(out/'wel.png'),full_page=True)
    pg.goto(SITE+'terms.html'); ok('terms page opens, no side scroll','Terms and privacy' in pg.inner_text('h1') and J("document.documentElement.scrollWidth<=innerWidth")); pg.screenshot(path=str(out/'terms.png'),full_page=True)
    b.close()
print('failures:',fails)
