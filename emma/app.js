(function(){
 'use strict';
 var ISO={AUT:'AT',SUI:'CH',GER:'DE',ITA:'IT',FRA:'FR',USA:'US',CAN:'CA',FIN:'FI',SVK:'SK',SLO:'SI',AND:'AD',NOR:'NO',SWE:'SE',CZE:'CZ'},ORTS={de:'de-DE',en:'en-GB',sv:'sv-SE'};
 var BERGFEX={'Gosau':'https://www.bergfex.at/gosau/wetter/','Flachau':'https://www.bergfex.com/flachau/wetter/','Val di Fassa':'https://www.bergfex.com/sommer/passo-pellegrino-fassatal/wetter/'};
 var $=function(i){return document.getElementById(i)},DE={},L='de',D=null,B={},F=[],uhr=0;
 function el(t,k,x){var e=document.createElement(t);if(k)e.className=k;if(x!=null)e.textContent=x;return e}
 function merk(k,v){try{if(v===undefined)return localStorage.getItem(k);if(v===null)localStorage.removeItem(k);else localStorage.setItem(k,v)}catch(e){return null}}
 function T(k,o){var s=TEXTE[L][k];if(s==null)s=TEXTE.de[k];if(s==null)s=k;for(var n in o||{})s=s.replace('{'+n+'}',o[n]);return s}
 // Zonenversatz fuer Berlin, damit der Countdown ueberall stimmt
 function berlin(d,z){var u=new Date(d+'T'+z+':00Z');var b=new Date(u.toLocaleString('en-US',{timeZone:'Europe/Berlin'}));var o=new Date(u.toLocaleString('en-US',{timeZone:'UTC'}));return new Date(u.getTime()-(b-o))}
 function tag(d,opt){return new Date(d+'T12:00:00Z').toLocaleDateString(ORTS[L],opt||{weekday:'short',day:'2-digit',month:'2-digit'})}
 function heute(){return new Date().toLocaleDateString('sv-SE',{timeZone:'Europe/Berlin'})}
 function land(k){if(k==='USA')return k;try{return new Intl.DisplayNames([ORTS[L]],{type:'region'}).of(ISO[k])}catch(e){return k}}
 function rang(n){if(L==='en'){var r=n%100;return n+(r>10&&r<14?'th':['th','st','nd','rd'][n%10]||'th')}if(L==='sv')return n+(/[12]$/.test(n)&&!/1[12]$/.test(n)?':a':':e');return n+'.'}
 function zeit(z){return z+T('uhr')+T('zeitz')}
 function zeile(r){var li=el('li'),t=el('time',null,tag(r.datum));t.dateTime=r.datum;li.append(t);var m=el('span');m.append(el('strong',null,T(r.disziplin)+T('in_')+r.ort),el('small',null,land(r.land)));li.append(m);return li}
 function wetter(r){var w=D.wetter;if(!w||Date.now()-Date.parse(w.stand)>864e5)return null;w=w.rennen[r.id];if(!w)return null;var a=WETTER.find(function(x){return w.code<=x[0]})||WETTER[2];return{bild:a[1],text:a[{de:2,en:3,sv:4}[L]],w:w}}
 function wertung(ol,liste){liste.forEach(function(w,i){var li=el('li',w[0]==='Emma Aicher'?'emma':'');var p=1+liste.filter(function(x){return x[2]>w[2]}).length;li.value=p;li.append(el('i',null,p),el('span',null,w[0]),el('b',null,w[2]+(ol.id?T('punkte'):'')));ol.append(li)})}
 function leer(){[].forEach.call(arguments,function(i){$(i).textContent=''})}
 function weg(r){var s=(B.status||{})[r.id]||{};if(s.neu&&s.neu!==r.datum)return T('versch',{d:tag(s.neu,{day:'numeric',month:'long'})});if(s.art==='verschoben'&&!s.neu)return T('verschoben');return r.status==='abgesagt'||s.art==='abgesagt'?T('abgesagt'):''}
// Offizielle Streamseiten der Sender: die Uebersicht zeigt am Renntag den laufenden Stream
var STREAM={'ZDF':['ZDF','https://www.zdf.de/wintersport-livestreams-live-tv-100'],'ARD':['ARD Sportschau','https://www.sportschau.de/wintersport'],'BR':['BR','https://www.sportschau.de/wintersport'],'Eurosport':['Eurosport bei Joyn','https://www.joyn.de/live-tv/eurosport1'],'ORF 1':['ORF 1 (AT)','https://on.orf.at/livestreams'],'ORF Sport +':['ORF Sport + (AT)','https://on.orf.at/livestreams'],'SRF zwei':['SRF zwei (CH)','https://www.srf.ch/play/tv/sport-livestreams']};
// Rennnummer (Codex) fuer den FIS-Liveticker, sonst die Uebersicht
var TICKER={'131608':5017,'131609':5018,'131654':5019};
function streams(r){var p=$('streams');p.textContent='';Object.keys(STREAM).forEach(function(s){if(((B.tv||{})[r.id]||[]).indexOf(s)<0)return;var a=el('a','knopf','▶ '+STREAM[s][0]);a.href=STREAM[s][1];a.rel='noopener';a.target='_blank';p.append(a)});var c=TICKER[r.id],t=el('a','knopf ticker','⏱ '+T('ticker'));t.href=c?'https://live.fis-ski.com/al/'+c:'https://www.fis-ski.com/DB/alpine-skiing/live.html';t.rel='noopener';t.target='_blank';p.append(t);$('live').hidden=false}
function sender(r){var s=(B.tv||{})[r.id],b=(B.startnummer||{})[r.id];return (b?' '+T('bib',{n:b.nr}).trim():'')+(s&&s.length?' '+T('live')+s.join(', ')+'.':'')}
// Datum und Uhrzeit einer Meldung, ohne bekannte Uhrzeit nur das Datum
function wann(d){if(!d)return'';var t=new Date(d.length>10?d:d+'T12:00:00Z');if(isNaN(t))return'';var o={day:'numeric',month:'long',timeZone:'Europe/Berlin'},s=t.toLocaleDateString(ORTS[L],o);return ' · '+s+(d.length>10?', '+t.toLocaleTimeString(ORTS[L],{hour:'2-digit',minute:'2-digit',timeZone:'Europe/Berlin'})+T('uhr'):'')}
// Fotos nur beim passenden Rennen: im Rennbericht, wenn das Rennen dazugehoert, sonst unter der Saison mit Ort und Datum
function bild(f){var r=D.rennen.find(function(x){return x.id===f.rennen}),t=T(r.disziplin)+T('in_')+r.ort,g=el('figure'),a=el('a'),i=el('img');a.href='/bilder/'+f.id+'.jpg';a.target='_blank';i.src='/bilder/'+f.id+'-klein.jpg';i.width=f.b;i.height=f.h;i.loading='lazy';i.alt='Emma Aicher, '+t;a.append(i);g.append(a,el('figcaption',null,t+', '+tag(r.datum,{day:'numeric',month:'long',year:'numeric'})+('platz' in r?': '+(r.platz?rang(r.platz):T('aus')):'')));g.append(el('small',null,T('foto')+f.name));return g}
function fotos(){leer('bfotos','sfotos');var im=((B.bericht||{}).rennen)||[],da=F.filter(function(f){return /^[a-z0-9-]+$/.test(f.id)&&f.bis>=heute()&&D.rennen.some(function(r){return r.id===f.rennen})}).sort(function(a,b){return a.datum<b.datum?1:-1}),x=da.filter(function(f){return im.indexOf(f.rennen)>=0}).slice(0,4),y=da.filter(function(f){return im.indexOf(f.rennen)<0}).slice(0,6);x.forEach(function(f){$('bfotos').append(bild(f))});y.forEach(function(f){$('sfotos').append(bild(f))});$('bfotos').hidden=!x.length;$('sfotobox').hidden=!y.length}
function bericht(){
 leer('bpunkte','blinks','ltab','high');var H=B.highlights||[];$('hlb').hidden=!H.length;H.forEach(function(x){if(!/^https:\/\//.test(x.url))return;var t=x[L]||x.de,li=el('li'),a=el('a',null,t[0]);a.href=x.url;a.rel='noopener';li.append(a,el('p',null,t[1]),el('small',null,x.quelle+' · '+tag(x.datum,{day:'numeric',month:'long'})));$('high').append(li)});var b=B.bericht,p=b&&(b.punkte[L]||b.punkte.de);$('bericht').hidden=!p;
 if(p){$('btitel').textContent=T(b.phase==='nach'?'nach':'vor')+b.ort;p.forEach(function(x){var k=el('div');k.append(el('dt',null,x[0]),el('dd',null,x[1]));$('bpunkte').append(k)});
  b.links.forEach(function(x){if(!/^https:\/\//.test(x[2]))return;var li=el('li'),a=el('a',null,x[0]);a.href=x[2];a.rel='noopener';li.append(a,el('small',null,x[1]+wann(x[3])));$('blinks').append(li)});
  $('bstand').textContent=T('bstand')+tag(B.stand.slice(0,10),{day:'numeric',month:'long',year:'numeric'})+'.'}
 var P=B.podest||{},r=D.rennen.filter(function(x){return P[x.id]}).pop();$('letztes').hidden=!r;if(!r)return;
 $('ltitel').textContent=T('letzt')+T(r.disziplin)+T('in_')+r.ort;
 var z=P[r.id].map(function(x,i){return[i+1+'.',x[0],x[1]]});if(!z.some(function(x){return x[1]==='Emma Aicher'})&&'platz' in r)z.push([r.platz?r.platz+'.':'–','Emma Aicher',r.platz?'GER':T('aus')]);
 z.forEach(function(x){var tr=el('tr',x[1]==='Emma Aicher'?'emma':'');x.forEach(function(y){tr.append(el('td',null,y))});$('ltab').append(tr)})}
function zeichnen(){
  if(!D)return;clearInterval(uhr);leer('naechste','saison','wertung','disz','meldungen');
  var h=heute(),liste=D.rennen.filter(function(r){return r.datum>=h&&!('platz' in r)}),komm=liste.filter(function(r){return !weg(r)}),mitW=false;bericht();fotos();
  liste.slice(0,8).forEach(function(r){var li=zeile(r),s=el('span',weg(r)?'rechts weg':'rechts',weg(r)?weg(r):r.zeiten?zeit(r.zeiten[0]):T(r.hinweis||'')),w=weg(r)?null:wetter(r);if(w){mitW=true;var k=el('small',null,w.bild+' '+w.w.min+' / '+w.w.max+' °C');k.title=w.text;k.setAttribute('aria-label',w.text+', '+w.w.min+' / '+w.w.max+' °C');s.append(k)}li.append(s);$('naechste').append(li)});
  $('wquelle').hidden=!mitW;
  D.rennen.filter(function(r){return 'platz' in r}).reverse().forEach(function(r){var li=zeile(r),s=el('span','rechts');s.append(r.platz?el('span','platz'+(r.platz<=3?' podest':''),rang(r.platz)):el('span','aus',T('aus')));li.append(s);$('saison').append(li)});
  wertung($('wertung'),D.wertung.liste);
  $('wstand').textContent=T('stand')+tag(D.wertung.stand,{day:'numeric',month:'long',year:'numeric'});
  (D.disziplinen||[]).forEach(function(x){var k=el('div'),o=el('ol','wertung');k.append(el('h3',null,T(x.name)),o);wertung(o,x.liste);if(!x.liste.some(function(y){return y[0]==='Emma Aicher'}))k.append(el('p','klein',(x.emma.punkte?T('emmaP',{p:x.emma.punkte}):T('emma0'))+(x.emma.rang?' ('+rang(x.emma.rang)+')':'')));$('disz').append(k)});
  document.querySelector('.diszh').hidden=!(D.disziplinen||[]).length;
  D.news.forEach(function(n){if(!/^https:\/\//.test(n.url))return;var li=el('li'),a=el('a',null,n.titel);a.href=n.url;a.rel='noopener';li.append(a,el('small',null,n.quelle+wann(n.datum)));$('meldungen').append(li)});
  $('stand').textContent=T('akt')+new Date(D.stand).toLocaleString(ORTS[L],{day:'2-digit',month:'2-digit',year:'numeric',hour:'2-digit',minute:'2-digit',timeZone:'Europe/Berlin'})+T('uhr')+T('zeitz')+'.';
  var gez=null;
  function wbox(n){if(gez===n.id)return;gez=n.id;streams(n);var k=$('wetter'),w=wetter(n);k.textContent='';k.hidden=!w;if(!w)return;var b=el('span','bild',w.bild);b.setAttribute('aria-hidden','true');
   k.append(b,el('span',null,T('wtag')+': '),el('b',null,w.text+', '+w.w.min+' / '+w.w.max+' °C'));var t=[];if(w.w.schnee)t.push(T('schnee',{s:w.w.schnee}));if(w.w.nass!=null)t.push(T('nass',{n:w.w.nass}));if(w.w.wind>=30)t.push(T('boeen',{w:w.w.wind}));
   var s=el('small',null,t.join(' · '));if(BERGFEX[n.ort]){var a=el('a',null,T('bf'));a.href=BERGFEX[n.ort];a.rel='noopener';s.append(t.length?' · ':'',a)}k.append(s)}
  function tick(){
   var jetzt=Date.now(),n=komm.find(function(r){return r.zeiten?berlin(r.datum,r.zeiten[r.zeiten.length-1]).getTime()+54e5>jetzt:r.datum>=heute()});
   if(!n){$('wann').textContent=T('ende');$('uhr').hidden=true;$('wetter').hidden=true;$('live').hidden=true;$('hinweis').textContent='';return}
   wbox(n);
   $('wann').textContent=T(n.disziplin)+T('in_')+n.ort+', '+tag(n.datum,{weekday:'long',day:'numeric',month:'long'})+(n.zeiten?', '+zeit(n.zeiten[0]):'');
   var z2=n.zeiten&&n.zeiten[1]?T('lauf2',{z:n.zeiten[1]}):'',r=Math.floor((berlin(n.datum,n.zeiten?n.zeiten[0]:'00:00')-jetzt)/1000);
   if(r<=0){$('uhr').hidden=true;$('hinweis').textContent=T('heute')+' '+z2+sender(n);return}
   $('uhr').hidden=false;var t=Math.floor(r/86400);$('t').textContent=t;$('t').nextSibling.textContent=T(t===1?'tag':'tage');$('h').textContent=Math.floor(r%86400/3600);$('m').textContent=Math.floor(r%3600/60);$('s').textContent=r%60;
   $('hinweis').textContent=(n.zeiten?z2+'Gemma, Emma!':T('offen'))+sender(n);
  }
  tick();uhr=setInterval(tick,1000);
 }
 // Sprache: eigene Wahl, sonst Browsersprache
 document.querySelectorAll('[data-i]').forEach(function(e){DE[e.dataset.i]=e.textContent});
 function sprache(l){L=l;document.documentElement.lang=l;document.querySelectorAll('[data-i]').forEach(function(e){if(D&&e.id==='wann')return;e.textContent=l==='de'?DE[e.dataset.i]:TEXTE[l][e.dataset.i]||DE[e.dataset.i]});document.querySelectorAll('[data-lang]').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.lang===l)});zeichnen()}
 document.querySelectorAll('[data-lang]').forEach(function(b){b.addEventListener('click',function(){merk('sprache',b.dataset.lang);sprache(b.dataset.lang)})});
 var q=new URLSearchParams(location.search),wahl=q.get('lang')||merk('sprache')||(navigator.language||'de').slice(0,2).toLowerCase();
 sprache(TEXTE[wahl]?wahl:'en');
 function laden(){return fetch('daten.json?'+Math.floor(Date.now()/6e5)).then(function(a){if(!a.ok)throw 0;return a.json()}).then(function(d){D=d;zeichnen();return fetch('berichte.json?'+Math.floor(Date.now()/6e5)).then(function(a){return a.json()}).then(function(b){B=b;zeichnen();return fetch('/bilder/liste.json',{cache:'no-cache'}).then(function(a){return a.json()}).then(function(f){F=f;fotos()})}).catch(function(){})})}
 laden().catch(function(){$('wann').textContent=T('fehler')});
 setInterval(function(){if(!document.hidden)laden().catch(function(){})},6e5);
 // App
 var app=matchMedia('(display-mode: standalone)').matches||navigator.standalone===true,frage=null;
 if(app)$('app').hidden=true;
 addEventListener('beforeinstallprompt',function(e){e.preventDefault();frage=e;$('installieren').hidden=false});
 $('installieren').addEventListener('click',function(){if(frage){frage.prompt();frage=null;this.hidden=true}});
 addEventListener('appinstalled',function(){$('installieren').hidden=true});
 if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(function(){});
 // Zaehler ohne Cookies und ohne IP. Eigene Besuche ausnehmen: ?ich=1 (wieder zaehlen: ?ich=0)
 try{
  if(q.get('ich')==='1')merk('ich','1');if(q.get('ich')==='0')merk('ich',null);
  if(location.hostname==='emma.bdkng.de'&&!merk('ich')&&navigator.doNotTrack!=='1'){
   var ref='';try{ref=document.referrer?new URL(document.referrer).hostname:''}catch(e){}
   var br=Math.min(screen.width,screen.height);
   navigator.sendBeacon('/z',new Blob([JSON.stringify({s:location.pathname,n:ref===location.hostname?0:1,r:q.get('von')||ref,l:L,g:br<600?'Handy':(navigator.maxTouchPoints>1&&br<1100?'Tablet':'Computer'),a:app?1:0})],{type:'application/json'}));
  }}catch(e){}
})();
