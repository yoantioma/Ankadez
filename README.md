# AnkadeZ

**Le passeport qui rend chaque entreprise finançable et chaque deal vérifiable, jusqu’au closing.**

AnkadeZ prépare les PME camerounaises au financement et les met en relation, avec leur accord, avec des financeurs.
Une entreprise sait en 45 secondes si elle est finançable, ce qui lui manque et qui peut l’aider. Un financeur reçoit
des dossiers prouvés, filtrés selon ses propres critères.

Le projet est lauréat du Business Innovation Hackathon du CIF 2026 (défi n° 3, 20 novembre 2026).

> Ce document explique pourquoi l’outil existe et comment il a été pensé. L’installation et l’exploitation sont décrites dans [docs/EXPLOITATION.md](docs/EXPLOITATION.md).

---

## Sommaire

1. [Le problème](#1-le-problème)
2. [Ce que fait AnkadeZ](#2-ce-que-fait-ankadez)
3. [Les principes qui guident la conception](#3-les-principes-qui-guident-la-conception)
4. [Pour qui : 11 profils](#4-pour-qui--11-profils)
5. [Le parcours d’un utilisateur](#5-le-parcours-dun-utilisateur)
6. [Les choix de conception, et pourquoi](#6-les-choix-de-conception-et-pourquoi)
7. [Le modèle de données](#7-le-modèle-de-données)
8. [Organisation du code](#8-organisation-du-code)
9. [Où en est le projet](#9-où-en-est-le-projet)

---

## 1. Le problème

Au Cameroun, l’argent existe, mais il ne trouve pas les entreprises, et les entreprises ne savent pas le convaincre.

- **3,4 %** des créateurs d’entreprise recourent au crédit bancaire au démarrage, contre **11,8 %** à la tontine (INS, RGE-3).
- Une PME qui emprunte paie un taux effectif global de **11,43 %**, contre **6,72 %** pour une grande entreprise
  (BEAC, 4ᵉ trimestre 2025, chiffres rapportés par la presse).

Il ne manque pas d’argent : il manque des **preuves lisibles**, des deux côtés.

- La PME ne sait pas ce qu’un banquier ou un investisseur attend, ni dans quel ordre le préparer.
- Le financeur reçoit des dossiers incomplets, invérifiables, qu’il doit trier un par un.
- Chacun refait le même travail de vérification, et la confiance ne se transmet pas d’un acteur à l’autre.

## 2. Ce que fait AnkadeZ

AnkadeZ couvre toute la chaîne, du premier diagnostic jusqu’au suivi après le financement :

```mermaid
flowchart LR
    A[Diagnostic<br/>45 secondes] --> B[Passeport<br/>et grade]
    B --> C[Montage et<br/>produits adaptés]
    C --> D[Mise en relation<br/>consentie]
    D --> E[Salle de données<br/>et vérifications]
    E --> F[Négociation]
    F --> G[Closing]
    G --> H[Suivi]
```

- **Le passeport** : un dossier unique, daté et vérifiable, que l’entreprise remplit une fois et présente à tous.
  Il dit trois choses : à quel point le dossier est prouvé (le grade), où en est l’entreprise (le stade) et ce que vaut
  chaque chiffre (la confiance).
- **Le rapprochement** : les financeurs décrivent ce qu’ils cherchent ; AnkadeZ classe les entreprises compatibles,
  avec une raison écrite pour chaque critère.
- **La salle de données** : les pièces rangées dans l’ordre où un financeur les lit, ouvertes seulement après un
  engagement de confidentialité.
- **L’écosystème** : à chaque étape, deux ou trois accompagnateurs (cabinets, centres de gestion agréés, incubateurs)
  sont recommandés à la PME.

## 3. Les principes qui guident la conception

Ces règles ne se négocient pas. Chaque écran et chaque calcul doit les respecter.

| Principe | Ce que cela change dans l’outil |
|---|---|
| Aucune probabilité de décision | L’indice mesure la compatibilité de critères, jamais l’intention d’investir. |
| Chaque chiffre a sa source | Source, date et niveau de preuve : déclaré, justifié, attesté, public, calculé ou fictif. |
| L’entreprise reste maîtresse de ses données | Rien ne part sans son clic ; tout accès se retire. |
| La PME n’est jamais seule | À chaque marche, des accompagnateurs sont proposés. |
| AnkadeZ ne touche jamais l’argent | Aucun dépôt, aucun crédit, aucun appel public à l’épargne. |
| Le rang se mérite | La place d’un acteur repose sur des faits, jamais sur un paiement. |
| L’IA rédige, elle ne chiffre pas | Elle aide à écrire un texte, jamais à produire un montant. |

## 4. Pour qui : 11 profils

Chaque personne choisit un profil à l’inscription. Ce profil fixe ses écrans, ses questions et son tableau de bord.

| Profil | Ce qu’il vient chercher |
|---|---|
| PME | Savoir si elle est finançable et préparer son dossier |
| Investisseur | Des dossiers vérifiés, triés selon sa thèse |
| Banque et finance | Des demandes complètes du premier coup |
| Collectivité territoriale | Rendre son territoire visible et financer ses projets |
| Accompagnement des PME | Être recommandé là où une PME a un manque |
| Partenaire technique et financier | Des projets prêts et un suivi d’impact |
| Incubateur et accélérateur | Trouver ses candidats et prouver ses résultats |
| Institution et garant | Des chiffres fiables pour décider |
| Diaspora | Investir ou revenir au pays en confiance |
| Investisseur particulier | Placer son épargne dans des entreprises vérifiées |
| Je découvre | Comprendre la plateforme avant de choisir |

## 5. Le parcours d’un utilisateur

L’arrivée dans l’outil tient en **moins de trois minutes**, en huit étapes :

1. **Accueil** : la promesse en une phrase et le choix du profil.
2. **Précision du profil** : le type de structure (banque, assurance, microfinance…).
3. **Écrans de présentation** : trois ou quatre écrans qui disent ce que le profil y gagne.
4. **Compte** : un code reçu par e-mail, sans mot de passe à inventer.
5. **Informations** : l’essentiel seulement ; les pièces viennent plus tard.
6. **Confidentialité** : trois engagements clairs et des consentements datés.
7. **Diagnostic ou monde idéal** : cinq ou six questions à un tap, avec un résultat immédiat.
8. **Tableau de bord** : personnalisé si l’étape 7 est remplie, générique sinon.

Le résultat du diagnostic est un **indice déclaré**, jamais un grade : un grade ne s’obtient qu’avec des pièces.

## 6. Les choix de conception, et pourquoi

### Pensé d’abord pour le téléphone

La plupart des dirigeants de PME ouvriront AnkadeZ sur un téléphone, parfois avec une connexion faible.

- Les écrans sont dessinés d’abord en 375 pixels de large, puis élargis pour l’ordinateur.
- Les pages sont produites par le serveur : peu de JavaScript, un affichage rapide même sur un téléphone modeste.
- Les animations restent légères et s’arrêtent si l’utilisateur a désactivé les animations.

### Une application, pas une constellation de services

AnkadeZ est une seule application Django adossée à PostgreSQL.

- Une petite équipe maintient plus facilement un seul ensemble cohérent.
- Les règles sensibles (droits d’accès, consentements, journal) vivent au même endroit, donc plus difficiles à contourner.
- Les calculs (score, compatibilité, montant) sont isolés des écrans : ils peuvent passer en tâche de fond ou en
  interface programmable sans être réécrits.

### Des calculs déterministes et explicables

Un financeur doit pouvoir comprendre pourquoi un dossier lui est proposé.

- Le rapprochement repose sur six critères pondérés : secteur, ticket, zone, stade, instrument, ESG.
- Une entreprise n’est montrée qu’à partir de 55 points sur 100, avec une raison écrite pour chaque critère.
- Les mêmes données donnent toujours le même résultat : aucun calcul n’est confié à une IA.

### Le grade se prouve, il ne se déclare pas

| Grade | Score | Ce qui l’ouvre |
|---|---|---|
| Structuring | 0 à 39 | Aucune pièce exigée |
| Pré-Ready | 40 à 59 | Immatriculation, identité des dirigeants, consentement |
| Investment-Ready | 60 à 74 | Comptes du dernier exercice, attestations, besoin chiffré |
| Série A | 75 à 89 | Comptes visés, contrats, prévisions |
| Institutional-Ready | 90 à 100 | Comptes audités, salle de données complète |

Sans pièce justifiée, le score plafonne à 59. Une faiblesse déclarée par l’entreprise ne la pénalise pas ;
la même faiblesse découverte par le financeur, si.

### La vie privée par défaut

- Un financeur voit d’abord un profil anonymisé ; le nom n’apparaît qu’avec l’accord de l’entreprise.
- Les pièces ne sont jamais servies en accès libre : l’application vérifie les droits à chaque téléchargement.
- Seuls les champs utiles sont demandés à l’inscription.
- Les entreprises de démonstration sont fictives et toujours marquées comme telles.

### Des paramètres hors du code

Les poids du diagnostic, les produits financiers, les programmes et les incitations se règlent dans l’administration.
L’équipe peut les ajuster après le pilote sans redéployer l’application.

## 7. Le modèle de données

Tout tourne autour d’une table centrale, l’**organisation**, qui représente aussi bien une PME qu’un fonds, une banque
ou un incubateur.

```mermaid
erDiagram
    ORGANISATION ||--o{ UTILISATEUR : "membres"
    ORGANISATION }o--|| SECTEUR : "secteur"
    ORGANISATION ||--o| PROFIL_PME : "profil"
    ORGANISATION ||--o{ EXERCICE_FINANCIER : "comptes"
    ORGANISATION ||--o{ PIECE : "salle de données"
    ORGANISATION ||--o| THESE : "monde idéal"
    THESE }o--o{ SECTEUR : "secteurs visés"
    ORGANISATION ||--o{ DEMANDE_ACCES : "demande ou reçoit"
```

- Les données propres à un type d’acteur vivent dans des tables liées (profil PME, thèse d’investissement).
- Les montants sont stockés en FCFA, en nombres entiers.
- Chaque version de la thèse d’un financeur est conservée : sa fraîcheur compte dans le rapprochement.

Une nouvelle version du modèle est en préparation. Elle permettra **plusieurs comptes par organisation**, avec une
appartenance vérifiée à l’inscription, des rôles (gérant, collaborateur, lecteur) et un historique des connexions
et des actions consultable par le gérant.

## 8. Organisation du code

```
config/              réglages, adresses
apps/core            page d’accueil, chiffres publics, diagnostic
apps/onboarding      parcours d’inscription en 8 étapes pour les 11 profils
apps/accounts        comptes, connexion par code
apps/annuaire        organisations, secteurs, écosystème
apps/pme             passeport, pièces, finances, score
apps/investissement  thèse, compatibilité, suivi des dossiers
apps/offres          produits financiers, programmes, incitations
templates/ static/   gabarits, styles, scripts
```

Des tests automatiques vérifient les règles qui ne doivent jamais casser : sources des chiffres, portes de preuve,
filtres éliminatoires, anonymisation, consentement et parcours d’inscription des 11 profils.

## 9. Où en est le projet

| Étape | Période |
|---|---|
| Prototype et victoire au hackathon | Novembre 2026 |
| Recherche et développement, pilote sur trois niches | Décembre 2026 à mai 2027 |
| Version 1.0 | Juin 2027 |

**Objectifs à 36 mois** : 600 entreprises scorées, 42 financements et 11 milliards FCFA mobilisés.

Hors du périmètre de la version 1.0 : application mobile native, garde de fonds, collecte des tickets des particuliers
(confiée à un partenaire agréé), rédaction d’actes juridiques.

---

*AnkadeZ n’est ni une banque, ni un conseiller en investissement, ni une plateforme de financement participatif.
L’indice mesure la compatibilité de critères, pas l’intention d’investir.*
