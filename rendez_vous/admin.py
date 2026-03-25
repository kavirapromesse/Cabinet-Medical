from django.contrib import admin
from .models import RendezVous


@admin.register(RendezVous)
class RendezVousAdmin(admin.ModelAdmin):
    list_display = ('date', 'heure', 'patient', 'medecin', 'motif', 'statut')
    list_filter = ('statut', 'medecin', 'date')
    search_fields = ('patient__nom', 'patient__prenom', 'medecin__nom', 'motif')
    ordering = ('-date', '-heure')
    date_hierarchy = 'date'