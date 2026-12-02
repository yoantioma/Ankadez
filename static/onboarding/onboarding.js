/* AnkadeZ · parcours d’onboarding : feuille de précision du profil, filtre des profils, code à 6 chiffres. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* --- Feuille de précision du profil (étape 2) --- */
  var voile = $('[data-voile]');
  var dernierDeclencheur = null;
  function fermer() {
    $$('.feuille.ouverte').forEach(function (f) { f.classList.remove('ouverte'); });
    if (voile) voile.classList.remove('ouvert');
    if (dernierDeclencheur) dernierDeclencheur.focus();
    if (location.search.indexOf('profil=') > -1) history.replaceState(null, '', location.pathname);
  }
  function ouvrir(cle, declencheur) {
    var f = $('#feuille-' + cle);
    if (!f) return false;
    fermer();
    dernierDeclencheur = declencheur || null;
    f.classList.add('ouverte');
    if (voile) voile.classList.add('ouvert');
    var premier = f.querySelector('input:checked') || f.querySelector('input[type=radio]');
    if (premier) setTimeout(function () { premier.focus({ preventScroll: true }); }, 60);
    return true;
  }
  $$('[data-profil]').forEach(function (el) {
    el.addEventListener('click', function (e) {
      if (ouvrir(el.getAttribute('data-profil'), el)) e.preventDefault();
    });
  });
  $$('[data-fermer]').forEach(function (el) {
    el.addEventListener('click', function (e) { e.preventDefault(); fermer(); });
  });
  if (voile) voile.addEventListener('click', fermer);
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && $('.feuille.ouverte')) fermer(); });
  var ouverte = $('.feuille.ouverte');
  if (ouverte) { var r = ouverte.querySelector('input'); if (r) r.focus({ preventScroll: true }); }

  /* --- Barre « Quel est votre profil ? » : filtre la liste --- */
  var filtre = $('[data-filtre]');
  if (filtre) {
    var norm = function (s) { return s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); };
    var lignes = $$('.ligne-profil');
    var aucun = $('[data-aucun]');
    filtre.addEventListener('input', function () {
      var t = norm(filtre.value.trim()), n = 0;
      lignes.forEach(function (l) {
        var ok = !t || norm(l.getAttribute('data-nom')).indexOf(t) > -1;
        l.hidden = !ok; if (ok) n++;
      });
      if (aucun) aucun.hidden = n > 0;
    });
    var go = $('[data-filtre-go]');
    if (go) go.addEventListener('click', function () {
      var premiere = lignes.filter(function (l) { return !l.hidden; })[0];
      if (filtre.value.trim() && premiere) premiere.click(); else filtre.focus();
    });
    filtre.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); go && go.click(); } });
  }

  /* --- Code à 6 chiffres : cases, clavier, compte à rebours --- */
  var saisie = $('[data-code-saisie]');
  if (saisie) {
    var cases = $$('.case-code');
    var form = saisie.form;
    var maj = function () {
      var v = saisie.value.replace(/\D/g, '').slice(0, 6);
      saisie.value = v;
      cases.forEach(function (c, i) {
        c.textContent = v[i] || '';
        c.classList.toggle('active', i === Math.min(v.length, 5) && v.length < 6);
      });
      if (v.length === 6) setTimeout(function () { form.requestSubmit ? form.requestSubmit() : form.submit(); }, 150);
    };
    saisie.addEventListener('input', maj);
    $('[data-cases]').addEventListener('click', function () { saisie.focus(); });
    $$('[data-touche]').forEach(function (b) {
      b.addEventListener('click', function () {
        var t = b.getAttribute('data-touche');
        saisie.value = t === '⌫' ? saisie.value.slice(0, -1) : (saisie.value + t).slice(0, 6);
        maj();
      });
    });
    // Le clavier de l’écran remplace le clavier natif sur téléphone ; sur ordinateur on tape directement.
    if (window.matchMedia('(min-width: 1024px)').matches) saisie.focus();
    document.addEventListener('keydown', function (e) {
      if (document.activeElement === saisie) return;
      if (/^\d$/.test(e.key)) { saisie.value = (saisie.value + e.key).slice(0, 6); maj(); }
      else if (e.key === 'Backspace') { saisie.value = saisie.value.slice(0, -1); maj(); }
    });
    var zone = $('[data-renvoyer]'), compte = $('[data-compte]');
    var reelle = zone && zone.closest('[data-renvoyer-form]');  // renvoi réel (code par e-mail) ou simulé (SMS)
    var reste = zone && zone.hasAttribute('data-attente') ? parseInt(zone.getAttribute('data-attente'), 10) || 0 : 59;
    var finir = function () {
      if (reelle) { zone.innerHTML = '<button type="submit">Renvoyer le code</button>'; return; }
      zone.innerHTML = '<button type="button">Renvoyer le code</button>';
      zone.querySelector('button').addEventListener('click', function () { zone.textContent = 'Nouveau code envoyé.'; });
    };
    if (zone && compte && reste > 0) {
      var minuteur = setInterval(function () {
        reste -= 1;
        if (reste <= 0) { clearInterval(minuteur); finir(); return; }
        compte.textContent = '0:' + (reste < 10 ? '0' : '') + reste;
      }, 1000);
    } else if (zone && !reelle && !zone.querySelector('button')) { finir(); }
  }
})();
