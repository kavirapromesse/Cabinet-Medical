from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from comptes.views import HomeView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', TemplateView.as_view(template_name='accueil_public.html'), name='accueil_public'),
    path('accueil/', HomeView.as_view(), name='home'),
    path('comptes/', include('comptes.urls')),
    path('patients/', include('patients.urls')),
    path('medecins/', include('medecins.urls')),
    path('rendez-vous/', include('rendez_vous.urls')),
    path('ordonnances/', include('ordonnances.urls')),
]