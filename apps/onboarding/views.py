"""Parcours d’onboarding AnkadeZ en 8 étapes (CDC v4, section 3).

Accueil → précision du profil (feuille) → écrans d’onboarding → compte → informations → confidentialité
→ diagnostic ou monde idéal → tableau de bord. L’état du parcours vit dans la session : aucun compte n’est créé
en base et aucun SMS n’est envoyé à ce stade (le code à 6 chiffres est simulé).
"""
import re

from django import forms
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from apps.accounts import codes

from . import contenu as C
from .mise import mise
from .compte import EmailDejaUtilise, creer_compte, email_disponible, enregistrer_etape7

CLE = 'onboarding'


# --- État du parcours -----------------------------------------------------------------------------

def _etat(request):
    return request.session.setdefault(CLE, {})


def _maj(request, **valeurs):
    etat = _etat(request)
    etat.update(valeurs)
    request.session.modified = True
    return etat


def _profil(cle):
    p = C.PROFILS.get(cle)
    if not p:
        raise Http404('Profil inconnu')
    return p


def _ctx(request, profil=None, **extra):
    etat = _etat(request)
    ctx = {'etat': etat, 'profil': profil, 'lang': etat.get('lang', 'fr'), 'tagline': C.TAGLINE}
    ctx.update(extra)
    return ctx


def _compte_ok(etat):
    return etat.get('compte_ok')


# --- Accueil et précision du profil ---------------------------------------------------------------

@require_http_methods(['GET', 'POST'])
def accueil(request):
    """Étape 1 (accueil) et étape 2 (feuille de précision du profil, ouverte par JS ou par ?profil=)."""
    erreur = None
    ouvert = request.GET.get('profil')
    if request.method == 'POST':
        cle = request.POST.get('profil', '')
        p = _profil(cle)
        sous = request.POST.get('sous_profil', '')
        domaines = request.POST.getlist('domaines')
        if p['sous_profils'] and sous not in p['sous_profils']:
            erreur, ouvert = 'Choisissez une réponse pour continuer.', cle
        elif p.get('domaines') and not domaines:
            erreur, ouvert = 'Choisissez au moins un domaine d’intervention.', cle
        else:
            request.session[CLE] = {'lang': _etat(request).get('lang', 'fr'), 'profil': cle, 'sous_profil': sous,
                                    'domaines': [d for d in domaines if d in p.get('domaines', [])]}
            return redirect('onboarding:intro', profil=cle, n=1)
    if ouvert and ouvert not in C.PROFILS:
        ouvert = None
    return render(request, 'onboarding/accueil.html', _ctx(
        request,
        tuiles=[C.PROFILS[k] for k in C.TUILES], liste=[C.PROFILS[k] for k in C.LISTE],
        grille=[C.PROFILS[k] for k in C.GRILLE], profils=C.PROFILS, ouvert=ouvert, erreur=erreur,
        selection=request.POST.get('sous_profil'), domaines_sel=request.POST.getlist('domaines')))


def langue(request, code):
    """Choix FR / EN sur l’accueil, mémorisé pour tout le parcours."""
    if code in ('fr', 'en'):
        _maj(request, lang=code)
    suite = request.GET.get('suite') or reverse('onboarding:accueil')
    return redirect(suite if suite.startswith('/') and not suite.startswith('//') else reverse('onboarding:accueil'))


def conditions(request):
    return render(request, 'onboarding/legal.html', _ctx(request, page='conditions'))


def donnees(request):
    return render(request, 'onboarding/legal.html', _ctx(request, page='donnees'))


# --- Étape 3 : écrans d’onboarding propres au profil ----------------------------------------------

def intro(request, profil, n):
    p = _profil(profil)
    etat = _etat(request)
    if etat.get('profil') != profil:
        # Arrivée directe par lien (profil sans sous-profil, ou lien partagé) : on (re)démarre le parcours.
        if p['sous_profils']:
            return redirect(reverse('onboarding:accueil') + f'?profil={profil}')
        request.session[CLE] = {'lang': etat.get('lang', 'fr'), 'profil': profil, 'sous_profil': '', 'domaines': []}
    total = len(p['intros'])
    if not 1 <= n <= total:
        raise Http404
    nom, titre, texte = p['intros'][n - 1]
    dernier = n == total
    suite = reverse('onboarding:compte', args=[profil]) if dernier else reverse('onboarding:intro', args=[profil, n + 1])
    retour = reverse('onboarding:intro', args=[profil, n - 1]) if n > 1 else (
        reverse('onboarding:accueil') + (f'?profil={profil}' if p['sous_profils'] else ''))
    return render(request, 'onboarding/intro.html', _ctx(
        request, p, **mise(p, 'intro', n), n=n, total=total, points=range(1, total + 1), nom=nom, titre=titre, texte=texte,
        visuel=f'onboarding/visuels/{profil}_{n}.html', dernier=dernier, suite=suite, retour=retour,
        passer=reverse('onboarding:compte', args=[profil])))


