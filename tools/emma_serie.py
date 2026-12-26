"""Serie „Emmas Weg“ als Hochkant-Videos 9:16 (ohne Ton oder mit Musikdatei).
Aufruf: python3 tools/emma_serie.py <teil.json> <ausgabe.mp4> [musik.mp3] | ... --bilder 1,5,9"""
import sys,os,json,subprocess,tempfile
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emma_karte as m
from playwright.sync_api import sync_playwright
FPS=25;START=2.8;JE=5.0;ENDE=3.4
def foto(n):
    if n.startswith('~'): return dict(foto(n[1:]),symbol=True) # Foto von einem anderen Ort
    ort,_,art=n.partition(':');o=m.ORTE[ort];return o if ort.startswith('_') else o.get(art or 'tag')
def seite(k):
    e=m.e;n=len(k['folien']);alle=[k['titelbild']]+[f['bild'] for f in k['folien']]+[k['folien'][-1]['bild']]
    bg=''.join(f'<div class="a bg" style="background-image:url(file://{m.E}orte/{foto(b)["datei"]});background-position:{foto(b).get("pos","50% 60%")}"></div>' for b in alle)
    nw=''.join(f'<div class="a nw">{"Symbolbild" if foto(b).get("symbol") else "Foto"}: {e(foto(b)["von"])}, {e(foto(b)["lizenz"])}</div>' for b in alle)
    fol=''.join(f'<div class="a fol"><div class="gross" style="font-size:{min(250,int(1500/max(len(z) for z in f["gross"].split("|"))))}px">{e(f["gross"]).replace("|","<br>")}</div><div class="txt">{e(f["text"])}</div></div>' for f in k['folien'])
    return '<!doctype html><meta charset=utf-8><style>'+m.CSS.split('html,body')[0]+'''*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;overflow:hidden;position:relative;font-family:K;color:#fff;background:#071231}
.a{position:absolute}.bg{inset:-40px;background-size:cover}#d{inset:0;background:linear-gradient(rgba(7,18,49,.55),rgba(7,18,49,.1) 34%,rgba(7,18,49,.25) 55%,rgba(7,18,49,.72))}
#balken{left:54px;right:54px;top:210px;display:flex;gap:12px}#balken i{flex:1;height:12px;border-radius:6px;background:rgba(255,255,255,.35);overflow:hidden}#balken b{display:block;height:100%;background:#FFE500}
#marke{left:54px;top:250px;font:italic 900 70px/1 K;text-shadow:0 4px 0 #071231}#marke b{color:#FFE500;font-weight:900}#teil{right:54px;top:256px;background:#C81E33;font:600 40px/1 K;padding:12px 24px 15px;border-radius:12px}
#titel{left:54px;right:40px;top:560px;font:italic 900 236px/.88 K;letter-spacing:-6px;text-shadow:0 7px 0 #071231,0 16px 60px rgba(7,18,49,.7)}#titel span{color:#FFE500}#unter{left:0;top:1130px;background:#FFE500;color:#071231;font:italic 900 82px/1.02 K;padding:30px 90px 38px 54px;clip-path:polygon(0 0,100% 0,95% 100%,0 100%);max-width:1040px}
.fol{left:54px;right:54px;bottom:400px}.gross{font:italic 900 200px/.92 K;letter-spacing:-5px;color:#FFE500;text-shadow:0 7px 0 #071231,0 16px 60px rgba(7,18,49,.8);margin-bottom:44px}.txt{background:#fff;color:#071231;font:600 60px/1.24 K;padding:40px 46px 46px;border-radius:30px}
.nw{right:30px;bottom:300px;font:400 24px K;background:rgba(7,18,49,.6);padding:6px 12px;border-radius:6px}
#ende{left:54px;right:54px;top:620px}#ende p{font:600 58px/1.25 K;text-shadow:0 3px 20px #071231}#ende h2{font:italic 900 128px/.98 K;color:#FFE500;text-shadow:0 6px 0 #071231;margin:14px 0 44px}#ende .k{display:inline-block;background:#C81E33;padding:20px 34px 26px;border-radius:16px;text-shadow:none}#q{left:54px;bottom:300px;font:400 24px K;background:rgba(7,18,49,.6);padding:6px 12px;border-radius:6px}
svg{left:0;top:0;width:1080px;height:1920px}</style>'''+f'''{bg}<div class=a id=d></div><div class=a id=balken>{'<i><b></b></i>'*n}</div><div class=a id=marke>GEMMA <b>EMMA!</b></div><div class=a id=teil>Teil {k['teil']} von {k['von']}</div>
<div class=a id=titel>Emmas<br><span>Weg</span></div><div class=a id=unter>{e(k['titel'])}</div>{fol}
<div class=a id=ende><p>{e(k['ende'][0])}</p><h2>{e(k['ende'][1])}</h2><p class=k>Folge uns, dann verpasst du nichts!</p></div><div class=a id=q>Quelle: Wikipedia (CC BY-SA 4.0)</div>{nw}
<svg class=a viewBox="0 0 1080 1920"><g id=w><path d="M-200 -400L1300 160V2700H-200Z" fill="#8FE0FF"/><path d="M-200 -400L1300 160" stroke="#fff" stroke-width="60"/></g><g id=sk>{m.ski("translate(0 0) scale(1.15) rotate(20)")}</g></svg>'''+'<script>const N=%d,S=%s,J=%s,E=%s;'%(n,START,JE,ENDE)+'''
const $=i=>document.getElementById(i),q=s=>[...document.querySelectorAll(s)],k=(t,a,d)=>Math.max(0,Math.min(1,(t-a)/d)),aus=x=>1-Math.pow(1-x,3),B=q('.bg'),F=q('.fol'),W=q('.nw'),L=q('#balken b'),z=[0,...[...Array(N+1)].map((_,i)=>S+i*J)];
function bild(t){let i=0;while(i<z.length-1&&t>=z[i+1])i++;const s=t-z[i];
 B.forEach((b,j)=>{b.style.opacity=j==i?1:0;b.style.transform=`scale(${1.02+.018*s}) translateX(${(j%2?-1:1)*s*4}px)`});W.forEach((w,j)=>w.style.opacity=j==i?1:0);
 L.forEach((l,j)=>l.style.width=100*k(t,z[j+1],J)+'%');
 const auf=(e,an,a,dx,dy)=>{const p=aus(k(s,a,.4));e.style.opacity=an&&s>=a?1:0;e.style.transform=`translate(${dx*(1-p)}px,${dy*(1-p)}px)`};
 auf($('titel'),i==0,0,0,0);auf($('unter'),i==0,.35,-1000,0);F.forEach((f,j)=>{const an=j+1==i;f.style.opacity=an?1:0;auf(f.children[0],an,.3,-900,0);auf(f.children[1],an,.75,0,500)});
 auf($('ende'),i==N+1,.3,0,300);$('q').style.opacity=i==N+1?1:0;$('teil').style.opacity=1;
 // Skifahrerin zieht den Schnee ueber das Bild: Wechsel genau in der Mitte
 let y=9e3,x=9e3,wy=9e3;for(const c of z.slice(1)){const p=(t-c+.55)/1.1;if(p>0&&p<1){x=-380+1850*p;y=x*.373+(1250-1500*0)-620*Math.abs(0);wy=p<.5?2100-2500*aus(p*2):-400-2700*Math.pow(p*2-1,2)*1}}
 $('w').setAttribute('transform',`translate(0 ${wy})`);$('sk').setAttribute('transform',`translate(${x} ${y-420})`)}
</script>'''
def baue(k,out,musik=None,bilder=None):
    t=tempfile.mkdtemp();open(t+'/s.html','w').write(seite(k));d=START+JE*len(k['folien'])+ENDE
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox','--allow-file-access-from-files']);g=b.new_page(viewport={'width':1080,'height':1920});g.goto('file://'+t+'/s.html');g.evaluate('document.fonts.ready');g.wait_for_timeout(400)
        if bilder:
            for i,x in enumerate(bilder): g.evaluate(f'bild({x})');g.screenshot(path=f'{out}-{i}.jpg',type='jpeg',quality=85)
            return
        ton=['-i',musik,'-af',f'afade=t=out:st={d-1.2}:d=1.2,loudnorm=I=-14:TP=-1.2'] if musik else ['-f','lavfi','-i','anullsrc=r=44100:cl=stereo']
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r',str(FPS),'-i','-']+ton+['-t',str(d),'-c:v','libx264','-preset','veryfast','-crf','22','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-ar','44100','-movflags','+faststart',out],stdin=subprocess.PIPE)
        for i in range(int(d*FPS)): g.evaluate(f'bild({i/FPS})');ff.stdin.write(g.screenshot(type='jpeg',quality=88))
        ff.stdin.close();ff.wait()
if __name__=='__main__':
    a=sys.argv;k=json.load(open(a[1]))
    baue(k,a[2],bilder=[float(x) for x in a[4].split(',')]) if len(a)>4 else baue(k,a[2],a[3] if len(a)>3 else None)
