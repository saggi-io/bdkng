"""Responsive BDKNG-Seiten mit WebKit testen. Nur lokale Dateien, keine Live-Aufrufe."""
from datetime import datetime, timezone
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
        return r.width>0 && r.right>w+2 && !el.closest('.kopf-rub,.rub-nav,[hidden],.bs-examples') && getComputedStyle(el).position!=='fixed'
      }).map(el=>[el.tagName,el.className,el.parentElement.className,el.textContent.trim().slice(0,32),Math.round(el.getBoundingClientRect().right-w)]).slice(0,5);
      const tiny=[...document.querySelectorAll('select,input[type="search"],#aboUrl')].filter(el=>el.offsetWidth && parseFloat(getComputedStyle(el).fontSize)<16).map(el=>el.id||el.name);
      return [w,document.documentElement.scrollWidth,spills,tiny];
    }""")
    print("SIZE",label,report,flush=True)
    return report[1]>report[0]+1 or report[0]!=page.viewport_size['width']

with sync_playwright() as pw:
    browser=pw.webkit.launch()
    errors=[]
    for w,h in [(320,568),(360,780),(375,812),(390,844),(393,852),(414,896),(430,932),(768,1024),(820,1180),(834,1194),(1024,1366),(1024,768),(1180,820),(1440,900)]:
        context=browser.new_context(viewport=dict(width=w,height=h),is_mobile=w<1440,has_touch=w<1440,device_scale_factor=2,locale='de-DE',timezone_id='Europe/Berlin',service_workers='block')
        context.route("**/*",local)
        page=context.new_page()
        page.clock.set_fixed_time(datetime(2026,12,26,15,0,tzinfo=timezone.utc))
        page.set_default_timeout(5000)
        for name in ['index','termine','sport','muell','aktuell','kompakt','genuss','ehrenamt']:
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
                    start=page.locator('a[href^="webcal:"]').first
                    if w==1440: start.click()
                    else: start.tap()
                    page.locator('#kalenderAbo').wait_for()
                    assert page.locator('#aboUrl').input_value().endswith('.ics')
                    if name=='muell':
                        assert page.locator('#aboUrl').input_value().endswith('/kalender/muell-fuerstengrund.ics')
                    assert page.locator('#aboApp').get_attribute('href')==page.locator('#aboUrl').input_value().replace('https:', 'webcal:')
                    if w==1440 and name=='muell':
                        page.locator('#aboCopy').click()
                        page.wait_for_function("() => !!document.getElementById('aboStatus').textContent")
                        assert page.locator('#aboUrl').evaluate('el => el.selectionStart===0 && el.selectionEnd===el.value.length') or 'kopiert' in page.locator('#aboStatus').inner_text()
                    if measure(page,name+'-Abo'): errors.append((w,name+'-Abo'))
                    page.locator('#aboClose').click()
                    assert not page.locator('#kalenderAbo').is_visible()
                if name=='index':
                    page.locator('#bdkng-search input[type=search]').fill('Tennis Bad König')
                    page.locator('#bdkng-search .bs-btn').click()
                    page.locator('.bs-out').wait_for()
                    page.wait_for_function("() => !!document.querySelector('.bs-out .bs-tools')")
                    if measure(page,'Suche'):errors.append((w,'Suche'))
                    if w in (390,820):
                        cases=[
                            ('Wann ist der Buden Zauber?', '17:30 Uhr'),
                            ('Welche Jugend spielt am 28.12.?','B-Jugend'),
                            ('Hüttenzauber TSG Handball','14:30'),
                            ('Was ist am 30.01.2027 los?', 'Kinderfastnacht'),
                            ('Fastnachtsparty Tickets','gastro@tsg-bad-koenig.de'),
                            ('Vereinsabend TSG','12.03.2027'),
                            ('Wann ist KiLA?', '20.02.2027'),
                            ('Hallenturnier Beerfelden','12:54'),
                            ('Öffnungszeiten an Silvester','PENNY'),
                            ('Rathaus zwischen den Jahren geöffnet?', 'Notdienst'),
                            ('Müllkalender für Bad König Zell 2027','Zell'),
                            ('Wie kann ich den Müllkalender abonnieren?', 'Link'),
                            ('Wann wird die Biotonne in Zell 2027 geleert?', '12.01.2027'),
                            ('Gelber Sack Kernstadt Januar 2027', '13.01.2027'),
                            ('Biotonne Zell am 29.12.2026', 'Biotonne'),
                            ('Wer spielt beim Budenzauber?', 'Pferdestall'),
                            ('Welche Jugend spielt am 29.12.?', 'D-Jugend'),
                            ('Wann spielt die HSG Odenwald Handball?', 'Bachgau'),
                            ('Tischtennis Bad König', 'TTC Kimbach'),
                            ('Tennis Bad König', 'Wixhausen'),
                        ]
                        for q,expected in cases:
                            page.locator('#bdkng-search input[type=search]').fill(q)
                            page.locator('#bdkng-search .bs-btn').tap()
                            answer=page.locator('.bs-out').inner_text()
                            ok=expected in answer and ('Silvester' not in q or 'Straßner' not in answer) and ('Buden Zauber' not in q or ('09:05' not in answer and '17:00' not in answer))
                            if 'Biotonne' in q and '2027' in q: ok=ok and '29.12.2026' not in answer
                            print('SUCHE',w,q,ok,answer[:70] if not ok else '',flush=True)
                            if not ok or measure(page,'Antwort'):errors.append((w,q))
            except Exception as e:
                print('TESTFEHLER',w,name,str(e)[:160],flush=True)
                errors.append((w,name))
        context.close()
    browser.close()
    print('ERGEBNIS',errors)
    assert not errors,errors
