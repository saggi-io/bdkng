#!/usr/bin/env python3
"""GEMMA EMMA!: dynamische Plakate (dunkel, Schneestaub, schraege Tabelle). Entwurf.
Aufruf: python3 tools/emma_dynamik.py <karte.json> <ziel.jpg>
Stile: nacht, sonne, blick; klassik zeichnet emma_karte.py. Fotos von Emma stehen in tools/emma/fotos/fotos.json.
karte: {titel, band, zeilen:[[platz,name,land,wert]], fuss, foto}"""
import sys,os,json,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emma_karte as m
def schnee(n,seed,x0,x1,y0,y1,gross,op):
    r=random.Random(seed);s=''
    for _ in range(n):
        x=r.uniform(x0,x1);y=r.triangular(y0,y1,y1);q=r.random()**3*gross+1.2
        s+=f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{q:.1f}" fill="#fff" opacity="{r.uniform(.25,op):.2f}"/>'
    return s
FOTOS=json.load(open(m.E+'fotos/fotos.json'))
def bild(k):
    """Echtes Foto von Emma (k["emma"]: tor, ziel, portrait) oder Ortsfoto: (url, nachweis, position, ist_echt)"""
    b=k.get('emma')
    if b: f=FOTOS[b];return f"file://{m.E}fotos/{f['datei']}",'Archivfoto Soldeu 2024: Tournasol7, CC BY 4.0',f.get(k['stil'],'50% 40%'),True
    f=m.foto_zu({'ort':k.get('foto') or k['ort'],'nacht':k.get('nacht')})
    if not f: return '','',"50% 50%",False
    return f"file://{m.E}orte/{f['datei']}",f"{'Symbolbild' if f.get('symbol') else 'Foto'}: {f['von']}, {f['lizenz']}",f.get('pos','50% 60%'),False
def wahl(k):
    """Stilwechsel fuer Ankuendigungen und Ergebnisse, fest aus Datum und Art: klassik, sonne, blick, nacht."""
    import datetime
    if k.get('stil'): return k
    if k['typ'] not in('ankuendigung','ergebnis') or k['datum']<'2026-12-28': return dict(k,stil='klassik')
    i=datetime.date.fromisoformat(k['datum']).toordinal()*3+(3 if k.get('zwischen') else 2 if k['typ']=='ergebnis' else 0 if k.get('vorab') else 1);st=['klassik','sonne','blick','nacht'][i%4]
    k=dict(k,stil=st)
    # Fotos von Emma: zurzeit keine freigegeben (Nutzer, 26.12.2026), deshalb Ortsfoto mit Zeichnung
    return k
def felder(k):
    """Kartendaten (Ergebnis oder Ankuendigung) in die Felder der Stile uebersetzen"""
    if 'zeilen' in k or k['typ'] not in('ergebnis','ankuendigung'): return k
    k=m.mit_bib(k);k=dict(k,titel=k['disziplin'],titel2='in '+k['ort']);d=m.datum(k['datum'])
    if k['typ']=='ergebnis':
        z=[[f'{i+1}.',n,l] for i,(n,l) in enumerate(k['podest'][:3])]
        if k.get('ausfall'): z.append(['–','Emma Aicher','Aus'])
        elif k.get('platz') and k['platz']>3: z.append([f"{k['platz']}.",'Emma Aicher','GER'])
        k.update(zeilen=z,band=d,box=[('Emma','Aus' if k.get('ausfall') else f"{k['platz']}.")],zahl='AUS' if k.get('ausfall') else f"{k['platz']}.",ruf='Leider raus!' if k.get('ausfall') else 'Emma gewinnt!' if k['platz']==1 else f"Emma: Platz {k['platz']}!")
        if k.get('zwischen'):
            aus=k.get('ausfall');t=(k.get('zeiten') or [])[1:2];weiter=not aus and k['platz']<=30
            k.update(band='Zwischenstand nach Lauf 1',zw=True,ruf='Leider raus!' if aus else 'Emma führt!' if k['platz']==1 else f"Emma auf {k['platz']}!",box=k['box']+([('2. Durchgang',t[0])] if t and weiter else []),fuss='Kein Endergebnis'+(f', 2. Durchgang {t[0]} Uhr' if t and weiter else ''))
    else:
        t=k.get('zeiten') or [];nam=[f'{i+1}. Durchgang' for i in range(len(t))] if len(t)>1 else ['Start']
        k.update(zeilen=[['',n,x] for n,x in zip(nam,t)],box=list(zip(nam,t)),band=('Morgen, '+d.split(', ')[1]) if k.get('vorab') else d,zahl=f"{int(k['datum'][8:])}.{int(k['datum'][5:7])}.",ruf='Morgen!' if k.get('vorab') else 'Renntag!')
        if k.get('nr'): k.update(zeilen=k['zeilen']+[['','Emmas BIB',str(k['nr'])]],box=k['box']+[('BIB',str(k['nr']))])
    return k
