from django.test import TestCase

from apps.accounts.models import User
from apps.investissement.models import These

from .contenu import CASES_PME, PROFILS

INFOS_STRUCTURE = {'prenom': 'Aïcha', 'nom': 'Ndongo', 'email': 'aicha@exemple.cm', 'fonction': 'Gérante',
                   'structure': 'Exemple SARL', 'ville': 'Douala'}
INFOS_PARTICULIER = {'prenom': 'Serge', 'nom': 'Kamga', 'email': 'serge@exemple.cm', 'pays': 'France', 'devise': 'EUR'}


class ParcoursTests(TestCase):
    def demarrer(self, profil, sous_profil=None, domaines=None):
        p = PROFILS[profil]
        if p['sous_profils']:
            data = {'profil': profil, 'sous_profil': sous_profil or p['sous_profils'][0]}
            if domaines or p.get('domaines'):
                data['domaines'] = domaines or p['domaines'][:2]
            r = self.client.post('/bienvenue/', data)
            self.assertRedirects(r, f'/bienvenue/{profil}/decouvrir/1/')
        for n in range(1, len(p['intros']) + 1):
            self.assertEqual(self.client.get(f'/bienvenue/{profil}/decouvrir/{n}/').status_code, 200)

    def compte(self, profil, infos):
        self.client.post(f'/bienvenue/{profil}/compte/', {'indicatif': '+237', 'numero': '677123456', 'canal': 'sms'})
        self.client.post(f'/bienvenue/{profil}/code/', {'code': '123456'})
        r = self.client.post(f'/bienvenue/{profil}/informations/', infos)
        self.assertRedirects(r, f'/bienvenue/{profil}/confidentialite/')
        data = {'cgu': '1', 'donnees': '1'}
        if PROFILS[profil].get('financeur') or PROFILS[profil].get('prestataire'):
            r = self.client.post(f'/bienvenue/{profil}/confidentialite/', data)
            self.assertEqual(r.status_code, 200)  # NDA manquant
            data['nda'] = '1'
        return self.client.post(f'/bienvenue/{profil}/confidentialite/', data)

    def test_anciennes_adresses_renvoient_vers_le_parcours(self):
        self.assertRedirects(self.client.get('/compte/inscription/'), '/bienvenue/')
        self.assertRedirects(self.client.get('/compte/inscription/pme/'), '/bienvenue/?profil=pme')
        self.assertRedirects(self.client.get('/compte/inscription/investisseur/'), '/bienvenue/?profil=investisseur')

    def test_pme_cree_compte_organisation_et_passeport(self):
        self.demarrer('pme', 'TPE')
        r = self.compte('pme', INFOS_STRUCTURE)
        self.assertRedirects(r, '/bienvenue/pme/encore-45-secondes/')
        u = User.objects.get(email='aicha@exemple.cm')
        self.assertEqual(u.role, 'pme')
        self.assertFalse(u.has_usable_password())
        self.assertEqual(u.organisation.nom, 'Exemple SARL')
        self.assertEqual(u.telephone, '+237 677123456')
        self.assertEqual(int(self.client.session['_auth_user_id']), u.pk)
        reponses = [{'choix': 'Trésorerie'}, {'choix': '5 à 25 M FCFA'}, {'choix': '1 à 3 ans'}, {'choix': '10 à 50 M FCFA'},
                    {'choix': [CASES_PME[0][1], CASES_PME[1][1]]}, {'g0': 'Commerce', 'g1': 'Centre'}]
        for i, d in enumerate(reponses, start=1):
            self.client.post(f'/bienvenue/pme/questions/{i}/', d)
        r = self.client.get('/bienvenue/pme/resultat/')
        self.assertContains(r, '>30<')
        u.organisation.refresh_from_db()
        self.assertEqual(u.organisation.region, 'Centre')
        self.assertEqual(u.organisation.profil_pme.diagnostic['score'], 30)
        r = self.client.get('/bienvenue/pme/tableau-de-bord/')
        self.assertContains(r, 'Finalisez votre profil : 1 sur 3')
        self.assertContains(r, 'Ouvrir mon espace AnkadeZ')

    def test_investisseur_enregistre_sa_these(self):
        self.demarrer('investisseur', 'Business angel')
        self.compte('investisseur', INFOS_STRUCTURE)
        reponses = [{'choix': ['Prise de participation', 'Dette']}, {'choix': ['Énergie']}, {'choix': '100 à 500 M FCFA'},
                    {'choix': ['CEMAC', 'Littoral']}, {'g0': ['Seed'], 'g1': '3 à 5 ans'}]
        for i, d in enumerate(reponses, start=1):
            self.client.post(f'/bienvenue/investisseur/questions/{i}/', d)
        u = User.objects.get(email='aicha@exemple.cm')
        self.assertEqual(u.role, 'investisseur')
        t = These.objects.get(organisation=u.organisation)
        self.assertEqual((t.ticket_min, t.ticket_max), (100_000_000, 500_000_000))
        self.assertEqual(t.zones, ['CEMAC', 'Littoral'])
        self.assertEqual(t.stades, ['seed'])
        self.assertEqual(t.instruments, ['dette', 'equity'])
        self.assertEqual(t.horizon_annees, 5)
        self.assertEqual(t.type_acteur, 'business_angel')

    def test_particulier_et_je_decouvre(self):
        self.demarrer('diaspora')
        self.compte('diaspora', INFOS_PARTICULIER)
        u = User.objects.get(email='serge@exemple.cm')
        self.assertEqual((u.organisation.nom, u.organisation.pays), ('Serge Kamga', 'France'))
        self.client.logout()
        self.demarrer('decouvre')
        r = self.compte('decouvre', {**INFOS_STRUCTURE, 'email': 'visite@exemple.cm'})
        self.assertRedirects(r, '/bienvenue/decouvre/tableau-de-bord/')
        v = User.objects.get(email='visite@exemple.cm')
        self.assertEqual(v.role, 'visiteur')
        self.assertIsNone(v.organisation)

    def test_email_deja_utilise(self):
        User.objects.create_user('aicha@exemple.cm', 'x')
        self.demarrer('pme')
        self.client.post('/bienvenue/pme/compte/', {'indicatif': '+237', 'numero': '677123456'})
        self.client.post('/bienvenue/pme/code/', {'code': '123456'})
        r = self.client.post('/bienvenue/pme/informations/', INFOS_STRUCTURE)
        self.assertContains(r, 'Un compte existe déjà')

    def test_tous_les_ecrans_repondent(self):
        for cle in PROFILS:
            self.client.logout()
            self.demarrer(cle)
            self.compte(cle, {**(INFOS_PARTICULIER if PROFILS[cle].get('particulier') else INFOS_STRUCTURE),
                              'email': f'{cle}@exemple.cm'})
            for n in range(1, len(PROFILS[cle]['questions']) + 1):
                self.assertEqual(self.client.get(f'/bienvenue/{cle}/questions/{n}/').status_code, 200)
            self.assertEqual(self.client.get(f'/bienvenue/{cle}/tableau-de-bord/').status_code, 200)


