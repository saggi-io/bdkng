// Fotoplakat: läuft nur auf dem Gerät. Das Foto wird ganz und unverändert gezeigt, Text steht nur im Rahmen.
(function(){'use strict';
var $=function(i){return document.getElementById(i)},c=$('c'),x=c.getContext('2d'),foto=null,datei=null,karten=[],k=null,farbe='gelb',format='beitrag';
var FOLGEN={id:'folgen',typ:'folgen'},WUNSCH=new URLSearchParams(location.search).get('k');if(WUNSCH==='folgen')format='story';
var F={gelb:{g:'#FFE500',t:'#071231',a:'#0B4DA2',n1:'#071231',n2:'#C81E33',z:'#071231',zt:'#FFE500'},blau:{g:'#071231',t:'#fff',a:'#FFE500',n1:'#fff',n2:'#FFE500',z:'#FFE500',zt:'#071231'},weiss:{g:'#fff',t:'#071231',a:'#0B4DA2',n1:'#071231',n2:'#0B4DA2',z:'#FFE500',zt:'#071231'}};
var TAGE=['Sonntag','Montag','Dienstag','Mittwoch','Donnerstag','Freitag','Samstag'],MON=['Januar','Februar','März','April','Mai','Juni','Juli','August','September','Oktober','November','Dezember'];
function tag(d){var t=new Date(d+'T12:00:00');return TAGE[t.getDay()]+', '+t.getDate()+'. '+MON[t.getMonth()]}
function kurz(d){return tag(d).split(', ')[1]}
function merk(n,w){try{if(w===undefined)return localStorage.getItem('plakat-'+n)||'';localStorage.setItem('plakat-'+n,w)}catch(e){return''}}
// Fotospeicher im Browser
function db(f){return new Promise(function(ja,nein){try{var o=indexedDB.open('gemma-plakat',1);o.onupgradeneeded=function(){o.result.createObjectStore('foto')};o.onerror=nein;o.onsuccess=function(){var t=o.result.transaction('foto','readwrite'),r=f(t.objectStore('foto'));t.oncomplete=function(){ja(r.result)};t.onerror=nein}}catch(e){nein(e)}})}
function meld(t){$('meldung').textContent=t||''}
function nachweis(){var n=$('name').value.trim(),q=$('quelle').value.trim();return n+(n&&q?' / ':'')+q}
function name(k){if(!k)return'Eigener Text';if(k.typ==='folgen')return'Folgt uns! (WhatsApp-Status)';var a=k.typ==='ankuendigung'?(k.vorab?'Morgen Rennen':'Renntag'):k.typ==='startnummer'?'Startnummer '+k.nr:k.typ==='ergebnis'?(k.zwischen?'Zwischenstand':'Ergebnis'):k.typ==='abgesagt'?'Abgesagt':'Verschoben';return a+': '+k.disziplin+' '+k.ort+', '+kurz(k.datum)}
// Inhalt der Karte: band, titel, zeilen
function inhalt(){
 if(!k)return{band:'',titel:$('t1').value.trim()||'Hopp, Emma!',unter:$('t2').value.trim(),zeilen:[]};
 if(k.typ==='folgen')return{band:'Folgt uns!',titel:'Fancommunity',unter:'für Emma Aicher',zeilen:[['','Instagram','gemmaemma.fan'],['','TikTok','gemmaemma.fan'],['','Facebook','GEMMA EMMA!']]};
 var o={band:tag(k.datum),titel:k.disziplin,unter:'in '+k.ort,zeilen:[]},z=k.zeiten||[];
 if(k.typ==='ergebnis'){if(k.zwischen)o.band='Zwischenstand nach Lauf 1';
  o.zeilen=(k.podest||[]).map(function(p,i){return[i+1+'.',p[0],p[1]]});
  if(k.ausfall)o.zeilen.push(['–','Emma Aicher','Ausfall']);else if(!o.zeilen.some(function(p){return p[1]==='Emma Aicher'}))o.zeilen.push([k.platz+'.','Emma Aicher','GER'])}
 else if(k.typ==='startnummer')o.zeilen=[['','Emmas BIB (Startnummer)',String(k.nr)]].concat(z[0]?[['','Start',z[0]+' Uhr']]:[]);
 else if(k.typ==='abgesagt')o.band='Abgesagt';
 else if(k.typ==='verschoben'){o.band='Verschoben';o.zeilen=[['','Neuer Termin',k.neu?kurz(k.neu):'folgt']]}
 else{o.band=(k.vorab?'Morgen, '+kurz(k.datum):tag(k.datum));o.zeilen=z.map(function(t,i){return['',z.length>1?i+1+'. Durchgang':'Start',t+' Uhr']});if(k.nr)o.zeilen.push(['','Emmas BIB (Startnummer)',String(k.nr)])}
 return o}
function schrift(s,g,kursiv){x.font=(kursiv?'italic ':'')+s+' '+g+'px K'}
function passend(t,s,g,b,kursiv){schrift(s,g,kursiv);while(x.measureText(t).width>b&&g>18){g-=2;schrift(s,g,kursiv)}return g}
function male(){
 var f=F[farbe],B=1080,H=format==='story'?1920:1350,oben=format==='story'?230:0,unten=format==='story'?250:0;c.width=B;c.height=H;x.fillStyle=f.g;x.fillRect(0,0,B,H);x.textBaseline='alphabetic';x.textAlign='left';
 var o=inhalt(),n=o.zeilen.length,ue=!!o.unter;
 // Name oben
 var g=passend('GEMMA EMMA!',900,150,B-88,true),y=oben+36+g*.78;x.fillStyle=f.n1;x.fillText('GEMMA ',44,y);var w=x.measureText('GEMMA ').width;x.fillStyle=f.n2;x.fillText('EMMA!',44+w,y);
 var fy=y+34,platz=(H-unten)-fy-40-92-(ue&&!k?168:96)-n*62-124,v=foto?foto.naturalWidth/foto.naturalHeight:1.5;
 // Ganzes Foto, nie beschnitten und nie verdeckt
 var fb=B,fh=fb/v;if(fh>platz){fh=platz;fb=fh*v}var fx=(B-fb)/2;
 if(foto)x.drawImage(foto,fx,fy,fb,fh);else{x.fillStyle='#8FB9D3';x.fillRect(fx,fy,fb,fh);x.fillStyle='#071231';schrift(600,44);x.textAlign='center';x.fillText('Hier kommt dein Foto hin',B/2,fy+fh/2);x.textAlign='left'}
 y=fy+fh+30;schrift(400,23);x.fillStyle=f.t;x.textAlign='right';x.fillText('Foto: '+(nachweis()||'Nachweis fehlt'),B-44,y);x.textAlign='left';
 // Freie Höhe gleichmäßig verteilen
 var luft=Math.max(0,Math.min(60,(platz-fh)/3));y+=20+luft;
 if(o.band){g=passend(o.band,900,46,700,true);w=x.measureText(o.band).width;x.fillStyle='#C81E33';x.beginPath();x.moveTo(0,y);x.lineTo(w+108,y);x.lineTo(w+84,y+72);x.lineTo(0,y+72);x.fill();x.fillStyle='#fff';x.fillText(o.band,44,y+52)}
 y+=92;
 passend(k?o.titel+' '+o.unter:o.titel,900,84,B-88,true);x.fillStyle=f.t;y+=76;x.fillText(o.titel,44,y);
 if(ue){x.fillStyle=f.a;if(k)x.fillText(o.unter,44+x.measureText(o.titel+' ').width,y);else{passend(o.unter,600,46,B-88);y+=72;x.fillText(o.unter,44,y)}}
 y+=20+luft/2;
 o.zeilen.forEach(function(r){var e=r[1].indexOf('Emma')===0;if(e){x.fillStyle=f.z;x.fillRect(28,y,B-56,60)}x.fillStyle=e?f.zt:f.t;schrift(900,42,true);if(r[0])x.fillText(r[0],50,y+44);x.textAlign='right';passend(r[2],900,42,300,true);x.fillText(r[2],B-50,y+44);x.textAlign='left';passend(r[1],600,40,640);x.fillText(r[1],r[0]?142:50,y+44);y+=62});
 // Fuß
 y=H-unten-38;schrift(600,38);x.fillStyle=f.a;x.fillText('emma.bdkng.de',44,y);
 x.save();x.translate(B-206,y-18);x.rotate(-.06);x.fillStyle='#fff';x.fillRect(-160,-38,320,76);x.strokeStyle='#C81E33';x.lineWidth=5;x.strokeRect(-160,-38,320,76);x.fillStyle='#C81E33';x.textAlign='center';schrift(900,31,true);x.fillText('VON FANS FÜR FANS',0,-4);schrift(400,21);x.fillText('inoffizielle Fancommunity',0,24);x.restore();x.textAlign='left';
 $('teilen').disabled=$('laden').disabled=!foto}
function text(){
 var t='',ht='#redbull #gemmaemma #emmaaicher #skiweltcup',z=(k&&k.zeiten)||[];
 if(!k)t=[$('t1').value.trim()||'Hopp, Emma!',$('t2').value.trim()].filter(Boolean).join('\n\n');
 else if(k.typ==='folgen'){$('text').value='Ich habe eine Fancommunity für Emma Aicher gestartet! ⛷️💛 Folgt uns und schickt es gern an Ski-Fans weiter:\n\nhttps://www.instagram.com/gemmaemma.fan/\nhttps://www.tiktok.com/@gemmaemma.fan\nhttps://www.facebook.com/61597891839924\n\nFoto: '+(nachweis()||'…')+' #redbull';return}
 else{var wo=k.disziplin+' in '+k.ort;ht+=' #'+k.ort.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g,'');
  if(k.typ==='ergebnis'){t=k.ausfall?(k.zwischen?'Schade: Emma ist im 1. Lauf ausgeschieden. ':'Diesmal hat es nicht sein sollen: Emma ist ausgeschieden. ')+wo+'.\n\nKopf hoch, Emma!':(k.zwischen?'Zwischenstand nach dem 1. Lauf: ':'')+'Platz '+k.platz+' für Emma! '+wo+'.';}
  else if(k.typ==='startnummer')t='Emma startet mit der Nummer '+k.nr+'! 🎿\n\n'+wo+(z[0]?', '+kurz(k.datum)+' um '+z[0]+' Uhr':'')+'.';
  else if(k.typ==='abgesagt')t='Leider abgesagt: '+wo+'.';
  else if(k.typ==='verschoben')t='Neuer Termin: '+wo+(k.neu?' ist jetzt am '+tag(k.neu)+'.':' ist verschoben.');
  else t=(k.vorab?'Morgen':'Heute')+' ist Renntag! 🎿\n\n'+wo+(z.length?', Start um '+z[0]+' Uhr':'')+'.\n\nlet’s have some fuuuuuuun!'}
 $('text').value=t+'\n\nAlles zum Rennen: https://emma.bdkng.de\n\nFoto: '+(nachweis()||'…')+'\n\n'+ht}
function neu(){$('eigen').hidden=!!k;male();text()}
function info(){var p=$('fotoinfo');p.className='klein';if(!datei){p.textContent='Einmal wählen, dann merkt sich dieses Gerät das Foto.';return}
 var ab=new Date(+merk('seit')||Date.now()),bis=new Date(ab);bis.setMonth(bis.getMonth()+6);var d=function(t){return t.toLocaleDateString('de-DE')};$('dateitext').textContent='Anderes Foto auswählen';
 if(bis<new Date()){p.className='klein alt';p.textContent='Die 6 Monate sind seit '+d(bis)+' vorbei. Bitte das Foto neu herunterladen.'}else p.textContent='Gemerkt. Nutzbar bis '+d(bis)+', dann neu herunterladen.'}
function nimm(b,sichern){return new Promise(function(ja){var i=new Image(),l=new FileReader();i.onload=function(){foto=i;datei=b;if(sichern){merk('seit',String(b.lastModified||Date.now()));db(function(s){return s.put(b,'aktuell')}).catch(function(){meld('Das Foto konnte nicht gemerkt werden, geht aber für jetzt.')})}info();male();ja()};i.onerror=function(){meld('Dieses Foto lässt sich nicht öffnen. Bitte JPG nehmen.');ja()};l.onload=function(){i.src=l.result};l.onerror=i.onerror;l.readAsDataURL(b)})}
function wahl(id,liste,start,f){Object.keys(liste).forEach(function(s){var b=document.createElement('button');b.type='button';b.textContent=liste[s];b.setAttribute('aria-pressed',s===start);b.onclick=function(){$(id).querySelectorAll('button').forEach(function(a){a.setAttribute('aria-pressed',a===b)});f(s);male()};$(id).append(b)})}
function alsDatei(){return new Promise(function(ja){c.toBlob(function(b){ja(new File([b],'gemma-emma-'+(k?k.id:'plakat')+(format==='story'?'-story':'')+'.jpg',{type:'image/jpeg'}))},'image/jpeg',.93)})}
function speichern(f){var a=document.createElement('a');a.href=URL.createObjectURL(f);a.download=f.name;a.click();setTimeout(function(){URL.revokeObjectURL(a.href)},9e3)}
function kopieren(){return navigator.clipboard?navigator.clipboard.writeText($('text').value).then(function(){return true},function(){return false}):Promise.resolve(false)}
function pruef(){if($('name').value.trim())return true;meld('Bitte zuerst den Namen des Fotografen eintragen.');$('name').focus();return false}
var fertig=null;
$('datei').onchange=function(){if(this.files[0]){meld();nimm(this.files[0],true)}};
$('name').oninput=function(){merk('name',this.value);male();text()};$('quelle').oninput=function(){merk('quelle',this.value);male();text()};
$('t1').oninput=$('t2').oninput=neu;
$('karte').onchange=function(){k=karten[this.value]||null;neu()};
$('teilen').onclick=function(){if(!pruef())return;var kp=kopieren();alsDatei().then(function(f){
 if(navigator.canShare&&navigator.canShare({files:[f]}))return navigator.share({files:[f]}).then(function(){return kp}).then(function(o){meld(o?'Der Text ist kopiert, einfach einfügen.':'Den Text bitte unten kopieren.')},function(e){if(e.name!=='AbortError'){speichern(f);meld('Teilen ging nicht, das Plakat ist gespeichert.')}});
 speichern(f);return kp.then(function(o){meld('Plakat gespeichert'+(o?', Text kopiert.':'.'))})})};
// iPhone und iPad: Webseiten dürfen nicht direkt in die Fotos schreiben, das geht nur über „Bild sichern“ im Teilen-Menü
var apfel=/iPhone|iPad|iPod/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
if(apfel){$('laden').textContent='In Fotos sichern';$('fotohilfe').hidden=false}
$('laden').onclick=function(){if(!pruef())return;meld();alsDatei().then(function(f){
 if(apfel&&navigator.canShare&&navigator.canShare({files:[f]}))return navigator.share({files:[f]}).then(function(){meld('Fertig. Mit „Bild sichern“ liegt das Plakat in deinen Fotos.')},function(e){if(e.name!=='AbortError'){speichern(f);meld('Das ging nicht, das Plakat liegt jetzt unter „Dateien“.')}});
 speichern(f);meld('Plakat gespeichert.')})};
$('kopie').onclick=function(){kopieren().then(function(o){if(!o)$('text').select();meld(o?'Text kopiert.':'Text ist markiert, bitte kopieren.')})};
$('name').value=merk('name');$('quelle').value=merk('quelle')||'Red Bull Content Pool';farbe=F[merk('farbe')]?merk('farbe'):'gelb';
wahl('farben',{gelb:'Gelb',blau:'Blau',weiss:'Weiß'},farbe,function(s){farbe=s;merk('farbe',s)});wahl('formate',{beitrag:'Beitrag',story:'Story'},format,function(s){format=s});
info();
Promise.all([fetch('karten/liste.json',{cache:'no-store'}).then(function(r){return r.json()}).catch(function(){meld('Die Rennen konnten nicht geladen werden.');return[]}),db(function(s){return s.get('aktuell')}).catch(function(){return null}),document.fonts.load('italic 900 40px K'),document.fonts.load('600 40px K'),document.fonts.load('400 40px K')]).then(function(a){
 karten=a[0].concat(FOLGEN);var s=$('karte'),w=WUNSCH,i=karten.findIndex(function(y){return y.id===w});
 if(w&&i<0)meld('Dieser Beitrag ist noch nicht da. Bitte in ein paar Minuten neu laden.');
 karten.forEach(function(y,n){s.add(new Option(name(y),n))});s.add(new Option('Eigener Text','eigen'));if(i<0)i=0;k=karten[i]||null;s.value=k?i:'eigen';neu();if(a[1])return nimm(a[1])})
})();
