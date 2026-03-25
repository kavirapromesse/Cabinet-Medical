from django.contrib import admin
from .models import Patient


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('nom', 'prenom', 'date_naissance', 'sexe', 'telephone', 'numero_securite_sociale')
    list_filter = ('sexe', 'groupe_sanguin')
    search_fields = ('nom', 'prenom', 'numero_securite_sociale', 'telephone')
    ordering = ('nom', 'prenom')