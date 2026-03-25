from django.db import models


class Patient(models.Model):
    SEXE_CHOICES = [
        ('M', 'Masculin'),
        ('F', 'Feminin'),
    ]

    GROUPE_SANGUIN_CHOICES = [
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
        ('O+', 'O+'), ('O-', 'O-'),
    ]

    nom = models.CharField(max_length=100, verbose_name="Nom")
    prenom = models.CharField(max_length=100, verbose_name="Prenom")
    date_naissance = models.DateField(verbose_name="Date de naissance")
    sexe = models.CharField(max_length=1, choices=SEXE_CHOICES, verbose_name="Sexe")
    telephone = models.CharField(max_length=20, verbose_name="Telephone")
    email = models.EmailField(blank=True, null=True, verbose_name="Email")
    adresse = models.TextField(verbose_name="Adresse")
    numero_securite_sociale = models.CharField(
        max_length=15, unique=True, verbose_name="N Securite Sociale"
    )
    groupe_sanguin = models.CharField(
        max_length=3, choices=GROUPE_SANGUIN_CHOICES,
        blank=True, null=True, verbose_name="Groupe sanguin"
    )
    allergies = models.TextField(blank=True, null=True, verbose_name="Allergies connues")
    antecedents = models.TextField(blank=True, null=True, verbose_name="Antecedents medicaux")
    date_inscription = models.DateTimeField(auto_now_add=True, verbose_name="Date d'inscription")
    date_modification = models.DateTimeField(auto_now=True, verbose_name="Derniere modification")

    class Meta:
        ordering = ['nom', 'prenom']
        verbose_name = "Patient"
        verbose_name_plural = "Patients"

    def __str__(self):
        return self.nom.upper() + " " + self.prenom

    def nom_complet(self):
        return self.prenom + " " + self.nom.upper()