def klein(t,g,n): return min(g,int(g*n/max(len(t),1)))
GLANZ='<ellipse cx="800" cy="1085" rx="300" ry="120" fill="#8FE0FF" opacity=".85" filter="url(#w)"/>'
STEMPEL='<div class="stp">VON FANS FÜR FANS<i>inoffizielle Fancommunity</i></div><style>.stp{position:absolute;right:46px;bottom:34px;color:#C81E33;border:5px solid #C81E33;border-radius:12px;text-align:center;font:italic 900 34px/1.1 K;padding:8px 18px 10px;transform:rotate(-4deg);background:#fff}.stp i{display:block;font:400 22px/1.2 K}</style>'
def grund(): return '<!doctype html><meta charset=utf-8><style>'+m.CSS.split('*{')[0]+'*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;overflow:hidden;position:relative;font-family:K}.a{position:absolute}.n{font:400 20px/1 K;color:#fff;background:rgba(7,18,49,.65);padding:7px 12px;border-radius:6px}</style>'
def sonne(k):
    e=m.e;u,nw,pos,echt=bild(k)
    ski='' if echt else '<svg class=a style="left:470px;top:560px;width:600px;height:400px" viewBox="0 0 600 400">'+m.ski("translate(300 200) scale(.95) rotate(12)")+'</svg>'
    zt=''.join(f'<div><span>{e(n)}</span><b>{e(x)}</b></div>' for n,x in k['box'])
    re=f'<div class="a tvs">Live:<br>{e(", ".join(k["tv"]))}</div>' if k.get('tv') else ''
    if k['typ']=='ergebnis': re=f'<div class="a l" style="top:{948 if len(k["zeilen"])>3 else 1000}px">'+''.join(f'<div class="{"e" if n=="Emma Aicher" else ""}"><b>{e(p)}</b><span style="font-size:{klein(n,33,17)}px;align-self:center">{e(n)}</span><i>{e(l)}</i></div>' for p,n,l in k['zeilen'])+'</div>'
    return grund()+f'''<style>body{{background:#FFE500;color:#071231}}.str{{left:-60px;width:1300px;transform:rotate(-7deg)}}h1{{left:44px;top:50px;font:italic 900 236px/.8 K;letter-spacing:-8px}}h1 b{{display:block;color:#fff;font-weight:900;text-shadow:0 0 0 #071231,5px 6px 0 #071231}}
.ph{{left:0;top:440px;width:1080px;height:560px;clip-path:polygon(0 17%,100% 0,100% 83%,0 100%);background:url({u}) {pos}/cover}}.rt{{left:0;top:474px;transform:rotate(-5deg);transform-origin:left;background:#C81E33;color:#fff;font:italic 900 62px/1 K;padding:18px 70px 24px 56px}}
.d{{left:56px;top:1006px;font:italic 900 86px/.95 K;letter-spacing:-2px}}.d b{{color:#0B4DA2;font-weight:900}}.z{{left:56px;bottom:40px;display:flex;gap:16px}}.z div{{background:#071231;color:#fff;border-radius:14px;padding:12px 26px 16px}}.z span{{display:block;font:600 25px/1.2 K}}.z b{{font:italic 900 66px/1 K;color:#FFE500}}.l{{left:636px;width:410px;font:600 33px/1 K;white-space:nowrap}}.l div{{display:flex;padding:11px 14px;border-bottom:3px solid rgba(7,18,49,.16)}}.l b{{font:italic 900 38px/.9 K;width:62px}}.l i{{margin-left:auto;font:400 27px/1.2 K}}.l .e{{background:#071231;color:#FFE500}}.tvs{{left:640px;top:1024px;width:400px;font:600 38px/1.25 K;color:#0B4DA2}}</style>
<div class="a str" style="top:395px;height:56px;background:#fff"></div><h1 class=a>GEMMA<b>EMMA!</b></h1><div class="a ph"></div>{ski}<div class="a rt">{e(k["band"])}</div><div class="a n" style="left:20px;top:935px">{e(nw)}</div>
<div class="a d"><span style="font-size:{klein(k["titel"],86,11)}px">{e(k["titel"])}</span><br><b style="font-size:{klein(k["titel2"],86,12)}px">{e(k["titel2"])}</b></div>{re}<div class="a z">{zt}</div>{STEMPEL}'''
def blick(k):
    e=m.e;u,nw,pos,echt=bild(k)
    ski='' if echt else '<svg class=a style="left:0;top:0;width:1080px;height:1350px" viewBox="0 0 1080 1350"><ellipse cx="640" cy="640" rx="330" ry="170" fill="#8FE0FF" opacity=".75" style="filter:blur(50px)"/>'+schnee(260,4,0,620,560,860,9,.95)+m.ski("translate(640 640) scale(1.15) rotate(12)")+'</svg>'
    z=''.join(f'<div class="{"e" if n=="Emma Aicher" else ""}"><b>{e(p)}</b><span style="font-size:{klein(n,35,18)}px;align-self:center">{e(n)}</span><i>{e(l)}</i></div>' for p,n,l,*_ in k['zeilen'])
    if k.get('tv'): z+=f'<p style="font:600 30px/1.25 K;color:#0B4DA2;margin-top:12px">Live: {e(", ".join(k["tv"]))}</p>'
    gr=520 if len(k['zahl'])<3 else 360 if k['zahl'][-1]=='.' and len(k['zahl'])<4 else 270
    dat=k['typ']=='ankuendigung' # Datum mit Monat: etwas kleiner und hoeher, damit der letzte Punkt frei steht
    if dat: gr=236
    bib=f'<div class="a bib"><i>BIB</i><b>{int(k["nr"])}</b></div><style>.bib{{left:60px;top:236px;width:250px;background:#fff;color:#071231;border:9px solid #071231;border-radius:32px 32px 18px 18px;text-align:center;transform:rotate(-4deg);overflow:hidden;box-shadow:0 12px 30px rgba(7,18,49,.4)}}.bib i{{display:block;background:#E5243B;color:#fff;font:600 44px/1 K;letter-spacing:4px;padding:8px 0 12px}}.bib b{{display:block;font:italic 900 170px/1 K;padding:0 14px 12px 0;letter-spacing:-6px}}</style>' if k.get('nr') and k['typ']=='ankuendigung' else ''
    return grund()+f'''<style>body{{background:#071231;color:#fff}}.bg{{inset:0 0 330px 0;background:url({u}) {pos}/cover}}.vl{{inset:0 0 330px 0;background:linear-gradient(rgba(7,18,49,.55),transparent 42%,transparent 60%,rgba(7,18,49,.75))}}h1{{left:0;right:0;top:44px;text-align:center;font:italic 900 142px/1 K;letter-spacing:-5px;white-space:nowrap;text-shadow:0 6px 0 #071231}}h1 b{{color:#FFE500;font-weight:900}}
.nr{{left:26px;top:560px;font:italic 900 520px/.8 K;color:#FFE500;letter-spacing:-20px;text-shadow:0 12px 0 #071231,0 24px 60px rgba(7,18,49,.6)}}.un{{left:0;right:0;top:0;height:1350px;background:#fff;clip-path:polygon(0 74%,100% 68%,100% 100%,0 100%)}}.rs{{left:0;right:0;top:0;height:1350px;background:#C81E33;clip-path:polygon(0 72%,100% 66%,100% 68%,0 74%)}}
.t{{left:56px;top:1006px;color:#071231;font:italic 900 76px/.95 K;letter-spacing:-2px}}.t b{{color:#0B4DA2;font-weight:900}}.l{{left:600px;top:960px;width:446px;color:#071231;font:600 35px/1 K}}.l div{{white-space:nowrap;display:flex;padding:10px 14px;border-bottom:3px solid rgba(7,18,49,.13)}}.l b{{font:italic 900 40px/.9 K;min-width:16px;padding-right:12px}}.l i{{margin-left:auto;font:400 28px/1.2 K}}.l .e{{background:#FFE500}}.zw{{left:0;top:236px;background:#C81E33;color:#fff;font:italic 900 52px/1 K;padding:16px 60px 20px 56px;clip-path:polygon(0 0,100% 0,95% 100%,0 100%)}}.w{{left:56px;bottom:46px;color:#0B4DA2;font:600 42px/1 K}}</style>
<div class="a bg" style="top:{178 if echt else 0}px"></div><div class="a vl" style="{'background:linear-gradient(transparent 60%,rgba(7,18,49,.6))' if echt else ''}"></div>{ski}<h1 class=a style="{'top:20px' if echt else ''}">GEMMA <b>EMMA!</b></h1><div class="a nr" style="font-size:{gr}px;top:{708 if dat else 560+int((520-gr)*.72)}px;letter-spacing:{0 if dat else -gr//26}px">{e(k["zahl"])}</div>{bib}<div class="a rs"></div><div class="a un"></div><div class="a n" style="right:20px;top:{846 if echt else 198}px">{e(nw)}</div>
{'<div class="a zw">Zwischenstand nach Lauf 1</div>' if k.get('zw') else ''}<div class="a t">{e(k["titel"])}<br><b style="font-size:{klein(k["titel2"],78,12)}px">{e(k["titel2"])}</b><div style="font:600 32px/1.4 K;letter-spacing:0">{e(k["band"])}</div></div><div class="a l">{z}</div><div class="a w">emma.bdkng.de</div>{STEMPEL}'''
def seite(k):
    k=felder(k);st=k['stil']
    return sonne(k) if st=='sonne' else blick(k) if st=='blick' else nacht(k)
