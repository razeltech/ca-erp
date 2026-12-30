"""Bank and cash balance: passbook from payments and expenses, other entries, and the check against the real balance. Invented data only."""
import sys,pathlib,datetime,zipfile,re
import xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright
app=pathlib.Path(sys.argv[1]).as_uri(); out=pathlib.Path(sys.argv[2]); out.mkdir(exist_ok=True); fails=0
def ok(n,c,x=''):
    global fails
    fails+=not c; print(('PASS ' if c else 'FAIL ')+n,'' if c else x)
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome')
    def page(w=1300,h=900,q='?demo'):
        c=b.new_context(viewport={'width':w,'height':h},accept_downloads=True); pg=c.new_page(); pg.set_default_timeout(6000); pg.errs=[]; pg.dlg=[]
        pg.on('pageerror',lambda e:pg.errs.append(str(e))); pg.on('dialog',lambda d:(pg.dlg.append(d.message),d.accept()))
        pg.clock.install(); pg.clock.set_fixed_time(datetime.datetime(2026,12,26,10)); pg.goto(app+q); return pg
    pg=page(); J=lambda e:pg.evaluate(e); mod=lambda:pg.inner_text('#mod'); T=lambda:pg.inner_text('#app'); save=lambda t='Save':pg.click(f'#mod >> text="{t}"')
    bal=lambda:J("[bkBal('bank',iso(T0())),bkBal('cash',iso(T0()))].join()")
    def form(js,**k):
        J(js)
        for a,v in k.items(): (pg.select_option if a in('kind','acc','mode','rest','cat') else pg.fill)('#m_'+a,v)
        save()
    J("go('exp')"); ok('sample balance',bal()=='42601,1850',bal()); t=T(); ok('shown on the page','₹42,601' in t and '₹1,850' in t and 'not checked yet' in t,t[:600]); profit=J("cashM(ym(T0())).left")
    form("paid('f1')",amt='5000'); J('closeM()'); ok('payment by UPI adds to the bank',bal()=='47601,1850',bal())
    form("paid('f2')",amt='3500',mode='Cash'); J('closeM()'); ok('cash payment adds to cash',bal()=='47601,5350',bal())
    form("addExp()",amt='1000',mode='Cash'); ok('cash expense takes from cash',bal()=='47601,4350',bal())
    form("paid('f1')",amt='1000',tds='500'); J('closeM()'); ok('TDS never reaches the bank',bal()=='48601,4350',bal()); J("unpaid('f1',pays(db.fees[0])[1].id)"); ok('undo takes it back',bal()=='47601,4350',bal())
    p2=J("cashM(ym(T0())).left"); J("go('exp')"); pg.click('text=Other money in or out'); pg.select_option('#m_kind','b2c'); pg.fill('#m_amt','2000'); save(); ok('withdrawal moves bank to cash',bal()=='45601,6350',bal())
    form("bkMove()",kind='in',acc='bank',amt='10000',note='Own <money>'); form("bkMove()",kind='out',acc='cash',amt='350'); ok('own money in and out',bal()=='55601,6000',bal()); ok('these do not change profit',J("cashM(ym(T0())).left")==p2,(p2,J("cashM(ym(T0())).left")))
    J("bkMove()"); save(); ok('amount needed','amount' in pg.dlg[-1]); J('closeM()')
    t=T(); ok('passbook lists them','Cash withdrawn' in t and 'Own <money>' in t and 'Balance at the start of Dec 2026' in t and '₹55,601' in t,t[-1500:]); pg.screenshot(path=str(out/'bank.png'),full_page=True)
    pg.select_option('select[aria-label=Account]','cash'); t=T(); ok('cash passbook','Withdrawn from the bank' in t and '₹6,000' in t); pg.select_option('select[aria-label=Account]','bank')
    # self check
    n=J("bkRows('bank').length"); form("bkMatch()",bal='55601'); ok('matches','It matches' in mod() and '₹55,601' in mod(),mod()); J('closeM()'); ok('all ticked and remembered',J("bkRows('bank').every(r=>db.bank.ok[r.k])&&bkSay('bank')")=='matched on 26 Dec 2026' and '✓ matched on 26 Dec 2026' in T())
    form("bkMatch()",bal='55101'); t=mod(); ok('less in the bank','Off by ₹500' in t and '₹500 less' in t and 'Every entry here is ticked' in t,t); pg.screenshot(path=str(out/'off.png')); J('closeM()'); ok('page says off','off by ₹500' in T())
    form("addExp()",amt='500',mode='UPI'); form("bkMatch()",bal='55101'); ok('fixed, matches again','It matches' in mod(),mod()); J('closeM()')
    form("addExp()",amt='750',mode='UPI'); form("bkMatch()",bal='55101'); t=mod(); ok('more in the bank, points at the entry','₹750 more' in t and 'Look at this first' in t and '− ₹750' in t,t); J('closeM()')
    form("bkMatch()",acc='cash',bal='6000'); ok('cash count matches','It matches' in mod() and 'cash count' in mod(),mod()); J('closeM()')
    J("bkMatch()"); save(); ok('balance needed','balance' in pg.dlg[-1]); pg.fill('#m_on','2026-01-01'); pg.fill('#m_bal','5'); save(); ok('not before the start','before' in pg.dlg[-1]); J('closeM()')
    k=J("bkRows('bank').pop().k"); pg.locator('#app input[type=checkbox]').last.check(); ok('tick is kept',J(f"db.bank.ok['{k}']")==1); pg.reload(); pg.wait_for_selector('.side'); ok('survives reload',J(f"db.bank.ok['{k}']")==1 and bal()=='54351,6000',bal())
    J("go('exp')"); pg.once('dialog',lambda d:None); pg.locator('#app >> text=Delete').first.click(); ok('other entry can be deleted',J("db.mov.length")==2,J("db.mov.length"))
    # assistant, pack, backup
    m=J("local('what is my bank balance?')"); ok('assistant knows the balance','Bank balance: ₹' in m and 'Cash in hand: ₹' in m,m); ok('AI is told the balance',J("JSON.parse(ctx()).bank_balance")==J("bkBal('bank',iso(T0()))"))
    S_=J("packSheets('2026-27')"); names=[x[0] for x in S_]; ok('pack has both books','Bank book' in names and 'Cash book' in names,names); bk=S_[names.index('Bank book')][1]; ok('book ends at the balance',bk[-1][4]==J("bkBal('bank','2027-03-31')") and bk[1][1].startswith('Opening balance on') and bk[1][4]==40000,bk[-1])
    sm={r[0]:r[1] for r in S_[0][1] if len(r)>1 and isinstance(r[0],str)}; ok('summary has year-end balances',sm.get('Bank balance at year end')==J("bkBal('bank','2027-03-31')") and 'Cash in hand at year end' in sm,sm)
    ok('last year has no books',not any('book' in x[0] for x in J("packSheets('2024-25')"))); ok('file is made',J("xlsx(packSheets('2026-27')).size")>3000)
    r=J("(()=>{const x=migrate(JSON.parse(backupJSON()));return [x.bank.from==db.bank.from,x.bank.open.bank,x.mov.length,Object.keys(x.bank.ok).length>3].join()})()"); ok('backup keeps it',r=='true,40000,2,true',r)
    r=J("(()=>{const a=migrate({clients:[],bank:'x',mov:'y'}),b=migrate({clients:[],bank:{from:5,open:[1],ok:null,chk:'z'}});return [a.bank.from,a.mov.length,b.bank.from,b.bank.open.bank,typeof b.bank.ok].join('|')})()"); ok('broken data is repaired',r=='|0||0|object',r); ok('no errors',not pg.errs,pg.errs)
    # starting fresh
    pg=page(q='?demo'); J("db.bank=blank().bank;db.mov=[];save();go('exp')"); ok('asks for the opening balance','Set my opening balance' in T() and 'Check with my bank' not in T()); ok('assistant says how to start','Set my opening balance' in J("local('bank balance')"))
    pg.click('text=Set my opening balance'); pg.fill('#m_from','2027-01-05'); pg.fill('#m_bank','100'); save(); ok('no future start','today or earlier' in pg.dlg[-1]); pg.fill('#m_from','2026-12-24'); pg.fill('#m_bank',''); save(); ok('balance needed','bank balance' in pg.dlg[-1])
    pg.fill('#m_bank','10000'); save(); ok('only entries from the start date count',bal()=='10000,-650',bal()); ok('warns when cash is below zero','below zero' in T()); ok('older entries left out',J("bkRows('bank').length")==0 and J("db.exp.length")==3)
    pg=page(390,800,'?demo=repair'); J("go('exp')"); ok('fits a phone',J('document.documentElement.scrollWidth<=innerWidth')); pg.locator('text=Bank and cash balance').scroll_into_view_if_needed(); pg.screenshot(path=str(out/'phone.png')); J("bkMatch()"); pg.fill('#m_bal','1'); save(); ok('result fits a phone',J("document.querySelector('#mod .mbox').scrollWidth<=innerWidth") and 'Off by' in mod()); ok('no errors on phone',not pg.errs,pg.errs)
    b.close()
print('failures:',fails)
