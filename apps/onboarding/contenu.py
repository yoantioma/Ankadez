"""Contenu du parcours d’onboarding AnkadeZ (cahier des charges v4.0, section 3 et 4 ;
feuille de route « Parcours d’onboarding v2 » du 29 novembre 2026 ; canvas « Parcours d’onboarding »).

Tous les textes affichés viennent de ces documents. Les options de réponse que les documents ne détaillent pas
(ex. « Quels secteurs ? ») sont marquées « à valider » en commentaire. Les chiffres des écrans de présentation et des
écrans de résultat des financeurs sont ceux des maquettes : des exemples, à remplacer par les vraies données.
"""

TAGLINE = 'Le passeport qui rend chaque entreprise finançable et chaque deal vérifiable, jusqu’au closing.'

# --- Listes réutilisées (à valider) ---------------------------------------------------------------
REGIONS = ['Adamaoua', 'Centre', 'Est', 'Extrême-Nord', 'Littoral', 'Nord', 'Nord-Ouest', 'Ouest', 'Sud', 'Sud-Ouest']
SECTEURS = ['Agro-transformation', 'Commerce', 'BTP', 'Numérique', 'Énergie', 'Santé', 'Logistique', 'Industrie',
            'Éducation', 'Tourisme']
VILLES = ['Yaoundé', 'Douala', 'Bafoussam', 'Garoua', 'Bamenda', 'Maroua', 'Ngaoundéré', 'Bertoua', 'Ebolowa', 'Buea',
          'Kribi', 'Limbé', 'Kumba', 'Dschang', 'Mbalmayo', 'Autre']
PAYS_RESIDENCE = ['France', 'Belgique', 'Allemagne', 'Suisse', 'Royaume-Uni', 'Canada', 'États-Unis', 'Italie',
                  'Espagne', 'Côte d’Ivoire', 'Gabon', 'Autre']
DEVISES = [('EUR', 'EUR · Euro'), ('USD', 'USD · Dollar américain'), ('GBP', 'GBP · Livre sterling'),
           ('CAD', 'CAD · Dollar canadien'), ('CHF', 'CHF · Franc suisse'), ('XAF', 'XAF · Franc CFA')]
HORIZONS = ['Moins d’un an', '1 à 3 ans', '3 à 5 ans', 'Plus de 5 ans']

UN = 'Un seul choix.'
PLUSIEURS = 'Plusieurs choix possibles.'


def q(texte, options, multi=False, resume=None, aide=None, groupes=None, champ=None, liste=False):
    """Une question à un tap. `groupes` : plusieurs blocs de choix sur le même écran ; `champ` : saisie libre."""
    return {'texte': texte, 'options': options, 'multi': multi, 'aide': aide or (PLUSIEURS if multi else UN),
            'resume': resume, 'groupes': groupes or [], 'champ': champ, 'liste': liste}


def g(titre, options, multi=False):
    return {'titre': titre, 'options': options, 'multi': multi}


# --- Diagnostic PME : la case « Qu’avez-vous déjà ? » et ses poids (CDC v4, 4.1) ------------------------
CASES_PME = [
    # (clé, libellé de la case, poids, action proposée si la case est vide)
    ('immatriculation', 'Immatriculation à jour (RCCM, NIU, DSF déposée)', 15, 'Régularisez votre immatriculation (RCCM, NIU, DSF)'),
    ('etats', 'États financiers des 2 derniers exercices (SYSCOHADA)', 15, 'Ajoutez vos états financiers des 2 derniers exercices'),
    ('plan', 'Plan d’affaires à jour avec usage des fonds chiffré', 15, 'Mettez à jour votre plan d’affaires et l’usage des fonds'),
    ('montant', 'Montant, forme (dette, capital, mixte) et raison connus', 15, 'Chiffrez votre besoin : montant, forme et raison'),
    ('reporting', 'Reporting mensuel fiable (ventes, trésorerie, créances)', 10, 'Tenez un reporting mensuel des ventes et de la trésorerie'),
    ('statuts', 'Statuts, PV et registre des associés à jour', 10, 'Mettez à jour statuts, PV et registre des associés'),
    ('impots', 'Impôts et cotisations sociales (dont CNPS) à jour', 10, 'Régularisez impôts et cotisations CNPS'),
    ('documents', 'Documents rangés dans un dossier numérique partageable', 10, 'Rangez vos pièces dans un dossier numérique partageable'),
]

