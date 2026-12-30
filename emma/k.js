// Kommentar-Vorschläge aus dem Link hinter # (base64url, JSON-Liste mit wo, url, text). Nichts wird gespeichert oder verschickt.
(async () => {
  const l = document.getElementById('l'); let d = [];
  if (location.hash === '#gruppen') { try { d = await (await fetch('gruppen.json', { cache: 'no-store' })).json(); document.querySelector('.h').textContent = 'Tippen kopiert den Text und öffnet Facebook. Dort die Gruppe wählen, einfügen, posten.'; } catch (e) {} } else
  try { d = JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(location.hash.slice(1).replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0)))); } catch (e) {}
  d = (Array.isArray(d) ? d : []).filter(x => /^https:\/\/www\.(instagram|facebook)\.com\//.test(x.url)).slice(0, 5);
  if (!d.length) { l.textContent = 'Gerade gibt es keine Vorschläge. Der nächste kommt vor dem nächsten Rennen.'; return; }
  for (const x of d) {
    const k = document.createElement('div'), h = document.createElement('h2'), t = document.createElement('textarea'), b = document.createElement('button');
    k.className = 'k'; h.textContent = String(x.wo).slice(0, 60); t.rows = 4; t.value = String(x.text).slice(0, 400); t.setAttribute('aria-label', 'Kommentar für ' + h.textContent); b.textContent = 'Kopieren und öffnen';
    b.onclick = async () => { try { await navigator.clipboard.writeText(t.value); } catch (e) { t.select(); document.execCommand('copy'); } b.textContent = 'Kopiert ✓'; b.className = 'ok'; location.href = x.url; };
    k.append(h, t, b); l.append(k);
  }
})();
