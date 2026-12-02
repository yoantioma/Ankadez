"""Enregistrement du parcours d’onboarding dans la base de l’app (comptes, organisations, passeport, thèse).

Le compte est créé à la fin de l’étape « Confidentialité » (« Compte créé. Encore 45 secondes ? ») :
utilisateur sans mot de passe (CDC v4 : aucun mot de passe à la création), organisation à vérifier,
puis le diagnostic ou le monde idéal de l’étape 7 complète le passeport de la PME ou la thèse du financeur.
"""
from django.contrib.auth import login
from django.db import transaction

from apps.accounts.models import User
from apps.annuaire.models import Organisation, Secteur

ROLE = {
    'pme': User.Role.PME,
    'investisseur': User.Role.INVESTISSEUR, 'banque': User.Role.INVESTISSEUR, 'ptf': User.Role.INVESTISSEUR,
    'diaspora': User.Role.INVESTISSEUR, 'particulier': User.Role.INVESTISSEUR,
    'accompagnement': User.Role.PARTENAIRE, 'incubateur': User.Role.PARTENAIRE,
    'institution': User.Role.INSTITUTION, 'collectivite': User.Role.INSTITUTION,
    'decouvre': User.Role.VISITEUR,
}

KIND = {
    'pme': Organisation.Kind.PME,
    'investisseur': Organisation.Kind.INVESTISSEUR, 'banque': Organisation.Kind.INVESTISSEUR, 'ptf': Organisation.Kind.INVESTISSEUR,
    'diaspora': Organisation.Kind.INVESTISSEUR, 'particulier': Organisation.Kind.INVESTISSEUR,
    'accompagnement': Organisation.Kind.CONSULTANT, 'incubateur': Organisation.Kind.INCUBATEUR,
    'institution': Organisation.Kind.INSTITUTION, 'collectivite': Organisation.Kind.INSTITUTION,
}

TYPE_ACTEUR = {
    'Fonds d’investissement': 'fonds', 'Business angel': 'business_angel', 'Repreneur': 'repreneur',
    'Partenaire de joint-venture': 'fonds', 'Tontine ou mutuelle d’investissement': 'mutuelle',
    'Fonds de garantie': 'garantie', 'Société de bourse, gestion d’actifs ou fintech': 'marche',
    'Expert-comptable': 'cabinet', 'Centre de gestion agréé (CGA)': 'cabinet',
}
TYPE_PROFIL = {'banque': 'banque', 'ptf': 'ptf', 'diaspora': 'diaspora', 'incubateur': 'incubateur',
               'institution': 'public', 'collectivite': 'public', 'accompagnement': 'cabinet'}

# Libellés de l’onboarding → mots à chercher dans les secteurs de l’annuaire.
MOTS_SECTEURS = {
    'Agro-transformation': ['agro'], 'Agriculture': ['agri'], 'Agritech': ['agritech'], 'Numérique': ['numérique'],
    'Énergie': ['énergie'], 'Santé': ['santé'], 'Logistique': ['logistique'], 'Éducation': ['éducation'],
    'Commerce': ['commerce'], 'Industrie': ['industrie'], 'Fintech': ['fintech'], 'Climat': ['greentech'],
}

STADES = {'Angel / Pré-seed': 'angel', 'Seed': 'seed', 'Série A': 'serie_a', 'Série B+': 'serie_b',
          'Développement et reprise': 'developpement'}
