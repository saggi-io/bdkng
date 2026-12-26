'use strict';
(function () {
  var box = document.getElementById('bdkng-search');
  if (!box) return;
  var form = box.querySelector('form'), input = box.querySelector('input[type=search]');
  var out = box.querySelector('.bs-out'), mic = box.querySelector('.bs-mic');
  var Z = 'Europe/Berlin', data = {}, loading = null;
  var WT = ['Sonntag', 'Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag'];
  var ARTEN = [
    { key: 'Rest', re: /rest|grau|schwarz/i, name: 'Restmüll' },
    { key: 'Bio', re: /bio|braun/i, name: 'Biotonne' },
    { key: 'Papier', re: /papier|blau|karton|pappe/i, name: 'Papier' },
    { key: 'Gelber-Sack', re: /gelb|sack|säcke|saecke|verpackung|plastik/i, name: 'Gelbe Säcke' },
    { key: 'SA', re: /sonderabfall|schadstoff|sondermüll|sondermuell|kleinmengen/i, name: 'Sonderabfall-Kleinmengensammlung' }
  ];
  function heute() { return new Intl.DateTimeFormat('sv-SE', { timeZone: Z }).format(new Date()); }
  function plus(iso, n) { var d = new Date(iso + 'T12:00:00Z'); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); }
  function deDatum(iso) { var d = new Date(iso + 'T12:00:00Z'); return WT[d.getUTCDay()] + ', ' + iso.slice(8) + '.' + iso.slice(5, 7) + '.' + iso.slice(0, 4); }
  function tageBis(iso) { var n = Math.round((new Date(iso + 'T12:00:00Z') - new Date(heute() + 'T12:00:00Z')) / 864e5); return n === 0 ? 'heute' : n === 1 ? 'morgen' : n === 2 ? 'übermorgen' : 'in ' + n + ' Tagen'; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function laden() {
    if (loading) return loading;
    loading = Promise.all([fetch('/data/muell.json').then(function (r) { return r.json(); }).catch(function () { return null; }),
      fetch('/data/news.json').then(function (r) { return r.json(); }).catch(function () { return []; }),
      fetch('/data/sport-termine.json').then(function (r) { return r.json(); }).catch(function () { return null; }),
      fetch('/data/wetter-aktuell.json').then(function (r) { return r.json(); }).catch(function () { return null; }),
      fetch('/data/wissen-badkoenig.json').then(function (r) { return r.json(); }).catch(function () { return null; }),
      fetch('/data/termine-kalender.json').then(function (r) { return r.json(); }).catch(function () { return null; }),
      fetch('/data/speisekarte-kebab.json').then(function (r) { return r.json(); }).catch(function () { return null; }),
      fetch('/data/speisekarten/index.json', { cache: 'no-cache' }).then(function (r) { return r.json(); }).catch(function () { return null; }),
      fetch('/data/termine-eigene.json', { cache: 'no-cache' }).then(function (r) { return r.json(); }).catch(function () { return null; }),fetch('/data/termine-kirche.json',{cache:'no-cache'}).then(function(r){return r.json()}).catch(function(){return null})]).then(function (a) { data.karten = a[7] && a[7].karten || []; data.kal = (a[5] && a[5].termine || []).concat(a[8] && a[8].termine || [],a[9] && a[9].termine || []).sort(function (x, y) { return (x.datum + (x.uhrzeit || '')).localeCompare(y.datum + (y.uhrzeit || '')); }); data.karte = a[6]; data.muell = a[0]; data.news = a[1] || []; data.spiele = a[2] && a[2].spiele || []; data.ergebnisse = a[2] && a[2].ergebnisse || []; data.hbErg = (a[2] && a[2].handball_ergebnisse || []).filter(function (x) { return x.hg + x.ag > 0; }); data.tennis = a[2] && a[2].tennis || []; data.tt = a[2] && a[2].tischtennis || []; data.handball = a[2] && a[2].handball || []; data.la = a[2] && a[2].leichtathletik || []; data.wetter = a[3]; data.wissen = a[4] && a[4].eintraege || []; });
    return loading;
  }
  function ortsteil(q, muell) {
    var map = { 'kernstadt': 'Kernstadt', 'bad könig': 'Kernstadt', 'bad koenig': 'Kernstadt', 'etzen': 'Etzen-Gesäß', 'gesäß': 'Etzen-Gesäß', 'fürstengrund': 'Fürstengrund', 'fuerstengrund': 'Fürstengrund', 'gumpersberg': 'Gumpersberg', 'kimbach': 'Kimbach', 'momart': 'Momart', 'nieder-kinzig': 'Nieder-Kinzig', 'nieder kinzig': 'Nieder-Kinzig', 'niederkinzig': 'Nieder-Kinzig', 'ober-kinzig': 'Ober-Kinzig', 'ober kinzig': 'Ober-Kinzig', 'oberkinzig': 'Ober-Kinzig', 'zell': 'Zell' };
    var l = q.toLowerCase();
    for (var k in map) if (map[k]!=='Kernstadt' && l.indexOf(k) >= 0 && muell.ortsteile[map[k]]) return map[k];
    if(/kernstadt|bad k(ö|oe)nig/.test(l))return 'Kernstadt';
    return null;
  }
  function naechster(ot, art, m) { var t = heute(), l = (m.ortsteile[ot][art] || []).filter(function (d) { return d >= t; }); return l; }
  function quelleMuell(m) { return '<p class="bs-src">Quelle: <a href="' + esc(m.url) + '" target="_blank" rel="noopener">' + esc(m.quelle) + '</a> · Stand ' + esc(m.stand.slice(8) + '.' + m.stand.slice(5, 7) + '.' + m.stand.slice(0, 4)) + '</p>'; }
  function muellAntwort(q) {
    var m = data.muell; if (!m) return null;
    var ot = ortsteil(q, m);
    var arten = ARTEN.filter(function (a) { return a.re.test(q); });
    if (!ot) {
      var b = Object.keys(m.ortsteile).map(function (o) { return '<button type="button" class="bs-chip" data-q="' + esc(q + ' ' + o) + '">' + esc(o) + '</button>'; }).join('');
      return '<p>Für welchen Ortsteil?</p><div class="bs-chips">' + b + '</div>';
    }
    var jahr=(q.match(/\b20\d\d\b/)||[])[0];
    var exaktesDatum=kalenderDatum(q);
    if(!jahr&&exaktesDatum)jahr=exaktesDatum.slice(0,4);
    if(!jahr&&/nächste[nsrm]* jahr|naechste[nsrm]* jahr/i.test(q))jahr=String(+heute().slice(0,4)+1);
    if(jahr){
      if(!m.jahreskalender||!m.jahreskalender[jahr])return '<p>Für '+esc(jahr)+' liegt noch kein Müllkalender vor.</p><a href="/muell.html#abfallkalender">Verfügbare Kalender ansehen</a>';
      var link='<p><a href="/muell.html?jahr='+jahr+'&amp;ot='+encodeURIComponent(ot)+'#abfallkalender">Müllkalender '+jahr+' · '+esc(ot)+'</a></p><a href="'+esc(m.jahreskalender[jahr].replace('ot=Alle','ot='+encodeURIComponent(ot)))+'">RESO-Original öffnen</a>';
      if(!arten.length&&!exaktesDatum)return link;
      var werte={}, namen=arten.length?arten:ARTEN;
      var monat=q.toLowerCase().match(/\b(januar|februar|märz|maerz|april|mai|juni|juli|august|september|oktober|november|dezember)\b/);
      var nr=monat?String('januar februar märz april mai juni juli august september oktober november dezember'.split(' ').indexOf(monat[1].replace('maerz','märz'))+1).padStart(2,'0'):'';
      namen.forEach(function(a){(m.ortsteile[ot][a.key]||[]).forEach(function(tag){
        if(tag.slice(0,4)!==jahr||(exaktesDatum&&tag!==exaktesDatum)||(nr&&tag.slice(5,7)!==nr))return;
        if(/nächst|naechst/i.test(q)&&tag<heute())return;
        (werte[tag]||(werte[tag]=[])).push(a.name);
      })});
      var daten=Object.keys(werte).sort(), titel='<p><strong>Abfuhr in '+esc(ot)+' · '+esc(exaktesDatum?deDatum(exaktesDatum):jahr)+'</strong></p>';
      if(!daten.length)return titel+'<p>Für diese Auswahl ist keine Abholung eingetragen.</p>'+link;
      var zeilen=daten.map(function(tag){return '<li><strong>'+esc(deDatum(tag))+'</strong> · '+esc(werte[tag].join(', '))+'</li>'});
      return titel+'<ul>'+zeilen.slice(0,4).join('')+'</ul>'+(zeilen.length>4?'<details><summary>Weitere Termine ('+(zeilen.length-4)+')</summary><ul>'+zeilen.slice(4).join('')+'</ul></details>':'')+'<p>'+esc(m.hinweis)+'</p>'+link;
    }
    var alle = !arten.length; if (alle) arten = ARTEN.slice(0, 4);
    // Alle kommenden Abholungen nach Datum aufsteigend (gleiche Tage zusammengefasst)
    var grenze = plus(heute(), alle ? 28 : 120), tage = {}, leer = [];
    arten.forEach(function (a) {
      var l = naechster(ot, a.key, m);
      if (!l.length) { leer.push(a.name); return; }
      l.filter(function (d, k) { return k === 0 || (d <= grenze && k < (alle ? 9 : 3)); }).forEach(function (d) { (tage[d] = tage[d] || []).push(a); });
    });
    var h = '<p><strong>Abfuhr in ' + esc(ot) + '</strong> (nach Datum)</p><ul>';
    Object.keys(tage).sort().forEach(function (d) {
      h += '<li><strong>' + esc(deDatum(d).replace(/\.\d{4}$/, '.')) + '</strong> (' + tageBis(d) + '): ' + tage[d].map(function (a) { return esc(a.name); }).join(', ') + (tage[d].some(function (a) { return a.key === 'SA'; }) ? '<br><small>' + esc(m.arten.SA) + '</small>' : '') + '</li>';
    });
    leer.forEach(function (n) { h += '<li>' + esc(n) + ': kein weiterer Termin im Kalender.</li>'; });
    return h + '</ul><p class="bs-note">' + esc(m.hinweis) + '</p>' + quelleMuell(m);
  }

  function kalenderDatum(l) {
    var dm=l.match(/\b(\d{1,2})\.(\d{1,2})(?:\.(\d{4})\b|\.(\d{2})\b|\.?(?!\d))/);
    if(!dm)return '';
    var t=heute(),md=String(dm[2]).padStart(2,'0')+'-'+String(dm[1]).padStart(2,'0');
    var jahr=dm[3]||(dm[4]?'20'+dm[4]:String(Number(t.slice(0,4))+(md<t.slice(5)?1:0)));
    return jahr+'-'+md;
  }
  function lokalAntwort(q) {
    var l=q.toLowerCase(), t=heute(), d=kalenderDatum(l);
    if(!d)d=/übermorgen|uebermorgen/.test(l)?plus(t,2):/morgen/.test(l)?plus(t,1):/heute/.test(l)?t:'';
    var alle=data.kal||[],rubrik='/termine.html#kalender';
    function liste(arr,heading,href) {
      if(!arr.length)return null;
      return '<p><strong>'+esc(heading)+'</strong></p><ul>'+arr.map(function(e){
        var detail=[e.hinweis||e.info,e.reservierung&&'Ticketreservierung '+e.reservierung].filter(Boolean).join(' · ');
        return '<li>'+esc(deDatum(e.datum))+' · <strong>'+esc(e.titel)+'</strong> · '+(e.uhrzeit?esc(e.uhrzeit)+(e.ende?'–'+esc(e.ende):'')+' Uhr':'Uhrzeit noch offen')+(e.ort?' · '+esc(e.ort):'')+(detail&&!/^Bis \d|^\d\d:\d\d–/.test(detail)?'<br>'+esc(detail):'')+'</li>';
      }).join('')+'</ul><p><a href="'+esc(href||rubrik)+'">Weitere Informationen</a></p>';
    }
    if(/buden[\s-]*zauber|trinkfreunde holzwurm|1\.?\s*fc mokkes|schuhfreunde heinrich|sportfreunde pferdestall|sg birkenhöhe/.test(l)) {
      var b=alle.find(function(e){return /Kinnicher Budenzauber 2026/i.test(e.titel)});
      if(!b)return null;
      var artikel=(data.news||[]).find(function(n){return n.id==='hand-2026-12-22-690274492'});
      return '<p><strong>Kinnicher Budenzauber 2026</strong><br>'+esc(deDatum(b.datum))+' um <strong>'+esc(b.uhrzeit)+' Uhr</strong> · '+esc(b.ort)+' · Eintritt frei.</p>'+
      (/teams|mannschaft|mitspiel|wer |auslosung/.test(l)&&artikel?'<p>'+artikel.paragraphs.filter(function(line){return /Birkenhöhe|Los am Turnierabend/.test(line)}).map(esc).join(' ')+'</p>':'')+
      '<p><a href="/sport.html#hand-2026-12-22-690274492">Die fünf Teams und alle Infos</a></p>';
    }
    if(/h[üu]e?tten[\s-]*zauber/.test(l)){
      return liste(alle.filter(function(x){return /hüttenzauber/i.test(x.titel)&&(/heubach/.test(l)?/Heubach/.test(x.ort):/piazza|handball|tsg|wandelhalle/.test(l)?/Piazza/.test(x.ort):true)}),'Hüttenzauber am 28. Dezember','/termine.html#kalender');
    }
    if(/silvester[\s-]*turnier|[a-g][ -]?jugend|welche jugend|jugendturnier/.test(l)){
      var stufe=l.match(/\b([a-g])[ -]?jugend/);
      var jug=alle.filter(function(x){return (x.jugend&&(!stufe||x.jugend===stufe[1].toUpperCase())||!stufe&&/silvester[\s-]*turnier/.test(l)&&!/jugend/.test(l)&&/Kinnicher Budenzauber/.test(x.titel))&&(!d||x.datum===d)});
      return liste(jug,'TSG-Silvesterturnier · Sportzentrum Bad König','/sport.html#tsg-silvesterturnier-2026');
    }
    if(/hallen(?:spiele?|fußball|fussball|turnier)|seniorenturnier|beerfelden.*(?:sg |spiel)|sg .*beerfelden/.test(l)&&!/handball|tennis|kila|kreismeisterschaft/.test(l)){
      var spiele=(data.spiele||[]).filter(function(x){return x.competition&&(!d||x.date===d)});
      if(spiele.length)return '<p><strong>SG Bad König/Zell · '+esc(spiele[0].competition)+'</strong><br>'+esc(deDatum(spiele[0].date))+' · Anstoßzeiten vorläufig</p><ul>'+spiele.map(function(x){return '<li>'+esc(x.time)+' Uhr · '+esc(x.home)+' – '+esc(x.away)+'</li>'}).join('')+'</ul><a href="/sport.html#sg-hallenturnier-2027">Zum Hallenturnier</a>';
    }
    var thema=/kinderfastnacht|kinderfasching/.test(l)?/Kinderfastnacht/i:/fastnachtsparty|fastnacht.*(party|ticket|karte|eintritt)/.test(l)?/Fastnachtsparty/i:/kila\b|kreismeisterschaften halle/.test(l)?/mit KiLA/i:/vereinsabend|kinnicher (stubb|abend)/.test(l)?/Vereinsabend|Kinnicher Abend/i:/fastnacht|fasching/.test(l)?/fastnacht|fasching/i:null;
    if(thema)return liste(alle.filter(function(e){return thema.test(e.titel)&&(!/tsg/i.test(l)||/TSG/.test(e.veranstalter||e.titel))&&(!d||e.datum===d)}),'Veranstaltungen in Bad König',rubrik);
    if(/gottesdienst|wort-gottes-feier|hl\. messe|kirchentermine/.test(l)){
      return liste(alle.filter(function(e){return e.art==='gottesdienst'&&e.datum>=t&&(!d||e.datum===d)&&(!/kathol/.test(l)||e.gemeinde==='kath')&&(!/evangel/.test(l)||e.gemeinde==='ev')}).slice(0,8),'Gottesdienste in Bad König',rubrik);
    }
    if(/kalender|termine|müll|muell|abfuhr|abfall|sport/.test(l)&&/\babo\b|abonnier|\.ics|outlook|google.kalender|kalender.app/i.test(l)){
      var m=/müll|muell|abfall|abfuhr/.test(l), ot=m&&data.muell&&ortsteil(q,data.muell);
      var url=m?'/muell.html'+(ot?'?ot='+encodeURIComponent(ot):'')+'#muellWoche':/sport|spiel/.test(l)?'/sport.html':'/termine.html#kalender';
      return '<p>'+(m?'Wähle zuerst deinen Ortsteil. ':'')+'Über „Kalender abonnieren“ öffnest du die Kalender-App oder kopierst den Link für Outlook oder Google Kalender. Ein Download allein übernimmt keine späteren Änderungen.</p><a href="'+esc(url)+'">'+(m?'Müllkalender':/sport/.test(url)?'Sportkalender':'Veranstaltungskalender')+' öffnen</a>';
    }
    if(t<='2026-12-31'&&/silvester|31\.\s*12\.?|31\. dezember/.test(l)&&/öffn|oeffn|geöffnet|einkauf|offen|bis wann|auf\b|zu\b|rewe|edeka|rossmann|penny|aldi|märkte|supermarkt|geschäfte/.test(l)&&!/bäck|metzg|stra(ss|ß)ner|rathaus|arzt|praxis|therme/.test(l)){
      var n=data.news.find(function(x){return x.id==='silvester-oeffnungszeiten-2026'});
      if(n)return '<p><strong>'+esc(n.title)+'</strong></p><ul>'+n.paragraphs.filter(function(x){return /^(REWE|ALDI SÜD|EDEKA|ROSSMANN|PENNY)/.test(x)}).map(function(x){return '<li>'+esc(x)+'</li>'}).join('')+'</ul><a href="/aktuell.html#silvester-oeffnungszeiten-2026">Zu den Öffnungszeiten und Quellen</a>';
    }
    if(d&&/termin|was (ist|geht|läuft|gibt)|veranstaltung/.test(l)&&!/arzt|rathaus|abfuhr|müll|muell|wetter|öffnungs/.test(l))return terminAntwort(q);
    return null;
  }
  function terminAntwort(q) {
    var l = q.toLowerCase(), t = heute(), tage = [];
    if (/übermorgen|uebermorgen/.test(l)) tage = [plus(t, 2)]; else if (/morgen/.test(l)) tage = [plus(t, 1)]; else if (/heute/.test(l)) tage = [t];
    else if (/wochenende|\bwe\b/.test(l)) { var wd = new Date(t + 'T12:00:00Z').getUTCDay(); var sa = plus(t,wd===0?-1:(6-wd+7)%7); tage = [plus(sa, -1), sa, plus(sa, 1)]; }
    tage = tage.filter(function (d) { return d >= t; });
    var datum=kalenderDatum(l);if(datum)tage=[datum];
    if (!tage.length) return /wochenende|\bwe\b|heute|morgen/.test(l) ? '<p>Dafür habe ich keine kommenden Termine gefunden.</p>' : null;
    var treffer = [];
    data.news.forEach(function (n) {
      if (n.categories.indexOf('termine') < 0) return;
      n.paragraphs.forEach(function (p) { if (/^\s*(Änderungen|Quellen?:|Stand:)/.test(p) || /Stand: \d/.test(p)) return; if ((data.spiele || []).length && /Fußball/.test(p)) return; tage.forEach(function (d) { if (p.indexOf(d.slice(8) + '.' + d.slice(5, 7) + '.') >= 0 && p.length < 400) treffer.push({ p: p.replace(/^•\s*/, ''), n: n }); }); });
    });
    var fb = (data.spiele || []).filter(function (x) { return tage.indexOf(x.date) >= 0; });
    var hb = (data.handball || []).filter(function (x) { return tage.indexOf(x.date) >= 0; });
    var court=(data.tennis||[]).map(function(x){return Object.assign({sport:'Tennis'},x)}).concat((data.tt||[]).map(function(x){return Object.assign({sport:'Tischtennis'},x)})).filter(function(x){return tage.indexOf(x.date)>=0&&!x.erg});
    var la = (data.la || []).filter(function (x) { return tage.indexOf(x.date) >= 0; });
    var ev = [], seen = {};
    (data.kal || []).forEach(function (k) { tage.forEach(function (d) { if (k.datum === d || (k.bis && k.datum <= d && k.bis >= d)) { var p = deDatum(d).replace(/\.\d{4}$/, '.') + (k.uhrzeit ? ', ' + k.uhrzeit + ' Uhr' : '') + ': ' + k.titel + (k.ort ? ' – ' + k.ort : ''); if (!seen[k.titel + d]) { seen[k.titel + d] = 1; ev.push({ p: p, n: null, k: k.titel.slice(0, 25) }); } } }); });
    treffer.forEach(function (x) { if (seen[x.p] || /Handball|Fußball/.test(x.p) || ev.some(function (e) { return e.k && x.p.indexOf(e.k) >= 0; })) return; seen[x.p] = 1; ev.push(x); });
    if (!ev.length && !fb.length && !hb.length && !court.length && !la.length) return '<p>' + (/heute/.test(l) ? 'Für heute habe ich keine Termine gefunden.' : 'Dafür habe ich keine Termine gefunden.') + ' Alle kommenden Termine findest du unter <a href="/termine.html">Termine &amp; Veranstaltungen</a>.</p>';
    var h = '<p><strong>📅 Veranstaltungen</strong></p>';
    h += ev.length ? '<ul>' + ev.map(function (x) { return '<li>' + esc(x.p) + '</li>'; }).join('') + '</ul><p class="bs-src">Quellen: <a href="https://www.badkoenig.de/kultur-freizeit/veranstaltungen/veranstaltungskalender/" target="_blank" rel="noopener">Veranstaltungskalender der Stadt Bad König</a>, <a href="/termine.html">BDKNG Termine</a> (Stadtnachrichten)</p>' : '<p>Keine Veranstaltungen eingetragen.</p>';
    if (fb.length || hb.length || la.length || court.length) {
      h += '<p><strong>🏆 Sport</strong></p><ul>';
      fb.forEach(function (x) { h += '<li>' + esc(deDatum(x.date)) + ', ' + esc(x.time) + ' Uhr: ⚽ ' + esc(x.home) + ' – ' + esc(x.away) + '</li>'; });
      hb.forEach(function (x) { h += '<li>' + esc(deDatum(x.date)) + ', ' + esc(x.time) + ' Uhr: 🤾 ' + esc(x.home) + ' – ' + esc(x.away) + ' (' + esc(x.team) + ')</li>'; });
      court.forEach(function(x){h+='<li>'+esc(deDatum(x.date))+' · '+esc(x.time)+' Uhr · '+esc(x.sport)+' · '+esc(x.home)+' – '+esc(x.away)+'</li>'});
      la.forEach(function (x) { h += '<li>' + esc(deDatum(x.date)) + (x.time ? ', ' + esc(x.time) + ' Uhr' : '') + ': 🏃 ' + esc(x.titel) + (x.ort ? ' (' + esc(x.ort) + ')' : '') + '</li>'; });
      h += '</ul><p class="bs-src">Quellen: FuPa, nuLiga, HLV Kreis Odenwald</p>';
    }
    return h;
  }
  function stichwort(q) {
    var w = q.toLowerCase().split(/[^a-zäöüß0-9-]+/).filter(function (x) { return x.length > 2 && !/^(kann|ich|von|nach|wann|die|der|das|wie|was|ist|und|für|mit|gibt|es|bad|könig|koenig|fahren|fahrenn|wird|wer|wo|zum|zur|den|dem|ein|eine|noch|auch|nicht|heute|morgen)$/.test(x); });
    if (!w.length) return null;
    var t = heute(), res = [];
    data.news.forEach(function (n) {
      var txt = (n.title + ' ' + n.paragraphs.join(' ')).toLowerCase(), s = 0;
      w.forEach(function (x) { if (txt.indexOf(x) >= 0) s += n.title.toLowerCase().indexOf(x) >= 0 ? 3 : 1; });
      if (s && n.valid_until && n.valid_until < t) s -= 2;
      if (s >= (w.length > 1 ? 2 : 1)) res.push({ n: n, s: s });
    });
    res.sort(function (a, b) { return b.s - a.s || (b.n.checked > a.n.checked ? 1 : -1); });
    return res.slice(0, 3);
  }
  var RUB = { aktuell: 'Aktuelles', verkehr: 'Verkehr', termine: 'Termine', sport: 'Sport', genuss: 'Genuss', wichtig: 'Wichtig', wetter: 'Wetter', muell: 'Müll' };
  function news(q) {
    var r = stichwort(q); if (!r) return '<p>Bitte stelle eine Frage oder gib ein Stichwort ein.</p>';
    if (!r.length) return null;
    return r.map(function (x) {
      var n = x.n, c = n.categories[0];
      return '<div class="bs-hit"><h3><a href="/' + esc(c) + '.html#' + esc(n.id) + '">' + esc(n.title) + '</a></h3><p>' + esc(n.paragraphs[0] || '') + '</p><p class="bs-src">' + esc(RUB[c] || c) + ' · Quelle: <a href="' + esc(n.url) + '" target="_blank" rel="noopener">' + esc(n.source) + '</a> · Stand ' + esc(n.checked.slice(8) + '.' + n.checked.slice(5, 7) + '.' + n.checked.slice(0, 4)) + '</p></div>';
    }).join('');
  }
  var TEAMN = { m1: 'SG Bad König/Zell · 1. Mannschaft (Kreisliga A)', m2: 'SG Bad König/Zell · 2. Mannschaft (Kreisliga B)', k1: 'SpVgg Kinzigtal · 1. Mannschaft', k2: 'SpVgg Kinzigtal · 2. Mannschaft' };
  function vn(s) { return esc(String(s).replace(/^Spvgg /, 'SpVgg ')); }
  function klubFilter(l, ql) { if (/kinzig/.test(ql)) return l.filter(function (x) { return /^k/.test(x.team); }); if (/\bsg\b|bad k(ö|oe)nig\/?zell|\bzell\b|1a|1b/.test(ql)) return l.filter(function (x) { return /^m/.test(x.team); }); return l; }
  function spieleAntwort(q) {
    var ql = q.toLowerCase();
    var absicht = /\b(spiel|spiele|spielt|spielen|spielplan|fußballspiel|fussballspiel|fußballspiele|fussballspiele|heimspiel|heimspiele|auswärtsspiel|anpfiff|anstoß|derby|kreisliga|ergebnis(se)?)\b/.test(ql);
    var gegner = /\b(gegen|wann|spielt|nächste|nächsten)\b/.test(ql) && (data.spiele || []).some(function (x) { return (x.home + ' ' + x.away).toLowerCase().split(/[^a-zäöüß-]+/).some(function (t) { return t.length > 5 && !/könig|zell|michelstadt/.test(t) && ql.indexOf(t) >= 0; }); }) || (/kinzig/.test(ql) && /\b(wann|spielt|nächste|nächsten|gegen)\b/.test(ql));
    if (/gehfu|walking|training|trainier/.test(ql)) return null;
    if (!absicht && !gegner) return null;
    var t = heute(), l = klubFilter((data.spiele || []).filter(function (x) { return x.date >= t; }), ql);
    if (!l.length) return null;
    var w = q.toLowerCase().split(/[^a-zäöüß0-9-]+/).filter(function (x) { return x.length > 4 && !/fußball|fussball|spiel|spiele|kreisliga|heimspiel|auswärts|nächste|nächsten|anstehende|wann|wieder|nächstes|wochenende|kinzig|spvgg|könig|koenig/.test(x); });
    var f = w.length ? l.filter(function (x) { var s = (x.home + ' ' + x.away).toLowerCase(); return w.some(function (y) { return s.indexOf(y) >= 0; }); }) : l;
    if (!f.length) f = l;
    var h = '<p>Die nächsten Fußballspiele' + (/kinzig/.test(ql) ? ' der SpVgg Kinzigtal' : /^m/.test(f[0].team) && f.every(function (x) { return /^m/.test(x.team); }) ? ' der SG Bad König/Zell' : ' (SG Bad König/Zell und SpVgg Kinzigtal)') + ':</p><ul>';
    f.slice(0, 8).forEach(function (x) { h += '<li>' + esc(deDatum(x.date)) + ', ' + esc(x.time) + ' Uhr (' + tageBis(x.date) + '): <strong>' + vn(x.home) + ' – ' + vn(x.away) + '</strong> <small>(' + esc(x.competition ? x.competition+(x.provisional?' · vorläufig':'') : TEAMN[x.team] || '') + ')</small></li>'; });
    return h + '</ul><p class="bs-src">Quelle: <a href="https://www.fupa.net/region/odenwald" target="_blank" rel="noopener">FuPa</a> · Änderungen bitte beim Verein prüfen. Alle Sportarten: <a href="/sport.html">Sport &amp; Vereine</a></p>';
  }
  function ttAntwort(q) {
    var ql = q.toLowerCase();
    if (!/tischtennis|\btt\b|ttc|tt-|kimbach.*(spiel|ergebnis)|fürstengrund.*(spiel|ergebnis)/.test(ql)) return null;
    var t = heute(), all = data.tt || [];
    var erg = all.filter(function (x) { return x.erg && x.date <= t; }).sort(function (a, b) { return b.date.localeCompare(a.date); });
    var kommend = all.filter(function (x) { return !x.erg && x.date >= t; });
    var willErg = /gespielt|ergebnis|gewonnen|verloren|wie (ging|lief)|endstand/.test(ql);
    var h = '';
    var zeile = function (x, mitErg) { var wir = /Bad K|Kimbach|Fürstengrund/.test(x.home) ? 'h' : 'a', p = (x.erg || '0:0').split(':').map(Number), d = wir === 'h' ? p[0] - p[1] : p[1] - p[0]; return '<li>' + esc(deDatum(x.date)) + (mitErg ? '' : ', ' + esc(x.time) + ' Uhr') + ' · ' + esc(x.liga) + ': <strong>' + esc(x.home) + ' – ' + esc(x.away) + (mitErg ? ' ' + esc(x.erg) : '') + '</strong>' + (mitErg ? ' <small>(' + (d > 0 ? '✅ Sieg' : d < 0 ? '❌ Niederlage' : '🤝 Unentschieden') + ')</small>' : '') + '</li>'; };
    if (erg.length && (willErg || !kommend.length)) h += '<p>🏓 Tischtennis – letzte Ergebnisse (TSG Bad König, TTC Kimbach, RV-TTC Fürstengrund):</p><ul>' + erg.slice(0, 8).map(function (x) { return zeile(x, true); }).join('') + '</ul>';
    if (kommend.length && !willErg) h += '<p>🏓 Tischtennis – nächste Spiele:</p><ul>' + kommend.slice(0, 8).map(function (x) { return zeile(x, false); }).join('') + '</ul>';
    if (!h) return null;
    return h + '<p class="bs-src">Quelle: <a href="https://httv.click-tt.de" target="_blank" rel="noopener">click-TT (Hessischer Tischtennis-Verband)</a></p>';
  }
  function ergebnisAntwort(q) {
    var ql = q.toLowerCase();
    if (!/gespielt|ergebnis|ausgang|gewonnen|verloren|unentschieden|endstand|wie (ging|lief|stand|steht)|tore|geschossen/.test(ql)) return null;
    if (/tischtennis|leichtathlet|\btennis/.test(ql)) return null;
    var nurHb = /handball|hsg/.test(ql), nurFb = /fu(ß|ss)ball|\bsg\b|1a|1b|kicker|kinzig|spvgg/.test(ql) && !nurHb;
    var hbH = '';
    if (!nurFb) {
      var hl = (data.hbErg || []).slice(), hn = hl.length ? hl[0].date : '', ht = heute();
      if (/heute/.test(ql)) hl = hl.filter(function (x) { return x.date === ht; }); else if (/gestern/.test(ql)) hl = hl.filter(function (x) { return x.date === plus(ht, -1); }); else hl = hl.filter(function (x) { return x.date >= plus(hn, -2); });
      if (hl.length) hbH = '<p>🤾 Handball – HSG Odenwald:</p><ul>' + hl.slice(0, 8).map(function (x) { var hh = /Odenwald/.test(x.home), d = hh ? x.hg - x.ag : x.ag - x.hg; return '<li>' + esc(deDatum(x.date)) + ' · ' + esc(x.team) + ' (' + esc(x.liga) + '): <strong>' + esc(x.home) + ' – ' + esc(x.away) + ' ' + x.hg + ':' + x.ag + '</strong> <small>(' + (d > 0 ? '✅ Sieg' : d < 0 ? '❌ Niederlage' : '🤝 Unentschieden') + ')</small></li>'; }).join('') + '</ul><p class="bs-src">Quelle: <a href="https://hhv-handball.liga.nu" target="_blank" rel="noopener">nuLiga</a></p>';
      if (nurHb) return hbH || '<p>Dazu habe ich noch kein Handball-Ergebnis – nuLiga trägt die Ergebnisse meist kurz nach Spielende ein.</p>';
    }
    var l = klubFilter((data.ergebnisse || []).slice().sort(function (a, b) { return b.date.localeCompare(a.date); }), ql);
    if (!l.length) return hbH || null;
    var t = heute(), neu = l[0].date, tage = {};
    if (/heute/.test(ql)) l = l.filter(function (x) { return x.date === t; });
    else if (/gestern/.test(ql)) l = l.filter(function (x) { return x.date === plus(t, -1); });
    else if (/wochenende|\bwe\b/.test(ql)) l = l.filter(function (x) { return x.date >= plus(neu, -2); });
    else if (/1b|zweite|reserve|\bii\b/.test(ql)) l = l.filter(function (x) { return /2$/.test(x.team); }).slice(0, 4);
    else if (/1a|erste/.test(ql)) l = l.filter(function (x) { return /1$/.test(x.team); }).slice(0, 4);
    else l = l.filter(function (x) { return x.date >= plus(neu, -2); });
    if (!l.length && hbH) return hbH;
    if (!l.length) return '<p>' + (/heute/.test(ql) ? 'Heute hat keine unserer Fußball-Mannschaften gespielt – oder das Ergebnis ist noch nicht eingetragen.' : 'Dazu habe ich kein Ergebnis gefunden.') + '</p><p class="bs-src">Quelle: <a href="https://www.fupa.net/club/tsg-bad-koenig" target="_blank" rel="noopener">FuPa</a></p>';
    var h = '<p>⚽ Fußball-Ergebnisse' + (/kinzig/.test(ql) ? ' der SpVgg Kinzigtal' : '') + ':</p><ul>';
    l.slice(0, 8).forEach(function (x) {
      var wir = (/^k/.test(x.team) ? /kinzigtal/i : /bad k/i).test(x.home) ? x.hg - x.ag : x.ag - x.hg, sym = wir > 0 ? '✅ Sieg' : wir < 0 ? '❌ Niederlage' : '🤝 Unentschieden';
      h += '<li>' + esc(deDatum(x.date)) + ' · ' + esc((TEAMN[x.team] || '').replace(/ \(Kreisliga .\)/, '')) + ': <strong>' + vn(x.home) + ' – ' + vn(x.away) + ' ' + x.hg + ':' + x.ag + '</strong> <small>(' + sym + ')</small></li>';
    });
    h += '</ul>';
    var ber = (data.news || []).filter(function (n) { return n.categories.indexOf('sport') >= 0 && /SG Bad K|Bad K(ö|oe)nig\/Zell|TSG Bad K|Zell/i.test(n.title + ' ' + (n.paragraphs[0] || '')) && n.checked >= plus(t, -3); }).slice(0, 2);
    if (ber.length) h += '<p>Spielberichte:</p><ul>' + ber.map(function (n) { return '<li><a href="' + esc(n.url) + '" target="_blank" rel="noopener">' + esc(n.title) + '</a> <small>(' + esc(n.source) + ')</small></li>'; }).join('') + '</ul>';
    return h + '<p class="bs-src">Quelle: <a href="https://www.fupa.net/club/tsg-bad-koenig" target="_blank" rel="noopener">FuPa</a></p>' + hbH;
  }
  function antworten(q) {
    q = q.trim(); if (!q) return;
    out.innerHTML = '<p class="bs-load">Ich suche …</p>'; out.hidden = false;
    laden().then(function () {
      var h = lokalAntwort(q);
      if (!h && !/grünschnitt|gruenschnitt|bauhof/i.test(q) && /müll|muell|abfall|abfuhr|tonne|sack|säcke|saecke|papier|biotonne|bio-?tonne|restmüll|restmuell|rest-?müll|gelbe?r? sa|sperrmüll|schadstoff|sonderabfall/i.test(q)) h = muellAntwort(q);
      if (!h && /\btennis\b|\btc bad k[öo]nig/i.test(q) && !/tischtennis|ergebnisse|gewonnen|verloren/i.test(q)) {
        var te=(data.tennis||[]).filter(function(x){return x.date>=heute()});
        if(te.length)h='<p><strong>🎾 TC Bad König · Nächste Spiele</strong></p><ul>'+te.slice(0,8).map(function(x){return '<li>'+esc(deDatum(x.date))+', '+esc(x.time)+' Uhr · '+esc(x.team)+' · '+esc(x.home)+' – '+esc(x.away)+' · '+esc(x.ort||'')+'</li>'}).join('')+'</ul><p><a href="/sport.html#sp-tennis">Zum Tennis-Spielplan</a></p>';
      }
      if (!h && heute()<='2027-01-03' && /rathaus|stadtverwaltung|standesamt|einwohnermelde|passamt/i.test(q) && /öffn|geöffnet|zeiten|geschlossen|auf\b|jahren|notdienst|wann|silvester/i.test(q))h='<p>Die Stadtverwaltung hat bis einschließlich 1. Januar geschlossen. Am 28., 29. und 30. Dezember bieten Standesamt sowie Einwohnermelde- und Passamt von 10 bis 12 Uhr Notdienst an. Regulär geöffnet ab 4. Januar.</p><a href="/aktuell.html#service-2026-12-24-rathaus-therme">Rathaus zwischen den Jahren</a>';
      if (!h) h = ttAntwort(q);
      if (!h) h = ergebnisAntwort(q);
      if (!h && !/handball/i.test(q) && !/gespielt|ergebnis|ausgang|gewonnen|verloren|letzte|vergangen|tabelle|torsch/i.test(q)) h = spieleAntwort(q);
      if (!h) h = kartenAntwort(q) || mittagAntwort(q) || karteAntwort(q) || serviceAntwort(q) || rathausAntwort(q) || sportAntwort(q) || wetterAntwort(q) || schnellAntwort(q);
      if (h) return zeige(h);
      var ta = terminAntwort(q);
      if (ta && /heute|morgen|wochenende|\bwe\b/i.test(q) && /termin|veranstalt|was (ist|geht|gibt|kann|läuft|laeuft|steht)|los\b|event|fest|markt|konzert|unternehm|ausgehen|spielt|spiele|tipp/i.test(q) && !/wetter|regen|müll|muell/i.test(q)) return zeige(ta);
      var fb = ta || news(q);
      ki(q, fb);
    });
  }
  var WI = { 'clear-day': 'sonnig', 'clear-night': 'klar', 'partly-cloudy-day': 'teils bewölkt', 'partly-cloudy-night': 'teils bewölkt', cloudy: 'bewölkt', fog: 'neblig', wind: 'windig', rain: 'Regen', sleet: 'Schneeregen', snow: 'Schnee', hail: 'Hagel', thunderstorm: 'Gewitter' };
  function wetterAntwort(q) {
    if (!/wetter|regen|temperatur|frost|grad|sonne|schnee|kalt|warm/i.test(q)) return null;
    var w = data.wetter; if (!w || !w.tage) return null;
    var t = heute(), tage = w.tage.filter(function (d) { return d.datum >= t; }).slice(0, 3);
    var h = '<div class="bs-hit"><h3>Wetter in Bad König</h3>';
    if (w.jetzt) h += '<p>Jetzt: ' + esc(w.jetzt.temp) + ' °C, ' + esc(WI[w.jetzt.icon] || w.jetzt.icon) + ', Wind ' + esc(w.jetzt.wind) + ' km/h</p>';
    h += '<ul>' + tage.map(function (d) { return '<li>' + esc(deDatum(d.datum)) + ': ' + esc(WI[d.icon] || d.icon) + ', ' + esc(d.tmin) + ' bis ' + esc(d.tmax) + ' °C' + (d.regen >= 0.5 ? ', Regen ca. ' + esc(Math.round(d.regen)) + ' mm' : '') + (d.tmin <= 0 ? ', Frost möglich' : '') + '</li>'; }).join('') + '</ul>';
    return h + '<p class="bs-src">Quelle: <a href="' + esc(w.quelle_url || 'https://brightsky.dev/') + '" target="_blank" rel="noopener">' + esc(w.quelle || 'Deutscher Wetterdienst') + '</a> · <a href="/wetter.html">Mehr auf der Wetterseite</a></p></div>';
  }
  function liste(kat, titel, n) {
    var t = heute();
    var r = (data.news || []).filter(function (x) { return (x.categories || []).indexOf(kat) >= 0 && (!x.valid_until || x.valid_until >= t); })
      .sort(function (a, b) { return a.checked < b.checked ? 1 : -1; }).slice(0, n);
    if (!r.length) return '<p>' + esc(titel) + ': Gerade liegt dazu nichts Aktuelles vor.</p>';
    return '<p><strong>' + esc(titel) + '</strong></p>' + r.map(function (x) { return '<div class="bs-hit"><h3><a href="/' + esc(kat) + '.html#' + esc(x.id) + '">' + esc(x.title) + '</a></h3><p>' + esc(x.paragraphs[0] || '') + '</p><p class="bs-src">Quelle: <a href="' + esc(x.url) + '" target="_blank" rel="noopener">' + esc(x.source) + '</a> · Stand ' + esc(x.checked.slice(8) + '.' + x.checked.slice(5, 7) + '.') + '</p></div>'; }).join('');
  }
  function standJetzt() { var d = new Date(); return d.toLocaleString('de-DE', { timeZone: Z, day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' }) + ' Uhr'; }
  function aktuell(kat, re, tage) {
    var t = heute(), grenze = plus(t, -tage);
    return (data.news || []).filter(function (x) { return (x.categories || []).indexOf(kat) >= 0 && x.checked >= grenze && (!x.valid_until || x.valid_until >= t) && (!re || re.test(x.title + ' ' + (x.paragraphs || []).join(' '))); })
      .sort(function (a, b) { return a.checked < b.checked ? 1 : -1; });
  }
  function treffer(r, kat) { return r.map(function (x) { return '<div class="bs-hit"><h3><a href="/' + esc(kat) + '.html#' + esc(x.id) + '">' + esc(x.title) + '</a></h3><p>' + esc(x.paragraphs[0] || '') + '</p><p class="bs-src">Quelle: <a href="' + esc(x.url) + '" target="_blank" rel="noopener">' + esc(x.source) + '</a> · Stand ' + esc(x.checked.slice(8) + '.' + x.checked.slice(5, 7) + '.') + '</p></div>'; }).join(''); }
  function schnellAntwort(q) {
    if (/odenwaldbahn|\bzug\b|züge|zuege|bahn\b|vias|rb ?82/i.test(q)) {
      var st = aktuell('verkehr', /(bahn|zug|vias|rmv|schiene)/i, 3).filter(function (x) { var tx = x.title + ' ' + (x.paragraphs || []).join(' '); return /(störung|ausfall|fällt aus|ersatzverkehr|verspät|sperr|gesperrt|bauarbeit)/i.test(tx) && !/(fährt wieder|wieder frei|endet|beendet|freigabe)/i.test(tx); });
      var h = st.length ? '<p><strong>🚆 Aktuelle Meldungen zur Odenwaldbahn</strong></p>' + treffer(st.slice(0, 3), 'verkehr')
        : '<div class="bs-hit"><h3>🚆 Odenwaldbahn</h3><p>✅ Derzeit liegen uns keine Infos über Störungen vor (Stand ' + esc(standJetzt()) + ').</p></div>';
      return h + '<p class="bs-src">Live-Fahrplan und kurzfristige Ausfälle: <a href="https://www.vias-online.de/" target="_blank" rel="noopener">VIAS</a> · <a href="https://www.rmv.de/" target="_blank" rel="noopener">RMV</a> · <a href="https://www.odenwaldmobil.de/news/" target="_blank" rel="noopener">odenwaldmobil</a></p>';
    }
    if (/\bbus(se)?\b|buslinie|busfahr|bushalte|schulbus|haltestelle|öpnv|oepnv|nahverkehr/i.test(q) && !/bürgerbus|buergerbus/i.test(q)) {
      return '<div class="bs-hit"><h3>🚌 Bus im Odenwaldkreis</h3><p>Aktuelle Störungen und Fahrpläne findest du direkt bei odenwaldmobil.</p></div><p class="bs-src">Quelle: <a href="https://www.odenwaldmobil.de/news/" target="_blank" rel="noopener">Störungen &amp; Hinweise</a> · <a href="https://www.odenwaldmobil.de/fahrplaene/" target="_blank" rel="noopener">Fahrpläne</a></p>';
    }
    if (/sperrung|gesperrt|stau|verkehr|baustelle|umleitung|b ?45|unfall/i.test(q)) {
      var live = aktuell('verkehr', null, 2).filter(function (x) { return /^verkehr-live/.test(x.id) && !/bis Ende|202[7-9]/.test(x.title + (x.paragraphs || []).join(' ')); });
      var dauer = aktuell('verkehr', /(sperrung|gesperrt|baustelle|umleitung|b ?45)/i, 14).filter(function (x) { return live.indexOf(x) < 0; }).slice(0, 3);
      var h = live.length ? '<p><strong>🚧 Aktuell (Stau, Unfall, Sperrung)</strong></p>' + treffer(live.slice(0, 4), 'verkehr')
        : '<div class="bs-hit"><h3>🚧 Verkehr rund um Bad König</h3><p>✅ Derzeit liegen uns keine Meldungen über Staus oder Unfälle vor (Stand ' + esc(standJetzt()) + ').</p></div>';
      if (dauer.length) h += '<p><strong>Baustellen und längere Sperrungen</strong></p>' + treffer(dauer, 'verkehr');
      return h + '<p class="bs-src">Live-Lage: <a href="https://www.hessenschau.de/verkehr/index.html" target="_blank" rel="noopener">hessenschau Verkehrsservice</a></p>';
    }
    if (/neues|neuigkeit|was gibt.?s|nachrichten|aktuell/i.test(q) && !/termin|wochenende|heute|morgen/i.test(q)) return liste('aktuell', 'Neues aus Bad König', 5);
    return null;
  }

  function wissen(re) { return (data.wissen || []).filter(function (e) { return re.test(e.titel); })[0]; }
  function wQuelle(e) { return '<p class="bs-src">Quelle: <a href="' + esc(e.url) + '" target="_blank" rel="noopener">' + esc(/wittich/.test(e.url) ? 'Bad Königer Stadtnachrichten' : 'Stadt Bad König') + '</a></p>'; }
  function sportAntwort(q) {
    if (!/handball|fußball und|fussball und|wann spielen|spiele am wochenende|hsg|leichtathlet/i.test(q)) return null;
    var t = heute(), fb = (data.spiele || []).filter(function (x) { return x.date >= t; }).slice(0, 4), hb = (data.handball || []).filter(function (x) { return x.date >= t; }).slice(0, 5), la = (data.la || []).filter(function (x) { return x.date >= t; }).slice(0, 3);
    if (/leichtathlet/i.test(q) && !/fu(ß|ss)ball|handball/i.test(q)) { fb = []; hb = []; }
    if (!fb.length && !hb.length && !la.length) return null;
    var h = '';
    if (fb.length) h += '<p><strong>⚽ Fußball – SG Bad König/Zell</strong></p><ul>' + fb.map(function (x) { return '<li>' + esc(deDatum(x.date)) + ', ' + esc(x.time) + ' Uhr: ' + esc(x.home) + ' – ' + esc(x.away) + '</li>'; }).join('') + '</ul>';
    if (hb.length) h += '<p><strong>🤾 Handball – HSG Odenwald</strong></p><ul>' + hb.map(function (x) { return '<li>' + esc(deDatum(x.date)) + ', ' + esc(x.time) + ' Uhr (' + esc(x.team) + '): ' + esc(x.home) + ' – ' + esc(x.away) + '</li>'; }).join('') + '</ul>';
    if (la.length) h += '<p><strong>🏃 Leichtathletik in Bad König</strong></p><ul>' + la.map(function (x) { return '<li>' + esc(deDatum(x.date)) + (x.time ? ', ' + esc(x.time) + ' Uhr' : '') + ': ' + esc(x.titel) + (x.ort ? ' (' + esc(x.ort) + ')' : '') + '</li>'; }).join('') + '</ul>';
    return h + '<p class="bs-src">Quellen: <a href="https://www.fupa.net/club/tsg-bad-koenig" target="_blank" rel="noopener">FuPa</a> · <a href="https://hhv-handball.liga.nu/" target="_blank" rel="noopener">nuLiga Handball</a> · <a href="https://odenwald.hlv.de/home/veranstaltungen/sportveranstaltungen" target="_blank" rel="noopener">HLV Kreis Odenwald</a></p>';
  }
  function rathausAntwort(q) {
    var l = q.toLowerCase();
    if (/öffnungszeit|oeffnungszeit|geöffnet|rathaus.*(offen|auf)|wann hat .*rathaus/.test(l)) {
      var o = wissen(/Öffnungszeiten der Stadtverwaltung/); if (!o) return null;
      return '<div class="bs-hit"><h3>Öffnungszeiten Rathaus Bad König</h3><p>' + esc(o.text).replace(/\. /g, '.<br>') + '</p></div>' + wQuelle(o);
    }
    if (/ansprechpartner|ansprechperson|zuständig|zustaendig|wie erreiche ich das rathaus|amt\b|verwaltung/.test(l)) {
      var a = wissen(/Ansprechpartner Stadtverwaltung/), b = wissen(/Bürgermeister/); if (!a) return null;
      var teile = a.text.split(/\.\s+(?=[A-ZÄÖÜ])/).filter(function (x) { return /\d{3}/.test(x); });
      var treffer = teile.filter(function (x) { var k = x.split(':')[0].toLowerCase(); return k.split(/[\s,\/&]+/).some(function (w) { return w.length > 4 && l.indexOf(w) >= 0; }); });
      if (treffer.length) return '<div class="bs-hit"><h3>Ansprechpartner im Rathaus</h3><ul>' + treffer.map(function (x) { return '<li>' + esc(x.replace(/\.$/, '')) + '</li>'; }).join('') + '</ul></div>' + wQuelle(a);
      var chips = teile.map(function (x) { var k = x.split(':')[0]; return '<button type="button" class="bs-chip" data-q="' + esc('Ansprechpartner ' + k) + '">' + esc(k.length > 40 ? k.slice(0, 38) + '…' : k) + '</button>'; }).join('');
      return '<p><strong>Wofür suchst du einen Ansprechpartner?</strong></p><div class="bs-chips">' + chips + '</div><p>Zentrale: 06063 5009-0 · <a href="mailto:stadtverwaltung@badkoenig.de">stadtverwaltung@badkoenig.de</a></p>' + (b ? '<p>' + esc(b.titel) + ': ' + esc(b.text.slice(0, 160)) + '</p>' : '') + wQuelle(a);
    }
    return null;
  }
  // Speisekarte Kebab & Pizzahaus: Button und Preisfragen direkt aus data/speisekarte-kebab.json (ohne KI)
  // Alle Speisekarten (Button „Speisekarten & Mittagstisch“): Übersicht aus data/speisekarten/index.json
  function kartenAntwort(q) {
    if (!/speisekarten|alle karten|wo kann (ich|man) essen|essen gehen|restaurants? in bad k/i.test(q)) return null;
    var L = data.karten || [], M = L.filter(function (k) { return k.mittagstisch; });
    var h = '<div class="bs-hit"><h3>🍽️ Speisekarten in Bad König</h3>';
    if (M.length) h += '<p><strong>🍲 Mittagstisch:</strong> ' + M.map(function (k) { return '<a href="' + esc(k.url) + '#mittag">' + esc(k.name) + '</a>'; }).join(', ') + '</p>';
    h += '<p>' + L.map(function (k) { return '<a class="bs-kaffee-btn bs-link-btn" href="' + esc(k.url) + '">' + esc(k.emoji || '🍽️') + ' ' + esc(k.name) + '</a>'; }).join(' ') + '</p>';
    return h + '<p><a class="bs-kaffee-btn bs-link-btn" href="/speisekarten.html">Alle Gastronomiebetriebe &amp; Speisekarten</a></p><p><small>Frag auch einfach: „Was kostet ein Dürüm?“ oder „Wo gibt es Mittagstisch?“</small></p></div>';
  }
  // Mittagstisch: aktuelle Wochen-/Tageskarten aller Gastronomiebetriebe (kommen per Mail an info@bdkng.de)
  function mittagAntwort(q) {
    if (!/mittagstisch|mittagessen|mittagsangebot|mittagskarte|wochenkarte|tagesessen|tagesgericht|was gibt.{0,20}mittag/i.test(q)) return null;
    var L = (data.karten || []).filter(function (k) { return k.mittagstisch; });
    if (!L.length) return '<div class="bs-hit"><h3>🍲 Mittagstisch in Bad König</h3><p>Gerade hat uns noch kein Gastronomiebetrieb einen aktuellen Mittagstisch geschickt. Die ganze Gastronomie mit Link findest du unter Genuss.</p><p><a class="bs-kaffee-btn bs-link-btn" href="/genuss.html#wirtschaften">🍽️ Gastronomie in Bad König</a></p></div>';
    return L.map(function (k) {
      var m = k.mittagstisch, tage = (m.tage || []).map(function (t) { return '<li><strong>' + esc(t.tag || '') + ':</strong> ' + (t.gerichte || []).map(function (g) { return esc(g[1] || '') + (g[3] ? ' (' + esc(g[3]) + ' €)' : ''); }).join(', ') + '</li>'; }).join('');
      return '<div class="bs-hit"><h3>' + esc(k.emoji || '🍲') + ' ' + esc(m.titel || 'Mittagstisch') + ' – ' + esc(k.name) + '</h3>' + (tage ? '<ul>' + tage + '</ul>' : '') + (m.text ? '<p>' + esc(m.text) + '</p>' : '') + '<p><a class="bs-kaffee-btn bs-link-btn" href="' + esc(k.url) + '#mittag">Ganze Karte</a>' + (k.telefon ? ' <a class="bs-kaffee-btn bs-link-btn" href="tel:' + esc(k.telefon.replace(/[^\d+]/g, '')) + '">📞 ' + esc(k.telefon) + '</a>' : '') + '</p></div>';
    }).join('') + '<p class="bs-src">Quelle: die Gastronomiebetriebe selbst (per Mail an BDKNG) · Angaben ohne Gewähr</p>';
  }
  function karteAntwort(q) {
    var k = data.karte; if (!k) return null;
    var l = q.toLowerCase(), knopf = /speisekarte|kebab ?(&|und) ?pizzahaus|dönerhaus|döner haus|dönerladen/.test(l);
    var preis = /was kostet|kostet|preis|wie teuer|€|euro/.test(l);
    var GER = /döner|drehspie|dürüm|durum|yufka|pomm-döner|jumbo|junior|bowl|kochkäse|teller|iskender|lahmacun|pide|pizza|calzone|falafel|salat|pommes|nuggets|schnitzel|börek|ayran|cola|fanta|sprite|bier|red ?bull|margherita|funghi|hawaii|salami|tonno|kentucky|formaggi|sucuk/;
    if (!knopf && !(preis && GER.test(l))) return null;
    var tel = k.telefon.replace(/\s/g, ''), kopf = '<div class="bs-hit"><h3>🥙 ' + esc(k.name) + '</h3>';
    var fuss = '<p><a class="bs-kaffee-btn bs-link-btn" href="/speisekarte-kebab.html">🥙 Ganze Speisekarte</a> <a class="bs-kaffee-btn bs-link-btn" href="tel:+49' + tel.slice(1) + '">📞 ' + esc(k.telefon) + '</a></p></div><p class="bs-src">Quelle: Speisekarte des Kebab &amp; Pizzahauses Bad König · ' + esc(k.stand.replace(/^Speisekarte \(Flyer\) vom /, 'Stand ')) + '</p>';
    var info = '<p>📍 ' + esc(k.adresse) + '<br>🕘 ' + esc(k.zeiten) + '<br>🛵 ' + esc(k.liefer) + '</p><p><strong>🔥 ' + esc(k.aktion.replace('Aktion: ', '')) + '</strong></p>';
    if (knopf && !preis) return kopf + '<p><a href="/speisekarte-kebab.html"><img src="/assets/speisekarte/kebab-pizzahaus-bad-koenig.webp" alt="Speisekarte Kebab &amp; Pizzahaus" style="width:100%;border-radius:12px;display:block" loading="lazy"></a></p>' + info + fuss;
    var w = l.replace(/[?!.,]/g, ' ').split(/\s+/).filter(function (x) { return x.length > 2 && !/^(was|kostet|kosten|wie|teuer|ein|eine|einen|der|die|das|beim|bei|im|mit|und|preis|euro|gibt|es|ist|bad|könig|kebab|pizzahaus|haus)$/.test(x); });
    var hits = [];
    k.gruppen.forEach(function (g) { g.liste.forEach(function (z) {
      var t = (g.titel + ' ' + z[1] + ' ' + z[2]).toLowerCase().replace('durum', 'dürüm');
      if (w.length && w.every(function (x) { return t.indexOf(x.replace('durum', 'dürüm').replace(/s$/, '')) >= 0; })) hits.push([g, z]);
    }); });
    if (!hits.length) return null;
    return kopf + '<ul>' + hits.slice(0, 12).map(function (h) { var z = h[0].spalten, p = h[1].slice(3).filter(Boolean); return '<li>' + (h[1][0] ? esc(h[1][0]) + ' · ' : '') + '<strong>' + esc(h[1][1].replace(/^NEU /, '')) + '</strong>' + (h[1][2] ? ' – ' + esc(h[1][2]) : '') + ': <strong>' + p.map(function (x, i) { return esc(x) + ' €' + (z.length > 1 && p.length > 1 ? ' (' + esc(z[i]) + ')' : ''); }).join(' / ') + '</strong></li>'; }).join('') + '</ul>' + (hits.length > 12 ? '<p>… und mehr auf der Karte.</p>' : '') + '<p><small>🔥 ' + esc(k.aktion.replace('Aktion: ', '')) + '</small></p>' + fuss;
  }
  function serviceAntwort(q) {
    var l = q.toLowerCase();
    if (/grünschnitt|gruenschnitt|bauhof|grüngut/.test(l)) {
      var g = wissen(/Grünschnitt/); if (!g) return null;
      var ss = g.text.split(/(?<=\.)\s+(?=[A-ZÄÖÜ])/).filter(function (x) { return !/Hotline/.test(x); });
      var naechst = ss.filter(function (x) { return /Nächster|nächste/.test(x); });
      var rest = ss.filter(function (x) { return naechst.indexOf(x) < 0; });
      var top = naechst.length ? '<p class="bs-gruen-next"><strong>📅 ' + esc(naechst.join(' ').replace(/^Nächster Grünschnitt-Termin:\s*/, 'Nächster Termin: ').replace(/\.$/, '')) + '</strong></p>' : '';
      var zeiten = rest.filter(function (x) { return /Annahmezeiten|Uhr/.test(x); }), ort = rest.filter(function (x) { return zeiten.indexOf(x) < 0; });
      return '<div class="bs-hit"><h3>Grünschnitt am Bauhof</h3>' + top + (zeiten.length ? '<p>🕘 ' + esc(zeiten.join(' ')) + '</p>' : '') + (ort.length ? '<p>📍 ' + esc(ort.join(' ')) + '</p>' : '') + '<p>Fragen zur Müllabfuhr: Hotline 0800 9600100 (kostenlos).</p></div>' + wQuelle(g);
    }
    if (/notfall,|notruf|apotheke|notdienst|bereitschaft|ärzte|arzt|116 ?117|zahnarzt|giftnotruf|störungsdienst/.test(l)) {
      var ap = wissen(/Apotheken-Notdienst/), nt = wissen(/Notruftafel/), nd = wissen(/Bereitschaftsdienst/);
      var tel = function (n, nr) { return '<li>' + esc(n) + ': <a href="tel:' + nr.replace(/[^\d+]/g, '') + '"><strong>' + esc(nr) + '</strong></a></li>'; };
      var h = '<div class="bs-hit"><h3>🚨 Notruf</h3><ul>' + tel('Feuerwehr, Notarzt, Rettungsdienst', '112') + tel('Polizei', '110') + '</ul></div>';
      var apOk = ap && (!ap.gueltig_bis || ap.gueltig_bis >= heute());
      h += '<div class="bs-hit"><h3>💊 Apotheken-Notdienst</h3>' + (apOk ? '<p>' + esc(ap.text) + '</p>' : '') + '<p><a class="bs-kaffee-btn bs-link-btn" href="https://www.aponet.de/apotheke/notdienstsuche" target="_blank" rel="noopener">Notdienst heute finden (aponet.de, PLZ 64732)</a></p></div>';
      if (nt) {
        var li = nt.text.split(/\.\s+/).map(function (x) { var mm = x.replace(/\.$/, '').match(/^(.*?)\s+((?:0|1)[\d \/-]*\d)$/); return mm && !/^(Polizei-Notruf|Feuerwehr-Notruf|Notarzt)/.test(mm[1]) ? tel(mm[1], mm[2].replace('/', ' ')) : ''; }).join('');
        h += '<div class="bs-hit"><h3>📞 Ärzte, Störungen und weitere Nummern</h3><ul>' + li + '</ul>' + (nd ? '<p><small>' + esc((nd.text.match(/Die ÄBD-Zentrale[^]*?Uhr\./) || [''])[0]) + '</small></p>' : '') + '</div>';
      }
      return h + (nt ? wQuelle(nt) : '') + (apOk ? '<p class="bs-src">Apotheken-Notdienst: <a href="' + esc(ap.url) + '" target="_blank" rel="noopener">Bad Königer Stadtnachrichten</a></p>' : '');
    }
    if (/therme|hallenbad|schwimmbad(?!str)|thermalbad|sauna|salzgrotte|baden gehen|schwimmen/.test(l)) {
      var th = wissen(/Odenwald-Therme/); if (!th) return null;
      var ts = th.text.split(/(?<=\.)\s+(?=[A-ZÄÖÜ])/).filter(function (x) { return !/https?:/.test(x); });
      var son = ts.filter(function (x) { return /^Sonder/.test(x); })[0] || '';
      var rest = ts.filter(function (x) { return x !== son; });
      var sonder = son.replace(/^Sonder-Öffnungszeiten:\s*/, '').replace(/\.$/, '').split(/;\s*/).filter(function (x) { var m = x.match(/(\d{2})\.(\d{2})\.(\d{4})(?![\s\S]*\d{2}\.\d{2}\.\d{4})/); return !m || (m[3] + '-' + m[2] + '-' + m[1]) >= heute(); });
      return '<div class="bs-hit"><h3>♨️ Odenwald-Therme Bad König</h3><ul>' + rest.map(function (x) { return '<li>' + esc(x.replace(/\.$/, '')) + '</li>'; }).join('') + '</ul>' + (sonder.length ? '<p><strong>Abweichende Zeiten:</strong></p><ul>' + sonder.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ul>' : '') + '<p><a class="bs-kaffee-btn bs-link-btn" href="https://ampel.odenwald-therme.de/thermalbad.php" target="_blank" rel="noopener">Wie voll ist es gerade?</a> <a class="bs-kaffee-btn bs-link-btn" href="https://www.odenwald-therme.de/eintrittspreise/" target="_blank" rel="noopener">Eintrittspreise</a></p></div><p class="bs-src">Quelle: <a href="' + esc(th.url) + '" target="_blank" rel="noopener">Odenwald-Therme</a> · Angaben ohne Gewähr</p>';
    }
    if (/bürgerbus|buergerbus/.test(l)) { var bb = wissen(/Bürgerbus/); if (bb) return '<div class="bs-hit"><h3>🚌 Bürgerbus Bad König</h3><p>' + esc(bb.text) + '</p></div>' + wQuelle(bb); }
    if (/parken|parkpl|parkhaus|brötchentaste|e-mobil|emobil|lades|laden.*auto|e-auto|elektroauto/.test(l)) {
      var pk = wissen(/Parken und E-Lade/); if (!pk) return null;
      var saetze = pk.text.split(/(?<!\bu\. a)\.\s+(?=[A-ZÄÖÜ])/).map(function (x) { return x.replace(/\.$/, ''); });
      var lade = saetze.filter(function (x) { return /^E-Ladesäulen/.test(x); }), rest = saetze.filter(function (x) { return !/^E-Ladesäulen/.test(x); });
      var fett = function (x) { var i = x.indexOf(':'); return i > 0 && i < 60 ? '<strong>' + esc(x.slice(0, i)) + '</strong>' + esc(x.slice(i)) : esc(x); };
      return '<div class="bs-hit"><h3>🅿️ Parken in Bad König</h3><ul>' + rest.map(function (x) { return '<li>' + fett(x) + '</li>'; }).join('') + '</ul></div>' + (lade.length ? '<div class="bs-hit"><h3>⚡ E-Ladesäulen</h3><ul>' + lade[0].replace(/^E-Ladesäulen:\s*/, '').split(/,\s*/).map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ul></div>' : '') + wQuelle(pk);
    }
    if (/katastroph|krisenfall|stromausfall|sirene|warntag|warnung|evakuier|bevölkerungsschutz|schweinepest/.test(l)) {
      var BS = 'https://www.badkoenig.de/leben-wohnen/schutz-hilfe/bevoelkerungsschutz/';
      return '<div class="bs-hit"><h3>⚠️ Was tun im Katastrophenfall?</h3><ul><li><strong>Notruf:</strong> Feuerwehr und Rettungsdienst <a href="tel:112">112</a>, Polizei <a href="tel:110">110</a>.</li><li><strong>Warnungen:</strong> Warn-App <a href="https://www.bbk.bund.de/DE/Warnung-Vorsorge/Warn-App-NINA/warn-app-nina_node.html" target="_blank" rel="noopener">NINA</a>, Radio (hr), Sirenen und Cell Broadcast. Aktuelle Warnungen auch unter <a href="/wichtig.html">Wichtige Meldungen</a>.</li><li><strong>Vorsorge:</strong> Vorrat für 10 Tage, Notgepäck, wichtige Dokumente griffbereit – Checklisten beim <a href="https://www.bbk.bund.de/DE/Warnung-Vorsorge/Vorsorge/vorsorge_node.html" target="_blank" rel="noopener">BBK</a>.</li></ul></div><div class="bs-hit"><h3>🏛️ Infos der Stadt Bad König</h3><p>Die Stadt arbeitet dabei eng mit Feuerwehr, Rettungsdienst, THW und Freiwilligen zusammen. Eigene Hinweise gibt es zu:</p><ul><li><a href="' + BS + 'stromausfall/" target="_blank" rel="noopener">Stromausfall</a></li><li><a href="' + BS + 'afrikanische-schweinepest/" target="_blank" rel="noopener">Afrikanische Schweinepest</a></li><li><a href="' + BS + 'bundesweiter-warntag/" target="_blank" rel="noopener">Warntag</a></li></ul><p><a class="bs-kaffee-btn bs-link-btn" href="' + BS + '" target="_blank" rel="noopener">Bevölkerungsschutz bei der Stadt</a></p></div><p class="bs-src">Quellen: <a href="' + BS + '" target="_blank" rel="noopener">Stadt Bad König</a>, BBK</p>';
    }
    return null;
  }
  var KAFFEE = 'https://bdkng.de/kaffee/';
  // Daumen hoch/runter: anonym, nur Zählung (keine IP, keine Cookies)
  function stimme(v, w, q) { try { var d = JSON.stringify({ p: location.pathname, n: 0, v: v, w: w, q: String(q || '').slice(0, 80) }), u = 'https://n8n.sagmeister.io/webhook/bdkng-zugriff'; if (navigator.sendBeacon) navigator.sendBeacon(u, new Blob([d], { type: 'text/plain' })); else fetch(u, { method: 'POST', body: d, mode: 'no-cors', keepalive: true }); } catch (e) {} }
  window.bdkngStimme = stimme;
  var letzteFrage = '';
  function zeige(h) {
    out.innerHTML = h + '<div class="bs-tools"><button type="button" class="bs-speak">🔊 Vorlesen</button><span class="bs-rate"><span>Hilfreich?</span><button type="button" class="bs-d" data-v="hoch" aria-label="Antwort hilfreich">👍</button><button type="button" class="bs-d" data-v="runter" aria-label="Antwort nicht hilfreich">👎</button></span></div>';
      [].forEach.call(out.querySelectorAll('.bs-d'), function (b) { b.addEventListener('click', function () { stimme(b.getAttribute('data-v'), 'ki', letzteFrage); var r = out.querySelector('.bs-rate'); r.innerHTML = b.getAttribute('data-v') === 'hoch' ? '<span>Danke! 💚</span>' : '<span>Danke – wir verbessern das. <a href="/kontakt.html?thema=hinweis">Was fehlt?</a></span>'; }); });
      var sp = out.querySelector('.bs-speak');
      if (!window.speechSynthesis) sp.hidden = true; else sp.addEventListener('click', function () {
        window.speechSynthesis.cancel(); var u = new SpeechSynthesisUtterance(out.innerText.replace('🔊 Vorlesen', '')); u.lang = 'de-DE'; window.speechSynthesis.speak(u);
      });
  }
  function ki(q, fb) {
    letzteFrage = q;
    out.innerHTML = '<p class="bs-load">Ich schaue genauer nach …</p>';
    var c = new AbortController(), t = setTimeout(function () { c.abort(); }, 75000);
    fetch('https://n8n.sagmeister.io/webhook/bdkng-frage', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ q: q }), signal: c.signal })
      .then(function (r) { return r.json(); }).then(function (j) {
        clearTimeout(t);
        if (j.limit) return zeige('<div class="bs-kaffee"><p><strong>Die KI-Suche hat gerade ihr Limit erreicht.</strong> ☕</p><p>BDKNG ist ein privates Angebot ohne Paywall. Die KI-Suche kostet pro Frage ein paar Cent. Wenn du magst, gib mir einen Kaffee aus – das hilft auch beim Ziel, eine eigene BDKNG-App für iPhone und Android anzubieten. Freiwillig, danke dir! 🙏</p><p><a class="bs-kaffee-btn" href="' + KAFFEE + '" target="_blank" rel="noopener">☕ Kaffee ausgeben</a></p><p class="bs-note">Müll, Termine und Stichworte kannst du weiterhin suchen. Die KI-Suche ist bald wieder da.</p></div>');
        zeige('<p>' + esc(j.antwort || 'Dazu habe ich nichts gefunden.').replace(/\n+/g, '<br>') + '</p><p class="bs-note">KI-Antwort aus den Infos dieser Seite – bitte bei Wichtigem die genannte Quelle prüfen.</p>');
      }).catch(function () { clearTimeout(t); if (fb) return zeige(fb); zeige('<p>Dazu habe ich auf dieser Seite nichts gefunden. Du kannst uns einen Hinweis über das <a href="/kontakt.html?thema=hinweis">Kontaktformular</a> schicken.</p>'); });
  }
  (function () {
    var fld = input.closest('.bs-field'); if (!fld) return;
    var x = document.createElement('button'); x.type = 'button'; x.className = 'bs-clear'; x.hidden = true; x.setAttribute('aria-label', 'Eingabe löschen'); x.textContent = '✕';
    fld.appendChild(x);
    function sync() { x.hidden = !input.value; }
    input.addEventListener('input', sync);
    x.addEventListener('click', function () { input.value = ''; sync(); out.hidden = true; out.innerHTML = ''; input.focus(); });
    form.addEventListener('submit', function () { setTimeout(sync, 0); });
    out.addEventListener('click', function () { setTimeout(sync, 0); });
    setInterval(sync, 600);
  })();
  form.addEventListener('submit', function (e) { e.preventDefault(); antworten(input.value); });
  out.addEventListener('click', function (e) { var b = e.target.closest('.bs-chip'); if (b) { input.value = b.getAttribute('data-q'); antworten(input.value); } });
  (function () { var ex = box.querySelector('.bs-examples'), inn = box.querySelector('.bs-ex-inner'); if (!ex) return;
    function breite() { if (!inn) return; inn.style.width = ''; if (getComputedStyle(inn).display !== 'flex') return; var bs = inn.querySelectorAll('.bs-example'), sum = 0, max = 0; bs.forEach(function (b) { var w = b.getBoundingClientRect().width + 8; sum += w; if (w > max) max = w; }); inn.style.width = Math.max(ex.clientWidth, Math.ceil(sum / 2 + max)) + 'px'; }
    breite(); window.addEventListener('resize', function () { breite(); ende(); }); if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { breite(); ende(); });
    var wrap = document.createElement('div'); wrap.className = 'bs-ex-wrap'; ex.parentNode.insertBefore(wrap, ex); wrap.appendChild(ex);
    var pl = document.createElement('button'), pr = document.createElement('button'); pl.type = pr.type = 'button'; pl.className = 'bs-ex-pfeil l'; pr.className = 'bs-ex-pfeil r'; pl.textContent = '‹'; pr.textContent = '›'; pl.setAttribute('aria-label', 'Weitere Fragen links'); pr.setAttribute('aria-label', 'Weitere Fragen rechts'); wrap.appendChild(pl); wrap.appendChild(pr);
    pl.addEventListener('click', function () { ex.scrollBy({ left: -ex.clientWidth * 0.8 }); }); pr.addEventListener('click', function () { ex.scrollBy({ left: ex.clientWidth * 0.8 }); });
    ex.addEventListener('wheel', function (e) { if (Math.abs(e.deltaY) > Math.abs(e.deltaX) && ex.scrollWidth > ex.clientWidth) { var vor = ex.scrollLeft; ex.scrollLeft += e.deltaY; if (ex.scrollLeft !== vor) e.preventDefault(); } }, { passive: false });
    function ende() { var a = ex.scrollLeft <= 4, z = ex.scrollLeft + ex.clientWidth >= ex.scrollWidth - 4; ex.classList.toggle('am-ende', z); ex.classList.toggle('am-start', a); pl.hidden = a; pr.hidden = z; } ex.addEventListener('scroll', ende, { passive: true }); window.addEventListener('resize', ende); ende(); })();
  box.querySelectorAll('button.bs-example').forEach(function (b) { b.addEventListener('click', function () { input.value = b.textContent; antworten(input.value); }); });
  input.addEventListener('focus', laden, { once: true });
  var SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) { mic.hidden = true; } else {
    var rec = null;
    mic.addEventListener('click', function () {
      if (rec) { rec.stop(); return; }
      rec = new SR(); rec.lang = 'de-DE'; rec.interimResults = false; rec.maxAlternatives = 1;
      mic.classList.add('on'); mic.setAttribute('aria-pressed', 'true');
      rec.onresult = function (e) { input.value = e.results[0][0].transcript; antworten(input.value); };
      rec.onend = function () { rec = null; mic.classList.remove('on'); mic.setAttribute('aria-pressed', 'false'); };
      rec.onerror = function () { rec = null; mic.classList.remove('on'); };
      rec.start();
    });
  }

  (function () {
    var K = 'bdkng-kaffee-zu', zu = 0;
    try { zu = +localStorage.getItem(K) || 0; } catch (e) {}
    if (Date.now() - zu < 14 * 864e5) return;
    var d = document.createElement('div'); d.className = 'bs-hint';
    d.innerHTML = '<span class="bs-cup" aria-hidden="true">☕</span><span class="bs-txt"><strong>BDKNG ist privat und ohne Paywall.</strong> Wenn dir die Infos helfen, freue ich mich über einen Kaffee. Ziel ist eine eigene BDKNG-App für iPhone und Android – jede Spende hilft dabei. Freiwillig, danke dir!</span><a class="bs-gift" href="https://bdkng.de/kaffee/" target="_blank" rel="noopener">Kaffee ausgeben</a><button type="button" aria-label="Hinweis schließen">×</button>';
    d.querySelector('button').addEventListener('click', function () { try { localStorage.setItem(K, Date.now()); } catch (e) {} d.remove(); });
    box.insertAdjacentElement('afterend', d);
  })();
})();
(function(){var t=document.getElementById('daumenTop');if(!t)return;
 try{if(localStorage.getItem('bdkng_daumen')){t.innerHTML='<span>Danke für dein Feedback! 💚 Das Angebot wird laufend verbessert und weiterentwickelt.</span>';return}}catch(e){}
 [].forEach.call(t.querySelectorAll('button'),function(b){b.addEventListener('click',function(){var v=b.getAttribute('data-v');if(window.bdkngStimme)window.bdkngStimme(v,'seite','');try{localStorage.setItem('bdkng_daumen',v)}catch(e){}
  t.innerHTML=v==='hoch'?'<span>Danke! 💚 Erzähl es gern weiter.</span>':'<span>Danke für die ehrliche Meinung. <a href="/kontakt.html#feedback">Was sollen wir besser machen?</a></span>'})})})();
