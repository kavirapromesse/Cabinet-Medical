from django import forms
from django.contrib.auth.models import User
from .models import Medecin


class MedecinForm(forms.ModelForm):
    """Formulaire pour creer ou modifier un medecin avec son compte."""

    nom_utilisateur = forms.CharField(
        max_length=150, label="Nom d'utilisateur",
        help_text="Identifiant de connexion du medecin."
    )
    mot_de_passe = forms.CharField(
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
        label="Mot de passe",
        min_length=8,
        help_text="Minimum 8 caracteres.",
        required=False,
    )

    class Meta:from django import forms
from django.contrib.auth.models import User
from .models import Medecin


class MedecinForm(forms.ModelForm):
    nom_utilisateur = forms.CharField(
        max_length=150, label="Nom d'utilisateur",
        help_text="Identifiant de connexion du medecin."
    )
    mot_de_passe = forms.CharField(
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
        label="Mot de passe",
        min_length=8,
        help_text="Minimum 8 caracteres.",
        required=False,
    )

    class Meta:
        model = Medecin
        fields = ['nom', 'prenom', 'specialite', 'telephone', 'email', 'actif']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            try:
                profil = self.instance.profilutilisateur
                self.initial['nom_utilisateur'] = profil.user.username
                self.fields['mot_de_passe'].help_text = "Laissez vide pour garder le mot de passe actuel."
            except Exception:
                self.fields['mot_de_passe'].required = True
        else:
            self.fields['mot_de_passe'].required = True

    def clean_nom_utilisateur(self):
        username = self.cleaned_data['nom_utilisateur']
        queryset = User.objects.filter(username=username)
        if self.instance and self.instance.pk:
            try:
                profil = self.instance.profilutilisateur
                queryset = queryset.exclude(pk=profil.user.pk)
            except Exception:
                pass
        if queryset.exists():
            raise forms.ValidationError("Ce nom d'utilisateur est deja pris.")
        return username
        model = Medecin
        fields = [
            'nom', 'prenom', 'specialite', 'numero_rpps',
            'telephone', 'email', 'date_embauche', 'actif',
        ]
        widgets = {
            'date_embauche': forms.DateInput(
                attrs={'type': 'date'}, format='%Y-%m-%d'
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            # Mode modification
            if self.instance.date_embauche:
                self.initial['date_embauche'] = self.instance.date_embauche.strftime('%Y-%m-%d')
            # Remplir le nom d'utilisateur existant
            try:
                profil = self.instance.profilutilisateur
                self.initial['nom_utilisateur'] = profil.user.username
                self.fields['mot_de_passe'].help_text = "Laissez vide pour garder le mot de passe actuel."
            except Exception:
                self.fields['mot_de_passe'].required = True
        else:
            # Mode creation : mot de passe obligatoire
            self.fields['mot_de_passe'].required = True

    def clean_nom_utilisateur(self):
        username = self.cleaned_data['nom_utilisateur']
        queryset = User.objects.filter(username=username)
        # En modification, exclure le user actuel
        if self.instance and self.instance.pk:
            try:
                profil = self.instance.profilutilisateur
                queryset = queryset.exclude(pk=profil.user.pk)
            except Exception:
                pass
        if queryset.exists():
            raise forms.ValidationError("Ce nom d'utilisateur est deja pris.")
        return username