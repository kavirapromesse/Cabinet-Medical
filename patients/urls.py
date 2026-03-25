from django.urls import path
from . import views

app_name = 'patients'

urlpatterns = [
    path('', views.PatientListView.as_view(), name='patient_list'),
    path('<int:pk>/', views.PatientDetailView.as_view(), name='patient_detail'),
    path('nouveau/', views.PatientCreateView.as_view(), name='patient_create'),
    path('<int:pk>/modifier/', views.PatientUpdateView.as_view(), name='patient_update'),
    path('<int:pk>/supprimer/', views.PatientDeleteView.as_view(), name='patient_delete'),
]