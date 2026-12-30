"""Lustige Kurzvideos 9:16 fuer GEMMA EMMA! mit selbst gezeichneten Figuren.
Aufruf: python3 tools/emma_spass.py typen|vergleich <ausgabe.mp4> <musik.mp3>   oder   ... <ausgabe> --bilder 1,4,7"""
import sys,os,subprocess,tempfile
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emma_karte as m
from playwright.sync_api import sync_playwright
FPS=25
KOPF='<!doctype html><meta charset=utf-8><style>'+m.CSS.split('html,body')[0]+'''*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;overflow:hidden;position:relative;font-family:K;color:#071231;background:#071231}
.a{position:absolute}.sz{position:absolute;inset:0;overflow:hidden}svg{position:absolute;left:0;top:0;width:1080px;height:1920px}
.marke{position:absolute;left:54px;top:210px;font:italic 900 66px/1 K}.nr{position:absolute;right:54px;top:200px;font:italic 900 80px/1 K}
.t{position:absolute;left:54px;right:54px;top:320px;font:italic 900 168px/.9 K;letter-spacing:-5px}.u{position:absolute;left:54px;right:120px;top:1330px;background:#fff;color:#071231;border-radius:30px;padding:34px 42px 40px;font:600 62px/1.18 K}
.auf{position:absolute;left:54px;right:54px;top:430px;font:italic 900 210px/.88 K;letter-spacing:-6px}.auf i{display:block;font:italic 900 86px/1.05 K;letter-spacing:-1px;margin-top:46px}
.ende{position:absolute;left:54px;right:54px;top:470px;font:italic 900 176px/.9 K;letter-spacing:-5px}.ende p{font:600 66px/1.2 K;letter-spacing:0;margin-top:50px}.ende b{display:inline-block;margin-top:60px;background:#C81E33;color:#fff;font:600 58px/1 K;letter-spacing:0;padding:24px 36px 32px;border-radius:18px}</style>'''
JS='''const k=(t,a,d)=>Math.max(0,Math.min(1,(t-a)/d)),aus=x=>1-Math.pow(1-x,3),q=s=>[...document.querySelectorAll(s)],S=q('.sz');
const f=(s,sel)=>s.querySelector(sel);
function rein(el,s,a,dx,dy){if(!el)return;const p=aus(k(s,a,.28));el.style.opacity=s>=a?1:0;el.style.transform=`translate(${dx*(1-p)}px,${dy*(1-p)}px)`}
function bild(t){let i=0;while(i<Z.length-1&&t>=Z[i+1])i++;const s=t-Z[i];S.forEach((e,j)=>e.style.display=j==i?'block':'none');const e=S[i];
 rein(f(e,'.t'),s,0,-900,0);rein(f(e,'.u'),s,.45,0,700);if(f(e,'.ende'))f(e,'.ende').style.transform=`scale(${1+.35*(1-aus(k(s,0,.25)))})`;if(BEW[i])BEW[i](e,s)}
const tr=(e,sel,v)=>{const x=f(e,sel);if(x)x.setAttribute('transform',v)},op=(e,sel,v)=>{const x=f(e,sel);if(x)x.setAttribute('opacity',v)};'''
SOFA='<ellipse cx="540" cy="1262" rx="440" ry="22" fill="#071231" opacity=".18"/><rect x="170" y="830" width="740" height="330" rx="70" fill="#C81E33"/><rect x="110" y="960" width="150" height="270" rx="60" fill="#E5243B"/><rect x="820" y="960" width="150" height="270" rx="60" fill="#E5243B"/><rect x="230" y="1070" width="620" height="150" rx="40" fill="#E5243B"/><path d="M190 1225v40M890 1225v40" stroke="#071231" stroke-width="26" stroke-linecap="round"/>'
def fan(arme,mund='<path d="M505 868Q540 896 575 868" fill="none" stroke="#071231" stroke-width="10" stroke-linecap="round"/>',augen='<circle cx="508" cy="822" r="10" fill="#071231"/><circle cx="572" cy="822" r="10" fill="#071231"/>'):
    # Fan mit Pudelmuetze und Schal, von vorn auf dem Sofa
    return f'''<g class="fan"><path d="M480 1120L455 1250M600 1120L625 1250" stroke="#0B4DA2" stroke-width="66" stroke-linecap="round"/><path d="M430 1262h52M600 1262h52" stroke="#071231" stroke-width="34" stroke-linecap="round"/>
<path d="M420 1140Q420 930 540 930Q660 930 660 1140Z" fill="#071231"/><g class="kopf"><circle cx="540" cy="825" r="98" fill="#FFD9BF"/>{augen}{mund}<path d="M436 800Q436 690 540 690Q644 690 644 800Z" fill="#FFE500"/><rect x="426" y="772" width="228" height="42" rx="21" fill="#fff"/><circle cx="540" cy="680" r="34" fill="#fff"/></g>
<path d="M450 934Q540 982 630 934" fill="none" stroke="#FFE500" stroke-width="46" stroke-linecap="round"/><path d="M600 950l22 110" stroke="#FFE500" stroke-width="42" stroke-linecap="round"/>{arme}</g>'''
ARM='stroke="#071231" stroke-width="54" stroke-linecap="round" stroke-linejoin="round" fill="none"'
HAND=lambda x,y:f'<circle cx="{x}" cy="{y}" r="30" fill="#FFD9BF"/>'
RUH=f'<path d="M440 1000L400 1100L470 1130M640 1000L680 1100L610 1130" {ARM}/>'+HAND(480,1130)+HAND(600,1130)
def blase(x,y,b,h,txt,sp,gr=56,kl='bl'):
    z=txt.split('|');return f'<g class="{kl}"><path d="{sp}" fill="#fff"/><rect x="{x}" y="{y}" width="{b}" height="{h}" rx="40" fill="#fff"/>'+''.join(f'<text x="{x+b/2}" y="{y+h/2+gr*.36+(i-(len(z)-1)/2)*gr*1.05}" text-anchor="middle" font-family="K" font-weight="900" font-style="italic" font-size="{gr}" fill="#C81E33">{w}</text>' for i,w in enumerate(z))+'</g>'