INSTRUMENTS = {
    'Prise de participation': 'equity', 'Dette': 'dette', 'Reprise': 'equity', 'Joint-venture': 'equity',
    'Crédit court terme': 'dette', 'Crédit moyen terme': 'dette', 'Crédit-bail': 'credit_bail', 'Affacturage': 'dette',
    'Garantie': 'garantie', 'Subvention': 'subvention', 'Ligne de crédit': 'dette', 'Investir dans une PME': 'equity',
}
TICKETS = {  # (min, max) en FCFA
    'Moins de 25 M FCFA': (None, 25_000_000), '25 à 100 M FCFA': (25_000_000, 100_000_000),
    '100 à 500 M FCFA': (100_000_000, 500_000_000), '500 M à 2 Md FCFA': (500_000_000, 2_000_000_000),
    'Plus de 2 Md FCFA': (2_000_000_000, None),
    'Moins de 100 000 FCFA': (25_000, 100_000), '100 000 à 500 000 FCFA': (100_000, 500_000),
    '500 000 à 2 M FCFA': (500_000, 2_000_000), 'Plus de 2 M FCFA': (2_000_000, None),
}
TICKET_MIN = {'Moins de 5 M FCFA': None, '5 à 10 M FCFA': 5_000_000, '10 à 50 M FCFA': 10_000_000, 'Plus de 50 M FCFA': 50_000_000}
TICKET_MAX = {'Jusqu’à 50 M FCFA': 50_000_000, '50 à 150 M FCFA': 150_000_000, '150 à 500 M FCFA': 500_000_000, 'Plus de 500 M FCFA': None}
HORIZONS = {'Moins de 3 ans': 3, '3 à 5 ans': 5, '5 à 7 ans': 7, 'Plus de 7 ans': 10,
            'Moins d’un an': 1, '1 à 3 ans': 3, 'Plus de 5 ans': 7}
ZONES = {'Cameroun, toutes régions': ['Cameroun'], 'Grand Nord': ['Nord', 'Extrême-Nord', 'Adamaoua']}
NON_NEGOCIABLES = {'États financiers certifiés': 'comptes_certifies', 'Garanties': 'garanties'}


class EmailDejaUtilise(Exception):
    pass


def email_disponible(email, user=None):
    qs = User.objects.filter(email__iexact=email)
    if user is not None and user.is_authenticated:
        qs = qs.exclude(pk=user.pk)
    return not qs.exists()


def _secteurs(libelles):
    ids = set()
    for lib in libelles:
        for mot in MOTS_SECTEURS.get(lib, []):
            ids.update(Secteur.objects.filter(nom__icontains=mot).values_list('pk', flat=True))
    return list(ids)


@transaction.atomic
def creer_compte(request, profil, etat):
    """Crée (ou complète) l’utilisateur et son organisation, puis ouvre la session. Renvoie l’utilisateur."""
    infos = etat['infos']
    cle = profil['cle']
    telephone = f"{etat.get('indicatif', '')} {etat.get('numero', '')}".strip()
    user = request.user if request.user.is_authenticated else None
    if not email_disponible(infos['email'], user):
        raise EmailDejaUtilise(infos['email'])
    if user is None:
        user = User(email=User.objects.normalize_email(infos['email']), role=ROLE[cle])
        user.set_unusable_password()  # CDC v4 : aucun mot de passe à la création
    user.first_name, user.last_name = infos['prenom'], infos['nom']
    user.telephone = telephone or user.telephone
    if not user.organisation_id:
        user.role = ROLE[cle]
    user.save()
    if cle in KIND and user.organisation is None:
        particulier = profil.get('particulier')
        kind = KIND[cle]
        if cle == 'pme' and etat.get('sous_profil', '').startswith('Startup'):
            kind = Organisation.Kind.STARTUP
        org = Organisation.objects.create(
            kind=kind,
            nom=f"{infos['prenom']} {infos['nom']}" if particulier else infos['structure'],
            categorie=(etat.get('sous_profil') or profil['nom'])[:160],
            ville=infos.get('ville', '') if not particulier else infos.get('ville_origine', ''),
            pays='Cameroun' if not particulier else infos.get('pays', 'Cameroun'),
            email=infos['email'], telephone=telephone, a_verifier=True, completude=20,
            type_acteur=TYPE_ACTEUR.get(etat.get('sous_profil', ''), TYPE_PROFIL.get(cle, '')),
            description=('Domaines : ' + ', '.join(etat['domaines'])) if etat.get('domaines') else '',
        )
        user.organisation = org
        user.save(update_fields=['organisation'])
        if cle == 'pme':
            from apps.pme.models import EntrepriseProfile
            EntrepriseProfile.objects.get_or_create(organisation=org)
    if request.user != user:
        login(request, user, backend='django.contrib.auth.backends.ModelBackend')
    return user