# Accompagnateurs recommandés selon la case manquante (CDC v4, 9.1).
ACCOMPAGNATEURS_PME = {
    'immatriculation': 'Guichet d’entreprise, conseil administratif',
    'etats': 'Expert-comptable, CGA, fiscaliste',
    'impots': 'Expert-comptable, CGA, fiscaliste',
    'plan': 'Mentor, conseil en structuration',
    'montant': 'Mentor, conseil en structuration',
    'reporting': 'Expert-comptable, CGA',
    'statuts': 'Avocat OHADA',
    'documents': 'Incubateur, accélérateur',
}

LECTURE_SCORE = [  # (seuil, phrase de lecture)
    (75, 'Votre dossier est solide'),
    (60, 'Vous êtes presque prêt'),
    (40, 'Vous êtes à mi-chemin'),
    (0, 'Vous posez les bases'),
]

CARTOUCHE = ('AnkadeZ n’est ni une banque, ni un conseiller en investissement, ni une plateforme de financement '
             'participatif. L’indice mesure la compatibilité de critères, pas l’intention d’investir. Les taux sont '
             'indicatifs et ne constituent pas une offre de crédit.')

# --- Les 11 profils --------------------------------------------------------------------------------
# intros : (nom de l’écran, titre qui dit le gain, texte). Le visuel est dans templates/onboarding/visuels/<clé>_<n>.html.

