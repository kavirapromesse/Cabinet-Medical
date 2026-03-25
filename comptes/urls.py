from django.urls import path
from . import views

app_name = 'comptes'

urlpatterns = [
    path('connexion/', views.ConnexionView.as_view(), name='connexion'),
    path('deconnexion/', views.DeconnexionView.as_view(), name='deconnexion'),
    path('inscription/', views.InscriptionPatientView.as_view(), name='inscription'),
    path('mot-de-passe/', views.ModifierMotDePasseView.as_view(), name='modifier_mot_de_passe'),
    path('profil/', views.MonProfilView.as_view(), name='mon_profil'),
]