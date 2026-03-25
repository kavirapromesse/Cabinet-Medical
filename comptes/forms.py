from django import forms
from django.contrib.auth.models import User
from patients.models import Patient


class ConnexionForm(forms.Form):
    nom_utilisateur = forms.CharField(
        max_length=150, label="Nom d'utilisateur"
    )
    mot_de_passe = forms.CharField(
        widget=forms.PasswordInput, label="Mot de passe"
    )


class InscriptionPatientForm(forms.Form):
    nom_utilisateur = forms.CharField(
        max_length=150, label="Nom d'utilisateur",
        help_text="Choisissez un identifiant unique."
    )
    mot_de_passe = forms.CharField(
        widget=forms.PasswordInput, label="Mot de passe",
        min_length=8, help_text="Minimum 8 caracteres."
    )
    mot_de_passe_confirmation = forms.CharField(
        widget=forms.PasswordInput, label="Confirmer le mot de passe"
    )
    email = forms.EmailField(label="Email")
    nom = forms.CharField(max_length=100, label="Nom")
    prenom = forms.CharField(max_length=100, label="Prenom")
    date_naissance = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        label="Date de naissance"
    )
    sexe = forms.ChoiceField(
        choices=[('', '-- Choisir --')] + list(Patient.SEXE_CHOICES),
        label="Sexe"
    )
    telephone = forms.CharField(max_length=20, label="Telephone")
    adresse = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3}), label="Adresse"
    )
    numero_securite_sociale = forms.CharField(
        max_length=15, label="N de Securite Sociale"
    )

    def clean_nom_utilisateur(self):
        username = self.cleaned_data['nom_utilisateur']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Ce nom d'utilisateur est deja pris.")
        return username

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Un compte existe deja avec cet email.")
        return email

    def clean_numero_securite_sociale(self):
        numero = self.cleaned_data['numero_securite_sociale']
        if Patient.objects.filter(numero_securite_sociale=numero).exists():
            raise forms.ValidationError("Ce numero de securite sociale est deja enregistre.")
        return numero

    def clean(self):
        cleaned_data = super().clean()
        mdp = cleaned_data.get('mot_de_passe')
        mdp_confirm = cleaned_data.get('mot_de_passe_confirmation')
        if mdp and mdp_confirm and mdp != mdp_confirm:
            raise forms.ValidationError("Les mots de passe ne correspondent pas.")
        return cleaned_data


class ModifierMotDePasseForm(forms.Form):
    ancien_mot_de_passe = forms.CharField(
        widget=forms.PasswordInput, label="Mot de passe actuel"
    )
    nouveau_mot_de_passe = forms.CharField(
        widget=forms.PasswordInput, label="Nouveau mot de passe",
        min_length=8, help_text="Minimum 8 caracteres."
    )
    confirmation_mot_de_passe = forms.CharField(
        widget=forms.PasswordInput, label="Confirmer le nouveau mot de passe"
    )

    def clean(self):
        cleaned_data = super().clean()
        nouveau = cleaned_data.get('nouveau_mot_de_passe')
        confirmation = cleaned_data.get('confirmation_mot_de_passe')
        if nouveau and confirmation and nouveau != confirmation:
            raise forms.ValidationError("Les nouveaux mots de passe ne correspondent pas.")
        return cleaned_data