# --- Étape 4 : compte par téléphone (ou e-mail, ou Google) -----------------------------------------

def _chiffres(valeur):
    return re.sub(r'\D', '', valeur or '')


def _format_numero(chiffres):
    if len(chiffres) == 9:
        return f'{chiffres[0]} {chiffres[1:3]} {chiffres[3:5]} {chiffres[5:7]} {chiffres[7:9]}'
    return chiffres


INDICATIFS = [('+237', 'CM'), ('+33', 'FR'), ('+32', 'BE'), ('+49', 'DE'), ('+41', 'CH'), ('+44', 'GB'), ('+1', 'US/CA'),
              ('+39', 'IT'), ('+34', 'ES'), ('+225', 'CI'), ('+241', 'GA')]


@require_http_methods(['GET', 'POST'])
def compte(request, profil):
    p = _profil(profil)
    etat = _etat(request)
    if etat.get('profil') != profil:
        return redirect('onboarding:intro', profil=profil, n=1)
    if request.user.is_authenticated:
        _maj(request, compte_ok=True, mode_compte='connecte')
        return redirect('onboarding:informations', profil=profil)
    erreur = None
    indicatif = etat.get('indicatif', '+237')
    numero = etat.get('numero', '')
    canal = etat.get('canal', 'whatsapp')
    if request.method == 'POST':
        indicatif = request.POST.get('indicatif', '+237')
        if indicatif not in dict(INDICATIFS):
            indicatif = '+237'
        numero = _chiffres(request.POST.get('numero'))
        canal = 'sms' if request.POST.get('canal') == 'sms' else 'whatsapp'
        valide = len(numero) == 9 and numero[0] in '26' if indicatif == '+237' else 6 <= len(numero) <= 12
        if not valide:
            erreur = ('Entrez un numéro camerounais à 9 chiffres (ex. 6 77 12 34 56).' if indicatif == '+237'
                      else 'Entrez un numéro valide, sans l’indicatif.')
        else:
            _maj(request, indicatif=indicatif, numero=numero, canal=canal, mode_compte='telephone')
            return redirect('onboarding:code', profil=profil)
    return render(request, 'onboarding/compte.html', _ctx(
        request, p, **mise(p, 'compte'), erreur=erreur, indicatif=indicatif, numero=_format_numero(numero), canal=canal,
        indicatifs=INDICATIFS, retour=reverse('onboarding:intro', args=[profil, len(p['intros'])]), etape=1))


@require_http_methods(['GET', 'POST'])
def compte_email(request, profil):
    """Alternative au téléphone : un code à 6 chiffres est envoyé par e-mail (même mécanisme que la connexion)."""
    p = _profil(profil)
    if _etat(request).get('profil') != profil:
        return redirect('onboarding:intro', profil=profil, n=1)
    if request.user.is_authenticated:
        return redirect('onboarding:compte', profil=profil)
    erreur, info = None, None
    email = codes.email_en_attente(request, 'inscription') or _etat(request).get('email_compte', '')
    envoye = bool(codes.email_en_attente(request, 'inscription')) and not request.GET.get('changer')
    if request.method == 'POST':
        action = request.POST.get('action', 'envoyer')
        if action == 'verifier':
            try:
                verifie = codes.verifier(request, request.POST.get('code'), 'inscription')
                _maj(request, compte_ok=True, mode_compte='email', email_compte=verifie, email_verifie=verifie)
                return redirect('onboarding:informations', profil=profil)
            except codes.CodeErreur as e:
                erreur = str(e)
                envoye = bool(codes.email_en_attente(request, 'inscription'))
        else:
            email = (request.POST.get('email') or email or '').strip().lower()
            try:
                forms.EmailField().clean(email)
                if not email_disponible(email):
                    raise codes.CodeErreur('Un compte existe déjà avec cette adresse : connectez-vous.')
                codes.envoyer(request, email, 'inscription')
                _maj(request, email_compte=email)
                envoye, info = True, ('Nouveau code envoyé.' if action == 'renvoyer' else None)
            except forms.ValidationError:
                erreur, envoye = 'Entrez une adresse e-mail valide.', False
            except codes.CodeErreur as e:
                erreur = str(e)
                envoye = bool(codes.email_en_attente(request, 'inscription'))
    return render(request, 'onboarding/compte_email.html', _ctx(
        request, p, **mise(p, 'code'), erreur=erreur, info=info, envoye=envoye, email=email, cases=range(6),
        attente=min(codes.attente_restante(request), 59), retour=reverse('onboarding:compte', args=[profil]), etape=1))


