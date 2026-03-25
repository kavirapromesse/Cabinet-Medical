from django.contrib import admin
from .models import Specialite, Medecin


@admin.register(Specialite)
class SpecialiteAdmin(admin.ModelAdmin):
    list_display = ('nom',)
    search_fields = ('nom',)


@admin.register(Medecin)
class MedecinAdmin(admin.ModelAdmin):
    list_display = ('nom', 'prenom', 'specialite', 'telephone', 'actif')
    list_filter = ('specialite', 'actif')
    search_fields = ('nom', 'prenom')
    ordering = ('nom', 'prenom')