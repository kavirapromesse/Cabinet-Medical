from django.db import models
from patients.models import Patient
from medecins.models import Medecin


class Ordonnance(models.Model):
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, verbose_name="Patient"
    )
    medecin = models.ForeignKey(
        Medecin, on_delete=models.CASCADE, verbose_name="Medecin prescripteur"
    )
    diagnostic = models.TextField(verbose_name="Diagnostic")
    notes = models.TextField(blank=True, null=True, verbose_name="Notes complementaires")
    date_creation = models.DateTimeField(auto_now_add=True, verbose_name="Date de creation")
    date_modification = models.DateTimeField(auto_now=True, verbose_name="Derniere modification")

    class Meta:
        ordering = ['-date_creation']
        verbose_name = "Ordonnance"
        verbose_name_plural = "Ordonnances"

    def __str__(self):
        return "Ordonnance " + str(self.pk) + " - " + str(self.patient)


class LignePrescription(models.Model):
    ordonnance = models.ForeignKey(
        Ordonnance, on_delete=models.CASCADE,
        related_name='lignes', verbose_name="Ordonnance"
    )
    medicament = models.CharField(max_length=200, verbose_name="Medicament")
    dosage = models.CharField(max_length=100, verbose_name="Dosage")
    posologie = models.CharField(max_length=200, verbose_name="Posologie")
    duree = models.CharField(max_length=100, verbose_name="Duree du traitement")
    instructions = models.TextField(
        blank=True, null=True, verbose_name="Instructions particulieres"
    )

    class Meta:
        verbose_name = "Ligne de prescription"
        verbose_name_plural = "Lignes de prescription"

    def __str__(self):
        return self.medicament + " - " + self.dosage