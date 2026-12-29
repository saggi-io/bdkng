#!/usr/bin/env python3
"""GEMMA EMMA!: rendert data/emma-karten/*.json zu emma/karten/<id>.jpg (1080 x 1350) mit Chrome.
Typen: ankuendigung, ergebnis, abgesagt, verschoben."""
import json,os,re,subprocess,sys,tempfile,datetime,html
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));E=W+'/tools/emma/'
S='file://'+W+'/emma/schrift/'
TAGE=['Montag','Dienstag','Mittwoch','Donnerstag','Freitag','Samstag','Sonntag']
MON=['Januar','Februar','März','April','Mai','Juni','Juli','August','September','Oktober','November','Dezember']
ORTE=json.load(open(E+'orte.json'))
def foto_zu(k):
    # Nachtrennen: beleuchtete Piste vom Ort, sonst Symbolbild; sonst Tagfoto vom Ort
    o=ORTE.get(k.get('foto') or k['ort'],{})
    if k.get('nacht'): return o.get('nacht') or ORTE['_nacht']
    return o.get('tag')
e=lambda s:html.escape(str(s))
def datum(d,jahr=False):
    d=datetime.date.fromisoformat(d);return f'{TAGE[d.weekday()]}, {d.day}. {MON[d.month-1]}'+(f' {d.year}' if jahr else '')
