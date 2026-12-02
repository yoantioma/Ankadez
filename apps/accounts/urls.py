from django.urls import path

from . import views

app_name = 'accounts'
urlpatterns = [
    path('connexion/', views.connexion, name='connexion'),
    path('connexion/mot-de-passe/', views.ConnexionMotDePasse.as_view(), name='connexion_mdp'),
    path('deconnexion/', views.Deconnexion.as_view(), name='deconnexion'),
    path('inscription/', views.inscription, name='inscription'),
    path('inscription/<str:role>/', views.inscription_compte, name='inscription_compte'),
    path('bienvenue/<str:role>/', views.onboarding, name='onboarding'),
]