def szene(bg,hell,nr,titel,text,svg):
    c='#fff' if hell else '#071231'
    return f'<div class="sz" style="background:{bg};color:{c}"><div class="marke">GEMMA EMMA!</div><div class="nr">{nr}</div><div class="t">{titel}</div><svg viewBox="0 0 1080 1920">{svg}</svg><div class="u">{text}</div></div>'
def auf(bg,c,titel,unter,extra=''):
    return f'<div class="sz" style="background:{bg};color:{c}"><div class="marke">GEMMA EMMA!</div><div class="auf">{titel}<i>{unter}</i></div>{extra}</div>'
def ende(bg,c,titel,text):
    return f'<div class="sz" style="background:{bg};color:{c}"><div class="marke">GEMMA EMMA!</div><div class="ende">{titel}<p>{text}</p><b>Folge GEMMA EMMA!</b></div><svg viewBox="0 0 1080 1920"><path d="M0 1500L1080 1740V1920H0Z" fill="#fff"/><g class="ski">{m.ski("translate(0 0) scale(.95) rotate(12)")}</g></svg></div>'
SKI="(e,s)=>tr(e,'.ski',`translate(${-300+1000*aus(k(s,.1,1.3))+s*14} ${1395+222*aus(k(s,.1,1.3))+s*3})`)"
def typen():
    sofa=lambda arme,**x:f'<g class="alles">{SOFA}{fan(arme,**x)}</g>'
    s=[auf('#FFE500','#071231','5 Typen<br>beim Ski&shy;rennen','Welcher bist du?',f'<svg viewBox="0 0 1080 1920"><path d="M0 1380L1080 1660V1920H0Z" fill="#fff"/><g class="ski">{m.ski("translate(0 0) scale(1.05) rotate(14)")}</g></svg>'),
     szene('#0B4DA2',True,'1/5','Der Profi','Stand selbst noch nie auf Ski.',sofa(f'<path d="M440 1000L400 1100L470 1130" {ARM}/>{HAND(480,1130)}<g class="arm"><path d="M640 1000L740 940L800 850" {ARM}/>{HAND(806,838)}<path d="M808 836L836 786" stroke="#FFD9BF" stroke-width="20" stroke-linecap="round"/></g>',mund='<ellipse cx="540" cy="876" rx="26" ry="18" fill="#071231"/>')+blase(60,570,560,170,'„Viel zu spät|am Tor!“','M400 720L470 800L500 720Z')),
     szene('#8FE0FF',False,'2/5','<span style="font-size:132px">Die Mitfahrerin</span>','Legt sich in jede Kurve. Auf dem Sofa.',f'<g class="alles">{SOFA}{fan(f"""<path d="M440 1000L350 1050L300 980M640 1000L730 1050L780 980" {ARM}/>{HAND(298,968)}{HAND(782,968)}<path d="M298 900L220 1180M782 900L860 1180" stroke="#071231" stroke-width="12" stroke-linecap="round"/>""")}</g>'),
     szene('#FFE500',False,'3/5','Der Rechner','Nach drei Fahrerinnen steht für ihn der Gesamtweltcup fest.',sofa(f'<path d="M440 1000L400 1090L490 1090M640 1000L680 1090L590 1090" {ARM}/><rect x="468" y="1010" width="144" height="150" rx="16" fill="#fff" stroke="#0B4DA2" stroke-width="10"/><path d="M490 1050h100M490 1084h100M490 1118h60" stroke="#0B4DA2" stroke-width="10"/>{HAND(470,1100)}{HAND(610,1100)}').replace('644 800Z" fill="#FFE500"','644 800Z" fill="#0B4DA2"')+''.join(f'<text class="z{i}" font-family="K" font-weight="900" font-style="italic" font-size="{g}" fill="#0B4DA2">{w}</text>' for i,(w,g) in enumerate([('+100',84),('340',70),('× 2',76),('= ?!',96),('60',66),('–186',74)]))),
     szene('#C81E33',True,'4/5','Die Nervöse','Schaut das Rennen nur durch die Finger.',sofa(f'<path d="M440 1000L370 960L478 838M640 1000L710 960L602 838" {ARM}/><g class="haende"><g stroke="#FFC7A3" stroke-width="22" stroke-linecap="round"><path d="M478 850L486 786M506 850L514 782M534 852L530 790M602 850L594 786M574 850L566 782"/></g></g>',mund='<path d="M506 884l14-10 14 10 14-10 14 10 14-10" fill="none" stroke="#071231" stroke-width="8" stroke-linejoin="round"/>').replace('#C81E33','#071231').replace('#E5243B','#0B4DA2').replace('d="M420 1140Q420 930 540 930Q660 930 660 1140Z" fill="#071231"','d="M420 1140Q420 930 540 930Q660 930 660 1140Z" fill="#8FE0FF"').replace('stroke="#071231" stroke-width="54"','stroke="#8FE0FF" stroke-width="54"')),
     szene('#8FE0FF',False,'5/5','Der Snacker','Holt genau dann Chips, wenn Emma startet.',f'{SOFA}<g class="weg">{fan(f"""<path d="M440 1000L390 1080L470 1100M640 1000L700 1060L650 1080" {ARM}/><path d="M462 1010h156l-16 150h-124z" fill="#FFE500" stroke="#fff" stroke-width="8"/><text x="540" y="1100" text-anchor="middle" font-family="K" font-weight="900" font-style="italic" font-size="38" fill="#C81E33">CHIPS</text>{HAND(456,1120)}{HAND(624,1120)}""")}</g>'+blase(60,520,560,170,'„Hab ich was|verpasst?“','M360 670L450 760L470 670Z')),
     ende('#0B4DA2','#fff','Na,<br>ertappt?','Dein Skikumpel ist eh Nummer 1.')]
    z=[0,2.2,5.2,8.2,11.2,14.2,17.4];bew=[SKI.replace('1395','1255').replace('222','235'),
     "(e,s)=>{tr(e,'.arm',`rotate(${Math.sin(s*14)*7} 640 1000)`);tr(e,'.kopf',`rotate(${Math.sin(s*14)*3} 540 920)`);op(e,'.bl',s>.5?1:0)}",
     "(e,s)=>tr(e,'.alles',`rotate(${Math.sin(s*4.2)*12} 540 1262)`)",
     "(e,s)=>{const P=[[150,1010],[130,760],[820,740],[760,640],[880,900],[250,660]];P.forEach((p,i)=>{const a=k(s,.3+i*.22,.25);op(e,'.z'+i,a);tr(e,'.z'+i,`translate(${p[0]} ${p[1]-s*16+Math.sin(s*5+i)*10}) rotate(${(i%2?-1:1)*9})`)});tr(e,'.kopf',`rotate(${Math.sin(s*6)*4} 540 920)`)}",
     "(e,s)=>{tr(e,'.fan',`translate(${Math.sin(s*46)*6} ${Math.cos(s*39)*3})`);tr(e,'.haende',`translate(0 ${-10+(s%1.1<.25?26:0)})`)}",
     "(e,s)=>{const r=1-aus(k(s,1.35,.4));tr(e,'.weg',`translate(${900*r} ${-Math.abs(Math.sin(r*9))*40})`);op(e,'.bl',s>1.8?1:0)}",SKI]
    return s,z,20.6,bew
