"""Expected TDS, details on bills, TDS by client and the year-end pack. Every name and number here is invented."""
import sys,pathlib,datetime,zipfile,re
import xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright
app=pathlib.Path(sys.argv[1]).as_uri(); out=pathlib.Path(sys.argv[2]); out.mkdir(exist_ok=True); fails=0
def ok(n,c,x=''):
    global fails
    fails+=not c; print(('PASS ' if c else 'FAIL ')+n,'' if c else x)
N={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
def book(path):
    z=zipfile.ZipFile(path); assert z.testzip() is None; r={}
    for i,s in enumerate(ET.fromstring(z.read('xl/workbook.xml')).find('m:sheets',N)):
        rows=[]
        for row in ET.fromstring(z.read(f'xl/worksheets/sheet{i+1}.xml')).iter('{%s}row'%N['m']):
            d={}
            for c in row:
                k=ord(re.match('[A-Z]+',c.get('r'))[0])-65; v=c.find('m:v',N)
                d[k]=''.join(t.text or '' for t in c.iter('{%s}t'%N['m'])) if c.get('t')=='inlineStr' else (datetime.date(1899,12,30)+datetime.timedelta(int(v.text)) if c.get('s')=='3' else float(v.text))
            rows.append([d.get(j,'') for j in range(max(d,default=-1)+1)])
        r[s.get('name')]=rows
    return r
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome')
    def page(w=1300,h=900,q='?demo'):
        c=b.new_context(viewport={'width':w,'height':h},accept_downloads=True); pg=c.new_page(); pg.set_default_timeout(6000); pg.errs=[]; pg.dlg=[]
        pg.on('pageerror',lambda e:pg.errs.append(str(e))); pg.on('dialog',lambda d:(pg.dlg.append(d.message),d.accept()))
        pg.clock.install(); pg.clock.set_fixed_time(datetime.datetime(2026,12,26,10)); pg.goto(app+q); return pg
    pg=page(); J=lambda e:pg.evaluate(e); mod=lambda:pg.inner_text('#mod'); f="db.fees.find(f=>f.id=='t1')"
    save=lambda:pg.click('#mod >> text="Save"')
    def doc(js,shot=''):
        with pg.context.expect_page() as e: J(js)
        w=e.value; w.wait_for_load_state(); t=w.inner_text('body'); shot and w.screenshot(path=str(out/shot),full_page=True); w.close(); return t
    def fresh(amt=50000,**k):
        J(f"db.fees=db.fees.filter(f=>f.id!='t1');db.fees.push({{id:'t1',cid:'c3',desc:'Annual work',amt:{amt},due:'2027-01-05',on:'2026-12-20',paid:false,inv:'INV/2026-27/050'}});save();R()")
    J("db.clients.forEach(c=>c.lang='');save();go('set')")
    # settings: checks, then save
    def firm(**k):
        for a,v in k.items(): pg.fill('#'+a,v)
        pg.dlg.clear(); pg.click('.pane >> text="Save" >> nth=0'); return ' '.join(pg.dlg)
    ok('bad PAN refused','PAN' in firm(span='AB12') and J("F().pan")==''); ok('bad IFSC refused','IFSC' in firm(span='abcde1234f',sif='XYZ'))
    ok('account needs IFSC','both' in firm(sif='',sac_='000011112222')); pg.check('#sng'); ok('non-GST with a GST rate refused','GST' in firm(sif='demo0123456',sr='18')); 
    ok('good details saved',firm(sr='',sacn='Sample Associates',sbk='Demo Bank')=='' and J("[F().pan,F().ifsc,F().acno,F().nogst].join()")=='ABCDE1234F,DEMO0123456,000011112222,true',J("JSON.stringify(F())"))
    pg.screenshot(path=str(out/'set.png'))
    # client with TDS
    J("editClient('c3')"); pg.fill('#m_tdsr','45'); save(); ok('TDS above 30 refused','30' in ' '.join(pg.dlg)); pg.fill('#m_tdsr','10'); pg.fill('#m_tan','X1'); save(); ok('bad TAN refused','TAN' in pg.dlg[-1]); pg.fill('#m_tan','abcd12345e'); save()
    ok('client saved',J("cl('c3').tdsr===10&&cl('c3').tan=='ABCD12345E'")); fresh()
    ok('ask is less TDS',J(f"[left({f}),exTds({f}),ask({f})].join()")=='50000,5000,45000'); ok('others not changed',J("db.fees.filter(f=>f.cid!='c3'&&!f.paid).every(f=>ask(f)==left(f))"))
    for L,w in(('en','after ₹5,000 TDS'),('formal','after ₹5,000 TDS'),('hi','₹5,000 TDS काटने के बाद'),('te','₹5,000 TDS మినహాయించిన తర్వాత')):
        m=J(f"mFee({f},'{L}')"); ok('reminder '+L,'₹45,000' in m and w in m and 'undefined' not in m,m); print('   ',m)
        m=J(f"mInv({f},'{L}')"); ok('invoice text '+L,'₹50,000' in m and '₹45,000' in m and w in m and '₹45,000 ₹5,000' not in m,m); print('   ',m)
    m=J("mStmt(cl('c3'),'en')"); ok('statement text','₹45,000' in m and '₹50,000' not in m,m)
    ok('bank details when there is no UPI','000011112222' in J(f"mFee({f},'en')") and 'DEMO0123456' in J(f"mFee({f},'en')")); J("db.firm.pay='sample@upi';save()"); ok('UPI first','sample@upi' in J(f"mFee({f},'en')") and '000011112222' not in J(f"mFee({f},'en')"))
    # bill
    t=doc("invoice('t1')",'bill.png'); ok('bill shows TDS and net',all(x in t for x in('Less: TDS @ 10%','₹5,000.00','Net payable','₹45,000.00','₹50,000.00')),t); ok('bill shows PAN, bank, no GST',all(x in t for x in('PAN: ABCDE1234F','Demo Bank','000011112222','DEMO0123456','Not registered under GST. No GST charged.')),t); ok('bill QR asks net','pay ₹45,000.00' in t)
    t=doc("printStmt('c3')",'stmt.png'); ok('printed statement net','Net payable: ₹45,000.00' in t and 'pay ₹45,000.00' in t,t)
    J("payQR('t1')"); ok('QR asks net','Pay ₹45,000' in mod() and '₹50,000 less ₹5,000 TDS' in mod(),mod()); J("closeM();go('fees')"); ok('fees row','₹45,000 after TDS' in pg.inner_text('body')); pg.screenshot(path=str(out/'fees.png'),full_page=True)
    # payment form
    J("paid('t1')"); ok('form filled',pg.input_value('#m_amt')=='45000' and pg.input_value('#m_tds')=='5000'); pg.screenshot(path=str(out/'pay.png')); save(); ok('paid and closed',J(f"{f}.paid&&tdsOf({f})==5000&&recd({f})==45000")); J('closeM()')
    t=doc("invoice('t1')"); ok('receipt has no expected line','Net payable' not in t and 'TDS deducted' in t,t)
    fresh(); J("paid('t1')"); pg.fill('#m_amt','20000'); pg.fill('#m_tds',''); save(); J('closeM()'); ok('part payment, TDS still expected',J(f"[left({f}),exTds({f}),ask({f})].join()")=='30000,5000,25000'); m=J(f"mFee({f},'en')"); ok('part reminder','₹25,000' in m and '₹20,000 received; after ₹5,000 TDS' in m,m); print('   ',m)
    J("paid('t1')"); pg.fill('#m_amt','10000'); pg.fill('#m_tds','2000'); save(); J('closeM()'); ok('part TDS counted',J(f"[left({f}),exTds({f}),ask({f})].join()")=='18000,3000,15000'); t=doc("invoice('t1')"); ok('bill after part TDS','remaining' in t and '₹15,000.00' in t,t)
    # typed command
    name=J("cl('c3').name")
    for amt,want in(('45000','0,5000,true'),('50000','0,0,true'),('20000','30000,0,false')):
        fresh(); J("cpNew&&0") if J("typeof cpNew!='undefined'") else None
        a=J(f"parseCmd('{name} paid {amt}')"); ok('command finds invoice '+amt,a and a['v']['fid']=='t1',a); J(f"(()=>{{const v={{fid:'t1',amt:{amt}}};if(ACT.paid.bad(v))throw ACT.paid.bad(v);ACT.paid.go(v)}})()"); ok('command '+amt,J(f"[left({f}),tdsOf({f}),!!{f}.paid].join()")==want,J(f"[left({f}),tdsOf({f}),!!{f}.paid].join()"))
    fresh(); ok('no amount means all of it',J("(()=>{const v={fid:'t1'};ACT.paid.go(v)})(),"+f"[left({f}),recd({f}),tdsOf({f})].join()")=='0,45000,5000')
    fresh(); ok('cleared TDS is respected',J("(()=>{ACT.paid.go({fid:'t1',amt:'45000',tds:''})})(),"+f"[left({f}),tdsOf({f})].join()")=='5000,0')
    # one invoice different, GST base
    fresh(); J("closeM();editFee('t1')"); pg.fill('#m_tdsp','0'); save(); ok('none on this invoice',J(f"ask({f})")==50000); J("editFee('t1')"); ok('0 is remembered',pg.input_value('#m_tdsp')=='0'); pg.fill('#m_tdsp','2'); save(); ok('2% on this invoice',J(f"exTds({f})")==1000); J("editFee('t1')"); pg.fill('#m_tdsp',''); save(); ok('blank follows client',J(f"exTds({f})")==5000)
    J("Object.assign(db.firm,{gst:18,nogst:false,gstin:'36ABCDE1234F1Z5'})"); fresh(59000); ok('TDS is on the amount before GST',J(f"exTds({f})")==5000); t=doc("invoice('t1')",'gstbill.png'); ok('GST bill',all(x in t for x in('CGST','before GST','₹54,000.00')) and 'Not registered' not in t,t)
    # AI never sees the bank details
    m=J("mask('Pay to 000011112222 IFSC DEMO0123456 PAN ABCDE1234F TAN ABCD12345E').t"); ok('bank details hidden from AI',not re.search('0000|DEMO|ABCD',m),m)
    # TDS by client and the pack, by hand: 59,000 and 11,800 with GST inside
    J("""(()=>{db.fees=[{id:'a',cid:'c3',desc:'Work A & <B>',amt:59000,due:'2026-06-10',on:'2026-06-01',inv:'INV/2026-27/001'},{id:'b',cid:'c3',desc:'Work B',amt:11800,due:'2026-12-30',on:'2026-12-20',inv:'INV/2026-27/002',paid:false},{id:'o',cid:'c1',desc:'Old work',amt:1180,due:'2026-03-20',on:'2026-03-10',inv:'INV/2025-26/001',paid:true,paidOn:'2026-04-02',mode:'Cash'}];
      settle(db.fees[0],[{id:'p',on:'2026-07-01',amt:54000,tds:5000,mode:'UPI',ref:'R1'}]);db.exp=[{id:'e',on:'2026-05-01',amt:3000,cat:'Rent',note:'=1+1',mode:'Cash'},{id:'g',on:'2026-03-31',amt:999,cat:'Rent',note:'',mode:'Cash'}];cl('c3').pan='AAAAA0000A';save();go('fees')})()""")
    r=J("tdsRows('2026-27').map(o=>[o.c.id,o.base,o.tds,o.exp].join())"); ok('TDS by client',r==['c3,60000,5000,1000'],r); t=pg.inner_text('body'); ok('table on Fees','ABCD12345E' in t and 'AAAAA0000A' in t and 'FY 2026-27: ₹5,000' in t,t[-900:]); pg.screenshot(path=str(out/'tds.png'),full_page=True)
    def pack(y,n=''):
        J("packAsk()"); pg.select_option('#m_y',y)
        with pg.expect_download() as d: pg.click('#mod >> text=Download')
        x=out/f'pack{y}{n}.xlsx'; d.value.save_as(x); return book(x)
    k=pack('2026-27'); D=datetime.date
    ok('sheets',list(k)==['Summary','Invoices','Receipts','TDS by client','Expenses','Bank book','Cash book','GST by month'],list(k))
    ok('invoices sheet',len(k['Invoices'])==4 and k['Invoices'][1][1]==D(2026,6,1) and k['Invoices'][1][5:7]==['Work A & <B>',50000] and k['Invoices'][1][10:]==[59000,54000,5000,0,0] and sum(k['Invoices'][1][7:10])==9000,k['Invoices'])
    ok('invoice totals',k['Invoices'][3][10]==70800 and k['Invoices'][3][14]==11800,k['Invoices'][3]); ok('receipts by date paid',[x[1] for x in k['Receipts'][1:3]]==['INV/2025-26/001','INV/2026-27/001'] and k['Receipts'][3][6]==55180,k['Receipts'])
    ok('TDS sheet',k['TDS by client'][1]==[name,'AAAAA0000A','ABCD12345E',60000,5000,1000],k['TDS by client']); ok('only this year, text stays text',k['Expenses'][1:]==[[D(2026,5,1),'Rent','=1+1','Cash',3000],['Total','','','',3000]],k['Expenses'])
    s={x[0]:x[1] for x in k['Summary'] if len(x)>1}; ok('summary',s['Invoices, total']==70800 and s['Invoices, before GST']==60000 and s['Money received']==55180 and s['TDS deducted by clients']==5000 and s['Money received plus TDS, before GST']==51000 and s['Total expenses']==3000 and s['Money received plus TDS, before GST, minus expenses']==48000 and s['Clients still owe you at year end']==11800,s)
    ok('GST by month',[x[0] for x in k['GST by month'][1:]]==['Jun 2026','Dec 2026','Total'] and k['GST by month'][3][1]==60000 and k['GST by month'][3][5]==70800,k['GST by month'])
    k=pack('2025-26'); s={x[0]:x[1] for x in k['Summary'] if len(x)>1}; ok('last year: unpaid on 31 March',s['Clients still owe you at year end']==1180 and s['Money received']==0,s)
    ok('app can read it too',J("(async()=>{const r=await readXlsx(await xlsx(packSheets('2026-27')).arrayBuffer());return r[0][0]})()")==J("F().name"))
    J("db.fees=[];db.exp=[];save()"); k=pack('2026-27','-empty'); ok('empty year still opens',k['Invoices'][0][0]=='Invoice'); ok('no errors',not pg.errs,pg.errs)
    # a small business: same, without tax-office words it does not need
    pg=page(q='?demo=freelance'); J("Object.assign(db.clients[1],{tdsr:10,tan:'ABCD12345E'});save();go('fees')"); t=pg.inner_text('body'); ok('small business','₹11,250 after TDS' in t and 'Add your PAN' in t,t[:900]); t=doc("invoice('f1')"); ok('small business bill','BILL' in t and 'Net payable' in t and 'GST' not in t,t); pack_=J("packSheets('2026-27')[1][1][0].includes('PAN')"); ok('no client PAN column',pack_==False); ok('no errors in small business',not pg.errs,pg.errs)
    # set up as not registered
    pg=page(q=''); pg.click('text=Set up my practice'); pg.fill('#w_n','Sample Tax Desk'); pg.select_option('#w_g','0'); pg.click('.wzf >> text=Next'); ok('setup remembers no GST',J('F().nogst')==True)
    pg=page(390,800); J("Object.assign(cl('c2'),{tdsr:10,tan:'ABCD12345E'});db.firm.pan='ABCDE1234F';save();go('fees')"); ok('fits a phone',J('document.documentElement.scrollWidth<=innerWidth')); pg.locator('text=TDS deducted by clients').first.scroll_into_view_if_needed(); pg.screenshot(path=str(out/'phone.png')); J("go('set')"); ok('settings fit a phone',J('document.documentElement.scrollWidth<=innerWidth'))
    b.close()
print('failures:',fails)
