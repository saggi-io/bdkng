'use strict';
document.querySelectorAll('.external-embed').forEach(box=>{
 const load=box.querySelector('.load-radar'),unload=box.querySelector('.unload-radar'),host=box.querySelector('.radar-host'),consent=box.querySelector('.embed-consent');
 load.addEventListener('click',()=>{if(host.firstChild)return;const frame=document.createElement('iframe');frame.src=box.dataset.embedSrc;if(host.classList.contains('station-host')&&frame.src==='https://wetter-badkoenig.de/einbetten/index.html'){frame.id='wbk-wetter';frame.loading='lazy';frame.style.height='960px';}frame.title=host.classList.contains('station-host')?'Wetterstation Bad König – Live-Werte':'Regenradar rund um Bad König – Windy';frame.referrerPolicy='no-referrer';frame.setAttribute('allow','fullscreen');host.append(frame);consent.hidden=true;unload.hidden=false;unload.focus();});
 unload.addEventListener('click',()=>{host.replaceChildren();unload.hidden=true;consent.hidden=false;load.focus();});
});

window.addEventListener('message',function(event){
 const frame=document.getElementById('wbk-wetter');
 const height=event.data&&event.data.wbkHoehe;
 if(frame&&event.origin==='https://wetter-badkoenig.de'&&event.source===frame.contentWindow&&typeof height==='number'&&Number.isFinite(height)&&height>0&&height<10000){frame.style.height=height+'px';}
});
