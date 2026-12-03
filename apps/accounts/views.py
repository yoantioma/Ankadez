from django import forms
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods

from . import codes
from .forms import ConnexionForm
from .models import User

# L’inscription passe par le parcours d’onboarding en 8 étapes (apps.onboarding, CDC v4 · 3).
# Les anciennes adresses restent valides et y renvoient, avec le bon profil présélectionné.
PROFIL_PAR_ROLE = {'pme': 'pme', 'investisseur': 'investisseur', 'partenaire': 'accompagnement', 'institution': 'institution'}


def _vers_onboarding(role=None):
    url = reverse('onboarding:accueil')
    cle = PROFIL_PAR_ROLE.get(role)
    return redirect(f'{url}?profil={cle}' if cle else url)


def inscription(request):
    return _vers_onboarding()


def inscription_compte(request, role):
    if request.user.is_authenticated and request.user.organisation_id:
        return redirect('core:espace')
    return _vers_onboarding(role)


@login_required
def onboarding(request, role):
    """Compte sans organisation : il reprend le parcours d’onboarding (l’étape compte est alors sautée)."""
    if request.user.organisation_id:
        return redirect('core:espace')
    return _vers_onboarding(request.user.role)


def _suite(request):
    suite = request.POST.get('next') or request.GET.get('next') or ''
    if suite and url_has_allowed_host_and_scheme(suite, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return suite
    return reverse('core:espace')


@require_http_methods(['GET', 'POST'])
def connexion(request):
    """Connexion sans mot de passe : un code à 6 chiffres est envoyé à l’adresse e-mail du compte."""
    if request.user.is_authenticated:
        return redirect(_suite(request))
    erreur, info = None, None
    email = codes.email_en_attente(request, 'connexion')
    etape = 'code' if email and not request.GET.get('changer') else 'email'
    if request.method == 'POST':
        action = request.POST.get('action')
        if action in ('envoyer', 'renvoyer'):
            email = (request.POST.get('email') or email or '').strip().lower()
            try:
                forms.EmailField().clean(email)
                existe = User.objects.filter(email__iexact=email, is_active=True).exists()
                codes.envoyer(request, email, 'connexion', envoyer_vraiment=existe)
                etape = 'code'
                info = 'Nouveau code envoyé.' if action == 'renvoyer' else None
            except forms.ValidationError:
                erreur, etape = 'Entrez une adresse e-mail valide.', 'email'
            except codes.CodeErreur as e:
                erreur = str(e)
                etape = 'code' if codes.email_en_attente(request, 'connexion') else 'email'
        elif action == 'verifier':
            try:
                verifie = codes.verifier(request, request.POST.get('code'), 'connexion')
                user = User.objects.filter(email__iexact=verifie, is_active=True).first()
                if user is None:
                    raise codes.CodeErreur('Code incorrect. Demandez un nouveau code.')
                login(request, user, backend='django.contrib.auth.backends.ModelBackend')
                return redirect(_suite(request))
            except codes.CodeErreur as e:
                erreur = str(e)
                etape = 'code' if codes.email_en_attente(request, 'connexion') else 'email'
    return render(request, 'accounts/connexion_code.html', {
        'retour': reverse('core:landing'), 'photo': 'img/recit/agricultrice.webp', 'etape': etape, 'email': email or '', 'erreur': erreur, 'info': info, 'cases': range(6),
        'attente': min(codes.attente_restante(request), 59), 'next': request.POST.get('next') or request.GET.get('next', '')})


class ConnexionMotDePasse(LoginView):
    """Connexion par mot de passe, gardée pour les comptes créés avant la connexion par code."""
    template_name = 'accounts/connexion.html'
    authentication_form = ConnexionForm
    redirect_authenticated_user = True


class Deconnexion(LogoutView):
    pass
