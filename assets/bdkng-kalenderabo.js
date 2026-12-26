// Immer zuerst einen Link anbieten, der auch ohne registrierte Kalender-App funktioniert.
(function(){
 'use strict';
 var dialog;
 function setup(){
   dialog=document.createElement('dialog');
   dialog.id='kalenderAbo';
   dialog.setAttribute('aria-labelledby','aboTitel');
   dialog.style.cssText='max-width:min(94vw,34rem);width:100%;border:1px solid #aeb8b3;border-radius:16px;padding:1.35rem;color:#14251e;background:#fff;box-shadow:0 12px 50px #0003;max-height:90vh;overflow:auto;box-sizing:border-box;margin:auto';
   dialog.innerHTML='<h2 id="aboTitel">Kalender abonnieren</h2>'+
     '<p id="aboName" style="font-weight:bold"></p>'+
     '<p>Kopiere diesen Link. Wähle im Kalender auf dem PC „Kalender hinzufügen“ und dann in Outlook „Aus dem Internet abonnieren“ oder in Google Kalender „Per URL“.</p>'+
     '<label for="aboUrl">Link zum Kalender</label><input id="aboUrl" readonly style="display:block;width:100%;box-sizing:border-box;border:1px solid #758f83;border-radius:6px;padding:.65rem;font:inherit;margin:6px 0 12px">'+
     '<button type="button" class="btn" id="aboCopy">Link kopieren</button>'+
     '<p id="aboStatus" role="status" style="min-height:1.5em;margin:.4rem 0"></p>'+
     '<a id="aboApp" class="text-link">Kalender-App öffnen</a>'+
     '<p><a id="aboDownload" class="text-link" download>Kalenderdatei herunterladen (.ics)</a><br><small>Ein einmaliger Import übernimmt spätere Änderungen nicht. Ein Abo wird automatisch aktualisiert.</small></p>'+
     '<button type="button" id="aboClose" class="btn">Schließen</button>';
   document.body.appendChild(dialog);
   var field=dialog.querySelector('#aboUrl'),status=dialog.querySelector('#aboStatus');
   field.addEventListener('click',function(){field.select()});
   dialog.querySelector('#aboCopy').addEventListener('click',async function(){
     field.focus();field.select();
     try{await navigator.clipboard.writeText(field.value);status.textContent='Link kopiert.'}
     catch(e){var ok=false;try{ok=document.execCommand('copy')}catch(x){}status.textContent=ok?'Link kopiert.':'Der Link ist markiert. Drücke Strg+C oder ⌘+C zum Kopieren.'}
   });
   dialog.querySelector('#aboClose').addEventListener('click',function(){if(dialog.close)dialog.close();else dialog.removeAttribute('open')});
 }
 document.addEventListener('click',function(e){
   var a=e.target.closest('a[href^="webcal:"]');if(!a||a.id==='aboApp')return;
   var raw=a.getAttribute('href');
   if(!/^webcal:\/\/bdkng\.de\/kalender\/[a-z0-9-]+\.ics$/.test(raw))return;
   e.preventDefault();
   if(!dialog)setup();
   var url=raw.replace(/^webcal:/,'https:');
   dialog.querySelector('#aboName').textContent=a.getAttribute('data-kalender')||(/\/sport\.ics$/.test(raw)?'Sport in Bad König':'Termine in Bad König');
   dialog.querySelector('#aboUrl').value=url;
   dialog.querySelector('#aboStatus').textContent='';
   dialog.querySelector('#aboApp').href=raw;
   dialog.querySelector('#aboDownload').href=url;
   if(dialog.showModal)dialog.showModal();else{dialog.style.position='fixed';dialog.style.inset='0';dialog.style.zIndex='100000';dialog.setAttribute('open','')}
 });
})();
