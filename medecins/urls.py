from django.urls import path
from . import views

app_name = 'medecins'

urlpatterns = [
    path('', views.MedecinListView.as_view(), name='medecin_list'),
    path('<int:pk>/', views.MedecinDetailView.as_view(), name='medecin_detail'),
    path('nouveau/', views.MedecinCreateView.as_view(), name='medecin_create'),
    path('<int:pk>/modifier/', views.MedecinUpdateView.as_view(), name='medecin_update'),
    path('<int:pk>/supprimer/', views.MedecinDeleteView.as_view(), name='medecin_delete'),
    path('<int:pk>/agenda/', views.MedecinAgendaView.as_view(), name='medecin_agenda'),
]