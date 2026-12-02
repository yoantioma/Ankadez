"""Code à 6 chiffres envoyé par e-mail : connexion sans mot de passe et vérification de l’adresse à l’inscription.

Le code n’est jamais conservé en clair : la session garde son empreinte (HMAC), l’adresse visée, l’usage,
l’heure d’expiration et le nombre d’essais. Limites : 10 minutes de validité, 5 essais par code,
1 envoi par minute et par navigateur, 5 envois par heure et par adresse.
"""
import secrets
import time

from django.conf import settings
from django.core.cache import cache
from django.core.mail import send_mail
from django.utils.crypto import constant_time_compare, salted_hmac

CLE_SESSION = 'code_email'
VALIDITE = 10 * 60
ESSAIS_MAX = 5
ATTENTE_RENVOI = 60
ENVOIS_PAR_HEURE = 5


class CodeErreur(Exception):
    """Message lisible par l’utilisateur."""


def _empreinte(email, code, usage):
    return salted_hmac('ankadez.code_email', f'{usage}:{email.lower()}:{code}').hexdigest()


def attente_restante(request):
    info = request.session.get(CLE_SESSION) or {}
    return max(0, int(info.get('envoye', 0) + ATTENTE_RENVOI - time.time()))


def envoyer(request, email, usage, envoyer_vraiment=True):
    """Génère un code, le range dans la session et l’envoie. `envoyer_vraiment=False` : adresse inconnue,
    on fait comme si (pour ne pas révéler quels comptes existent) sans rien envoyer."""
    email = email.strip().lower()
    if attente_restante(request):
        raise CodeErreur(f'Patientez {attente_restante(request)} secondes avant de demander un nouveau code.')
    compteur = f'code_email:{email}'
    if cache.get(compteur, 0) >= ENVOIS_PAR_HEURE:
        raise CodeErreur('Trop de codes demandés pour cette adresse. Réessayez dans une heure.')
    code = f'{secrets.randbelow(1_000_000):06d}'
    request.session[CLE_SESSION] = {'email': email, 'usage': usage, 'empreinte': _empreinte(email, code, usage),
                                    'expire': time.time() + VALIDITE, 'essais': 0, 'envoye': time.time()}
    if not envoyer_vraiment:
        return
    cache.set(compteur, cache.get(compteur, 0) + 1, 3600)
    try:
        send_mail(
            subject=f'Votre code AnkadeZ : {code}',
            message=(f'Votre code AnkadeZ : {code}\n\n'
                     'Il expire dans 10 minutes. Ne le partagez avec personne : l’équipe AnkadeZ ne vous le demandera jamais.\n\n'
                     'Vous n’avez rien demandé ? Ignorez simplement ce message.\n\n'
                     'AnkadeZ · le passeport de financement des PME'),
            from_email=settings.DEFAULT_FROM_EMAIL, recipient_list=[email], fail_silently=False)
    except Exception as exc:  # serveur SMTP absent ou mal configuré
        request.session.pop(CLE_SESSION, None)
        raise CodeErreur('L’e-mail n’a pas pu être envoyé. Réessayez dans un instant.') from exc


def verifier(request, code, usage):
    """Renvoie l’adresse vérifiée si le code est bon ; lève CodeErreur sinon."""
    info = request.session.get(CLE_SESSION)
    if not info or info.get('usage') != usage:
        raise CodeErreur('Demandez d’abord un code.')
    if time.time() > info['expire']:
        request.session.pop(CLE_SESSION, None)
        raise CodeErreur('Ce code a expiré. Demandez-en un nouveau.')
    if info['essais'] >= ESSAIS_MAX:
        request.session.pop(CLE_SESSION, None)
        raise CodeErreur('Trop d’essais. Demandez un nouveau code.')
    code = ''.join(c for c in (code or '') if c.isdigit())
    if len(code) != 6 or not constant_time_compare(info['empreinte'], _empreinte(info['email'], code, usage)):
        info['essais'] += 1
        request.session.modified = True
        reste = ESSAIS_MAX - info['essais']
        raise CodeErreur(f'Code incorrect. Encore {reste} essai{"s" if reste > 1 else ""}.' if reste else 'Trop d’essais. Demandez un nouveau code.')
    request.session.pop(CLE_SESSION, None)
    return info['email']


def email_en_attente(request, usage):
    info = request.session.get(CLE_SESSION) or {}
    return info.get('email') if info.get('usage') == usage else None