def _rep(etat, n, cle='choix'):
    return etat.get('reponses', {}).get(str(n), {}).get(cle, [])


@transaction.atomic
def enregistrer_etape7(user, profil, etat, diag=None):
    """Range le diagnostic dans le passeport (PME) ou le monde idéal dans la thèse (financeurs)."""
    org = user.organisation if user and user.is_authenticated else None
    if org is None:
        return
    cle = profil['cle']
    if cle == 'pme':
        from apps.pme.models import EntrepriseProfile
        p, _ = EntrepriseProfile.objects.get_or_create(organisation=org)
        p.diagnostic = {'source': 'onboarding', 'reponses': etat.get('reponses', {}), 'score': (diag or {}).get('score'),
                        'secteur': (_rep(etat, 6, 'g0') or [''])[0], 'region': (_rep(etat, 6, 'g1') or [''])[0]}
        p.reporting_mensuel = any('Reporting' in c for c in _rep(etat, 5))
        p.save()
        org.region = (_rep(etat, 6, 'g1') or [org.region])[0]
        secteurs = _secteurs(_rep(etat, 6, 'g0'))
        if secteurs and not org.secteur_id:
            org.secteur_id = secteurs[0]
        org.save(update_fields=['region', 'secteur'])
        return
    if org.kind != Organisation.Kind.INVESTISSEUR:
        org.description = (org.description + '\n' if org.description else '') + 'Monde idéal : ' + '; '.join(
            ', '.join(v.get('choix', []) + sum((v.get(f'g{i}', []) for i in range(3)), [])) for v in etat.get('reponses', {}).values())
        org.save(update_fields=['description'])
        return
    from apps.investissement.models import These, TheseVersion
    choix = [c for v in etat.get('reponses', {}).values() for c in v.get('choix', []) + v.get('g0', []) + v.get('g1', [])]
    ticket_min = ticket_max = None
    for c in choix:
        if c in TICKETS:
            ticket_min, ticket_max = TICKETS[c]
    if cle == 'banque':
        ticket_min = TICKET_MIN.get((_rep(etat, 2, 'g0') or [''])[0])
        ticket_max = TICKET_MAX.get((_rep(etat, 2, 'g1') or [''])[0])
    zones = []
    for c in choix:
        if c in ZONES:
            zones += ZONES[c]
        elif c in ('Cameroun', 'CEMAC', 'UEMOA', 'Littoral', 'Centre', 'Ouest', 'Tchad', 'Gabon', 'Congo', 'Centrafrique', 'Guinée équatoriale'):
            zones.append(c)
    horizon = next((HORIZONS[c] for c in choix if c in HORIZONS), None)
    donnees = {
        'ticket_min': ticket_min, 'ticket_max': ticket_max, 'zones': sorted(set(zones)),
        'stades': [STADES[c] for c in choix if c in STADES],
        'instruments': sorted({INSTRUMENTS[c] for c in choix if c in INSTRUMENTS}),
        'horizon_annees': horizon, 'non_negociables': [NON_NEGOCIABLES[c] for c in choix if c in NON_NEGOCIABLES],
        'type_acteur': org.type_acteur if org.type_acteur in dict(These.TYPES) else '',
    }
    these, _ = These.objects.update_or_create(organisation=org, defaults=donnees)
    secteurs = _secteurs(choix)
    these.secteurs.set(secteurs)
    TheseVersion.objects.create(these=these, donnees={**donnees, 'secteurs': list(these.secteurs.values_list('nom', flat=True)),
                                                       'source': 'onboarding'})
