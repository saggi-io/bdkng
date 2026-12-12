'use strict';
(function () {
  var box = document.getElementById('bdkng-kosten'); if (!box) return;
  fetch('/data/kosten.json', { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (k) {
    var eur = function (n) { return n.toFixed(2).replace('.', ',') + ' €'; };
    var mon = new Date().toLocaleDateString('sv-SE', { timeZone: 'Europe/Berlin' }).slice(0, 7); // Spenden zählen nur im eigenen Monat
    var summe = k.posten.filter(function (p) { return !p.ab || p.ab <= mon; }).reduce(function (s, p) { return s + p.monat; }, 0), sp = (!k.spenden_stand_monat || k.spenden_stand_monat === mon) ? (k.spenden_monat || 0) : 0, pz = Math.min(100, Math.round(sp / summe * 100));
    box.querySelector('.ks-summe').textContent = eur(summe);
    box.querySelector('.kosten-balken i').style.width = pz + '%';
    box.querySelector('.ks-sp').textContent = 'gespendet: ' + eur(sp);
    box.title = 'Server, Domains und KI – dein Kaffee hilft beim Betrieb und beim Ziel einer eigenen BDKNG-App.';
    box.hidden = false;
  }).catch(function () {});
})();
