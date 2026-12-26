"""Bills with several items, the GST rate kept on each invoice, the GST limit warning, logo, signature and Udyam number. Invented data only."""
import sys,pathlib,datetime,io,struct,zlib
from playwright.sync_api import sync_playwright
app=pathlib.Path(sys.argv[1]).as_uri(); out=pathlib.Path(sys.argv[2]); out.mkdir(exist_ok=True); fails=0
def ok(n,c,x=''):
    global fails
    fails+=not c; print(('PASS ' if c else 'FAIL ')+n,'' if c else x)
def png(w,h):
    ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)); return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress((b'\0'+b'\x5b\x5b\xf0'*w)*h))+ch(b'IEND',b'')
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome')
    def page(w=1300,h=900,q='?demo'):
        c=b.new_context(viewport={'width':w,'height':h}); pg=c.new_page(); pg.set_default_timeout(6000); pg.errs=[]; pg.dlg=[]; pg.yes=True
        pg.on('pageerror',lambda e:pg.errs.append(str(e))); pg.on('dialog',lambda d:(pg.dlg.append(d.message),d.accept() if pg.yes else d.dismiss()))
        pg.clock.install(); pg.clock.set_fixed_time(datetime.datetime(2026,12,26,10)); pg.goto(app+q); return pg
    pg=page(); J=lambda e:pg.evaluate(e); mod=lambda:pg.inner_text('#mod'); click=lambda t:pg.click(f'#mod >> text="{t}"')
    def row(i,d,q,r):
        e=pg.locator('#m_items .itr').nth(i).locator('input'); e.nth(0).fill(d); e.nth(1).fill(q); e.nth(2).fill(r)
    def doc(js,shot=''):
        with pg.context.expect_page() as e: J(js)
        w=e.value; w.wait_for_load_state(); t=w.inner_text('body'); im=w.evaluate('[...document.images].filter(i=>i.naturalWidth>0).length'); shot and w.screenshot(path=str(out/shot),full_page=True); w.close(); return t,im
    # several items
    J("go('fees')"); pg.click('text=Several items'); click('Create invoice'); ok('needs an item','item' in pg.dlg[-1]); row(0,'Site <visit>','3','500'); click('+ Add item'); row(1,'Cable, per metre','2.5','99.5'); ok('live total','₹1,748.75' in mod(),mod()); pg.screenshot(path=str(out/'items.png'))
    click('Create invoice'); f="db.fees[db.fees.length-1]"; ok('bill made',J(f"[{f}.amt,{f}.items.length,{f}.desc,{f}.gst].join('|')")=='1748.75|2|Site <visit> and 1 more|0',J(f"JSON.stringify({f})")); ok('ready to send','Send the invoice' in mod()); J('closeM()'); fid=J(f+'.id')
    t,_=doc(f"invoice('{fid}')"); ok('bill lists items',all(x in t for x in('Site <visit>','Cable, per metre','2.5','₹99.50','₹1,500.00','₹248.75','₹1,748.75','Seventy Five Paise')),t)
    J(f"editFee('{fid}')"); ok('items in edit',pg.locator('#m_items .itr').count()==2); row(1,'Cable','2','100'); ok('amount follows',pg.input_value('#m_amt')=='1700'); row(1,'','2','100'); click('Save'); ok('item needs a name','name' in pg.dlg[-1]); row(1,'Cable','2','100'); click('Save'); ok('edit saved',J(f+'.amt')==1700)
    J(f"editFee('{fid}')")
    for _ in range(2): pg.locator('#m_items .itr button').first.click()
    pg.fill('#m_amt','900'); click('Save'); ok('items removed, amount typed',J(f"{f}.amt==900&&!{f}.items")); J("location.reload()"); pg.wait_for_selector('.side'); ok('survives reload',J(f+'.amt')==900)
    J("wFile(db.work[0].id)"); click('Save'); ok('items when billing finished work',pg.locator('#m_items').count()==1); J('closeM()')
    # GST rate stays with the invoice
    J("go('set')"); ok('old bills at 0%',J("db.fees.every(f=>f.gst===0)")); n=J("db.fees.filter(f=>!f.paid).length"); pg.fill('#sr','18'); pg.fill('#sg','36ABCDE1234F1Z5'); pg.yes=False; pg.click('.pane >> text="Save" >> nth=0'); ok('asks about unpaid bills',f'{n} unpaid' in pg.dlg[-1],pg.dlg[-1]); ok('kept when declined',J("F().gst==18&&db.fees.every(f=>f.gst===0)"))
    pg.yes=True; J("addCharge('c3','New work',11800);save()"); ok('new bill has the new rate',J(f+'.gst')==18); t,_=doc(f"invoice({f}.id)"); ok('new bill shows GST','CGST @ 9%' in t and '₹10,000.00' in t,t); t,_=doc("invoice('f1')"); ok('old bill has no GST','CGST' not in t and 'TAX INVOICE' not in t,t)
    ok('profit uses each rate',J("(()=>{db.fees.forEach(f=>f.pays&&settle(f,[]));db.fees.forEach(f=>{f.paid=false});payAdd(db.fees.find(f=>f.id=='f1'),{amt:1000});payAdd("+f+",{amt:1180});return cashM(ym(T0())).got})()")==2000)
    ok('year-end pack uses each rate',J("packSheets('2026-27')[0][1].find(r=>r[0]=='Money received plus TDS, before GST')[1].b")==2000)
    J("go('set')"); pg.fill('#sr','5'); pg.click('.pane >> text="Save" >> nth=0'); ok('accepted: unpaid change, part paid do not',J("db.fees.filter(f=>!setd(f)).every(f=>f.gst==5)&&"+f+".gst==18")); J("editFee("+f+".id)"); pg.fill('#m_gst','12'); click('Save'); ok('rate can be corrected',J(f+'.gst')==12)
    ok('older data gets its rate',J("(()=>{const x=JSON.parse(JSON.stringify(db));x.fees.forEach(f=>delete f.gst);x.firm.gst=18;return migrate(x).fees.every(f=>f.gst==18)})()"))
    # with items and GST in another state
    J("(()=>{Object.assign(cl('c3'),{gstin:'27ABCDE1234F1Z5'});db.fees.push({id:'g',cid:'c3',desc:'Two things',amt:2360,items:[{d:'A',q:1,r:1180},{d:'B',q:2,r:590}],gst:18,due:'2027-01-01',on:'2026-12-26',inv:'INV/2026-27/090'});db.firm.sac='998311';save()})()")
    bad=[]
    for L in([[1,100]]*3,[[3,33.33],[7,19.99],[1,0.01]],[[2.5,99.5],[1,1]],[[1,999.99]]*7,[[0.333,1000]],[[1,1180]]):
        for st,rate in(('36',18),('27',18),('36',5),('36',0)):
            pg.evaluate("x=>{const[L,st,rate]=x;cl('c1').gstin=st+'ABCDE1234F1Z5';db.fees=db.fees.filter(f=>f.id!='r');const it=L.map(([q,r],i)=>({d:'i'+i,q,r}));db.fees.push({id:'r',cid:'c1',desc:'r',amt:itSum(it),items:it,gst:rate,due:'2027-01-01',on:'2026-12-26',inv:'R/1'})}",[L,st,rate])
            with pg.context.expect_page() as e: J("invoice('r')")
            w=e.value; w.wait_for_load_state(); n=w.evaluate("()=>{const num=s=>Math.round(+s.replace(/[^\\d.]/g,'')*100),R=[...document.querySelectorAll('table tr')].map(r=>[...r.cells].map(c=>c.innerText)),g=k=>{const r=R.find(r=>r[0].startsWith(k));return r?num(r[r.length-1]):0};return[R.filter(r=>r.length>3&&/^\\d+$/.test(r[0])).reduce((a,r)=>a+num(r[r.length-1]),0),g('CGST'),g('SGST'),g('IGST'),g('Total')]}"); w.close()
            if n[0]+n[1]+n[2]+n[3]!=n[4] or n[1]!=n[2] or (rate>0)!=(n[1]+n[3]>0): bad.append((L[:2],st,rate,n))
    ok('every bill adds up to the paisa',not bad,bad); J("db.fees=db.fees.filter(f=>f.id!='r');cl('c1').gstin='';save()")
    s=J("(()=>{const f={id:'r',cid:'c1',amt:6999.93,gst:18,on:'2026-12-26',due:'2026-12-26',inv:'R'},g=gstOf(f);return [g.base,g.tax].join()})()"); ok('pack split adds up too',s=='5932.15,1067.78',s)
    # logo, signature, Udyam
    J("go('set')"); pg.fill('#sa','Unsaved street'); pg.set_input_files('#pic_logo input',{'name':'l.png','mimeType':'image/png','buffer':png(1600,500)}); pg.wait_for_function("F().logo"); pg.set_input_files('#pic_sign input',{'name':'s.png','mimeType':'image/png','buffer':png(300,100)}); pg.wait_for_function("F().sign"); ok('typed text not lost',pg.input_value('#sa')=='Unsaved street'); ok('pictures kept small',J("F().logo.length")<150000)
    pg.set_input_files('#pic_logo input',{'name':'x.png','mimeType':'image/png','buffer':b'nope'}); pg.wait_for_timeout(300); ok('bad picture refused, old one kept','picture' in pg.dlg[-1] and J("!!pic('logo')"),pg.dlg[-1])
    pg.fill('#sud','ABC'); pg.click('.pane >> text="Save" >> nth=0'); ok('bad Udyam refused','Udyam' in pg.dlg[-1]); pg.fill('#sud','udyam-ap-01-0000001'); pg.click('.pane >> text="Save" >> nth=0'); pg.screenshot(path=str(out/'set.png'))
    t,im=doc("invoice('g')",'bill.png'); ok('logo and signature on bill',im==2,im); ok('Udyam, items and IGST',all(x in t for x in('Udyam: UDYAM-AP-01-0000001','IGST @ 18%','₹360.00','₹500.00','Before GST','998311')),t); _,im=doc("printStmt('c3')"); ok('logo on statement',im==1)
    pg.click('#pic_logo >> text=Remove'); ok('logo removed',J("F().logo")==''); ok('unsafe picture ignored',J("(()=>{const o=F().sign;F().sign='data:image/svg+xml;base64,AA';const r=pic('sign');F().sign=o;return r})()")==''); ok('pictures never reach AI',J("!ctx().includes('data:image')")); ok('no errors',not pg.errs,pg.errs)
    # GST limit
    pg=page(); bill=lambda a:J(f"db.fees=[{{id:'z',cid:'c1',desc:'x',amt:{a},due:'2026-12-01',on:'2026-12-01',inv:'I',paid:false}},{{id:'y',cid:'c1',desc:'x',amt:9000000,due:'2025-12-01',on:'2025-12-01',inv:'I',paid:false}}];save();go('fees')") or pg.inner_text('#app')
    ok('quiet when far','yearly limit' not in bill(1400000)); t=bill(1500000); ok('warns when near','getting close to the ₹20,00,000' in t); pg.screenshot(path=str(out/'limit.png')); ok('over the limit','That is above' in bill(2100000)); J("db.firm.glim=1000000"); ok('lower limit','₹10,00,000' in bill(800000)); J("db.firm.gstin='36ABCDE1234F1Z5'"); ok('quiet when registered','yearly limit' not in bill(5000000))
    pg=page(390,800,'?demo=repair'); J("go('fees')"); ok('fees fits a phone',J('document.documentElement.scrollWidth<=innerWidth')); pg.click('text=Several items'); ok('form fits a phone',J("document.querySelector('#mod .mbox').scrollWidth<=innerWidth")); pg.screenshot(path=str(out/'phone.png')); J("closeM();go('set')"); ok('settings fit a phone',J('document.documentElement.scrollWidth<=innerWidth')); ok('no errors in small business',not pg.errs,pg.errs)
    b.close()
print('failures:',fails)
