from django import forms
from .models import Patient


class PatientForm(forms.ModelForm):
    """Formulaire pour creer un patient avec son compte."""

    nom_utilisateur = forms.CharField(
        max_length=150, label="Nom d'utilisateur",
        help_text="Identifiant de connexion du patient."
    )
    mot_de_passe = forms.CharField(
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
        label="Mot de passe",
        min_length=8,
        help_text="Minimum 8 caracteres.",
        required=False,
    )

    class Meta:
        model = Patient
        fields = [
            'nom', 'prenom', 'date_naissance', 'sexe',
            'telephone', 'email', 'adresse',
            'numero_securite_sociale', 'groupe_sanguin',
            'allergies', 'antecedents',
        ]
        widgets = {
            'date_naissance': forms.DateInput(
                attrs={'type': 'date'}, format='%Y-%m-%d'
            ),
            'adresse': forms.Textarea(attrs={'rows': 3}),
            'allergies': forms.Textarea(attrs={'rows': 3}),
            'antecedents': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            if self.instance.date_naissance:
                self.initial['date_naissance'] = self.instance.date_naissance.strftime('%Y-%m-%d')
            try:
                profil = self.instance.profilutilisateur
                self.initial['nom_utilisateur'] = profil.user.username
                self.fields['mot_de_passe'].help_text = "Laissez vide pour garder le mot de passe actuel."
            except Exception:
                self.fields['mot_de_passe'].required = True
        else:
            self.fields['mot_de_passe'].required = True

    def clean_nom_utilisateur(self):
        from django.contrib.auth.models import User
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