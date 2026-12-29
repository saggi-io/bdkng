// Eingebettetes Foto aus dem Red Bull Content Pool: jeden Tag das nächste aus einbettung.json, geladen wird erst nach Klick
(function(){'use strict';
var probe=new URLSearchParams(location.search).get('foto')==='probe';
fetch('einbettung.json',{cache:'no-cache'}).then(function(a){return a.json()}).then(function(d){
 var l=(d.fotos||[]).filter(function(i){return /^[a-f0-9]{24}$/.test(i)});if(!l.length||!(d.frei||probe))return;
 var id=l[Math.floor(Date.now()/864e5)%l.length];document.getElementById('emmafoto').hidden=false;
 document.getElementById('fotoladen').onclick=function(){var b=document.getElementById('fotobox'),f=document.createElement('iframe');f.src='https://www.redbullcontentpool.com/embed/photos/'+id+'?mode=light';f.title=document.querySelector('#emmafoto h2').textContent+' – Red Bull Content Pool';f.referrerPolicy='strict-origin-when-cross-origin';f.allowFullscreen=true;b.textContent='';b.className='fotobox da';b.append(f)}
}).catch(function(){})})();
