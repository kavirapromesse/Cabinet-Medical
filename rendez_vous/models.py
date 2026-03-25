from django.db import models
from patients.models import Patient
from medecins.models import Medecin


class RendezVous(models.Model):
    STATUT_CHOICES = [
        ('planifie', 'Planifie'),
        ('confirme', 'Confirme'),
        ('en_cours', 'En cours'),
        ('termine', 'Termine'),
        ('annule', 'Annule'),
    ]

    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, verbose_name="Patient"
    )
    medecin = models.ForeignKey(
        Medecin, on_delete=models.CASCADE, verbose_name="Medecin"
    )
    date = models.DateField(verbose_name="Date")
    heure = models.TimeField(verbose_name="Heure")
    duree_minutes = models.PositiveIntegerField(
        default=30, verbose_name="Duree (minutes)"
    )
    motif = models.TextField(verbose_name="Motif de consultation")
    notes = models.TextField(blank=True, null=True, verbose_name="Notes")
    statut = models.CharField(
        max_length=10, choices=STATUT_CHOICES,
        default='planifie', verbose_name="Statut"
    )
    date_creation = models.DateTimeField(auto_now_add=True, verbose_name="Cree le")
    date_modification = models.DateTimeField(auto_now=True, verbose_name="Modifie le")

    class Meta:
        ordering = ['-date', '-heure']
        verbose_name = "Rendez-vous"
        verbose_name_plural = "Rendez-vous"
        unique_together = ['medecin', 'date', 'heure']

    def __str__(self):
        return "RDV " + str(self.patient) + " - Dr. " + str(self.medecin) + " le " + str(self.date)