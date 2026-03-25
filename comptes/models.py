from django.db import models
from django.contrib.auth.models import User


class ProfilUtilisateur(models.Model):
    ROLE_CHOICES = [
        ('medecin', 'Medecin'),
        ('patient', 'Patient'),
    ]

    user = models.OneToOneField(
        User, on_delete=models.CASCADE,
        related_name='profil', verbose_name="Utilisateur"
    )
    role = models.CharField(
        max_length=10, choices=ROLE_CHOICES, verbose_name="Role"
    )
    medecin_lie = models.OneToOneField(
        'medecins.Medecin', on_delete=models.SET_NULL,
        null=True, blank=True, verbose_name="Medecin lie"
    )
    patient_lie = models.OneToOneField(
        'patients.Patient', on_delete=models.SET_NULL,
        null=True, blank=True, verbose_name="Patient lie"
    )

    class Meta:
        verbose_name = "Profil utilisateur"
        verbose_name_plural = "Profils utilisateurs"

    def __str__(self):
        return self.user.username + " (" + self.get_role_display() + ")"

    def est_medecin(self):
        return self.role == 'medecin'

    def est_patient(self):
        return self.role == 'patient'