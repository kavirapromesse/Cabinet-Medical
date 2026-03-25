from django.db.models import Q
from django.views.generic import ListView, DetailView
from django.views import View
from django.urls import reverse_lazy
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from comptes.mixins import ConnexionRequise, MedecinRequis
from comptes.models import ProfilUtilisateur
from .models import Patient
from .forms import PatientForm


class PatientListView(ConnexionRequise, ListView):
    model = Patient
    template_name = 'patients/patient_list.html'
    context_object_name = 'patients'
    paginate_by = 20

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user

        # Admin voit tout
        if user.is_superuser:
            pass
        else:
            try:
                profil = user.profil
                if profil.est_patient() and profil.patient_lie:
                    # Patient ne voit que lui
                    return queryset.filter(pk=profil.patient_lie.pk)
                elif profil.est_medecin() and profil.medecin_lie:
                    # Medecin ne voit que ses patients (ceux qui ont eu un RDV avec lui)
                    queryset = queryset.filter(
                        rendezvous__medecin=profil.medecin_lie
                    ).distinct()
            except Exception:
                return queryset.none()

        recherche = self.request.GET.get('recherche', '')
        if recherche:
            queryset = queryset.filter(
                Q(nom__icontains=recherche) |
                Q(prenom__icontains=recherche) |
                Q(numero_securite_sociale__icontains=recherche)
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['recherche'] = self.request.GET.get('recherche', '')
        context['est_medecin'] = self._est_medecin()
        context['est_admin'] = self.request.user.is_superuser
        return context

    def _est_medecin(self):
        if self.request.user.is_superuser:
            return True
        try:
            return self.request.user.profil.est_medecin()
        except Exception:
            return False


class PatientDetailView(ConnexionRequise, DetailView):
    model = Patient
    template_name = 'patients/patient_detail.html'
    context_object_name = 'patient'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        # Filtrer les RDV et ordonnances selon le medecin connecte
        if user.is_superuser:
            context['rendez_vous'] = self.object.rendezvous_set.all().order_by('-date', '-heure')[:10]
            context['ordonnances'] = self.object.ordonnance_set.all().order_by('-date_creation')[:10]
        else:
            try:
                profil = user.profil
                if profil.est_medecin() and profil.medecin_lie:
                    context['rendez_vous'] = self.object.rendezvous_set.filter(
                        medecin=profil.medecin_lie
                    ).order_by('-date', '-heure')[:10]
                    context['ordonnances'] = self.object.ordonnance_set.filter(
                        medecin=profil.medecin_lie
                    ).order_by('-date_creation')[:10]
                else:
                    context['rendez_vous'] = self.object.rendezvous_set.all().order_by('-date', '-heure')[:10]
                    context['ordonnances'] = self.object.ordonnance_set.all().order_by('-date_creation')[:10]
            except Exception:
                context['rendez_vous'] = []
                context['ordonnances'] = []

        context['est_medecin'] = self._est_medecin()
        context['est_admin'] = user.is_superuser

        # Recuperer le nom d'utilisateur du patient
        try:
            profil_patient = self.object.profilutilisateur
            context['nom_utilisateur_patient'] = profil_patient.user.username
        except Exception:
            context['nom_utilisateur_patient'] = None

        return context

    def _est_medecin(self):
        if self.request.user.is_superuser:
            return True
        try:
            return self.request.user.profil.est_medecin()
        except Exception:
            return False


class PatientCreateView(MedecinRequis, View):
    def get(self, request):
        form = PatientForm()
        return render(request, 'patients/patient_form.html', {
            'form': form, 'titre': 'Nouveau Patient',
        })

    def post(self, request):
        form = PatientForm(request.POST)
        if form.is_valid():
            patient = form.save()
            username = form.cleaned_data['nom_utilisateur']
            password = form.cleaned_data['mot_de_passe']

            user = User.objects.create_user(
                username=username, password=password,
                email=patient.email or '',
                first_name=patient.prenom, last_name=patient.nom,
            )
            ProfilUtilisateur.objects.create(
                user=user, role='patient', patient_lie=patient,
            )
            messages.success(request, "Patient cree. Identifiant : " + username)
            return redirect('patients:patient_detail', pk=patient.pk)
        return render(request, 'patients/patient_form.html', {
            'form': form, 'titre': 'Nouveau Patient',
        })


class PatientUpdateView(MedecinRequis, View):
    def get(self, request, pk):
        patient = get_object_or_404(Patient, pk=pk)
        form = PatientForm(instance=patient)
        return render(request, 'patients/patient_form.html', {
            'form': form, 'titre': 'Modifier : ' + str(patient),
        })

    def post(self, request, pk):
        patient = get_object_or_404(Patient, pk=pk)
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            patient = form.save()
            username = form.cleaned_data['nom_utilisateur']
            password = form.cleaned_data.get('mot_de_passe')

            try:
                profil = patient.profilutilisateur
                user = profil.user
                user.username = username
                user.email = patient.email or ''
                user.first_name = patient.prenom
                user.last_name = patient.nom
                if password:
                    user.set_password(password)
                user.save()
            except ProfilUtilisateur.DoesNotExist:
                if not password:
                    messages.error(request, "Mot de passe obligatoire pour creer le compte.")
                    return render(request, 'patients/patient_form.html', {
                        'form': form, 'titre': 'Modifier : ' + str(patient),
                    })
                user = User.objects.create_user(
                    username=username, password=password,
                    email=patient.email or '',
                    first_name=patient.prenom, last_name=patient.nom,
                )
                ProfilUtilisateur.objects.create(
                    user=user, role='patient', patient_lie=patient,
                )

            msg = "Patient modifie."
            if password:
                msg += " Mot de passe mis a jour."
            messages.success(request, msg)
            return redirect('patients:patient_detail', pk=patient.pk)
        return render(request, 'patients/patient_form.html', {
            'form': form, 'titre': 'Modifier : ' + str(patient),
        })


class PatientDeleteView(View):
    """Seul l'admin peut supprimer un patient."""
    def get(self, request, pk):
        if not request.user.is_superuser:
            messages.error(request, "Seul l'administrateur peut supprimer un patient.")
            return redirect('patients:patient_list')
        patient = get_object_or_404(Patient, pk=pk)
        return render(request, 'patients/patient_confirm_delete.html', {
            'patient': patient,
        })

    def post(self, request, pk):
        if not request.user.is_superuser:
            messages.error(request, "Seul l'administrateur peut supprimer un patient.")
            return redirect('patients:patient_list')
        patient = get_object_or_404(Patient, pk=pk)
        try:
            profil = patient.profilutilisateur
            user = profil.user
            profil.delete()
            user.delete()
        except ProfilUtilisateur.DoesNotExist:
            pass
        patient.delete()
        messages.success(request, "Patient et son compte supprimes.")
        return redirect('patients:patient_list')