def vergleich():
    def z(nr,titel,oben,unten,ich):
        return f'''<div class="sz" style="background:#0B4DA2;color:#fff"><div class="a" style="left:0;right:0;top:985px;bottom:0;background:#FFE500"></div>
<div class="marke">{titel}</div><div class="nr">{nr}</div><div class="a" style="left:54px;top:310px;font:italic 900 96px/1 K;color:#FFE500">EMMA</div><div class="a o" style="left:54px;right:54px;top:408px;font:italic 900 {min(116,int(1700/len(oben)))}px/1 K;letter-spacing:-2px">{oben}</div>
<div class="a" style="left:54px;top:1020px;font:italic 900 96px/1 K;color:#C81E33">ICH</div><div class="a un" style="left:54px;right:54px;top:1118px;font:italic 900 {min(116,int(1700/len(unten)))}px/1 K;letter-spacing:-2px;color:#071231">{unten}</div>
<svg viewBox="0 0 1080 1920"><defs><clipPath id="o{nr[0]}"><rect width="1080" height="985"/></clipPath></defs><g clip-path="url(#o{nr[0]})"><path d="M0 700L1080 930V985H0Z" fill="#fff"/><g class="ski">{m.ski("translate(0 0) scale(.72) rotate(12)")}</g></g><path d="M0 1600L1080 1690V1920H0Z" fill="#fff"/>{ich}</svg></div>'''
    # Hobbyfahrer: Pudelmuetze, Schneepflug
    def ich(innen='',kl='ich'): return f'<g class="{kl}"><path d="M-150 96L-20 60M150 96L20 60" stroke="#C81E33" stroke-width="16" stroke-linecap="round"/><path d="M-26 -30L-60 66M26 -30L60 66" stroke="#0B4DA2" stroke-width="44" stroke-linecap="round"/><path d="M-56 -20Q-56 -150 0 -150Q56 -150 56 -20Z" fill="#071231"/><path d="M-46 -112L-140 -60M46 -112L140 -60" stroke="#071231" stroke-width="34" stroke-linecap="round"/><path d="M-140 -90L-176 70M140 -90L176 70" stroke="#071231" stroke-width="9" stroke-linecap="round"/><circle cx="0" cy="-200" r="58" fill="#FFD9BF"/><circle cx="-19" cy="-198" r="7"/><circle cx="19" cy="-198" r="7"/><circle cx="0" cy="-170" r="11" fill="#071231"/><path d="M-62 -214Q-62 -280 0 -280Q62 -280 62 -214Z" fill="#C81E33"/><rect x="-68" y="-228" width="136" height="26" rx="13" fill="#fff"/><circle cx="0" cy="-286" r="21" fill="#fff"/>{innen}</g>'
    huette='<path d="M640 1660V1500L780 1390L920 1500V1690Z" fill="#8A4B22"/><path d="M600 1520L780 1370L960 1520" fill="none" stroke="#071231" stroke-width="34" stroke-linecap="round" stroke-linejoin="round"/><rect x="740" y="1560" width="84" height="122" fill="#FFE500"/><path d="M596 1500Q780 1330 964 1500" fill="none" stroke="#fff" stroke-width="16"/>'
    s=[auf('#0B4DA2','#fff','Ski&shy;fahren','<span style="color:#FFE500">Emma und ich im Vergleich</span>',f'<svg viewBox="0 0 1080 1920"><path d="M0 1380L1080 1660V1920H0Z" fill="#fff"/><g class="ski">{m.ski("translate(0 0) scale(1.05) rotate(14)")}</g></svg>'),
     z('1/5','Das Tempo','über 100 km/h','gefühlt auch',ich()),z('2/5','Die Kurve','auf der Kante','auf dem Hintern',ich()),z('3/5','Die Strecke','zwei Durchgänge','zwei Hütten',huette+ich()),z('4/5','Der Abstand','Hundertstel','bis zur Mittagspause',ich()),z('5/5','Am nächsten Tag','wieder Training','Treppe rückwärts','<path d="M520 1900V1810H640V1730H760V1650H880V1570H1080V1920H520Z" fill="#0B4DA2"/>'+ich()),
     ende('#FFE500','#071231','<span style="font-size:148px">Kennst du so<br>jemanden?</span>','Dann weißt du ja, was zu tun ist.')]
    fahrt="tr(e,'.ski',`translate(${-300+1700*((s*1.05+.12)%1.25)} ${590+362*((s*1.05+.12)%1.25)})`);rein(f(e,'.o'),s,.1,-900,0);rein(f(e,'.un'),s,1,-900,0);"
    bew=[SKI.replace('1395','1255').replace('222','235'),
     "(e,s)=>{%str(e,'.ich',`translate(${200+s*62} ${1572+s*5}) rotate(${Math.sin(s*9)*5})`)}"%fahrt,
     "(e,s)=>{%sconst p=aus(k(s,1.5,.35));tr(e,'.ich',`translate(${240+s*110-p*0} ${1572+s*9+p*20}) rotate(${Math.sin(s*9)*5*(1-p)-78*p})`)}"%fahrt,
     "(e,s)=>{%sconst x=Math.min(s*150,300);tr(e,'.ich',`translate(${200+x} ${1575+x*.08}) rotate(${x<300?Math.sin(s*10)*5:0})`)}"%fahrt,
     "(e,s)=>{%str(e,'.ich',`translate(${170+s*18} ${1572+s*2}) rotate(${Math.sin(s*3)*3})`)}"%fahrt,
     "(e,s)=>{%sconst n=Math.min(3,Math.floor(s/.75)),p=aus(k(s%%.75,.3,.3));const y=[1478,1558,1638,1718],x=[960,830,705,580],i=Math.min(n,2),j=n>2?1:p;tr(e,'.ich',`translate(${x[i]+(x[i+1]-x[i])*j} ${y[i]+(y[i+1]-y[i])*j}) rotate(${Math.sin(s*20)*4})`)}"%fahrt,SKI]
    return s,[0,2.2,5.2,8.4,11.4,14.4,17.6],20.8,bew