def compte_google(request, profil):
    """Compte Google : la connexion OAuth n’est pas branchée dans ce prototype, on passe à l’étape suivante."""
    _profil(profil)
    if _etat(request).get('profil') != profil:
        return redirect('onboarding:intro', profil=profil, n=1)
    _maj(request, compte_ok=True, mode_compte='google')
    return redirect('onboarding:informations', profil=profil)


@require_http_methods(['GET', 'POST'])
def code(request, profil):
    p = _profil(profil)
    etat = _etat(request)
    if etat.get('profil') != profil:
        return redirect('onboarding:intro', profil=profil, n=1)
    if not etat.get('numero'):
        return redirect('onboarding:compte', profil=profil)
    erreur = None
    if request.method == 'POST':
        saisi = _chiffres(request.POST.get('code'))
        if len(saisi) != 6:
            erreur = 'Le code contient 6 chiffres.'
        else:
            _maj(request, compte_ok=True)
            return redirect('onboarding:informations', profil=profil)
    return render(request, 'onboarding/code.html', _ctx(
        request, p, **mise(p, 'code'), erreur=erreur, numero=f"{etat.get('indicatif', '+237')} {_format_numero(etat['numero'])}",
        canal='WhatsApp' if etat.get('canal') == 'whatsapp' else 'SMS', cases=range(6),
        touches=['1', '2', '3', '4', '5', '6', '7', '8', '9', '', '0', '⌫'],
        retour=reverse('onboarding:compte', args=[profil]), etape=1))


# --- Étape 5 : vos informations --------------------------------------------------------------------

class InfosStructure(forms.Form):
    prenom = forms.CharField(label='Prénom', max_length=60)
    nom = forms.CharField(label='Nom', max_length=60)
    email = forms.EmailField(label='E-mail professionnel')
    fonction = forms.CharField(label='Fonction', max_length=80)
    structure = forms.CharField(label='Nom de la structure', max_length=120)
    ville = forms.ChoiceField(label='Ville', choices=[(v, v) for v in C.VILLES])
    code_invitation = forms.CharField(label='Code d’invitation (facultatif)', max_length=30, required=False)


class InfosParticulier(forms.Form):
    prenom = forms.CharField(label='Prénom', max_length=60)
    nom = forms.CharField(label='Nom', max_length=60)
    email = forms.EmailField(label='E-mail')
    pays = forms.ChoiceField(label='Pays de résidence', choices=[(v, v) for v in C.PAYS_RESIDENCE])
    devise = forms.ChoiceField(label='Devise d’affichage', choices=C.DEVISES)
    ville_origine = forms.ChoiceField(label='Ville d’origine au Cameroun (facultatif)', required=False,
                                      choices=[('', '—')] + [(v, v) for v in C.VILLES if v != 'Autre'])
    code_invitation = forms.CharField(label='Code d’invitation (facultatif)', max_length=30, required=False)


EXEMPLES_STRUCTURE = {'prenom': 'Aïcha', 'nom': 'Ndongo', 'email': 'aicha.ndongo@sahelcredit.cm', 'fonction': 'Responsable PME',
                      'structure': 'Sahel Crédit SA', 'code_invitation': 'Ex. INCUB-2026'}
EXEMPLES_PARTICULIER = {'prenom': 'Serge', 'nom': 'Kamga', 'email': 'serge.kamga@gmail.com', 'code_invitation': 'Ex. B2M-PARIS'}


