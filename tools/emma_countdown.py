"""Countdown-Video 9:16 fuer GEMMA EMMA!: 5-4-3-2-1 wie im Starthaus, dann Rennankuendigung, mit eigener Musi.
Aufruf: python3 tools/emma_countdown.py <karte.json> <ausgabe.mp4>   (Karte wie data/emma-karten, dazu "wann": "Morgen", optional "nr": Startnummer)
Mit Musikdatei: python3 tools/emma_countdown.py <karte.json> <ausgabe.mp4> --musik <datei.mp3>"""
import sys,os,json,subprocess,tempfile
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emma_karte as m, emma_musi
from playwright.sync_api import sync_playwright
FPS=25;DAUER=19.5
def seite(k):
    f=m.foto_zu(k);e=m.e;z=k.get('zeiten') or []
    zt=''.join(f'<div>{i+1}. Durchgang<b>{e(x)}</b></div>' if len(z)>1 else f'<div>Start<b>{e(x)}</b></div>' for i,x in enumerate(z))
    tag=(k['wann']+', '+m.datum(k['datum']).split(', ')[1]) if k.get('wann') else m.datum(k['datum'])
    gr=min(138,int(1750/max(len(k['disziplin']),len(k['ort'])+3)))
    return '<!doctype html><meta charset=utf-8><style>'+m.CSS.split('html,body')[0]+'''*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;overflow:hidden;position:relative;font-family:K;color:#fff;background:#071231}
.a{position:absolute;will-change:transform}#bg{inset:-60px;background-size:cover;background-position:%s}#dunkel{inset:0;background:#071231}
#zahl{left:0;right:0;top:470px;text-align:center;font:italic 900 1050px/.95 K;color:#FFE500;text-shadow:0 14px 0 #071231,0 30px 80px rgba(7,18,49,.7)}
#oben{left:0;right:0;top:270px;text-align:center;font:italic 900 104px/1 K;text-shadow:0 5px 0 #071231}
#lampen{left:0;right:0;top:1560px;display:flex;justify-content:center;gap:34px}#lampen i{width:104px;height:104px;border-radius:50%%;border:9px solid #fff;background:#071231}
#name{left:54px;top:240px;font:italic 900 268px/.82 K;letter-spacing:-7px;text-shadow:0 7px 0 #071231,0 16px 50px rgba(7,18,49,.6);transform-origin:0 50%%}#name b{color:#FFE500;font-weight:900}
#tag{left:0;top:770px;background:#FFE500;color:#071231;font:italic 900 86px/1 K;padding:30px 90px 34px 60px;clip-path:polygon(0 0,100%% 0,95%% 100%%,0 100%%)}
#karte{left:50px;right:50px;top:950px;background:#fff;color:#071231;border-radius:34px;padding:44px 48px 46px}#karte h1{font:italic 900 %dpx/1 K;letter-spacing:-3px;white-space:nowrap}#karte h1 b{color:#0B4DA2;font-weight:900}
.z{display:flex;gap:22px;margin-top:30px}.z div{flex:1;background:#071231;color:#fff;border-radius:18px;padding:16px 30px 22px;font:600 36px/1.2 K}.z b{display:block;font:italic 900 104px/1 K;color:#FFE500}
#tv{margin-top:26px;font:600 45px/1.25 K;color:#0B4DA2}#spruch{left:54px;top:1662px;font:italic 900 70px/1.1 K;text-shadow:0 4px 0 #071231,0 6px 24px #071231;white-space:nowrap}
#hp{left:54px;top:1758px;background:#C81E33;font:600 50px/1 K;padding:20px 32px 24px;border-radius:14px}#nw{right:30px;top:190px;font:400 24px K;background:rgba(7,18,49,.6);padding:6px 12px;border-radius:6px}
#ski{left:0;top:0;width:1080px;height:1920px}#blitz{inset:0;background:#fff}#bib{z-index:5;left:220px;top:700px;width:640px;height:640px;background:#fff;color:#071231;border-radius:66px 66px 50px 50px;border:26px solid #C81E33;text-align:center;box-shadow:0 14px 50px rgba(7,18,49,.55)}#bib i{display:block;background:#C81E33;color:#fff;font:italic 900 92px/1 K;padding:18px 0 30px}#bib b{display:block;font:italic 900 %dpx/.98 K;letter-spacing:-12px;padding-right:26px}.z div.s{background:#C81E33}.z div.s b{color:#fff}.eng div{padding:16px 20px 22px}.eng b{font-size:88px}</style>'''%(f.get('pos','50% 60%'),gr,450 if len(str(k.get('nr','')))<2 else 400)+f'''
<div class=a id=bg style="background-image:url(file://{m.E}orte/{f['datei']})"></div><div class=a id=dunkel></div>
<div class=a id=oben>Who’s ready?</div><div class=a id=zahl>5</div><div class=a id=lampen><i></i><i></i><i></i><i></i><i></i></div>
<div class=a id=name>GEMMA<br><b>EMMA!</b></div><div class=a id=tag>{e(tag)}</div>{'<div class=a id=bib><i>BIB</i><b>'+str(int(k['nr']))+'</b></div>' if k.get('nr') else ''}
<div class=a id=karte><h1>{e(k['disziplin'])}<br><b>in {e(k['ort'])}</b></h1><div class="z{' eng' if k.get('nr') and len(z)>1 else ''}">{zt}{'<div class=s id=bk>Startnummer<b>'+str(int(k['nr']))+'</b></div>' if k.get('nr') else ''}</div>{'<p id=tv>Live: '+e(', '.join(k['tv']))+'</p>' if k.get('tv') else ''}</div>
<div class=a id=spruch>let’s have some <span id=u>fun!</span></div><div class=a id=hp>Livestream: emma.bdkng.de</div>
<svg class=a id=ski viewBox="0 0 1080 1920"><g id=sk>{m.ski("translate(0 0) scale(1.5) rotate(14)")}</g><g id=schnee fill="#fff"></g></svg>
<div class=a id=nw>{'Symbolbild' if f.get('symbol') else 'Foto'}: {e(f['von'])}, {e(f['lizenz'])}</div><div class=a id=blitz></div>'''+'''<script>
const $=i=>document.getElementById(i),B=60/140,k=(t,a,d)=>Math.max(0,Math.min(1,(t-a)/d)),aus=x=>1-Math.pow(1-x,3),fed=x=>x<=0?0:x>=1?1:1+Math.pow(2,-9*x)*Math.sin((x*8-.75)*2.094)*-1*-1;
let R=7;const zuf=()=>(R=(R*16807)%2147483647)/2147483647;const P=[...Array(70)].map(()=>[zuf(),zuf(),zuf(),zuf()]);
$('schnee').innerHTML=P.map(p=>`<circle r="${6+p[2]*20}"/>`).join('');const K=[...$('schnee').children],L=[...$('lampen').children];
function bild(t){const v=t<5,s=t-5,puls=v?0:Math.exp(-(s%B)/B*4)*.022,bar=n=>n*4*B;
 $('bg').style.transform=`scale(${v?1.22-.02*t:1.06+.012*s+puls})`;$('dunkel').style.opacity=v?.45:.12;
 for(const i of['oben','zahl','lampen'])$(i).style.display=v?'flex':'none';$('oben').style.display=$('zahl').style.display=v?'block':'none';
 if(v){const n=Math.floor(t),f=t-n;$('zahl').textContent=5-n;$('zahl').style.transform=`scale(${1.5-.5*aus(k(f,0,.16))-.05*f})`;$('zahl').style.opacity=1-.55*k(f,.75,.25);$('oben').textContent=n<2?'Who’s ready?':n<4?'Seid ihr ready?':'GEMMA!';
  L.forEach((l,i)=>l.style.background=i<=n?'#E5243B':'#071231')}
 const ein=(i,a,dx,dy)=>{const p=aus(k(s,a,.28));$(i).style.opacity=v||s<a?0:1;$(i).style.transform=`translate(${dx*(1-p)}px,${dy*(1-p)}px) scale(${1+puls*(i=='name'?1.6:.5)})`};
 ein('name',0,0,0);if(!v&&s<.3)$('name').style.transform=`scale(${2.1-1.1*aus(k(s,0,.26))})`;
 ein('tag',bar(1),-1100,0);ein('karte',bar(1)+B*2,0,1000);ein('spruch',bar(4),-1100,0);ein('hp',bar(5),-1100,0);
 if($('bib')){const e=bar(2),w=bar(3)+.5,p=aus(k(s,e,.3)),q=k(s,w,.38);$('bib').style.opacity=v||s<e||q>=1?0:1;$('bib').style.transform=`translate(${270*q}px,${330*q}px) rotate(${(-6+Math.sin(s*2.4)*2)*(1-q)}deg) scale(${(2.6-1.6*p)*(1-.72*q)*(1+puls)})`;const z=k(s,w+.3,.3);$('bk').style.opacity=z>0?1:0;$('bk').style.transform=`scale(${1.35-.35*aus(z)})`}
 $('u').textContent='f'+'u'.repeat(1+Math.floor(7*k(s,bar(4)+.3,1.1)))+'n!';
 const q=k(s,.1,1.75),x=-420+2000*q,y=800+760*q-60*Math.sin(q*9);$('sk').setAttribute('transform',`translate(${x} ${y})`);$('ski').style.opacity=!v&&q>0&&q<1?1:0;
 K.forEach((c,i)=>{const p=P[i],a=(p[0]+s*1.7)%1,ux=x-60-a*620*(.4+p[1]),uy=y+110-a*430*p[3]-a*140;c.setAttribute('cx',ux);c.setAttribute('cy',uy);c.setAttribute('opacity',(1-a)*.95)});
 $('blitz').style.opacity=v?0:Math.max(0,.9-s*4);$('nw').style.opacity=1}
</script>'''
def baue(k,out,standbilder=None,musik=None):
    t=tempfile.mkdtemp();open(t+'/s.html','w').write(seite(k))
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox','--allow-file-access-from-files']);g=b.new_page(viewport={'width':1080,'height':1920});g.goto('file://'+t+'/s.html');g.evaluate('document.fonts.ready');g.wait_for_timeout(300)
        if standbilder:
            for i,x in enumerate(standbilder): g.evaluate(f'bild({x})');g.screenshot(path=f'{out}-{i}.jpg',type='jpeg',quality=85)
            b.close();return
        if musik: ton=['-i',musik,'-af',f'afade=t=out:st={DAUER-1.3}:d=1.3,loudnorm=I=-14:TP=-1.2']
        else: emma_musi.baue(t+'/m.wav');ton=['-i',t+'/m.wav']
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r',str(FPS),'-i','-']+ton+['-t',str(DAUER),'-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',out],stdin=subprocess.PIPE)
        for i in range(int(DAUER*FPS)): g.evaluate(f'bild({i/FPS})');ff.stdin.write(g.screenshot(type='jpeg',quality=90))
        ff.stdin.close();ff.wait();b.close()
if __name__=='__main__':
    a=sys.argv;k=json.load(open(a[1]))
    baue(k,a[2],musik=a[4]) if '--musik' in a else baue(k,a[2],[float(x) for x in a[3].split(',')] if len(a)>3 else None)
