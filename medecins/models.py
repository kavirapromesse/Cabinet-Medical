from django.db import models


class Specialite(models.Model):
    nom = models.CharField(max_length=100, unique=True, verbose_name="Specialite")
    description = models.TextField(blank=True, null=True, verbose_name="Description")

    class Meta:
        ordering = ['nom']
        verbose_name = "Specialite"
        verbose_name_plural = "Specialites"

    def __str__(self):
        return self.nom


class Medecin(models.Model):
    nom = models.CharField(max_length=100, verbose_name="Nom")
    prenom = models.CharField(max_length=100, verbose_name="Prenom")
    specialite = models.ForeignKey(
        Specialite, on_delete=models.SET_NULL,
        null=True, blank=True, verbose_name="Specialite"
    )
    telephone = models.CharField(max_length=20, verbose_name="Telephone")
    email = models.EmailField(verbose_name="Email")
    actif = models.BooleanField(default=True, verbose_name="Actif")

    class Meta:
        ordering = ['nom', 'prenom']
        verbose_name = "Medecin"
        verbose_name_plural = "Medecins"

    def __str__(self):
        return self.nom.upper() + " " + self.prenom

    def nom_complet(self):
        return "Dr. " + self.prenom + " " + self.nom.upper()