def nacht(k):
    e=m.e;u,nw,pos,echt=bild(k);z='';ti=k['titel'] if k['typ']=='tabelle' else k['titel']+' '+k['titel2']
    for p,n,l,*w in k['zeilen']:
        w=w[0] if w else l;l='' if w==l else l
        z+=f'<div class="r{" e" if n=="Emma Aicher" else ""}"><b>{e(p)}</b><span>{e(n)} <i>{e(l)}</i></span><u>{e(w)}</u></div>'
    tvz=f'<p style="font:600 36px/1.3 K;margin-top:22px">Live: {e(", ".join(k["tv"]))}</p>' if k.get('tv') else ''
    fahne=''.join(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="#fff" opacity="{o}" filter="url(#w)"/>' for x,y,a,b,o in((110,1120,260,80,.75),(330,1165,260,70,.7),(40,1010,170,95,.45),(640,1235,420,62,.75),(980,1290,260,70,.7)))
    return '<!doctype html><meta charset=utf-8><style>'+m.CSS.split('*{')[0]+f'''*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1350px;overflow:hidden;position:relative;background:#071231;color:#fff;font-family:K}}
.a{{position:absolute}}.bg{{inset:0;background:url({u}) {pos}/cover;filter:saturate(.7) contrast(1.15)}}.bl{{inset:0;background:linear-gradient(165deg,rgba(7,18,49,.96) 30%,rgba(11,77,162,.72) 62%,rgba(7,18,49,.35))}}
.o{{left:640px;top:438px;font:italic 900 50px/1 K;color:#FFE500;text-shadow:0 4px 0 #071231}}.o b{{color:#FFE500;font-weight:900}}
h1{{left:56px;top:62px;font:italic 900 206px/.84 K;letter-spacing:-6px;text-transform:uppercase;text-shadow:0 8px 0 rgba(0,0,0,.35)}}h1 b{{display:block;color:#FFE500;font-weight:900}}
.bd{{left:0;top:420px;background:#C81E33;font:italic 900 48px/1 K;padding:17px 76px 20px 60px;clip-path:polygon(0 0,100% 0,95% 100%,0 100%)}}
.t{{left:60px;top:528px;width:800px}}.r{{display:flex;align-items:center;height:70px;margin-bottom:8px;transform:skewX(-10deg);background:rgba(255,255,255,.13);border-left:10px solid #8FE0FF}}.r>*{{transform:skewX(10deg)}}.r b{{font:italic 900 52px/1 K;width:92px;text-align:center}}.r span{{flex:1;font:600 44px/1 K}}.r i{{font:400 30px/1 K;opacity:.75}}.r u{{text-decoration:none;font:italic 900 54px/1 K;padding-right:30px}}
.r.e{{background:#FFE500;color:#071231;border-color:#C81E33;height:92px;width:860px;margin-left:-16px;box-shadow:0 12px 30px rgba(0,0,0,.4)}}.r.e span{{font:italic 900 52px/1 K}}.r.e u{{font-size:66px}}
.n{{right:20px;top:18px;font:400 20px/1 K;background:rgba(7,18,49,.6);padding:7px 12px;border-radius:6px}}.fu{{left:60px;bottom:30px;font:600 38px/1.15 K;color:#071231}}.fu i{{display:block;font:400 22px/1.3 K}}.st{{position:absolute;right:48px;bottom:32px}}
svg{{left:0;top:0;width:1080px;height:1350px}}</style><div class="a bg"></div><div class="a bl" style="{"background:linear-gradient(115deg,rgba(7,18,49,.95) 25%,rgba(11,77,162,.55) 62%,rgba(7,18,49,.05))" if echt else ""}"></div>
<svg class=a viewBox="0 0 1080 1350"><g opacity=".9"><path d="M840 0H905L665 470H600Z" fill="#0B4DA2"/><path d="M930 0H1080L840 470H690Z" fill="#0B4DA2" opacity=".55"/><path d="M1080 60V130L905 470H870Z" fill="#8FE0FF" opacity=".5"/></g></svg>
<h1 class=a>GEMMA<b>EMMA!</b></h1><div class="a bd" style="font-size:{klein(ti,48,17)}px">{e(ti)}</div><div class="a o">{e(k["ruf"])}</div><div class="a t">{z}{tvz}</div>{'<div class="a zw">Zwischenstand nach Lauf 1</div>' if k.get('zw') else ''}
<svg class=a viewBox="0 0 1080 1350"><defs><filter id=w x="-50%" y="-80%" width="200%" height="260%"><feGaussianBlur stdDeviation="28"/></filter></defs>
<path d="M0 1150L1080 1262V1350H0Z" fill="#fff"/>{fahne}{'' if echt else GLANZ}{schnee(420,3,0,760,960,1210,8,.95)}{schnee(120,5,0,1080,60,1100,4,.6)}{"" if echt else m.ski("translate(770 1080) scale(.8) rotate(8)")}{schnee(120,9,0,600,1060,1210,13,1)}</svg>
<div class="a n">{e(nw)}</div><div class="a fu">emma.bdkng.de<i>{e(k.get("fuss") or k["band"])}</i></div><div class="st">VON FANS FÜR FANS<i>inoffizielle Fancommunity</i></div><style>.st{{color:#C81E33;border:5px solid #C81E33;border-radius:12px;text-align:center;font:italic 900 34px/1.1 K;padding:8px 18px 10px;transform:rotate(-4deg);background:#fff}}.st i{{display:block;font:400 22px/1.2 K}}.zw{{left:44px;top:884px;background:#C81E33;color:#fff;font:italic 900 46px/1 K;padding:14px 46px 18px 30px;transform:skewX(-10deg)}}</style>'''
def zeichne(k,ziel):
    import subprocess
    k=wahl(k)
    if k['stil']=='klassik': return m.render(k,ziel)
    for _ in range(5): # Chrome liefert selten ein verrutschtes Bild: Ecke unten rechts pruefen
        m.render(k,ziel,seite=seite(k));px=subprocess.run(['convert',ziel,'-crop','1x1+1072+1344','-depth','8','rgb:-'],capture_output=True).stdout
        if len(px)>2 and px[0]>235: return
    raise SystemExit('Karte nicht sauber gerendert')
if __name__=='__main__': zeichne(json.load(open(sys.argv[1])),sys.argv[2])
