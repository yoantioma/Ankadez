"""Mise en scène de la version ordinateur (maquette « ordinateur ») : pour chaque écran, la disposition
(A : titre en haut, barre en bas ; B : l’inverse, en alternance), la couleur de la scène et la photo."""

# Photos plein cadre : la version la plus définie disponible (static/img/recit, sinon static/img/photos).
FICHIERS = {'D': 'recit/douala', 'F': 'recit/plantain', 'K': 'recit/financer', 'L': 'recit/agricultrice',
            'P': 'recit/reunion'}

# Décoratives : aucune ne représente une personne ou une entreprise citée à l’écran.
PHOTOS = {
    'pme': ['L', 'couture', 'F', 'K'],
    'investisseur': ['D', 'P', 'port', 'L'],
    'banque': ['P', 'couture', 'F', 'port'],
    'collectivite': ['D', 'solaire', 'P'],
    'accompagnement': ['P', 'K', 'couture'],
    'ptf': ['L', 'agro', 'solaire'],
    'incubateur': ['K', 'P', 'couture'],
    'institution': ['D', 'P', 'port', 'L'],
    'diaspora': ['D', 'port', 'F'],
    'particulier': ['couture', 'port', 'F'],
    'decouvre': ['D', 'P', 'port'],
}
TONS_INTRO = ['lilas', 'lavande', 'or', 'encre']
TONS_QUESTION = ['or', 'lilas', 'lavande']
PHOTOS_QUESTION = ['solaire', 'agro', 'D', 'port', 'F', 'L']
ETAPES = {  # étape : (rang après les écrans d’introduction, ton, photo)
    'compte': (0, 'or', 'couture'), 'code': (1, 'lavande', 'K'), 'informations': (2, 'lilas', 'D'),
    'confidentialite': (3, 'encre', 'P'), 'avant': (4, 'lavande', 'L'),
}


def mise(profil, etape, n=0):
    debut = 2 if profil['sous_profils'] else 1
    total = len(profil['intros'])
    if etape == 'intro':
        rang, ton, photo = debut + n - 1, TONS_INTRO[n - 1], PHOTOS[profil['cle']][n - 1]
    elif etape == 'question':
        rang, ton, photo = debut + total + 4 + n, TONS_QUESTION[(n - 1) % 3], PHOTOS_QUESTION[(n - 1) % 6]
    elif etape == 'resultat':
        rang, ton, photo = debut + total + 5 + len(profil['questions']), 'lavande', 'L'
    else:
        decalage, ton, photo = ETAPES[etape]
        rang = debut + total + decalage
    return {'mise': 'b' if rang % 2 else 'a', 'ton': ton, 'photo': f"img/{FICHIERS.get(photo, 'photos/' + photo)}.webp"}
