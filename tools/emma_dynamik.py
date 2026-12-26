#!/usr/bin/env python3
"""GEMMA EMMA!: dynamische Plakate (dunkel, Schneestaub, schraege Tabelle). Entwurf.
Aufruf: python3 tools/emma_dynamik.py <karte.json> <ziel.jpg>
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
def seite(k):
    e=m.e;f=m.foto_zu({'ort':k['foto']});z=''
    for p,n,l,w in k['zeilen']:
        z+=f'<div class="r{" e" if n=="Emma Aicher" else ""}"><b>{e(p)}</b><span>{e(n)} <i>{e(l)}</i></span><u>{e(w)}</u></div>'
    fahne=''.join(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="#fff" opacity="{o}" filter="url(#w)"/>' for x,y,a,b,o in((110,1120,260,80,.75),(330,1165,260,70,.7),(40,1010,170,95,.45),(640,1235,420,62,.75),(980,1290,260,70,.7)))
    return '<!doctype html><meta charset=utf-8><style>'+m.CSS.split('*{')[0]+f'''*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1350px;overflow:hidden;position:relative;background:#071231;color:#fff;font-family:K}}
.a{{position:absolute}}.bg{{inset:0;background:url(file://{m.E}orte/{f["datei"]}) {f.get("pos","50% 60%")}/cover;filter:saturate(.7) contrast(1.15)}}.bl{{inset:0;background:linear-gradient(165deg,rgba(7,18,49,.96) 30%,rgba(11,77,162,.72) 62%,rgba(7,18,49,.35))}}
.o{{left:640px;top:438px;font:italic 900 50px/1 K;color:#FFE500;text-shadow:0 4px 0 #071231}}.o b{{color:#FFE500;font-weight:900}}
h1{{left:56px;top:62px;font:italic 900 206px/.84 K;letter-spacing:-6px;text-transform:uppercase;text-shadow:0 8px 0 rgba(0,0,0,.35)}}h1 b{{display:block;color:#FFE500;font-weight:900}}
.bd{{left:0;top:420px;background:#C81E33;font:italic 900 48px/1 K;padding:17px 76px 20px 60px;clip-path:polygon(0 0,100% 0,95% 100%,0 100%)}}
.t{{left:60px;top:528px;width:800px}}.r{{display:flex;align-items:center;height:70px;margin-bottom:8px;transform:skewX(-10deg);background:rgba(255,255,255,.13);border-left:10px solid #8FE0FF}}.r>*{{transform:skewX(10deg)}}.r b{{font:italic 900 52px/1 K;width:92px;text-align:center}}.r span{{flex:1;font:600 44px/1 K}}.r i{{font:400 30px/1 K;opacity:.75}}.r u{{text-decoration:none;font:italic 900 54px/1 K;padding-right:30px}}
.r.e{{background:#FFE500;color:#071231;border-color:#C81E33;height:92px;width:860px;margin-left:-16px;box-shadow:0 12px 30px rgba(0,0,0,.4)}}.r.e span{{font:italic 900 52px/1 K}}.r.e u{{font-size:66px}}
.n{{right:20px;top:18px;font:400 20px/1 K;background:rgba(7,18,49,.6);padding:7px 12px;border-radius:6px}}.fu{{left:60px;bottom:30px;font:600 38px/1.15 K;color:#071231}}.fu i{{display:block;font:400 22px/1.3 K}}.st{{position:absolute;right:48px;bottom:32px}}
svg{{left:0;top:0;width:1080px;height:1350px}}</style><div class="a bg"></div><div class="a bl"></div>
<svg class=a viewBox="0 0 1080 1350"><g opacity=".9"><path d="M840 0H905L665 470H600Z" fill="#0B4DA2"/><path d="M930 0H1080L840 470H690Z" fill="#0B4DA2" opacity=".55"/><path d="M1080 60V130L905 470H870Z" fill="#8FE0FF" opacity=".5"/></g></svg>
<h1 class=a>GEMMA<b>EMMA!</b></h1><div class="a bd">{e(k["titel"])}</div><div class="a o">{e(k["band"])}</div><div class="a t">{z}</div>
<svg class=a viewBox="0 0 1080 1350"><defs><filter id=w x="-50%" y="-80%" width="200%" height="260%"><feGaussianBlur stdDeviation="28"/></filter></defs>
<path d="M0 1150L1080 1262V1350H0Z" fill="#fff"/>{fahne}<ellipse cx="800" cy="1085" rx="300" ry="120" fill="#8FE0FF" opacity=".85" filter="url(#w)"/>{schnee(420,3,0,760,960,1210,8,.95)}{schnee(120,5,0,1080,60,1100,4,.6)}{m.ski("translate(770 1080) scale(.8) rotate(8)")}{schnee(120,9,0,600,1060,1210,13,1)}</svg>
<div class="a n">Foto: {e(f["von"])}, {e(f["lizenz"])}</div><div class="a fu">emma.bdkng.de<i>{e(k["fuss"])}</i></div><div class="st">VON FANS FÜR FANS<i>inoffizielle Fancommunity</i></div><style>.st{{color:#C81E33;border:5px solid #C81E33;border-radius:12px;text-align:center;font:italic 900 34px/1.1 K;padding:8px 18px 10px;transform:rotate(-4deg);background:#fff}}.st i{{display:block;font:400 22px/1.2 K}}</style>'''
if __name__=='__main__': k=json.load(open(sys.argv[1]));m.render(k,sys.argv[2],seite=seite(k))
