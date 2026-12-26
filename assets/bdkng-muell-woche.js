(function(){
var box=document.getElementById('muellWoche');if(!box)return;
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function iso(d){return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2)}
var WT=['So','Mo','Di','Mi','Do','Fr','Sa'],IC={Rest:'⚫',Bio:'🟤',Papier:'🔵','Gelber-Sack':'🟡',SA:'⚠️'};
fetch('/data/muell.json',{cache:'no-cache'}).then(function(r){return r.json()}).then(function(d){
 var ots=Object.keys(d.ortsteil||d.ortsteile),O=d.ortsteile||d.ortsteil,cur='Kernstadt';
 try{cur=localStorage.getItem('bdkng-ot')||cur}catch(e){}
 if(ots.indexOf(cur)<0)cur=ots[0];
 var form=document.querySelector('#abfallkalender form'),year=form&&form.querySelector('[name="jahr"]'),district=form&&form.querySelector('[name="ot"]');
 var result=document.getElementById('jahrVorschau'),link=document.getElementById('resoDirekt');
 function plan(){
  if(!year||!district||!result)return;
  var o=district.value,y=year.value,all=o==='Alle',days={},count=0,mon=['Januar','Februar','März','April','Mai','Juni','Juli','August','September','Oktober','November','Dezember'];
  if(!d.jahreskalender[y])return;
  var url=d.jahreskalender[y].replace('ot=Alle','ot='+encodeURIComponent(o));
  link.href=url;link.textContent='RESO-Original für '+(all?'alle Ortsteile':o)+' '+y+' öffnen ↗';link.hidden=false;
  (all?ots:[o]).forEach(function(ot){Object.keys(O[ot]||{}).forEach(function(a){O[ot][a].forEach(function(dt){
   if(dt.slice(0,4)!==y)return;
   count++;var parts=days[dt]||(days[dt]={});(parts[a]||(parts[a]=[])).push(ot);
  })})});
  var dates=Object.keys(days).sort();
  result.innerHTML='<h3>'+esc(all?'Alle Ortsteile':o)+' · '+esc(y)+'</h3><p>'+count+' Abfuhrtermine · Monat aufklappen, um die Tage zu sehen.</p>'+
    mon.map(function(m,i){
     var list=dates.filter(function(dt){return +dt.slice(5,7)===i+1});
     return !list.length?'':'<details class="mw-month" style="padding:.45em 0;border-top:1px solid #b7c7bd"><summary style="cursor:pointer;font-weight:bold">'+m+' '+y+'</summary><ul class="mw-list">'+list.map(function(dt){
       var day=new Date(dt+'T12:00:00'),info=Object.keys(days[dt]).map(function(a){return (IC[a]||'•')+' '+esc(d.arten[a]||a)+(all?' – '+esc(days[dt][a].join(', ')):'')});
       return '<li><strong>'+WT[day.getDay()]+', '+dt.slice(8)+'.'+dt.slice(5,7)+'.</strong> '+info.join(' · ')+'</li>';
     }).join('')+'</ul></details>'
    }).join('');
 }
 function change(o){
   if(o==='Alle'){plan();return}
   if(ots.indexOf(o)<0)return;
   cur=o;try{localStorage.setItem('bdkng-ot',o)}catch(e){}
   draw();plan();
 }
 if(form){
  var param=new URLSearchParams(location.search);
  if(ots.indexOf(param.get('ot'))>=0)cur=param.get('ot');
  if(Object.keys(d.jahreskalender||{}).indexOf(param.get('jahr'))>=0)year.value=param.get('jahr');
  district.addEventListener('change',function(){change(district.value)});
  year.addEventListener('change',plan);
  form.addEventListener('submit',function(e){e.preventDefault();plan();result.querySelector('details')?.setAttribute('open','');result.focus();result.scrollIntoView({block:'center'})});
  form.removeAttribute('target');
  form.querySelector('button').textContent='Jahreskalender anzeigen';
 }
 function woche(o,start){var out=[];for(var i=0;i<7;i++){var dt=new Date(start.getTime()+i*864e5),k=iso(dt),arts=[];
   Object.keys(O[o]).forEach(function(a){if((O[o][a]||[]).indexOf(k)>=0)arts.push((IC[a]||'•')+' '+esc(d.arten[a]||a))});
   if(arts.length)out.push('<li><strong>'+WT[dt.getDay()]+', '+('0'+dt.getDate()).slice(-2)+'.'+('0'+(dt.getMonth()+1)).slice(-2)+'.</strong> '+arts.join(', ')+'</li>')}
  if(out.length)return '<ul class="mw-list">'+out.join('')+'</ul>';
  // nichts im gewählten Ortsteil: zeigen, was in den anderen Ortsteilen abgeholt wird
  var andere={};for(var j=0;j<7;j++){var dt2=new Date(start.getTime()+j*864e5),k2=iso(dt2);ots.forEach(function(x){if(x===o)return;Object.keys(O[x]).forEach(function(a){if((O[x][a]||[]).indexOf(k2)>=0){var key=k2+'|'+a;(andere[key]=andere[key]||{dt:dt2,a:a,o:[]}).o.push(x)}})})}
  var L=Object.keys(andere).sort().map(function(k){var z=andere[k];return '<li><strong>'+WT[z.dt.getDay()]+', '+('0'+z.dt.getDate()).slice(-2)+'.'+('0'+(z.dt.getMonth()+1)).slice(-2)+'.</strong> '+(IC[z.a]||'•')+' '+esc(d.arten[z.a]||z.a)+' – '+esc(z.o.join(', '))+'</li>'});
  return '<p class="mw-none">In '+esc(o)+' ist keine Abholung.</p>'+(L.length?'<p class="form-note">In anderen Ortsteilen:</p><ul class="mw-list">'+L.join('')+'</ul>':'<p class="form-note">Auch in den anderen Ortsteilen ist keine Abholung.</p>')}
 function draw(){var sel='<label class="mw-sel"><span>Ortsteil</span><select id="mwOt">'+ots.map(function(o){return '<option'+(o===cur?' selected':'')+'>'+esc(o)+'</option>'}).join('')+'</select></label>';var n=new Date();n.setHours(12,0,0,0);var wd=(n.getDay()+6)%7,mo=new Date(n.getTime()-wd*864e5),mo2=new Date(mo.getTime()+7*864e5);
  function bis(s){var e=new Date(s.getTime()+6*864e5);return ('0'+s.getDate()).slice(-2)+'.'+('0'+(s.getMonth()+1)).slice(-2)+'.–'+('0'+e.getDate()).slice(-2)+'.'+('0'+(e.getMonth()+1)).slice(-2)+'.'}
  var sl=cur.toLowerCase().replace(/ä/g,'ae').replace(/ö/g,'oe').replace(/ü/g,'ue').replace(/ß/g,'ss').replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,''),kal='/kalender/muell-'+sl+'.ics';
  var formOt=document.querySelector('#abfallkalender select[name="ot"]');
  if(formOt)formOt.value=cur;
  var jahre=Object.keys(d.jahreskalender||{}).sort().reverse().map(function(y){
   var url=d.jahreskalender[y].replace('ot=Alle','ot='+encodeURIComponent(cur));
   return '<a class="text-link" target="_blank" rel="noopener" href="'+esc(url)+'">'+esc(y)+' ↗</a>';
  });
  var kalenderLinks=jahre.length?'<p>RESO-Jahresplan für '+esc(cur)+': '+jahre.join(' · ')+'</p>':'';
  box.innerHTML='<h2>🗓️ Abfuhr in dieser und der nächsten Woche</h2>'+sel+'<h3>Diese Woche in '+esc(cur)+' ('+bis(mo)+')</h3>'+woche(cur,mo)+'<h3>Nächste Woche in '+esc(cur)+' ('+bis(mo2)+')</h3>'+woche(cur,mo2)+kalenderLinks+'<div class="kal-dl"><p><strong>📥 Müllkalender '+esc(cur)+' in deinen Kalender</strong><br>Alle Abfuhrtermine, mit Erinnerung am Vorabend um 18 Uhr.</p><a class="btn" data-kalender="Müllkalender '+esc(cur)+'" href="webcal://bdkng.de'+kal+'">Kalender abonnieren</a> <a class="text-link" href="'+kal+'" download>Als Datei herunterladen (.ics)</a></div>'+'<p class="form-note">'+esc(d.hinweis||'')+' Quelle: <a href="'+esc(d.url)+'" target="_blank" rel="noopener">'+esc(d.quelle)+'</a>, Stand '+esc(d.stand.slice(8)+'.'+d.stand.slice(5,7)+'.'+d.stand.slice(0,4))+'.</p>';
  box.hidden=false;document.getElementById('mwOt').addEventListener('change',function(e){change(e.target.value);document.getElementById('mwOt').focus()})}
 draw();plan();
}).catch(function(){box.hidden=false;box.innerHTML='<p>Die Abfuhrdaten konnten nicht geladen werden. <a href="#abfallkalender">Zum RESO-Jahreskalender</a></p>'});
})();
