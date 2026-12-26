(function(){
 'use strict';
 var LAND={AUT:'Österreich',SUI:'Schweiz',GER:'Deutschland',ITA:'Italien',FRA:'Frankreich',USA:'USA',CAN:'Kanada',FIN:'Finnland',SVK:'Slowakei',SLO:'Slowenien',AND:'Andorra',NOR:'Norwegen',SWE:'Schweden'};
 var $=function(i){return document.getElementById(i)};
 function el(t,k,x){var e=document.createElement(t);if(k)e.className=k;if(x!=null)e.textContent=x;return e}
 // Zonenversatz fuer Berlin, damit der Countdown ueberall stimmt
 function berlin(d,z){var u=new Date(d+'T'+z+':00Z');var b=new Date(u.toLocaleString('en-US',{timeZone:'Europe/Berlin'}));var o=new Date(u.toLocaleString('en-US',{timeZone:'UTC'}));return new Date(u.getTime()-(b-o))}
 function tag(d,opt){return new Date(d+'T12:00:00Z').toLocaleDateString('de-DE',opt||{weekday:'short',day:'2-digit',month:'2-digit'})}
 function heute(){return new Date().toLocaleDateString('sv-SE',{timeZone:'Europe/Berlin'})}
 function zeile(r){var li=el('li'),t=el('time',null,tag(r.datum));t.dateTime=r.datum;li.append(t);var m=el('span');m.append(el('strong',null,r.disziplin+' in '+r.ort),el('small',null,LAND[r.land]||r.land));li.append(m);return li}
 fetch('daten.json?'+Math.floor(Date.now()/6e5)).then(function(a){if(!a.ok)throw 0;return a.json()}).then(function(d){
  var h=heute(),komm=d.rennen.filter(function(r){return r.datum>=h&&r.status!=='abgesagt'&&!('platz' in r)});
  komm.slice(0,8).forEach(function(r){var li=zeile(r);li.append(el('span','rechts',r.zeiten?r.zeiten[0]+' Uhr':(r.hinweis||'')));$('naechste').append(li)});
  d.rennen.filter(function(r){return 'platz' in r}).reverse().forEach(function(r){var li=zeile(r),s=el('span','rechts');s.append(r.platz?el('span','platz'+(r.platz<=3?' podest':''),r.platz+'.'):el('span','aus','Ausfall'));li.append(s);$('saison').append(li)});
  d.wertung.liste.forEach(function(w){var li=el('li',w[0]==='Emma Aicher'?'emma':'');li.append(el('span',null,w[0]),el('b',null,w[2]+' Punkte'));$('wertung').append(li)});
  $('wstand').textContent='Stand: '+tag(d.wertung.stand,{day:'numeric',month:'long',year:'numeric'});
  d.news.forEach(function(n){var li=el('li'),a=el('a',null,n.titel);if(!/^https:\/\//.test(n.url))return;a.href=n.url;a.rel='noopener';li.append(a,el('small',null,n.quelle+' · '+new Date(n.datum).toLocaleDateString('de-DE',{day:'numeric',month:'long',timeZone:'Europe/Berlin'})));$('meldungen').append(li)});
  $('stand').textContent='Aktualisiert: '+new Date(d.stand).toLocaleString('de-DE',{day:'2-digit',month:'2-digit',year:'numeric',hour:'2-digit',minute:'2-digit',timeZone:'Europe/Berlin'})+' Uhr.';
  function tick(){
   var jetzt=Date.now(),n=komm.find(function(r){return r.zeiten?berlin(r.datum,r.zeiten[r.zeiten.length-1]).getTime()+54e5>jetzt:r.datum>=heute()});
   if(!n){$('wann').textContent='Die Weltcup-Saison ist vorbei. Bis zum nächsten Winter!';$('uhr').hidden=true;$('hinweis').textContent='';return}
   $('wann').textContent=n.disziplin+' in '+n.ort+', '+tag(n.datum,{weekday:'long',day:'numeric',month:'long'})+(n.zeiten?', '+n.zeiten[0]+' Uhr':'');
   var ziel=n.zeiten?berlin(n.datum,n.zeiten[0]):berlin(n.datum,'00:00'),r=Math.floor((ziel-jetzt)/1000);
   if(r<=0){$('uhr').hidden=true;$('hinweis').textContent=n.zeiten?'Heute ist Renntag!'+(n.zeiten[1]?' 2. Durchgang um '+n.zeiten[1]+' Uhr.':''):'Heute ist Renntag!';return}
   $('uhr').hidden=false;$('t').textContent=Math.floor(r/86400);$('t').nextSibling.textContent=Math.floor(r/86400)===1?'Tag':'Tage';$('h').textContent=Math.floor(r%86400/3600);$('m').textContent=Math.floor(r%3600/60);$('s').textContent=r%60;
   $('hinweis').textContent=n.zeiten?(n.zeiten[1]?'2. Durchgang um '+n.zeiten[1]+' Uhr. ':'')+'Gemma, Emma!':'Die genaue Startzeit steht noch nicht fest, gezählt wird bis zum Renntag.';
  }
  tick();setInterval(tick,1000);
 }).catch(function(){$('wann').textContent='Die Daten laden gerade nicht. Bitte versuch es später noch einmal.'});
})();
