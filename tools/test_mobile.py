"""Responsive BDKNG-Seiten mit WebKit testen. Nur lokale Dateien, keine Live-Aufrufe."""
from pathlib import Path
from urllib.parse import urlparse, unquote
from playwright.sync_api import sync_playwright
import mimetypes

ROOT = Path(__file__).resolve().parents[1]
def local(route):
    parsed = urlparse(route.request.url)
    if parsed.netloc != 'bdkng.de' or route.request.method != 'GET':
        return route.abort()
    path = (ROOT / unquote(parsed.path).lstrip('/')).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        return route.fulfill(status=404, body='Not found')
    kind=mimetypes.guess_type(str(path))[0] or 'application/octet-stream'
    if kind.startswith('text/') or kind=='application/javascript':
        kind+='; charset=utf-8'
    route.fulfill(path=path,content_type=kind)

def measure(page,label):
    report=page.evaluate("""() => {
      const w=document.documentElement.clientWidth;
      const spills=[...document.querySelectorAll('body *')].filter(el=>{
        const r=el.getBoundingClientRect();
        return r.width>0 && r.right>w+2 && !el.closest('nav,[hidden],.bs-examples') && getComputedStyle(el).position!=='fixed'
      }).map(el=>el.tagName+'#'+el.id+'.'+el.className).slice(0,5);
      const tiny=[...document.querySelectorAll('select,input[type="search"],#aboUrl')].filter(el=>el.offsetWidth && parseFloat(getComputedStyle(el).fontSize)<16).map(el=>el.id||el.name);
      return [w,document.documentElement.scrollWidth,spills,tiny];
    }""")
    print("SIZE",label,report,flush=True)
    return report[1]>report[0]+1 or report[0]!=page.viewport_size['width']

with sync_playwright() as pw:
    browser=pw.webkit.launch()
    errors=[]
    for w,h in [(320,568),(375,812),(390,844),(430,932),(768,1024),(820,1180),(1024,1366),(1180,820)]:
        context=browser.new_context(viewport=dict(width=w,height=h),is_mobile=True,has_touch=True,device_scale_factor=2,locale='de-DE',timezone_id='Europe/Berlin',service_workers='block')
        context.route("**/*",local)
        page=context.new_page()
        page.set_default_timeout(5000)
        for name in ['index','termine','sport','muell','aktuell']:
            try:
                page.goto('https://bdkng.de/'+name+'.html', wait_until='load')
                if name=='termine': page.locator('.tk-spalten').first.wait_for()
                if name=='sport': page.locator('#sp-tennis').wait_for()
                if name=='muell':
                    page.locator('#mwOt').select_option(label='Fürstengrund')
                    page.locator('#abfallkalender select[name=jahr]').select_option('2027')
                    page.locator('#abfallkalender form button').click()
                    assert 'Fürstengrund' in page.locator('#jahrVorschau h3').inner_text()
                if measure(page,name): errors.append((w,name))
                if name in ['termine','sport','muell']:
                    page.locator('a[href^="webcal:"]').first.tap()
                    page.locator('#kalenderAbo').wait_for()
                    assert page.locator('#aboUrl').input_value().endswith('.ics')
                    if measure(page,name+'-Abo'): errors.append((w,name+'-Abo'))
                    page.locator('#aboClose').tap()
                if name=='index':
                    page.locator('#bdkng-search input[type=search]').fill('Tennis Bad König')
                    page.locator('#bdkng-search .bs-btn').tap()
                    page.locator('.bs-out').wait_for()
                    page.wait_for_function("() => !!document.querySelector('.bs-out .bs-tools')")
                    if measure(page,'Suche'):errors.append((w,'Suche'))
            except Exception as e:
                print('TESTFEHLER',w,name,str(e)[:160],flush=True)
                errors.append((w,name))
        context.close()
    browser.close()
    print('ERGEBNIS',errors)
    assert not errors,errors