def ski(t):return open(E+'skifahrerin.svgteil').read().replace('TRANS',t)
CSS=f'''@font-face{{font-family:K;font-weight:400;src:url({S}kanit-400-normal.woff2)}}@font-face{{font-family:K;font-weight:600;src:url({S}kanit-600-normal.woff2)}}@font-face{{font-family:K;font-weight:900;font-style:italic;src:url({S}kanit-900-italic.woff2)}}
*{{box-sizing:border-box;margin:0}}html,body{{width:1080px;height:1350px;overflow:hidden}}body{{background:#fff;font:600 42px/1.25 K;color:#071231;position:relative}}
.foto{{position:absolute;left:0;top:0;width:1080px;height:var(--h);background:#0B4DA2;overflow:hidden}}.foto .b{{position:absolute;inset:0;background-size:cover}}.foto svg{{position:absolute;inset:0;width:100%;height:100%}}
.nachweis{{position:absolute;right:20px;top:16px;font:400 20px/1 K;color:#fff;background:rgba(7,18,49,.6);padding:7px 12px;border-radius:6px}}
.name{{position:absolute;left:44px;top:var(--nt);font:italic 900 var(--n)/.8 K;letter-spacing:-6px;color:#fff;text-shadow:0 4px 0 #071231,0 10px 34px rgba(7,18,49,.55);white-space:nowrap}}.name b{{display:block;color:#FFE500;font-weight:900}}
.rund{{position:absolute;right:44px;top:calc(var(--h) - 215px);width:270px;height:270px;border-radius:50%;border:10px solid #fff;overflow:hidden;background:#8FE0FF}}.rund svg{{width:100%;height:100%;display:block}}
.tag{{position:absolute;left:0;top:calc(var(--h) - 52px);background:#FFE500;font:italic 900 60px/1 K;padding:22px 64px 22px 60px;clip-path:polygon(0 0,100% 0,96% 100%,0 100%)}}
.u{{position:absolute;left:60px;right:60px;top:calc(var(--h) + 80px)}}h1{{font:italic 900 104px/.98 K;letter-spacing:-2px}}h1.s{{font-size:72px}}h1 b{{color:#0B4DA2;font-weight:900}}
.kurs{{position:absolute;right:30px;top:calc(var(--h) + 62px);width:300px;height:calc(1330px - var(--h) - 62px - 170px)}}
.z{{display:flex;gap:20px;margin-top:26px;width:660px}}.z div{{background:#071231;color:#fff;border-radius:16px;padding:14px 26px 18px;flex:1;font-size:29px}}.z b{{display:block;font:italic 900 76px/1 K;color:#FFE500;margin-top:4px}}
.tv{{font:600 34px/1.2 K;color:#0B4DA2;margin-top:16px;width:660px}}
.lz{{position:absolute;left:0;top:-6px;width:380px;height:412px;background:#fff;border:12px solid #071231;border-radius:46px 46px 26px 26px;text-align:center;transform:rotate(-4deg);box-shadow:0 14px 0 rgba(7,18,49,.16);overflow:hidden}}.lz i{{display:block;font:600 40px/1 K;background:#E5243B;color:#fff;padding:14px 0 16px}}.lz i:last-child{{position:absolute;left:0;right:0;bottom:0;background:#071231;letter-spacing:5px}}.lz b{{display:block;font:italic 900 270px/1 K;color:#071231;margin-top:-4px;letter-spacing:-10px;padding-right:18px}}.lr{{position:absolute;left:460px;right:0;top:30px}}.lr p:first-child{{font:italic 900 66px/1 K;color:#C81E33}}
.f{{position:absolute;left:60px;right:52px;bottom:36px;display:flex;align-items:center;justify-content:space-between;color:#0B4DA2;font-size:46px}}
.st{{color:#C81E33;border:5px solid #C81E33;border-radius:12px;text-align:center;font:italic 900 36px/1.1 K;padding:9px 20px 11px;transform:rotate(-4deg);background:#fff}}.st i{{display:block;font:400 24px/1.2 K}}
.gross{{position:absolute;left:50%;top:calc(var(--h) + 190px);transform:translate(-50%,-50%) rotate(-8deg);background:#fff;color:#C81E33;border:16px solid #C81E33;border-radius:28px;font:italic 900 176px/.95 K;padding:22px 46px 30px;white-space:nowrap;text-align:center}}.gross i{{display:block;font:italic 900 68px/1.2 K;color:#071231}}
table{{width:100%;border-collapse:collapse;margin-top:18px;font-size:44px}}td{{padding:10px 18px;border-top:3px solid rgba(7,18,49,.14);line-height:1.15}}td:first-child{{font:italic 900 54px/1 K;width:112px}}td:last-child{{text-align:right;color:#44506B;font-weight:400}}tr.e td{{background:#FFE500;border-color:#FFE500;color:#071231}}tr.e td:last-child{{font-weight:600}}
.q{{font:400 23px/1.3 K;color:#44506B;margin-top:12px}}'''
def kurs(eng=False):
    # Rennstrecke von oben: rote und blaue Tore, Skispur dazwischen. Slalom eng, sonst weit.
    n=8 if eng else 5;H=345;st=H/n;amp=44 if eng else 78;p=[(150+(amp if i%2 else -amp),30+st*i+st*.2) for i in range(n)]
    d='M150 0'
    x0,y0=150,0
    for x,y in p: d+=f' C{x0} {(y0+y)/2:.0f} {x} {(y0+y)/2:.0f} {x} {y:.0f}';x0,y0=x,y
    d+=f' C{x0} {(y0+H+20)/2:.0f} 150 {(y0+H+20)/2:.0f} 150 {H+20}'
    tore=''
    for i,(x,y) in enumerate(p):
        c='#E5243B' if i%2==0 else '#0B4DA2';s=1 if i%2==0 else -1;ix=x+s*20
        tore+=(f'<circle cx="{ix+4}" cy="{y+5}" r="10" fill="#071231" opacity=".18"/><circle cx="{ix}" cy="{y}" r="10" fill="{c}"/>' if eng else
          f'<rect x="{min(ix,ix+s*54)}" y="{y-1}" width="54" height="16" rx="3" fill="#071231" opacity=".15"/><rect x="{min(ix,ix+s*54)}" y="{y-9}" width="54" height="16" rx="3" fill="{c}"/>')
    return f'<svg class="kurs" viewBox="0 0 300 376" preserveAspectRatio="xMidYMin meet"><path d="{d}" fill="none" stroke="#DCEBF5" stroke-width="30"/><path d="{d}" fill="none" stroke="#7FA9C6" stroke-width="4" transform="translate(-7 0)"/><path d="{d}" fill="none" stroke="#7FA9C6" stroke-width="4" transform="translate(7 0)"/>{tore}<path d="M70 370H230" stroke="#071231" stroke-width="8" stroke-dasharray="16 16"/></svg>'
def mit_bib(k):
    """Ankuendigungen bekommen Emmas Startnummer (BIB) dazu, sobald sie in emma/berichte.json steht."""
    if k.get('typ')!='ankuendigung' or k.get('nr'): return k
    try: n=json.load(open(W+'/emma/berichte.json')).get('startnummer',{}).get(k.get('rennen'),{}).get('nr')
    except (OSError,ValueError): n=None
    return dict(k,nr=int(n)) if n else k
