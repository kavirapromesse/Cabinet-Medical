from django.urls import path
from . import views

app_name = 'rendez_vous'

urlpatterns = [
    path('', views.RendezVousListView.as_view(), name='rendezvous_list'),
    path('<int:pk>/', views.RendezVousDetailView.as_view(), name='rendezvous_detail'),
    path('nouveau/', views.RendezVousCreateView.as_view(), name='rendezvous_create'),
    path('<int:pk>/modifier/', views.RendezVousUpdateView.as_view(), name='rendezvous_update'),
    path('<int:pk>/supprimer/', views.RendezVousDeleteView.as_view(), name='rendezvous_delete'),
]