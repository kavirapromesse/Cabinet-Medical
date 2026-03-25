from django import forms
from django.forms import inlineformset_factory
from .models import Ordonnance, LignePrescription
from medecins.models import Medecin


class OrdonnanceForm(forms.ModelForm):
    """Formulaire ordonnance pour medecin - sans champ medecin."""
    class Meta:
        model = Ordonnance
        fields = ['patient', 'diagnostic', 'notes']
        widgets = {
            'diagnostic': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }


class OrdonnanceAdminForm(forms.ModelForm):
    """Formulaire ordonnance pour admin - avec champ medecin."""
    class Meta:
        model = Ordonnance
        fields = ['patient', 'medecin', 'diagnostic', 'notes']
        widgets = {
            'diagnostic': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['medecin'].queryset = Medecin.objects.filter(actif=True)


class LignePrescriptionForm(forms.ModelForm):
    class Meta:
        model = LignePrescription
        fields = ['medicament', 'dosage', 'posologie', 'duree', 'instructions']
        widgets = {
            'instructions': forms.Textarea(attrs={'rows': 2}),
        }


LignePrescriptionFormSet = inlineformset_factory(
    Ordonnance, LignePrescription,
    form=LignePrescriptionForm,
    extra=3, can_delete=True, min_num=1, validate_min=True,
)