PROFILS = {
    'pme': {
        'nom': 'PME', 'libelle': 'PME & startups', 'tuile': 'Je cherche un financement', 'tuile_sous': 'PME, startups · 2 min',
        'sous_titre': 'Votre entreprise est…',
        'sous_profils': ['Startup (moins de 3 ans)', 'TPE', 'PME', 'Coopérative ou GIC'],
        'intros': [
            ('Derisking', 'Rassurez votre banquier', 'Chaque pièce justifiée fait monter votre score. Votre risque baisse, vos chances de financement montent.'),
            ('Optimisation & incitations', 'Gardez plus, touchez plus', 'Exonérations, subventions, affacturage de vos factures : on repère ce à quoi vous avez droit et ce qui libère votre trésorerie.'),
            ('Scaling up & chaînes de valeur', 'Grandissez avec votre filière', 'Repérez vos fournisseurs, vos clients et les partenaires de votre filière pour changer d’échelle.'),
            ('Bancabilité & Investment readiness', 'Votre dossier, prêt en un clic', 'Votre passeport Investment-Ready s’exporte en un clic pour répondre aux appels à projets, aux banques et aux investisseurs.'),
        ],
        'mode': 'diagnostic',
        'questions': [
            q('De quoi avez-vous besoin ?', ['Trésorerie', 'Équipement', 'Croissance', 'Affacturage de factures en attente', 'Je ne sais pas encore'], multi=True, resume='Besoin'),
            q('Quel montant cherchez-vous ?', ['Moins de 5 M FCFA', '5 à 25 M FCFA', '25 à 100 M FCFA', '100 à 500 M FCFA', 'Plus de 500 M FCFA'], resume='Montant'),
            q('Depuis combien de temps l’entreprise existe-t-elle ?', ['Moins d’un an', '1 à 3 ans', '3 à 5 ans', '5 à 10 ans', 'Plus de 10 ans'], resume='Ancienneté'),  # tranches à valider
            q('Quel est votre chiffre d’affaires annuel ?', ['Moins de 10 M FCFA', '10 à 50 M FCFA', '50 à 100 M FCFA', '100 à 500 M FCFA', 'Plus de 500 M FCFA'], resume='Chiffre d’affaires'),  # tranches à valider
            q('Qu’avez-vous déjà ?', [c[1] for c in CASES_PME], multi=True, liste=True, aide='Cochez tout ce qui est vrai aujourd’hui.'),
            q('Votre secteur et votre région', [], groupes=[g('Secteur', SECTEURS), g('Région', REGIONS)], aide='Un choix par bloc.', resume='Secteur'),
        ],
        'arrivee': ['Score de bancabilité', '3 actions prioritaires', 'Financements et incitations accessibles maintenant'],
        'arrivee_texte': 'Score de bancabilité, 3 actions prioritaires, financements et incitations accessibles maintenant.',
    },
    'investisseur': {
        'nom': 'Investisseur', 'libelle': 'Investisseurs, repreneurs, JV', 'tuile': 'J’investis', 'tuile_sous': 'Fonds, repreneurs, JV · 2 min',
        'sous_titre': 'Vous êtes…',
        'sous_profils': ['Fonds d’investissement', 'Business angel', 'Repreneur', 'Partenaire de joint-venture', 'Tontine ou mutuelle d’investissement'],
        'intros': [
            ('Environnement des affaires', 'Le Cameroun, enfin lisible', 'Fiscalité, incitations, secteurs porteurs : l’essentiel pour investir sans angle mort.'),
            ('Due diligence & dossiers structurés', 'Des dossiers déjà vérifiés', 'États financiers, pièces légales, score de risque : votre due diligence démarre avec l’essentiel déjà contrôlé.'),
            ('Reprise d’entreprise', 'Reprenez une entreprise qui tourne', 'Accédez à des PME à céder, avec leur historique, leurs équipes et une valorisation indicative.'),
            ('Joint-venture', 'Trouvez votre partenaire local', 'Des entreprises vérifiées, prêtes à s’associer dans les secteurs qui vous intéressent.'),
        ],
        'mode': 'monde',
        'questions': [
            q('Quel type d’opération ?', ['Prise de participation', 'Dette', 'Reprise', 'Joint-venture'], multi=True, resume='Opération'),
            q('Quels secteurs vous intéressent ?', ['Agro-transformation', 'Numérique', 'Énergie', 'BTP', 'Santé', 'Logistique', 'Éducation', 'Tourisme'], multi=True, resume='Secteurs'),
            q('Quel ticket ?', ['Moins de 25 M FCFA', '25 à 100 M FCFA', '100 à 500 M FCFA', '500 M à 2 Md FCFA', 'Plus de 2 Md FCFA'], resume='Ticket'),
            q('Quelles zones ?', ['Cameroun, toutes régions', 'Littoral', 'Centre', 'Ouest', 'Grand Nord', 'CEMAC', 'UEMOA'], multi=True, resume='Zone'),
            q('Quel stade d’entreprise et quel horizon de sortie ?', [], groupes=[
                g('Stade', ['Angel / Pré-seed', 'Seed', 'Série A', 'Série B+', 'Développement et reprise'], multi=True),
                g('Horizon de sortie', ['Moins de 3 ans', '3 à 5 ans', '5 à 7 ans', 'Plus de 7 ans'])], aide='Stade : plusieurs choix. Horizon : un seul.'),
        ],
        'resultat_nombre': 14, 'resultat_nom': 'dossiers',
        'arrivee': ['Dossiers qui correspondent à votre monde idéal', 'Classés par compatibilité', 'Alertes sur les nouveaux dossiers'],
        'arrivee_texte': 'Dossiers qui correspondent à votre monde idéal, classés par compatibilité, et alertes sur les nouveaux.',
        'financeur': True,
    },
    'banque': {
        'nom': 'Banque & finance', 'libelle': 'Banque & finance', 'liste_sous': 'Banques, assurances, microfinance',
        'sous_titre': 'Votre structure est…',
        'sous_profils': ['Banque', 'Assurance', 'Microfinance (EMF)', 'Mutuelle d’épargne et de crédit', 'Mutuelle d’entreprise (santé, prévoyance)',
                         'Société de services financiers (affacturage, recouvrement, courtage)', 'Société de bourse, gestion d’actifs ou fintech'],
        'intros': [
            ('Dossiers bancables', 'Des dossiers complets du premier coup', 'Chaque demande arrive avec ses pièces, son score et son historique. Moins d’allers-retours, des décisions plus rapides.'),
            ('Accès direct', 'Les bonnes PME viennent à vous', 'Recevez les dossiers qui répondent à vos critères et échangez directement avec les dirigeants.'),
            ('Services & produits innovants', 'Placez vos produits au bon moment', 'Crédit, crédit-bail, affacturage, assurance : proposez vos offres aux entreprises qui en ont besoin maintenant.'),
            ('Marché financier', 'Un pipeline au-delà des frontières', 'Repérez les émetteurs de demain et les opportunités de syndication en CEMAC, en UEMOA et au-delà.'),
        ],
        'mode': 'monde',
        'questions': [
            q('Quels produits proposez-vous ?', ['Crédit court terme', 'Crédit moyen terme', 'Crédit-bail', 'Affacturage', 'Garantie', 'Assurance'], multi=True, resume='Produits'),
            q('Quel ticket minimum et maximum ?', [], groupes=[
                g('Ticket minimum', ['Moins de 5 M FCFA', '5 à 10 M FCFA', '10 à 50 M FCFA', 'Plus de 50 M FCFA']),
                g('Ticket maximum', ['Jusqu’à 50 M FCFA', '50 à 150 M FCFA', '150 à 500 M FCFA', 'Plus de 500 M FCFA'])], aide='Un choix par bloc.', resume='Ticket'),
            q('Quels secteurs privilégiez-vous ?', SECTEURS[:8], multi=True, resume='Secteurs'),
            q('Quelles zones couvrez-vous ?', ['Cameroun', 'CEMAC', 'UEMOA'], multi=True, resume='Zone'),
            q('Vos critères non négociables ?', ['Ancienneté minimale', 'États financiers certifiés', 'Garanties', 'Aucun'], multi=True),
        ],
        'resultat_nombre': 23, 'resultat_nom': 'dossiers',
        'arrivee': ['File de dossiers bancables sur vos critères', 'Demandes reçues', 'Délais de réponse'],
        'arrivee_texte': 'File de dossiers bancables qui correspondent à vos critères, demandes reçues et délais de réponse.',
        'financeur': True,
    },
    'collectivite': {
        'nom': 'Collectivité territoriale', 'libelle': 'Collectivité territoriale', 'liste_sous': 'Communes, régions · avec Back2Mboa',
        'sous_titre': 'Votre collectivité est…',
        'sous_profils': ['Commune', 'Communauté urbaine', 'Région'],
        'intros': [
            ('Votre territoire en chiffres', 'Votre territoire, enfin visible', 'Entreprises, filières, emplois : voyez l’économie de votre collectivité sur une seule carte.'),
            ('Attirer les investisseurs', 'Attirez ceux qui financent', 'Présentez vos projets structurants et vos atouts à des financeurs qualifiés, au Cameroun et dans la diaspora.'),
            ('Financer le développement local', 'Montez vos projets avec les bons partenaires', 'Fonds, bailleurs, partenariats public-privé : trouvez les financements adaptés à chaque projet local.'),
        ],
        'propulse': 'Propulsé par Back2Mboa',
        'mode': 'diagnostic',
        'questions': [
            q('Votre région et votre département', [], groupes=[g('Région', REGIONS)], champ='Département', aide='Choisissez votre région, puis indiquez le département.'),
            q('Quelles sont vos priorités ?', ['Emploi des jeunes', 'Agro-transformation', 'Infrastructures', 'Tourisme', 'Numérique', 'Assainissement'], multi=True),
            q('Combien de projets cherchent un financement ?', ['Aucun pour l’instant', '1 à 3', '4 à 10', 'Plus de 10']),
            q('Quel budget d’investissement annuel ?', ['Moins de 100 M FCFA', '100 à 500 M FCFA', '500 M à 2 Md FCFA', 'Plus de 2 Md FCFA']),
            q('Quels partenaires avez-vous déjà ?', ['FEICOM', 'PTF', 'PPP', 'Diaspora', 'Aucun pour l’instant'], multi=True),
        ],
        'arrivee': ['Carte économique du territoire', 'Projets en recherche de financement', 'PME invitées'],
        'arrivee_texte': 'Carte économique du territoire, projets en recherche de financement et PME invitées.',
    },
    'accompagnement': {
        'nom': 'Accompagnement des PME', 'libelle': 'Accompagnement des PME', 'liste_sous': 'Cabinets, CGA, prestataires',
        'sous_titre': 'Vous êtes…',
        'sous_profils': ['Cabinet de conseil', 'Centre de gestion agréé (CGA)', 'Expert-comptable', 'Autre prestataire pour les PME'],
        'domaines': ['Comptabilité & fiscalité', 'Juridique', 'Propriété intellectuelle', 'IT & digitalisation', 'Structuration & recherche de financement',
                     'Marketing, communication & vente', 'Coaching & formation', 'Gestion opérationnelle', 'Normes, qualité & conformité', 'Ressources humaines'],
        'intros': [
            ('Services & produits', 'Vos services devant les bonnes PME', 'Comptabilité, CGA, conseil, juridique : votre offre apparaît là où les entreprises en ont besoin pour devenir bancables.'),
            ('Recommandation', 'Recommandé là où ça compte', 'Quand un diagnostic révèle un manque, la plateforme vous recommande. Vos clients arrivent avec un besoin précis.'),
            ('Accès direct', 'Suivez vos clients jusqu’au financement', 'Accédez au dossier de vos clients, avec leur accord, et voyez leur score progresser à chaque étape.'),
        ],
        'mode': 'monde',
        'questions': [
            q('Quels services proposez-vous ?', ['Comptabilité', 'Certification CGA', 'Structuration financière', 'Juridique', 'Plan d’affaires', 'Fiscalité'], multi=True, resume='Services'),
            q('À quelle taille d’entreprise vous adressez-vous ?', ['Startups', 'TPE', 'PME', 'Coopératives et GIC'], multi=True, resume='Clients'),
            q('Quels secteurs connaissez-vous le mieux ?', SECTEURS, multi=True, resume='Secteurs'),
            q('Où intervenez-vous ?', REGIONS, multi=True, resume='Zone'),
            q('Comment facturez-vous ?', ['Forfait', 'Abonnement', 'Au succès'], multi=True),
        ],
        'resultat_nombre': 31, 'resultat_nom': 'dossiers',
        'arrivee': ['PME à qui vous êtes recommandé', 'Missions en cours', 'Progression du score de vos clients'],
        'arrivee_texte': 'PME à qui vous êtes recommandé, missions en cours et progression du score de vos clients.',
        'prestataire': True,
    },
    'ptf': {
        'nom': 'Partenaire technique et financier', 'libelle': 'Partenaires techniques et financiers', 'liste_sous': 'Bailleurs, fondations, ONG',
        'sous_titre': 'Vous êtes…',
        'sous_profils': ['Bailleur multilatéral', 'Bailleur bilatéral', 'Fondation', 'ONG internationale'],
        'intros': [
            ('Dossiers Investment-Ready', 'Des projets prêts, alignés sur vos critères', 'Recevez des projets structurés et vérifiés, alignés sur vos thématiques et vos pays d’intervention.'),
            ('Chaînes de valeur', 'Financez des filières entières', 'Visualisez chaque maillon d’une chaîne de valeur et ciblez celui où votre appui change tout.'),
            ('Impact & reporting', 'L’impact, bénéficiaire par bénéficiaire', 'Emplois, chiffre d’affaires, inclusion : suivez vos bénéficiaires en temps réel et exportez vos rapports.'),
        ],
        'mode': 'monde',
        'questions': [
            q('Quelles sont vos thématiques ?', ['Agriculture', 'Genre', 'Climat', 'Emploi des jeunes', 'Santé', 'Numérique'], multi=True, resume='Thématiques'),
            q('Quels sont vos instruments ?', ['Subvention', 'Garantie', 'Ligne de crédit', 'Assistance technique'], multi=True, resume='Instruments'),
            q('Vos pays et régions d’intervention', ['Cameroun', 'Tchad', 'Gabon', 'Congo', 'Centrafrique', 'Guinée équatoriale', 'UEMOA'], multi=True, resume='Zone'),
            q('Les indicateurs d’impact que vous suivez', ['Emplois', 'Chiffre d’affaires', 'Inclusion des femmes', 'Emploi des jeunes', 'Climat et environnement', 'Salariés déclarés à la CNPS'], multi=True, resume='Suivi'),
            q('La taille de vos programmes', ['Moins de 500 M FCFA', '500 M à 2 Md FCFA', '2 à 10 Md FCFA', 'Plus de 10 Md FCFA']),
        ],
        'resultat_nombre': 19, 'resultat_nom': 'dossiers',
        'arrivee': ['Projets alignés', 'Chaînes de valeur ciblées', 'Tableau d’impact de vos bénéficiaires'],
        'arrivee_texte': 'Projets alignés, chaînes de valeur ciblées et tableau d’impact de vos bénéficiaires.',
        'financeur': True,
    },
    'incubateur': {
        'nom': 'Incubateur & accélérateur', 'libelle': 'Incubateurs & accélérateurs', 'liste_sous': 'Programmes d’accompagnement',
        'sous_titre': 'Vous êtes…',
        'sous_profils': ['Incubateur', 'Accélérateur', 'Pépinière d’entreprises', 'Programme d’accompagnement'],
        'intros': [
            ('Sourcing', 'Trouvez vos prochaines pépites', 'Repérez les entreprises qui correspondent à votre programme, diagnostic à l’appui.'),
            ('Endossement', 'Votre caution compte', 'Endossez les entreprises que vous accompagnez : votre recommandation renforce leur score et leur ouvre des portes.'),
            ('Impact & reporting', 'Prouvez ce que vous apportez', 'Suivez la progression de vos cohortes et partagez des résultats chiffrés avec vos bailleurs.'),
        ],
        'mode': 'monde',
        'questions': [
            q('À quel stade accompagnez-vous ?', ['Idée', 'Amorçage', 'Croissance', 'Changement d’échelle'], multi=True, resume='Stade'),
            q('Quels secteurs ?', ['Agritech', 'Fintech', 'Énergie', 'Santé', 'Éducation', 'Industrie', 'Commerce', 'Numérique'], multi=True, resume='Secteurs'),
            q('Quelle taille de cohorte ?', ['Moins de 10 entreprises', '10 à 15 entreprises', '15 à 20 entreprises', 'Plus de 20 entreprises'], resume='Cohorte'),
            q('Que cherchez-vous ?', ['Sourcing de candidats', 'Financement des alumni', 'Partenaires'], multi=True, resume='Objectif'),
            q('Quels indicateurs devez-vous rapporter ?', ['Emplois', 'Chiffre d’affaires', 'Fonds levés', 'Progression du score', 'Inclusion des femmes'], multi=True),
        ],
        'resultat_nombre': 42, 'resultat_nom': 'dossiers',
        'arrivee': ['Candidats pour vos cohortes', 'Entreprises endossées', 'Rapport d’impact prêt à partager'],
        'arrivee_texte': 'Candidats pour vos cohortes, entreprises endossées et rapport d’impact prêt à partager.',
    },
    'institution': {
        'nom': 'Institution & garant', 'libelle': 'Institutions & garants', 'liste_sous': 'Ministères, régulateurs, garants, patronat',
        'sous_titre': 'Vous êtes…',
        'sous_profils': ['Ministère ou agence publique', 'Régulateur', 'Fonds de garantie', 'Chambre consulaire', 'Patronat ou association professionnelle'],
        'intros': [
            ('Régulation', 'Des données fiables pour décider', 'Des chiffres vérifiés sur le financement des PME, pour éclairer la réglementation.'),
            ('Veille & prise de décision', 'Pilotez avec des chiffres à jour', 'Demande de financement, secteurs, régions, délais : suivez l’écosystème en temps réel.'),
            ('Incitations & impact', 'Ciblez vos incitations', 'Orientez garanties et mesures incitatives vers les entreprises où elles ont le plus d’effet, et mesurez le résultat.'),
            ('Sensibilisation & éducation', 'Formez les entrepreneurs à grande échelle', 'Diffusez guides, formations et campagnes directement dans le parcours des PME.'),
        ],
        'mode': 'monde',
        'questions': [
            q('Quelle est votre mission ?', ['Régulation', 'Garantie', 'Promotion', 'Formation'], multi=True, resume='Mission'),
            q('Quels indicateurs voulez-vous suivre ?', ['Accès au crédit', 'Taux de défaut', 'Emplois créés', 'Délais de décision', 'Formalisation', 'Inclusion des femmes'], multi=True, resume='Indicateurs'),
            q('Quel est votre périmètre ?', ['National', 'Régional', 'Sectoriel'], resume='Périmètre'),
            q('Quels dispositifs gérez-vous ?', ['Fonds de garantie', 'Régimes d’incitation', 'Programmes d’appui', 'Campagnes de sensibilisation', 'Aucun pour l’instant'], multi=True),
            q('À quelle fréquence voulez-vous un rapport ?', ['Hebdomadaire', 'Mensuel', 'Trimestriel', 'Annuel'], resume='Rapport'),
        ],
        'resultat_nombre': 6, 'resultat_nom': 'tableaux de veille',
        'arrivee': ['Tableau de veille de l’écosystème', 'Effet des incitations', 'Campagnes de sensibilisation'],
        'arrivee_texte': 'Tableau de veille de l’écosystème, effet des incitations et campagnes de sensibilisation.',
    },
    'diaspora': {
        'nom': 'Diaspora', 'libelle': 'Diaspora', 'liste_sous': 'Investir et entreprendre au pays',
        'sous_profils': [], 'particulier': True,
        'intros': [
            ('Soft landing', 'Rentrer sans repartir de zéro', 'Emploi ou création d’entreprise : préparez votre retour avec des opportunités et des partenaires vérifiés.'),
            ('Marché financier local', 'Investissez au pays, en sécurité', 'Actions, obligations et fonds de la BVMAC, accessibles via des partenaires agréés par la COSUMAF.'),
            ('Investissement', 'Investissez dans une entreprise qui monte', 'Celle d’un proche ou non : des PME vérifiées, avec un suivi transparent de chaque franc investi.'),
        ],
        'mode': 'monde',
        'questions': [
            q('Quel est votre projet ?', ['Préparer mon retour', 'Placer mon épargne', 'Investir dans une PME'], multi=True, resume='Projet'),
            q('Votre pays de résidence et votre devise', [], groupes=[g('Pays de résidence', PAYS_RESIDENCE), g('Devise', [d[0] for d in DEVISES])], aide='Un choix par bloc.', resume='Résidence'),
            q('Quel budget ?', ['Moins de 5 000', '5 000 à 10 000', '10 000 à 30 000', 'Plus de 30 000'], resume='Budget', aide='Un seul choix, dans votre devise.'),
            q('Quel horizon ?', HORIZONS),
            q('Quelle implication ?', ['À distance', 'Active', 'Retour prévu'], resume='Implication'),
        ],
        'resultat_nombre': 9, 'resultat_nom': 'dossiers',
        'arrivee': ['Opportunités au pays filtrées par projet', 'Montants en euros ou en dollars', 'Suivi à distance'],
        'arrivee_texte': 'Opportunités au pays filtrées par projet, en euros ou en dollars, avec suivi à distance.',
        'financeur': True,
    },
    'particulier': {
        'nom': 'Investisseur particulier', 'libelle': 'Investisseur particulier', 'liste_sous': 'Épargne, bourse, petits tickets',
        'sous_profils': [], 'particulier': True,
        'intros': [
            ('Gestion de patrimoine', 'Faites travailler votre épargne', 'Une vue claire de vos placements et des options adaptées à votre profil.'),
            ('Marché financier local', 'La bourse, depuis votre mobile money', 'Achetez des titres de la BVMAC à partir de petits tickets, via des partenaires agréés par la COSUMAF.'),
            ('Investissement', 'Devenez actionnaire d’une PME', 'Des tickets accessibles dans des entreprises vérifiées : celle d’un proche ou une autre qui vous inspire.'),
        ],
        'mode': 'monde',
        'questions': [
            q('Quel est votre objectif ?', ['Faire fructifier mon épargne', 'Investir dans une PME'], multi=True, resume='Objectif'),
            q('Combien voulez-vous placer ?', ['Moins de 100 000 FCFA', '100 000 à 500 000 FCFA', '500 000 à 2 M FCFA', 'Plus de 2 M FCFA'], resume='Montant'),
            q('Sur combien de temps ?', HORIZONS, resume='Horizon'),
            q('Si votre placement baisse de 10 %, vous…', ['Vendez tout', 'Attendez que ça remonte', 'Rachetez à bas prix'], resume='Profil'),
            q('Quels secteurs vous parlent ?', SECTEURS, multi=True),
        ],
        'profil_risque': {'Vendez tout': 'Prudent', 'Attendez que ça remonte': 'Équilibré', 'Rachetez à bas prix': 'Dynamique'},
        'resultat_nombre': 11, 'resultat_nom': 'placements',
        'arrivee': ['Placements adaptés à votre profil', 'PME ouvertes aux particuliers', 'Suivi de vos tickets'],
        'arrivee_texte': 'Placements adaptés à votre profil, PME ouvertes aux particuliers et suivi de vos tickets.',
        'financeur': True,
    },
    'decouvre': {
        'nom': 'Je découvre', 'libelle': 'Je découvre', 'liste_sous': 'Explorer sans choisir de profil',
        'sous_profils': [],
        'intros': [
            ('Prouvez', 'Une entreprise, un passeport vérifié', 'Chaque entreprise prouve ce qu’elle vaut avec un dossier vérifié et un score que les financeurs comprennent.'),
            ('Matchez', 'Les bons partenaires se trouvent', 'PME, banques, investisseurs et accompagnateurs se rencontrent sur des critères qui comptent vraiment.'),
            ('Financez', 'Suivi jusqu’au closing', 'Du premier échange à la signature, chaque étape du financement est suivie au même endroit.'),
        ],
        'mode': None,
        'questions': [],
        'arrivee': ['Tableau de bord générique', 'Choisir un profil quand vous êtes prêt', 'Découvrir la plateforme'],
        'arrivee_texte': 'Tableau de bord générique, avec un bandeau pour choisir un profil quand l’utilisateur est prêt.',
    },
}

# Ordre de l’accueil : deux grandes tuiles, puis les neuf autres profils en liste (canvas, écran 1).
TUILES = ['pme', 'investisseur']
LISTE = ['banque', 'diaspora', 'particulier', 'accompagnement', 'incubateur', 'ptf', 'institution', 'collectivite', 'decouvre']
# Ordre de la grille sur ordinateur (maquette « ordinateur »).
GRILLE = ['pme', 'investisseur', 'banque', 'collectivite', 'accompagnement', 'ptf', 'incubateur', 'institution', 'diaspora',
          'particulier', 'decouvre']

for _cle, _p in PROFILS.items():
    _p['cle'] = _cle
