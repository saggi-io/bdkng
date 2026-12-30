import sys,subprocess;sys.path.insert(0,'/home/claude/bdkng/tools');import emma_karte as m
from playwright.sync_api import sync_playwright
BR='#A8501E';DB='#6E3010';HA='#F6CFA3'
SVG=f'''<svg viewBox="0 0 1080 1920" width="1080" height="1920">
<rect width="1080" height="1920" fill="#8FE0FF"/><circle cx="880" cy="690" r="86" fill="#FFE500"/>
<path d="M0 1180L210 830L350 1010L560 730L780 1020L900 900L1080 1130V1920H0Z" fill="#5BAEDB"/><path d="M560 730L470 850L525 890L570 845L620 895L655 855ZM210 830L145 940L200 965L240 930L290 933Z" fill="#fff"/>
<path d="M0 1250Q300 1170 560 1240T1080 1210V1920H0Z" fill="#fff"/><path d="M0 1440Q400 1360 1080 1470V1920H0Z" fill="#E4F3FB"/>
<g id="flocken" fill="#fff"></g>
<g stroke-linecap="round"><path d="M128 1330V640" stroke="#E5243B" stroke-width="30"/><path d="M952 1330V640" stroke="#0B4DA2" stroke-width="30"/><path d="M128 780v44M952 780v44" stroke="#fff" stroke-width="30" stroke-linecap="butt"/></g><ellipse cx="128" cy="1334" rx="52" ry="14" fill="#CBE4F2"/><ellipse cx="952" cy="1334" rx="52" ry="14" fill="#CBE4F2"/>
<path id="seil" stroke="#071231" stroke-width="9" fill="none" stroke-linecap="round"/><ellipse id="schatten" cx="540" cy="1318" rx="260" ry="20" fill="#CBE4F2"/>
<g id="aff">
 <path id="schwanz" stroke="{BR}" stroke-width="26" fill="none" stroke-linecap="round"/>
 <path d="M236 948Q540 1000 844 948Q760 1190 540 1190Q320 1190 236 948Z" fill="#E0B400"/>
 <path d="M420 850Q300 830 262 900Q300 960 400 960" stroke="{BR}" stroke-width="50" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M430 850Q390 842 352 850" stroke="#fff" stroke-width="66" fill="none" stroke-linecap="round"/>
 <g id="bauch"><path d="M396 930Q470 846 600 896Q700 936 722 1040L420 1100Z" fill="#fff" stroke="#C3D5E3" stroke-width="6"/><g font-family="K" font-weight="900" font-style="italic" text-anchor="middle" fill="#071231" transform="rotate(8 570 960)"><text x="584" y="958" font-size="48">SLALOM</text><text x="584" y="1014" font-size="64" fill="#C81E33">AFF</text></g></g>
 <path d="M680 1040Q740 930 800 860" stroke="{BR}" stroke-width="56" fill="none" stroke-linecap="round"/><path d="M660 1060Q780 1010 842 880" stroke="#BC6229" stroke-width="54" fill="none" stroke-linecap="round"/>
 <g id="fuss"><path d="M790 868Q790 800 838 782" stroke="{BR}" stroke-width="50" fill="none" stroke-linecap="round"/></g><path d="M838 882Q866 826 920 832" stroke="#BC6229" stroke-width="50" fill="none" stroke-linecap="round"/><path d="M906 832h20" stroke="{HA}" stroke-width="26" stroke-linecap="round"/><path d="M826 786l12-5" stroke="{HA}" stroke-width="26" stroke-linecap="round"/>
 <g id="kopf"><circle cx="258" cy="866" r="42" fill="{BR}"/><circle cx="258" cy="866" r="23" fill="{HA}"/><circle cx="466" cy="830" r="42" fill="{BR}"/><circle cx="466" cy="830" r="23" fill="{HA}"/>
  <g transform="rotate(-9 362 850)"><circle cx="362" cy="850" r="112" fill="{BR}"/><path d="M362 800C330 766 272 790 280 846C284 876 296 886 292 904C300 948 330 962 362 962C394 962 424 948 432 904C428 886 440 876 444 846C452 790 394 766 362 800Z" fill="{HA}"/>
  <path d="M300 852q22 22 44 0M380 852q22 22 44 0" stroke="#071231" stroke-width="9" fill="none" stroke-linecap="round"/><circle cx="350" cy="888" r="5" fill="{DB}"/><circle cx="374" cy="888" r="5" fill="{DB}"/><path id="mund" stroke="#071231" stroke-width="8" fill="none" stroke-linecap="round"/><circle cx="302" cy="888" r="14" fill="#F2A08A" opacity=".7"/><circle cx="422" cy="888" r="14" fill="#F2A08A" opacity=".7"/>
  <path d="M250 806Q246 690 362 690Q478 690 474 806Z" fill="#FFE500"/><rect x="238" y="786" width="248" height="40" rx="20" fill="#fff"/><circle cx="362" cy="682" r="34" fill="#fff"/><rect x="284" y="722" width="156" height="54" rx="26" fill="#071231"/><rect x="296" y="732" width="132" height="34" rx="17" fill="#C81E33"/><path d="M312 742h34" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity=".8"/></g></g>
 <path d="M236 948Q540 1130 844 948Q770 1206 540 1206Q310 1206 236 948Z" fill="#FFE500"/><path d="M262 990Q540 1150 818 990M300 1056Q540 1184 780 1056" stroke="#fff" stroke-width="12" fill="none" opacity=".85"/>
 <g id="arm"><path d="M462 1020Q500 1130 486 1206" stroke="{BR}" stroke-width="48" fill="none" stroke-linecap="round"/><path d="M452 990Q470 1024 480 1066" stroke="#C3D5E3" stroke-width="76" fill="none" stroke-linecap="round"/><path d="M452 990Q470 1024 480 1066" stroke="#fff" stroke-width="66" fill="none" stroke-linecap="round"/><circle cx="485" cy="1222" r="29" fill="{BR}"/><g transform="translate(485 1236)"><path d="M-54 6Q-10 62 58 26Q16 26 -26 -14Z" fill="#FFE500" stroke="#071231" stroke-width="6" stroke-linejoin="round"/></g></g>
</g>
<g transform="translate(842 1290)"><path d="M-22 40L10 -150M42 40L66 -146" stroke="#C81E33" stroke-width="18" stroke-linecap="round"/></g>
<g id="z" font-family="K" font-weight="900" font-style="italic" fill="#fff" stroke="#071231" stroke-width="10" paint-order="stroke" text-anchor="middle"><text>Z</text><text>Z</text><text>Z</text></g>
<g id="schn"><path d="M-104 38H96Q112 36 120 24" stroke="#E5243B" stroke-width="10" fill="none" stroke-linecap="round"/><path id="fuzz" d="M-84 28Q-40 8 20 14Q54 18 62 -22Q66 -46 88 -44Q110 -40 104 -10Q96 30 50 32Z" fill="{HA}"/><path d="M82 -40L74 -72M96 -40L104 -72" stroke="{HA}" stroke-width="8" stroke-linecap="round"/><circle cx="74" cy="-74" r="8" fill="#071231"/><circle cx="104" cy="-74" r="8" fill="#071231"/><circle cx="-14" cy="-24" r="50" fill="#0B4DA2"/><path d="M-14 -24q14 -12 20 6q2 24 -22 24q-32 -2 -30 -34q4 -34 40 -32" stroke="#fff" stroke-width="8" fill="none" stroke-linecap="round"/></g>
</svg>'''
def seite(oben,unten):
    return '<!doctype html><meta charset=utf-8><style>'+m.CSS.split('html,body')[0]+'''*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;overflow:hidden;position:relative;font-family:K;color:#071231}.a{position:absolute}svg{position:absolute;inset:0}
#t{left:0;right:0;top:330px;text-align:center;font:italic 900 148px/.94 K;letter-spacing:-4px}#t b{display:block;font:italic 900 80px/1.1 K;letter-spacing:-1px;color:#C81E33;margin-top:12px}
#u{left:0;right:0;top:1492px;text-align:center;font:italic 900 62px/1.05 K;white-space:nowrap;color:#0B4DA2}#w{left:0;right:0;top:1592px;text-align:center;font:600 30px/1 K;color:#44506B}</style>'''+SVG+f'<div class=a id=t>{oben}</div><div class=a id=u>{unten}</div><div class=a id=w>gemmaemma.fan</div>'+'''<script>
const $=i=>document.getElementById(i),D=6,T=Math.PI*2;let R=11;const r=()=>(R=(R*16807)%2147483647)/2147483647,P=[...Array(34)].map(()=>[r()*1080,r(),6+r()*8,r()]);
$('flocken').innerHTML=P.map(p=>`<circle r="${p[2]}" opacity=".9"/>`).join('');
function bild(t){const w=t/D*T,s=Math.sin(w*2),c=Math.cos(w*2),dx=s*30,dy=-Math.abs(s)*7,rot=-s*2.4;
 $('aff').setAttribute('transform',`translate(${dx} ${dy}) rotate(${rot} 540 960)`);
 const a=rot*Math.PI/180,pt=(x,y)=>[540+(x-540)*Math.cos(a)-(y-960)*Math.sin(a)+dx,960+(x-540)*Math.sin(a)+(y-960)*Math.cos(a)+dy],l=pt(240,952),q=pt(840,952);
 $('seil').setAttribute('d',`M128 790L${l}M952 790L${q}`);$('schatten').setAttribute('cx',540+dx);
 const v=Math.sin(w*2-1)*34;$('schwanz').setAttribute('d',`M640 1150Q${660+v*.4} 1230 ${640+v} 1262Q${606+v*1.4} 1292 ${600+v*1.3} 1250`);
 const at=Math.sin(w*3);$('bauch').setAttribute('transform',`translate(0 ${-at*5}) translate(540 1040) scale(1 ${1+at*.025}) translate(-540 -1040)`);$('kopf').setAttribute('transform',`rotate(${at*1.6} 380 950)`);
 $('mund').setAttribute('d',`M336 918Q362 ${934+at*6} 388 918`);$('arm').setAttribute('transform',`rotate(${-s*7} 470 1040)`);$('fuss').setAttribute('transform',`rotate(${Math.sin(w*4)*6} 790 868)`);
 [...$('z').children].forEach((e,i)=>{const p=(t/3+i/3)%1;e.setAttribute('x',420+p*190+Math.sin(p*9)*18);e.setAttribute('y',760-p*150);e.setAttribute('font-size',44+p*64);e.setAttribute('opacity',Math.min(1,p*6)*Math.min(1,(1-p)*4))});
 const x=-150+1380*(t/D);$('schn').setAttribute('transform',`translate(${x} ${1395+18*Math.sin(x/260)}) scale(${1+Math.sin(w*6)*.05} 1)`);
 [...$('flocken').children].forEach((e,i)=>{const p=P[i],y=((p[1]+t/D*(p[2]>10?2:1))%1)*2000-40;e.setAttribute('cx',p[0]+Math.sin(w+p[3]*6)*24);e.setAttribute('cy',y)})}
</script>'''
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
    open('s.html','w').write(seite('<span style="font-size:138px;color:#C81E33;position:relative;top:34px">Im Ruhemodus</span>','Bitte nicht wecken bis Flachau!'))
    g=b.new_page(viewport=dict(width=1080,height=1920));g.on('pageerror',lambda e:print('FEHLER',e));g.goto('file:///home/claude/posts/aff/s.html');g.evaluate('document.fonts.ready');g.wait_for_timeout(400)
    if 'test' in sys.argv:
        for i,t in enumerate([.75,2.6,4.4]): g.evaluate(f'bild({t})');g.screenshot(path=f't{i}.jpg',type='jpeg',quality=88)
    else:
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r','25','-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','runde.mp4'],stdin=subprocess.PIPE)
        for i in range(150): g.evaluate(f'bild({i/25})');ff.stdin.write(g.screenshot(type='jpeg',quality=94))
        ff.stdin.close();ff.wait();g.evaluate('bild(3.4)');g.screenshot(path='Slalom-Aff.jpg',type='jpeg',quality=93,clip=dict(x=0,y=285,width=1080,height=1350))
