from django.urls import path
from . import views

app_name = 'ordonnances'

urlpatterns = [
    path('', views.OrdonnanceListView.as_view(), name='ordonnance_list'),
    path('<int:pk>/', views.OrdonnanceDetailView.as_view(), name='ordonnance_detail'),
    path('nouvelle/', views.OrdonnanceCreateView.as_view(), name='ordonnance_create'),
    path('<int:pk>/modifier/', views.OrdonnanceUpdateView.as_view(), name='ordonnance_update'),
    path('<int:pk>/supprimer/', views.OrdonnanceDeleteView.as_view(), name='ordonnance_delete'),
    path('<int:pk>/pdf/', views.OrdonnancePDFView.as_view(), name='ordonnance_pdf'),
]