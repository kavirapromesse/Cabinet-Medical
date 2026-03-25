from django.contrib import admin
from .models import Ordonnance, LignePrescription


class LignePrescriptionInline(admin.TabularInline):
    model = LignePrescription
    extra = 1


@admin.register(Ordonnance)
class OrdonnanceAdmin(admin.ModelAdmin):
    list_display = ('id', 'patient', 'medecin', 'diagnostic', 'date_creation')
    list_filter = ('medecin', 'date_creation')
    search_fields = ('patient__nom', 'patient__prenom', 'diagnostic')
    ordering = ('-date_creation',)
    inlines = [LignePrescriptionInline]


@admin.register(LignePrescription)
class LignePrescriptionAdmin(admin.ModelAdmin):
    list_display = ('ordonnance', 'medicament', 'dosage', 'posologie', 'duree')
    search_fields = ('medicament',)