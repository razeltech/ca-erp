import sys,pathlib,re,json,html
from playwright.sync_api import sync_playwright
app=pathlib.Path(sys.argv[1]).resolve(); repo=app.parent; out=pathlib.Path(sys.argv[2]); fails=0
def ok(n,c,x=''):
    global fails
    fails+=not c; print(('PASS ' if c else 'FAIL ')+n,'' if c else x)
SITE='https://razeltech.github.io/ca-erp/'; ver=re.search(r"APPV='([\d.]+)'",app.read_text(encoding='utf-8'))[1]
ok('phone screenshots exist',all((repo/'assets/site'/f'm-{n}.webp').is_file() for n in('dash','out','work','inv','fees','chat')))
for f in('index.html','app.html','terms.html','README.md','llms.txt'):
    t=(repo/f).read_text(encoding='utf-8'); L=[u for u in re.findall(r'(?:src|href|content)="([^"$]+)"',t)+re.findall(re.escape(SITE)+r'[\w./?=-]+',t)]
    L={u.replace(SITE,'').split('?')[0].split('#')[0].rstrip('.') for u in L}; bad=[u for u in L if re.match(r'[\w./-]+\.(png|svg|jpg|webp|ico|html|webmanifest|json)$',u) and not (repo/u).is_file()]
    ok('no broken links in '+f,not bad,bad)
t=(repo/'index.html').read_text(encoding='utf-8'); d=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',t,re.S)[1]); g={x['@type']:x for x in d['@graph']}
ld=[(q['name'],q['acceptedAnswer']['text']) for q in g['FAQPage']['mainEntity']]; pg_=[(html.unescape(a),html.unescape(b)) for a,b in re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p></details>',t)]
ok('questions match the search data',ld==pg_ and len(ld)>5); ok('search data has this version',g['SoftwareApplication']['softwareVersion']==ver,ver)
ok('one version everywhere',f"practice-hub-v{ver}'" in (repo/'sw.js').read_text(encoding='utf-8') and f'## v{ver} ' in (repo/'CHANGELOG.md').read_text(encoding='utf-8'))
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome')
    for w,h in((1366,768),(390,800)):
        pg=b.new_page(viewport={'width':w,'height':h},reduced_motion='reduce'); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('requestfailed',lambda r:errs.append(r.url)); pg.goto((repo/'index.html').as_uri())
        n=pg.locator('.step').count(); seen=[]
        for i in range(n):
            pg.evaluate("i=>{document.documentElement.style.scrollBehavior='auto';const r=document.querySelectorAll('.step')[i].getBoundingClientRect();scrollTo(0,scrollY+r.top+r.height/2-innerHeight/2)}",i); 
            try: pg.wait_for_function("t=>document.querySelector('#cnt').textContent==t",arg=f'{i+1} / {n}',timeout=4000)
            except Exception: pass
            seen.append(pg.inner_text('#cnt'))
        if w<700: ok('phones get phone screenshots, with the text below the phone',pg.evaluate("(()=>{const im=document.querySelector('.scr.on img'),t=document.querySelector('.step.on h2').getBoundingClientRect(),s=document.querySelector('#laptop').getBoundingClientRect();return /\\/m-\\w+\\.webp$/.test(im.currentSrc)&&im.naturalWidth>0&&t.top>=s.bottom&&t.bottom<=innerHeight})()"))
        else: ok('wide screens keep the laptop screenshots',pg.evaluate("!/\\/m-/.test(document.querySelector('.scr.on img').currentSrc)"))
        ok(f'every step shows its screen at {w}',seen==[f'{i+1} / {n}' for i in range(n)],seen); ok(f'no side scroll or errors at {w}',not errs and pg.evaluate('document.documentElement.scrollWidth<=innerWidth'),errs)
    for k in('freelance','repair','coach'):
        pg=b.new_context().new_page(); pg.goto((repo/'index.html').as_uri()); pg.click(f'a[href="app.html?demo={k}"]'); pg.wait_for_selector('.side'); ok('sample opens: '+k,pg.evaluate('db.firm.kind')==k and pg.evaluate('db.clients.length')>0)
    b.close()
print('failures:',fails)
