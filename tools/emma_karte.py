#!/usr/bin/env python3
"""GEMMA EMMA!: rendert data/emma-karten/*.json zu emma/karten/<id>.jpg (1080 x 1350) mit Chrome.
Typen: ankuendigung, ergebnis, abgesagt, verschoben."""
import json,os,re,subprocess,sys,tempfile,datetime,html
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));E=W+'/tools/emma/'
S='file://'+W+'/emma/schrift/'
TAGE=['Montag','Dienstag','Mittwoch','Donnerstag','Freitag','Samstag','Sonntag']
MON=['Januar','Februar','März','April','Mai','Juni','Juli','August','September','Oktober','November','Dezember']
FOTO={'Gosau':('gosau.jpg','Foto: Herzi Pinki, CC BY-SA 3.0','50% 30%')}
e=lambda s:html.escape(str(s))
def datum(d,jahr=False):
    d=datetime.date.fromisoformat(d);return f'{TAGE[d.weekday()]}, {d.day}. {MON[d.month-1]}'+(f' {d.year}' if jahr else '')
def ski(t):return open(E+'skifahrerin.svgteil').read().replace('TRANS',t)
CSS=f'''@font-face{{font-family:K;font-weight:400;src:url({S}kanit-400-normal.woff2)}}@font-face{{font-family:K;font-weight:600;src:url({S}kanit-600-normal.woff2)}}@font-face{{font-family:K;font-weight:900;font-style:italic;src:url({S}kanit-900-italic.woff2)}}
*{{box-sizing:border-box;margin:0}}html,body{{width:1080px;height:1350px;overflow:hidden}}body{{background:#fff;font:600 42px/1.25 K;color:#071231;position:relative}}
.foto{{position:absolute;left:0;top:0;width:1080px;height:var(--h);background:#0B4DA2;overflow:hidden}}.foto .b{{position:absolute;inset:0;background-size:cover}}.foto svg{{position:absolute;inset:0;width:100%;height:100%}}
.nachweis{{position:absolute;left:24px;top:18px;font:400 22px/1 K;color:#fff;background:rgba(7,18,49,.72);padding:8px 14px;border-radius:6px}}
.rund{{position:absolute;right:52px;top:calc(var(--h) - 190px);width:290px;height:290px;border-radius:50%;border:10px solid #fff;overflow:hidden;background:#8FE0FF}}.rund svg{{width:100%;height:100%;display:block}}
.tag{{position:absolute;left:0;top:calc(var(--h) - 50px);background:#FFE500;font:italic 900 58px/1 K;padding:22px 64px 22px 72px;clip-path:polygon(0 0,100% 0,96% 100%,0 100%)}}
.u{{position:absolute;left:72px;right:72px;top:calc(var(--h) + 88px)}}h1{{font:italic 900 122px/.98 K;letter-spacing:-2px}}h1.s{{font-size:80px}}h1 b{{color:#0B4DA2;font-weight:900}}
.z{{display:flex;gap:24px;margin-top:34px}}.z div{{background:#071231;color:#fff;border-radius:16px;padding:18px 30px 22px;flex:1;font-size:32px}}.z b{{display:block;font:italic 900 84px/1 K;color:#FFE500;margin-top:6px}}
.f{{position:absolute;left:72px;right:72px;bottom:44px;display:flex;align-items:center;justify-content:space-between;color:#0B4DA2}}.f span{{font-size:42px}}.f small{{display:block;font:italic 900 34px/1.2 K;color:#071231}}
.st{{color:#C81E33;border:5px solid #C81E33;border-radius:12px;text-align:center;font:italic 900 34px/1.1 K;padding:10px 20px 12px;transform:rotate(-4deg);background:#fff}}.st i{{display:block;font:400 23px/1.2 K}}
.gross{{position:absolute;left:50%;top:385px;transform:translate(-50%,-50%) rotate(-9deg);background:#fff;color:#C81E33;border:16px solid #C81E33;border-radius:28px;font:italic 900 176px/.95 K;padding:24px 48px 32px;white-space:nowrap;text-align:center}}.gross i{{display:block;font:italic 900 72px/1.2 K;color:#071231}}
table{{width:100%;border-collapse:collapse;margin-top:24px;font-size:46px}}td{{padding:13px 18px;border-top:3px solid rgba(7,18,49,.14);line-height:1.15}}td:first-child{{font:italic 900 56px/1 K;width:112px}}td:last-child{{text-align:right;color:#44506B;font-weight:400}}tr.e td{{background:#FFE500;border-color:#FFE500;color:#071231}}tr.e td:last-child{{font-weight:600}}
.q{{font:400 25px/1.3 K;color:#44506B;margin-top:16px}}'''
def bau(k):
    typ=k['typ'];h=440 if typ=='ergebnis' else 640
    f=FOTO.get(k['ort'])
    if f: foto=f'<div class="b" style="background-image:url(file://{E}{f[0]});background-position:{f[2]}"></div><div class="nachweis">{f[1]}</div>'
    else: foto='<svg viewBox="0 0 1080 640" preserveAspectRatio="xMidYMid slice"><rect width="1080" height="640" fill="#0B4DA2"/><path d="M60 640L380 150 560 420 700 260 1010 640Z" fill="#8FE0FF"/><path d="M380 150L292 285 350 320 396 270 446 326 482 303Z M700 260L637 332 690 362 722 330 764 339Z" fill="#fff"/></svg>'
    rund=f'<div class="rund"><svg viewBox="0 0 400 400"><path d="M0 235L400 345V400H0Z" fill="#fff"/>{ski("translate(178 195) scale(.62) rotate(14)")}</svg></div>'
    kopf=f'<div class="foto">{foto}</div><div class="tag">{e(datum(k["datum"]))}</div>{rund}'
    fuss='<div class="f"><span><small>GEMMA EMMA!</small>emma.bdkng.de</span><div class="st">VON FANS FÜR FANS<i>inoffizielle Fancommunity</i></div></div>'
    if typ=='ergebnis':
        z=[(1+i,p[0],p[1]) for i,p in enumerate(k.get('podest',[])[:3])]
        if k.get('platz') and not any(x[1]=='Emma Aicher' for x in z): z.append((k['platz'],'Emma Aicher','GER'))
        if k.get('ausfall'): z.append(('–','Emma Aicher','Ausfall'))
        zeilen=''.join(f'<tr class="{"e" if n=="Emma Aicher" else ""}"><td>{p if p=="–" else str(p)+"."}</td><td>{e(n)}</td><td>{e(l)}</td></tr>' for p,n,l in z)
        inhalt=f'<h1 class="s">{e(k["disziplin"])}<br><b>in {e(k["ort"])}</b></h1><table>{zeilen}</table><p class="q">{e(k.get("quelle",""))}</p>'
    else:
        t=k.get('zeiten') or []
        zt=''.join(f'<div>{i+1}. Durchgang<b>{e(x)}</b></div>' if len(t)>1 else f'<div>Start<b>{e(x)}</b></div>' for i,x in enumerate(t))
        inhalt=f'<h1>{e(k["disziplin"])}<br><b>in {e(k["ort"])}</b></h1>'+(f'<div class="z">{zt}</div>' if zt else '')
    extra=''
    if typ=='abgesagt': extra='<div class="gross">ABGESAGT</div>'
    if typ=='verschoben': extra=f'<div class="gross" style="font-size:112px">VERSCHOBEN<i>{e("auf "+datum(k["neu"])) if k.get("neu") else "neuer Termin folgt"}</i></div>'
    if k.get('muster'): extra+='<div style="position:absolute;right:0;top:0;background:#C81E33;color:#fff;font-size:34px;padding:10px 26px">MUSTER</div>'
    return f'<!doctype html><meta charset="utf-8"><style>:root{{--h:{h}px}}{CSS}</style>{kopf}<div class="u">{inhalt}</div>{fuss}{extra}'
def render(k,ziel,b=1080,hh=1350,seite=None):
    with tempfile.TemporaryDirectory() as t:
        open(t+'/k.html','w').write(seite or bau(k))
        subprocess.run([os.environ.get('CHROME','google-chrome'),'--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--allow-file-access-from-files',f'--window-size={b},{hh}','--virtual-time-budget=3000',f'--screenshot={t}/k.png','file://'+t+'/k.html'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=90)
        subprocess.run(['convert',t+'/k.png','-quality','90',ziel],check=True)
if __name__=='__main__':
    for n in sorted(os.listdir(W+'/data/emma-karten')):
        if not n.endswith('.json') or not re.fullmatch(r'[a-z0-9-]+\.json',n): continue
        q=W+'/data/emma-karten/'+n;z=W+'/emma/karten/'+n[:-5]+'.jpg';r=open(q).read();m=W+'/emma/karten/'+n[:-5]+'.txt'
        import hashlib;s=hashlib.sha256((r+open(__file__).read()).encode()).hexdigest()
        if os.path.exists(z) and os.path.exists(m) and open(m).read()==s and '--alle' not in sys.argv: continue
        render(json.loads(r),z);open(m,'w').write(s);print(n)