@require_http_methods(['GET', 'POST'])
def informations(request, profil):
    p = _profil(profil)
    etat = _etat(request)
    if etat.get('profil') != profil:
        return redirect('onboarding:intro', profil=profil, n=1)
    if not _compte_ok(etat):
        return redirect('onboarding:compte', profil=profil)
    particulier = p.get('particulier', False)
    Form = InfosParticulier if particulier else InfosStructure
    initial = dict(etat.get('infos', {}))
    if not initial:
        initial = {'ville': 'Yaoundé'} if not particulier else {'pays': 'France', 'devise': 'EUR'}
        if etat.get('email_compte'):
            initial['email'] = etat['email_compte']
        if request.user.is_authenticated:
            initial.update({'email': request.user.email, 'prenom': request.user.first_name, 'nom': request.user.last_name})
    # Adresse déjà prouvée par un code (e-mail) ou compte déjà connecté : c’est l’identifiant du compte, on ne la change pas ici.
    verrouille = etat.get('email_verifie') or (request.user.email if request.user.is_authenticated else None)
    donnees = None
    if request.method == 'POST':
        donnees = request.POST.copy()
        if verrouille:
            donnees['email'] = verrouille
    if verrouille:
        initial['email'] = verrouille
    form = Form(donnees, initial=initial)
    if verrouille:
        form.fields['email'].widget.attrs['readonly'] = 'readonly'
    exemples = EXEMPLES_PARTICULIER if particulier else EXEMPLES_STRUCTURE
    for nom, champ in form.fields.items():
        if nom in exemples:
            champ.widget.attrs['placeholder'] = exemples[nom]
    if request.method == 'POST' and form.is_valid() and not email_disponible(form.cleaned_data['email'], request.user):
        form.add_error('email', 'Un compte existe déjà avec cette adresse : connectez-vous.')
    if request.method == 'POST' and form.is_valid():
        _maj(request, infos=form.cleaned_data)
        return redirect('onboarding:confidentialite', profil=profil)
    retour = reverse('onboarding:code', args=[profil]) if etat.get('mode_compte') == 'telephone' else reverse('onboarding:compte', args=[profil])
    return render(request, 'onboarding/informations.html', _ctx(
        request, p, **mise(p, 'informations'), form=form, particulier=particulier, retour=retour, etape=2))


# --- Étape 6 : confidentialité et consentement ------------------------------------------------------

@require_http_methods(['GET', 'POST'])
def confidentialite(request, profil):
    p = _profil(profil)
    etat = _etat(request)
    if etat.get('profil') != profil:
        return redirect('onboarding:intro', profil=profil, n=1)
    if not etat.get('infos'):
        return redirect('onboarding:informations', profil=profil)
    nda = bool(p.get('financeur') or p.get('prestataire'))
    erreur = None
    if request.method == 'POST':
        ok = request.POST.get('cgu') and request.POST.get('donnees') and (not nda or request.POST.get('nda'))
        if not ok:
            erreur = 'Cochez chaque case pour continuer.' if nda else 'Cochez les deux cases pour continuer.'
        else:
            try:
                creer_compte(request, p, etat)
            except EmailDejaUtilise:
                return redirect('onboarding:informations', profil=profil)
            # La connexion renouvelle la session : on y replace l'état du parcours.
            request.session[CLE] = etat
            _maj(request, consentement={'cgu': True, 'donnees': True, 'nda': nda})
            if not p['questions']:
                return redirect('onboarding:tableau', profil=profil)  # « Je découvre » : pas de questions.
            return redirect('onboarding:avant', profil=profil)
    return render(request, 'onboarding/confidentialite.html', _ctx(
        request, p, **mise(p, 'confidentialite'), nda=nda, erreur=erreur, retour=reverse('onboarding:informations', args=[profil]), etape=3))


def _consenti(etat, profil):
    return etat.get('profil') == profil and etat.get('consentement')


# --- Étape 7 : diagnostic ou monde idéal ------------------------------------------------------------

def avant(request, profil):
    p = _profil(profil)
    etat = _etat(request)
    if not _consenti(etat, profil):
        return redirect('onboarding:confidentialite', profil=profil)
    if not p['questions']:
        return redirect('onboarding:tableau', profil=profil)
    return render(request, 'onboarding/avant.html', _ctx(
        request, p, **mise(p, 'avant'), retour=reverse('onboarding:confidentialite', args=[profil]),
        commencer=reverse('onboarding:question', args=[profil, 1])))


def _cle_groupe(i):
    return f'g{i}'


