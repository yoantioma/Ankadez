from django.urls import path

from . import views

app_name = 'onboarding'
urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('langue/<str:code>/', views.langue, name='langue'),
    path('conditions-d-utilisation/', views.conditions, name='conditions'),
    path('protection-des-donnees/', views.donnees, name='donnees'),
    path('<str:profil>/decouvrir/<int:n>/', views.intro, name='intro'),
    path('<str:profil>/compte/', views.compte, name='compte'),
    path('<str:profil>/compte/e-mail/', views.compte_email, name='compte_email'),
    path('<str:profil>/compte/google/', views.compte_google, name='compte_google'),
    path('<str:profil>/code/', views.code, name='code'),
    path('<str:profil>/informations/', views.informations, name='informations'),
    path('<str:profil>/confidentialite/', views.confidentialite, name='confidentialite'),
    path('<str:profil>/encore-45-secondes/', views.avant, name='avant'),
    path('<str:profil>/questions/<int:n>/', views.question, name='question'),
    path('<str:profil>/resultat/', views.resultat, name='resultat'),
    path('<str:profil>/tableau-de-bord/', views.tableau, name='tableau'),
]