class InscriptionParEmailTests(TestCase):
    def test_code_par_email_puis_adresse_verrouillee(self):
        import re
        from django.core import mail
        from django.core.cache import cache
        cache.clear()
        self.client.post('/bienvenue/', {'profil': 'pme', 'sous_profil': 'PME'})
        r = self.client.post('/bienvenue/pme/compte/e-mail/', {'action': 'envoyer', 'email': 'nouvelle@exemple.cm'})
        self.assertContains(r, 'Entrez le code')
        code = re.search(r'(\d{6})', mail.outbox[-1].subject).group(1)
        r = self.client.post('/bienvenue/pme/compte/e-mail/', {'action': 'verifier', 'code': code})
        self.assertRedirects(r, '/bienvenue/pme/informations/')
        # L'adresse prouvée par le code ne peut pas être remplacée.
        self.client.post('/bienvenue/pme/informations/', {**INFOS_STRUCTURE, 'email': 'autre@exemple.cm'})
        self.client.post('/bienvenue/pme/confidentialite/', {'cgu': '1', 'donnees': '1'})
        self.assertTrue(User.objects.filter(email='nouvelle@exemple.cm').exists())
        self.assertFalse(User.objects.filter(email='autre@exemple.cm').exists())

    def test_adresse_deja_inscrite(self):
        User.objects.create_user('deja@exemple.cm', 'x')
        self.client.post('/bienvenue/', {'profil': 'pme', 'sous_profil': 'PME'})
        r = self.client.post('/bienvenue/pme/compte/e-mail/', {'action': 'envoyer', 'email': 'deja@exemple.cm'})
        self.assertContains(r, 'Un compte existe déjà')