def bau(k):
    k=mit_bib(k)
    typ=k['typ'];h={'ergebnis':500,'news':500,'saison':400,'fakt':600}.get(typ,730);n,nt={'ergebnis':('190px',84),'news':('190px',84),'saison':('150px',62)}.get(typ,('236px',104))
    f=foto_zu(k)
    if f: foto=f'<div class="b" style="background-image:url(file://{E}orte/{f["datei"]});background-position:{f.get("pos","50% 60%")}"></div><div class="nachweis">{"Symbolbild" if f.get("symbol") else "Foto"}: {e(f["von"])}, {e(f["lizenz"])}</div>'
    else: foto='<svg viewBox="0 0 1080 730" preserveAspectRatio="xMidYMax slice"><rect width="1080" height="730" fill="#0B4DA2"/><path d="M60 730L380 330 560 550 700 420 1010 730Z" fill="#8FE0FF"/><path d="M380 330L292 440 350 470 396 430 446 480 482 455Z M700 420L637 482 690 508 722 480 764 486Z" fill="#fff"/></svg>'
    rund=f'<div class="rund"><svg viewBox="0 0 400 400"><path d="M0 235L400 345V400H0Z" fill="#fff"/>{ski("translate(170 195) scale(.72) rotate(14)")}</svg></div>'
    kopf=f'<div class="foto">{foto}</div><div class="name">GEMMA<b>EMMA!</b></div><div class="tag">{e(datum(k["datum"]))}</div>{rund}'
    fuss='<div class="f"><span>emma.bdkng.de</span><div class="st">VON FANS FÜR FANS<i>inoffizielle Fancommunity</i></div></div>'
    if typ=='ergebnis':
        z=[(1+i,p[0],p[1]) for i,p in enumerate(k.get('podest',[])[:3])]
        if k.get('platz') and not any(x[1]=='Emma Aicher' for x in z): z.append((k['platz'],'Emma Aicher','GER'))
        if k.get('ausfall'): z.append(('–','Emma Aicher','Ausfall'))
        zeilen=''.join(f'<tr class="{"e" if n=="Emma Aicher" else ""}"><td>{p if p=="–" else str(p)+"."}</td><td>{e(n)}</td><td>{e(l)}</td></tr>' for p,n,l in z)
        inhalt=f'<h1 class="s">{e(k["disziplin"])}<br><b>in {e(k["ort"])}</b></h1><table>{zeilen}</table><p class="q">{e(k.get("quelle",""))}</p>'
        if k.get('zwischen'): kopf=kopf.replace(e(datum(k['datum'])),'<span style="font-size:52px">Zwischenstand nach Lauf 1</span>')
    elif typ=='startnummer':
        t=k.get('zeiten') or []
        inhalt='<style>.kurs{display:none}</style>'+f'<div class="lz"><i>BIB</i><b>{int(k["nr"])}</b><i>AICHER</i></div><div class="lr"><p>Emmas<br>Startnummer</p><h1 style="font-size:70px;margin-top:22px">{e(k["disziplin"])}<br><b style="font-size:{min(70,int(900/(len(k["ort"])+3)))}px;white-space:nowrap">in {e(k["ort"])}</b></h1>'+(f'<p class="tv" style="width:auto;font-size:40px">{e(t[0])} Uhr</p>' if t else '')+'</div>'
    else:
        t=k.get('zeiten') or []
        zt=''.join(f'<div>{i+1}. Durchgang<b>{e(x)}</b></div>' if len(t)>1 else f'<div>Start<b>{e(x)}</b></div>' for i,x in enumerate(t))
        if k.get('nr'): zt+=f'<div class="bz">BIB<b>{int(k["nr"])}</b></div><style>.z .bz,.z .bz b{{background:#FFE500;color:#071231}}</style>'
        lang=len(k['ort']);gr=104 if lang<=11 else 86 if lang<=13 else 68 if lang<=17 else 54
        inhalt=f'<h1>{e(k["disziplin"])}<br><b style="font-size:{gr}px;white-space:nowrap">in {e(k["ort"])}</b></h1>'+(f'<div class="z">{zt}</div>' if zt else '')+(f'<p class="tv">Live: {e(", ".join(k["tv"]))}</p>' if k.get('tv') else '')
    extra=''
    if typ=='start':
        kopf=f'<div class="foto">{foto}</div><div class="name">GEMMA<b>EMMA!</b></div><div class="tag">Wir sind da!</div>{rund}'
        inhalt='<h1 style="font-size:82px">Die Fancommunity<br><b>für Emma Aicher</b></h1><div class="z" style="width:auto">'+''.join(f'<div style="text-align:center;font:italic 900 40px/1.2 K;color:#FFE500;padding:22px 8px 26px">{x}</div>' for x in ('Rennen','Ergebnisse','News'))+'</div><p style="font:italic 900 46px/1 K;margin-top:34px">let’s have some fuuuuuuun!</p>'
        fuss=fuss.replace('emma.bdkng.de</span>','emma.bdkng.de</span>')
    if typ=='news':
        kopf=kopf.replace(e(datum(k['datum'])),e(k.get('band') or datum(k['datum'])))
        zeilen=''.join(f'<tr class="{"e" if "Emma Aicher" in z else ""}">'+''.join(f'<td>{e(x)}</td>' for x in z)+'</tr>' for z in k['zeilen'])
        inhalt=f'<style>.breit td:first-child{{font:600 44px/1.15 K;width:auto}}</style><h1 class="s">{e(k["titel"])}<br><b>{e(k["titel2"])}</b></h1><table class="{"breit" if len(k["zeilen"][0])==2 else ""}">{zeilen}</table><p class="q">{e(k["quelle"])}</p>'
    if typ=='fakt': # Wissenswertes und Aufrufe: band, titel, titel2, text, quelle
        kopf=kopf.replace(e(datum(k['datum'])),e(k['band']))
        inhalt=f'<h1 class="s">{e(k["titel"])}<br><b>{e(k["titel2"])}</b></h1><p style="font:600 54px/1.26 K;margin-top:30px">{e(k["text"])}</p><p class="q">{e(k.get("quelle",""))}</p>'
    if typ=='saison':
        kopf=kopf.replace(e(datum(k['datum'])),'Die Saison bisher')
        zeilen=''.join(f'<tr class="{"e" if z[2] in ("1.","2.","3.") else ""}"><td>{e(z[0])}</td><td>{e(z[1])}</td><td>{e(z[2])}</td></tr>' for z in k['zeilen'])
        inhalt=f'<style>.u{{top:calc(var(--h) + 72px)}}.sais{{font-size:37px;margin:0}}.sais td{{padding:9px 16px}}.sais td:first-child{{font:400 34px/1 K;width:130px}}.sais td:last-child{{font:italic 900 42px/1 K;color:#071231}}.rund{{top:calc(var(--h) - 250px)}}</style><table class="sais">{zeilen}</table><p class="q" style="font:600 31px/1.3 K;color:#0B4DA2">{e(k["fazit"])}</p><p class="q" style="margin-top:4px">{e(k["quelle"])}</p>'
    if typ not in('ergebnis','start','news','saison','fakt'): kopf=kurs(k['disziplin']=='Slalom')+kopf
    if k.get('vorab'): kopf=kopf.replace(e(datum(k['datum'])),'Morgen, '+e(datum(k['datum']).split(', ')[1]))
    if typ=='abgesagt': extra='<div class="gross">ABGESAGT</div>'
    if typ=='verschoben': extra=f'<div class="gross" style="font-size:118px">VERSCHOBEN<i>{e("auf "+datum(k["neu"])) if k.get("neu") else "neuer Termin folgt"}</i></div>'
    if k.get('muster'): extra+='<div style="position:absolute;left:0;top:0;background:#C81E33;color:#fff;font-size:28px;padding:8px 22px">MUSTER</div>'
    return f'<!doctype html><meta charset="utf-8"><style>:root{{--h:{h}px;--n:{n};--nt:{nt}px}}{CSS}</style>{kopf}<div class="u">{inhalt}</div>{fuss}{extra}'
