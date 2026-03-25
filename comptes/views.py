from django.views import View
from django.views.generic import TemplateView
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from datetime import date
from patients.models import Patient
from .models import ProfilUtilisateur
from .forms import ConnexionForm, InscriptionPatientForm, ModifierMotDePasseForm
from .mixins import ConnexionRequise


class HomeView(ConnexionRequise, View):
    def get(self, request):
        context = {}
        try:
            profil = request.user.profil
            context['profil'] = profil
            if profil.est_medecin() and profil.medecin_lie:
                context['medecin'] = profil.medecin_lie
                rdv_aujourdhui = profil.medecin_lie.rendezvous_set.filter(
                    date=date.today()
                ).order_by('heure')
                context['rdv_aujourdhui'] = rdv_aujourdhui
                rdv_prochains = profil.medecin_lie.rendezvous_set.filter(
                    date__gte=date.today()
                ).order_by('date', 'heure')[:10]
                context['rdv_prochains'] = rdv_prochains
            elif profil.est_patient() and profil.patient_lie:
                context['patient'] = profil.patient_lie
                rdv_prochains = profil.patient_lie.rendezvous_set.filter(
                    date__gte=date.today()
                ).order_by('date', 'heure')[:5]
                context['rdv_prochains'] = rdv_prochains
                ordonnances = profil.patient_lie.ordonnance_set.all().order_by('-date_creation')[:5]
                context['ordonnances_recentes'] = ordonnances
        except ProfilUtilisateur.DoesNotExist:
            context['profil'] = None
        return render(request, 'home.html', context)


class ConnexionView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('home')
        form = ConnexionForm()
        return render(request, 'comptes/connexion.html', {'form': form})

    def post(self, request):
        form = ConnexionForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['nom_utilisateur']
            password = form.cleaned_data['mot_de_passe']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, "Bienvenue " + user.first_name + " !")
                next_url = request.GET.get('next', '')
                if next_url:
                    return redirect(next_url)
                return redirect('home')
            else:
                messages.error(request, "Nom d'utilisateur ou mot de passe incorrect.")
        return render(request, 'comptes/connexion.html', {'form': form})


class DeconnexionView(View):
    def get(self, request):
        logout(request)
        messages.info(request, "Vous avez ete deconnecte.")
        return redirect('comptes:connexion')


class InscriptionPatientView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('home')
        form = InscriptionPatientForm()
        return render(request, 'comptes/inscription.html', {'form': form})

    def post(self, request):
        form = InscriptionPatientForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['nom_utilisateur'],
                password=form.cleaned_data['mot_de_passe'],
                email=form.cleaned_data['email'],
                first_name=form.cleaned_data['prenom'],
                last_name=form.cleaned_data['nom'],
            )
            patient = Patient.objects.create(
                nom=form.cleaned_data['nom'],
                prenom=form.cleaned_data['prenom'],
                date_naissance=form.cleaned_data['date_naissance'],
                sexe=form.cleaned_data['sexe'],
                telephone=form.cleaned_data['telephone'],
                email=form.cleaned_data['email'],
                adresse=form.cleaned_data['adresse'],
                numero_securite_sociale=form.cleaned_data['numero_securite_sociale'],
            )
            ProfilUtilisateur.objects.create(
                user=user,
                role='patient',
                patient_lie=patient,
            )
            messages.success(request, "Inscription reussie ! Connectez-vous maintenant.")
            return redirect('comptes:connexion')
        return render(request, 'comptes/inscription.html', {'form': form})


class ModifierMotDePasseView(ConnexionRequise, View):
    def get(self, request):
        form = ModifierMotDePasseForm()
        return render(request, 'comptes/modifier_mot_de_passe.html', {'form': form})

    def post(self, request):
        form = ModifierMotDePasseForm(request.POST)
        if form.is_valid():
            user = request.user
            ancien = form.cleaned_data['ancien_mot_de_passe']
            if not user.check_password(ancien):
                messages.error(request, "Le mot de passe actuel est incorrect.")
                return render(request, 'comptes/modifier_mot_de_passe.html', {'form': form})
            user.set_password(form.cleaned_data['nouveau_mot_de_passe'])
            user.save()
            login(request, user)
            messages.success(request, "Mot de passe modifie avec succes !")
            return redirect('home')
        return render(request, 'comptes/modifier_mot_de_passe.html', {'form': form})


class MonProfilView(ConnexionRequise, View):
    def get(self, request):
        context = {'user': request.user}
        try:
            profil = request.user.profil
            context['profil'] = profil
            if profil.est_patient() and profil.patient_lie:
                context['patient'] = profil.patient_lie
                context['rendez_vous'] = profil.patient_lie.rendezvous_set.all().order_by('-date', '-heure')[:10]
                context['ordonnances'] = profil.patient_lie.ordonnance_set.all().order_by('-date_creation')[:10]
            elif profil.est_medecin() and profil.medecin_lie:
                context['medecin'] = profil.medecin_lie
                context['rendez_vous'] = profil.medecin_lie.rendezvous_set.all().order_by('-date', '-heure')[:10]
        except ProfilUtilisateur.DoesNotExist:
            context['profil'] = None
        return render(request, 'comptes/mon_profil.html', context)