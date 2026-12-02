import re

from django.core import mail
from django.core.cache import cache
from django.test import TestCase

from apps.accounts.models import User


def code_recu():
    return re.search(r'(\d{6})', mail.outbox[-1].subject).group(1)


class ConnexionParCodeTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user('aicha@exemple.cm')  # sans mot de passe, comme après l'onboarding
        self.user.set_unusable_password()
        self.user.save()

    def test_code_envoye_puis_connexion(self):
        r = self.client.post('/compte/connexion/', {'action': 'envoyer', 'email': 'AICHA@exemple.cm'})
        self.assertContains(r, 'Entrez le code')
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['aicha@exemple.cm'])
        r = self.client.post('/compte/connexion/', {'action': 'verifier', 'code': code_recu()})
        self.assertRedirects(r, '/espace/', fetch_redirect_response=False)
        self.assertEqual(int(self.client.session['_auth_user_id']), self.user.pk)

    def test_adresse_inconnue_ne_revele_rien(self):
        r = self.client.post('/compte/connexion/', {'action': 'envoyer', 'email': 'inconnu@exemple.cm'})
        self.assertContains(r, 'Entrez le code')
        self.assertEqual(len(mail.outbox), 0)
        r = self.client.post('/compte/connexion/', {'action': 'verifier', 'code': '000000'})
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_mauvais_code_et_limite_des_essais(self):
        self.client.post('/compte/connexion/', {'action': 'envoyer', 'email': 'aicha@exemple.cm'})
        bon = code_recu()
        faux = '000000' if bon != '000000' else '111111'
        for _ in range(5):
            r = self.client.post('/compte/connexion/', {'action': 'verifier', 'code': faux})
        self.assertContains(r, 'Trop d’essais')
        r = self.client.post('/compte/connexion/', {'action': 'verifier', 'code': bon})
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_renvoi_limite_a_une_minute(self):
        self.client.post('/compte/connexion/', {'action': 'envoyer', 'email': 'aicha@exemple.cm'})
        r = self.client.post('/compte/connexion/', {'action': 'renvoyer'})
        self.assertContains(r, 'Patientez')
        self.assertEqual(len(mail.outbox), 1)

    def test_redirection_next_interne_seulement(self):
        self.client.post('/compte/connexion/', {'action': 'envoyer', 'email': 'aicha@exemple.cm', 'next': 'https://ailleurs.example/'})
        r = self.client.post('/compte/connexion/', {'action': 'verifier', 'code': code_recu(), 'next': 'https://ailleurs.example/'})
        self.assertEqual(r['Location'], '/espace/')

    def test_mot_de_passe_toujours_possible(self):
        self.assertEqual(self.client.get('/compte/connexion/mot-de-passe/').status_code, 200)
