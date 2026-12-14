"""Save as an app, scrolling windows, admin-only years, removed fields."""
from pt import *
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for size,n in ((PH,'phone'),(LP,'laptop')):
        w=fx_world();w.people()['loner'].update(died=1999,deceased=True)
        ctx,p=fx_page(b,w,size);goto(p,'loner')
        ck(n+' visitor sees no years',not re.search(r'1934|1999',p.inner_text('body')))
        p.goto(BASE+'index.html')
        ck(n+' button, no invite',p.is_visible('[data-install]') and not p.is_visible('.invite'))
        p.click('[data-install]');ck(n+' steps shown',p.is_visible('#installHelp'));p.click('#installHelp button')
        p.evaluate("dispatchEvent(new Event('appinstalled'))")
        ck(n+' installed: invite, no button',p.is_visible('.invite') and not p.is_visible('[data-install]'))
        for f in ['manifest.webmanifest','icons/apple-touch-icon.png','icons/icon-192.png','icons/icon-512.png','icons/share.jpg']:
            ck(n+' served '+f,p.request.get(BASE+f).ok)
        ctx.close()
        ctx,p=fx_page(b,w,size,admin=True);goto(p,'loner')
        ck(n+' admin years on person','Born 1934 · Died 1999' in p.inner_text('.hero'))
        ck(n+' fields dropped on save',not re.search(r'"(place|job|diedPlace)"',p.evaluate('serialize()')))
        p.evaluate("$id('cdList').innerHTML='<div style=\"height:150px\">x</div>'.repeat(12);codesDlg.showModal()")
        r=p.locator('#cdForm button').bounding_box();ck(n+' Add a member stays in view',r['y']+r['height']<=size['height'])
        ck(n+' codes list scrolls',p.evaluate("(()=>{const e=document.querySelector('#codesDlg .dbody');e.scrollTop=9999;return e.scrollTop>0})()"))
        p.evaluate("codesDlg.close();histDlg.showModal()");ck(n+' My changes is tall',p.locator('#histDlg').bounding_box()['height']>500)
        ck(n+' no errors',not errs(p),errs(p));ctx.close()
    b.close()
sys.exit(summary('App'))