def render(k,ziel,b=1080,hh=1350,seite=None):
    with tempfile.TemporaryDirectory() as t:
        open(t+'/k.html','w').write(seite or bau(k))
        for versuch in range(4):
          subprocess.run([os.environ.get('CHROME','google-chrome'),'--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--allow-file-access-from-files',f'--window-size={b},{hh}','--virtual-time-budget=3000',f'--screenshot={t}/k.png','file://'+t+'/k.html'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=90)
          # Chrome liefert selten ein verrutschtes Bild: unten links muss die Karte weiß sein
          px=subprocess.run(['convert',t+'/k.png','-crop',f'1x1+6+{hh-6}','-depth','8','rgb:-'],capture_output=True).stdout
          if seite or min(px[:3] or b'\0')>240: break
        else: raise SystemExit('Karte nicht sauber gerendert')
        subprocess.run(['convert',t+'/k.png','-quality','90',ziel],check=True)
if __name__=='__main__':
    for n in sorted(os.listdir(W+'/data/emma-karten')):
        if not n.endswith('.json') or not re.fullmatch(r'[a-z0-9-]+\.json',n): continue
        q=W+'/data/emma-karten/'+n;z=W+'/emma/karten/'+n[:-5]+'.jpg';r=open(q).read();m=W+'/emma/karten/'+n[:-5]+'.txt'
        import hashlib;sys.path.insert(0,W+'/tools');import emma_dynamik as dy;neu=dy.wahl(json.loads(r))['stil']!='klassik'
        s=hashlib.sha256((r+open(__file__).read()+(open(dy.__file__).read() if neu else '')).encode()).hexdigest()
        if os.path.exists(z) and os.path.exists(m) and open(m).read()==s and '--alle' not in sys.argv: continue
        dy.zeichne(json.loads(r),z);open(m,'w').write(s);print(n)
