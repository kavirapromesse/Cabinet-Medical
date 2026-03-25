from django import forms
from .models import RendezVous
from medecins.models import Medecin


class RendezVousForm(forms.ModelForm):
    """Formulaire RDV pour medecin - sans champ medecin."""
    class Meta:
        model = RendezVous
        fields = ['patient', 'date', 'heure', 'duree_minutes', 'motif', 'notes', 'statut']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'heure': forms.TimeInput(attrs={'type': 'time'}, format='%H:%M'),
            'motif': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        self.medecin = kwargs.pop('medecin', None)
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            if self.instance.date:
                self.initial['date'] = self.instance.date.strftime('%Y-%m-%d')
            if self.instance.heure:
                self.initial['heure'] = self.instance.heure.strftime('%H:%M')

    def clean(self):
        cleaned_data = super().clean()
        date_rdv = cleaned_data.get('date')
        heure = cleaned_data.get('heure')
        if self.medecin and date_rdv and heure:
            conflit = RendezVous.objects.filter(
                medecin=self.medecin, date=date_rdv, heure=heure
            ).exclude(statut='annule')
            if self.instance and self.instance.pk:
                conflit = conflit.exclude(pk=self.instance.pk)
            if conflit.exists():
                raise forms.ValidationError("Ce creneau est deja pris.")
        return cleaned_data


class RendezVousPatientForm(forms.ModelForm):
    """Formulaire RDV pour patient."""
    class Meta:
        model = RendezVous
        fields = ['medecin', 'date', 'heure', 'motif']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'heure': forms.TimeInput(attrs={'type': 'time'}, format='%H:%M'),
            'motif': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['medecin'].queryset = Medecin.objects.filter(actif=True)


class RendezVousAdminForm(forms.ModelForm):
    """Formulaire RDV pour admin - tous les champs."""
    class Meta:
        model = RendezVous
        fields = ['patient', 'medecin', 'date', 'heure', 'duree_minutes', 'motif', 'notes', 'statut']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'heure': forms.TimeInput(attrs={'type': 'time'}, format='%H:%M'),
            'motif': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['medecin'].queryset = Medecin.objects.filter(actif=True)
        if self.instance and self.instance.pk:
            if self.instance.date:
                self.initial['date'] = self.instance.date.strftime('%Y-%m-%d')
            if self.instance.heure:
                self.initial['heure'] = self.instance.heure.strftime('%H:%M')