@require_http_methods(['GET', 'POST'])
def question(request, profil, n):
    p = _profil(profil)
    etat = _etat(request)
    if not _consenti(etat, profil):
        return redirect('onboarding:confidentialite', profil=profil)
    qs = p['questions']
    if not 1 <= n <= len(qs):
        raise Http404
    qd = qs[n - 1]
    reponses = etat.setdefault('reponses', {})
    actuelle = reponses.get(str(n), {})
    erreur = None
    if request.method == 'POST':
        rep, manque = {}, False
        if qd['options']:
            choisis = [o for o in request.POST.getlist('choix') if o in qd['options']]
            if not qd['multi']:
                choisis = choisis[:1]
            manque = manque or not choisis
            rep['choix'] = choisis
        for i, grp in enumerate(qd['groupes']):
            choisis = [o for o in request.POST.getlist(_cle_groupe(i)) if o in grp['options']]
            if not grp['multi']:
                choisis = choisis[:1]
            manque = manque or not choisis
            rep[_cle_groupe(i)] = choisis
        if qd['champ']:
            rep['champ'] = (request.POST.get('champ') or '').strip()[:80]
            manque = manque or not rep['champ']
        if manque:
            erreur = 'Choisissez une réponse pour continuer.'
            actuelle = rep
        else:
            reponses[str(n)] = rep
            request.session.modified = True
            if n < len(qs):
                return redirect('onboarding:question', profil=profil, n=n + 1)
            etat = _maj(request, etape7=True)
            diag = None
            if profil == 'pme':
                diag = score_pme(etat)
            elif profil == 'collectivite':
                diag = indice_collectivite(etat)
            enregistrer_etape7(request.user, p, etat, diag)
            return redirect('onboarding:resultat', profil=profil)
    groupes = [{'cle': _cle_groupe(i), 'titre': g['titre'], 'options': g['options'], 'multi': g['multi'],
                'choisis': actuelle.get(_cle_groupe(i), [])} for i, g in enumerate(qd['groupes'])]
    # Pré-remplissage du pays et de la devise de la Diaspora depuis « Vos informations ».
    if profil == 'diaspora' and n == 2 and not actuelle:
        infos = etat.get('infos', {})
        groupes[0]['choisis'] = [infos.get('pays')] if infos.get('pays') else []
        groupes[1]['choisis'] = [infos.get('devise')] if infos.get('devise') else []
    libelle = 'Diagnostic' if p['mode'] == 'diagnostic' else 'Monde idéal'
    retour = reverse('onboarding:question', args=[profil, n - 1]) if n > 1 else reverse('onboarding:avant', args=[profil])
    return render(request, 'onboarding/question.html', _ctx(
        request, p, **mise(p, 'question', n), n=n, total=len(qs), segments=range(1, len(qs) + 1), q=qd, libelle=libelle,
        choisis=actuelle.get('choix', []), groupes=groupes, champ=actuelle.get('champ', ''), erreur=erreur,
        retour=retour, plus_tard=reverse('onboarding:tableau', args=[profil]) + '?plus_tard=1'))


# --- Résultats ---------------------------------------------------------------------------------------

def _rep(etat, n, cle='choix'):
    return etat.get('reponses', {}).get(str(n), {}).get(cle, [])


def score_pme(etat):
    """Pré-score déclaré (niveau D) : somme des cases cochées à l’écran « Qu’avez-vous déjà ? » (CDC v4, 4.1)."""
    coches = set(_rep(etat, 5))
    score = sum(poids for _, libelle, poids, _ in C.CASES_PME if libelle in coches)
    manquants = [c for c in C.CASES_PME if c[1] not in coches]
    actions = [{'texte': c[3], 'gain': c[2]} for c in sorted(manquants, key=lambda c: -c[2])[:3]]
    accompagnateurs = []
    for c in manquants:
        a = C.ACCOMPAGNATEURS_PME[c[0]]
        if a not in accompagnateurs:
            accompagnateurs.append(a)
    lecture = next(phrase for seuil, phrase in C.LECTURE_SCORE if score >= seuil)
    return {'score': score, 'actions': actions, 'accompagnateurs': accompagnateurs[:3], 'lecture': lecture}


