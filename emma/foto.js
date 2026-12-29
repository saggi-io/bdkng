// Fotos aus dem Red Bull Content Pool, nur per Einbettung. Geladen wird erst nach einmaliger Zustimmung, gewechselt wird von Hand: Red Bull zeigt in jeder neu geladenen Einbettung seine Cookie-Abfrage.
(function(){'use strict';
var $=function(i){return document.getElementById(i)},l=[],n=0,uhr=0,stopp=true,box=$('fotobox');
function merk(w){try{if(w===undefined)return localStorage.getItem('fotos');if(w)localStorage.setItem('fotos',w);else localStorage.removeItem('fotos')}catch(e){return null}}
function weiter(){clearTimeout(uhr);if(!stopp&&l.length>1)uhr=setTimeout(function(){if(document.hidden)weiter();else zeig(n+1)},9000)}
function zeig(i){n=(i+l.length)%l.length;clearTimeout(uhr);
 var f=document.createElement('iframe');f.src='https://www.redbullcontentpool.com/embed/photos/'+l[n].id+'?mode=dark';f.title='Emma Aicher, Red Bull Content Pool ('+(n+1)+'/'+l.length+')';f.referrerPolicy='strict-origin-when-cross-origin';f.allowFullscreen=true;f.dataset.f=l[n].hoch?'hoch':'quer';
 var fertig=false,da=function(){if(fertig||!f.isConnected)return;fertig=true;f.className='da';setTimeout(function(){while(box.firstChild&&box.firstChild!==f)box.firstChild.remove()},800);weiter()};
 f.onload=function(){setTimeout(da,700)};setTimeout(da,8000);while(box.children.length>1)box.lastChild.remove();box.append(f)}
function an(){$('fotowahl').hidden=true;document.querySelector('.hang').setAttribute('hidden','');$('emmafoto').hidden=false;$('fotosteuer').hidden=l.length<2;knopf();zeig(n)}
function aus(){merk('');clearTimeout(uhr);box.textContent='';$('emmafoto').hidden=true;document.querySelector('.hang').removeAttribute('hidden');$('fotowahl').hidden=false}
function knopf(){var k=$('fotostopp');k.textContent=stopp?'▶':'❚❚';k.setAttribute('aria-pressed',stopp)}
$('fotoja').onclick=function(){merk('ja');an()};$('fotonein').onclick=aus;$('fotovor').onclick=function(){zeig(n+1)};$('fotozur').onclick=function(){zeig(n-1)};$('fotostopp').onclick=function(){stopp=!stopp;knopf();if(stopp)clearTimeout(uhr);else weiter()};
fetch('einbettung.json',{cache:'no-cache'}).then(function(a){return a.json()}).then(function(d){
 l=(d.fotos||[]).filter(function(x,k,a){return /^[a-f0-9]{24}$/.test(x.id)&&a.findIndex(function(y){return y.id===x.id})===k});if(!l.length||!d.frei)return;
 n=Math.floor(Date.now()/864e5)%l.length;if(merk()==='ja')an();else $('fotowahl').hidden=false}).catch(function(){})})();