def baue(was,out,musik=None,bilder=None):
    s,z,d,bew=globals()[was]();t=tempfile.mkdtemp()
    open(t+'/s.html','w').write(KOPF+''.join(s)+f'<script>const Z={z},BEW=[{",".join(bew)}];'+JS+'</script>')
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox','--allow-file-access-from-files']);g=b.new_page(viewport={'width':1080,'height':1920});g.on('pageerror',lambda x:print('FEHLER',x));g.goto('file://'+t+'/s.html');g.evaluate('document.fonts.ready');g.wait_for_timeout(400)
        if bilder:
            for i,x in enumerate(bilder): g.evaluate(f'bild({x})');g.screenshot(path=f'{out}-{i}.jpg',type='jpeg',quality=85)
            return
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r',str(FPS),'-i','-','-i',musik,'-af',f'afade=t=out:st={d-1.2}:d=1.2,loudnorm=I=-14:TP=-1.2','-t',str(d),'-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-ar','44100','-movflags','+faststart',out],stdin=subprocess.PIPE)
        for i in range(int(d*FPS)): g.evaluate(f'bild({i/FPS})');ff.stdin.write(g.screenshot(type='jpeg',quality=90))
        ff.stdin.close();ff.wait()
if __name__=='__main__':
    a=sys.argv
    baue(a[1],a[2],bilder=[float(x) for x in a[4].split(',')]) if a[3]=='--bilder' else baue(a[1],a[2],a[3])