def indice_collectivite(etat):
    """Indice d’attractivité déclaré. Les poids sont provisoires : à fixer avec Back2Mboa (CDC v4, 4.3)."""
    score = 30
    score += {'Aucun pour l’instant': 0, '1 à 3': 8, '4 à 10': 12, 'Plus de 10': 14}.get((_rep(etat, 3) or [''])[0], 0)
    score += {'Moins de 100 M FCFA': 4, '100 à 500 M FCFA': 8, '500 M à 2 Md FCFA': 12, 'Plus de 2 Md FCFA': 14}.get((_rep(etat, 4) or [''])[0], 0)
    partenaires = [x for x in _rep(etat, 5) if x != 'Aucun pour l’instant']
    score += 4 * len(partenaires) + 2 * min(len(_rep(etat, 2)), 3)
    score = min(score, 78)
    actions = [{'texte': 'Publiez vos 3 projets prioritaires', 'gain': 10},
               {'texte': 'Cartographiez vos filières', 'gain': 7},
               {'texte': 'Invitez les PME de votre commune' if etat.get('sous_profil') != 'Région' else 'Invitez les PME de votre région', 'gain': 5}]
    lecture = next(phrase for seuil, phrase in C.LECTURE_SCORE if score >= seuil)
    return {'score': score, 'actions': actions, 'accompagnateurs': [], 'lecture': lecture}


def _abrege(valeurs):
    if not valeurs:
        return '—'
    if len(valeurs) > 3:
        return ', '.join(valeurs[:3]) + f' +{len(valeurs) - 3}'
    return ', '.join(valeurs)


def resume_monde(p, etat):
    lignes = []
    for i, qd in enumerate(p['questions'], start=1):
        if not qd['resume']:
            continue
        rep = etat.get('reponses', {}).get(str(i), {})
        valeurs = list(rep.get('choix', []))
        for j, _ in enumerate(qd['groupes']):
            valeurs += rep.get(_cle_groupe(j), [])
        if p['cle'] == 'particulier' and qd['resume'] == 'Profil':
            valeurs = [p['profil_risque'].get(v, v) for v in valeurs]
        if p['cle'] == 'diaspora' and qd['resume'] == 'Budget':
            devise = (_rep(etat, 2, 'g1') or [etat.get('infos', {}).get('devise', 'EUR')])[0]
            valeurs = [f'{v} {devise}' for v in valeurs]
        if p['cle'] == 'diaspora' and qd['resume'] == 'Résidence':
            valeurs = [' · '.join(valeurs)] if valeurs else []
        lignes.append((qd['resume'], _abrege(valeurs)))
    return lignes[:4]


def resultat(request, profil):
    p = _profil(profil)
    etat = _etat(request)
    if not _consenti(etat, profil):
        return redirect('onboarding:confidentialite', profil=profil)
    if not etat.get('etape7'):
        return redirect('onboarding:question', profil=profil, n=1)
    if not p['questions']:
        return redirect('onboarding:tableau', profil=profil)
    ctx = _ctx(request, p, **mise(p, 'resultat'), retour=reverse('onboarding:question', args=[profil, len(p['questions'])]),
               tableau=reverse('onboarding:tableau', args=[profil]), cartouche=C.CARTOUCHE)
    if p['mode'] == 'diagnostic':
        ctx['diag'] = score_pme(etat) if profil == 'pme' else indice_collectivite(etat)
        ctx['titre_score'] = 'Votre pré-score' if profil == 'pme' else 'Indice d’attractivité'
    else:
        ctx['lignes'] = resume_monde(p, etat)
        ctx['modifier'] = reverse('onboarding:question', args=[profil, 1])
    return render(request, 'onboarding/resultat.html', ctx)


# --- Étape 8 : tableau de bord d’arrivée --------------------------------------------------------------

def tableau(request, profil):
    p = _profil(profil)
    etat = _etat(request)
    if not _consenti(etat, profil):
        return redirect('onboarding:confidentialite', profil=profil)
    perso = bool(etat.get('etape7'))
    if not p['questions']:
        troisieme = 'Choisir votre profil'
    elif p['mode'] == 'diagnostic':
        troisieme = 'Compléter le diagnostic'
    else:
        troisieme = 'Compléter votre monde idéal'
    taches = [('Vérifier votre identité', False), ('Charger vos premières pièces', False), (troisieme, perso)]
    ctx = _ctx(request, p, perso=perso, taches=taches,
               faites=sum(1 for _, ok in taches if ok), cartouche=C.CARTOUCHE,
               reprendre=reverse('onboarding:avant', args=[profil]), choisir=reverse('onboarding:accueil'),
               espace=reverse('core:espace') if request.user.is_authenticated and request.user.organisation_id
               and request.user.role in ('pme', 'investisseur', 'partenaire') else None)
    if perso and p['mode'] == 'diagnostic':
        ctx['diag'] = score_pme(etat) if profil == 'pme' else indice_collectivite(etat)
    elif perso:
        ctx['lignes'] = resume_monde(p, etat)
    return render(request, 'onboarding/tableau.html', ctx)
