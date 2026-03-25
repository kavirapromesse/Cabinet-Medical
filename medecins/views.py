from django.views.generic import ListView, DetailView
from django.views import View
from django.urls import reverse_lazy
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from datetime import date, timedelta
from comptes.mixins import ConnexionRequise
from comptes.models import ProfilUtilisateur
from .models import Medecin
from .forms import MedecinForm


class MedecinListView(ConnexionRequise, ListView):
    model = Medecin
    template_name = 'medecins/medecin_list.html'
    context_object_name = 'medecins'


class MedecinDetailView(ConnexionRequise, DetailView):
    model = Medecin
    template_name = 'medecins/medecin_detail.html'
    context_object_name = 'medecin'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        try:
            profil = self.object.profilutilisateur
            context['nom_utilisateur'] = profil.user.username
        except Exception:
            context['nom_utilisateur'] = None
        return context


class MedecinCreateView(View):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('comptes:connexion')
        if not request.user.is_superuser:
            messages.error(request, "Seul l'administrateur peut creer un medecin.")
            return redirect('medecins:medecin_list')
        return super().dispatch(request, *args, **kwargs)

    def get(self, request):
        form = MedecinForm()
        return render(request, 'medecins/medecin_form.html', {
            'form': form, 'titre': 'Nouveau Medecin',
        })

    def post(self, request):
        form = MedecinForm(request.POST)
        if form.is_valid():
            medecin = form.save()
            username = form.cleaned_data['nom_utilisateur']
            password = form.cleaned_data['mot_de_passe']
            user = User.objects.create_user(
                username=username, password=password,
                email=medecin.email,
                first_name=medecin.prenom, last_name=medecin.nom,
            )
            ProfilUtilisateur.objects.create(
                user=user, role='medecin', medecin_lie=medecin,
            )
            messages.success(request, "Medecin cree. Identifiant : " + username)
            return redirect('medecins:medecin_detail', pk=medecin.pk)
        return render(request, 'medecins/medecin_form.html', {
            'form': form, 'titre': 'Nouveau Medecin',
        })


class MedecinUpdateView(View):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('comptes:connexion')
        if not request.user.is_superuser:
            messages.error(request, "Seul l'administrateur peut modifier un medecin.")
            return redirect('medecins:medecin_list')
        return super().dispatch(request, *args, **kwargs)

    def get(self, request, pk):
        medecin = get_object_or_404(Medecin, pk=pk)
        form = MedecinForm(instance=medecin)
        return render(request, 'medecins/medecin_form.html', {
            'form': form, 'titre': 'Modifier : ' + medecin.nom_complet(),
        })

    def post(self, request, pk):
        medecin = get_object_or_404(Medecin, pk=pk)
        form = MedecinForm(request.POST, instance=medecin)
        if form.is_valid():
            medecin = form.save()
            username = form.cleaned_data['nom_utilisateur']
            password = form.cleaned_data.get('mot_de_passe')
            try:
                profil = medecin.profilutilisateur
                user = profil.user
                user.username = username
                user.email = medecin.email
                user.first_name = medecin.prenom
                user.last_name = medecin.nom
                if password:
                    user.set_password(password)
                user.save()
            except ProfilUtilisateur.DoesNotExist:
                if not password:
                    messages.error(request, "Mot de passe obligatoire pour creer le compte.")
                    return render(request, 'medecins/medecin_form.html', {
                        'form': form, 'titre': 'Modifier : ' + medecin.nom_complet(),
                    })
                user = User.objects.create_user(
                    username=username, password=password,
                    email=medecin.email,
                    first_name=medecin.prenom, last_name=medecin.nom,
                )
                ProfilUtilisateur.objects.create(
                    user=user, role='medecin', medecin_lie=medecin,
                )
            msg = "Medecin modifie."
            if password:
                msg += " Mot de passe mis a jour."
            messages.success(request, msg)
            return redirect('medecins:medecin_detail', pk=medecin.pk)
        return render(request, 'medecins/medecin_form.html', {
            'form': form, 'titre': 'Modifier : ' + medecin.nom_complet(),
        })


class MedecinDeleteView(View):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('comptes:connexion')
        if not request.user.is_superuser:
            messages.error(request, "Seul l'administrateur peut supprimer un medecin.")
            return redirect('medecins:medecin_list')
        return super().dispatch(request, *args, **kwargs)

    def get(self, request, pk):
        medecin = get_object_or_404(Medecin, pk=pk)
        return render(request, 'medecins/medecin_confirm_delete.html', {
            'medecin': medecin,
        })

    def post(self, request, pk):
        medecin = get_object_or_404(Medecin, pk=pk)
        try:
            profil = medecin.profilutilisateur
            user = profil.user
            profil.delete()
            user.delete()
        except ProfilUtilisateur.DoesNotExist:
            pass
        medecin.delete()
        messages.success(request, "Medecin supprime.")
        return redirect('medecins:medecin_list')


class MedecinAgendaView(ConnexionRequise, View):
    def get(self, request, pk):
        medecin = get_object_or_404(Medecin, pk=pk)
        date_str = request.GET.get('date', '')
        if date_str:
            try:
                jour_reference = date.fromisoformat(date_str)
            except ValueError:
                jour_reference = date.today()
        else:
            jour_reference = date.today()

        lundi = jour_reference - timedelta(days=jour_reference.weekday())
        dimanche = lundi + timedelta(days=6)
        rendez_vous = medecin.rendezvous_set.filter(
            date__gte=lundi, date__lte=dimanche
        ).order_by('date', 'heure')

        jours_semaine = []
        noms_jours = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche']
        for i in range(7):
            jour = lundi + timedelta(days=i)
            rdv_jour = [rdv for rdv in rendez_vous if rdv.date == jour]
            jours_semaine.append({
                'nom': noms_jours[i],
                'date': jour,
                'rendez_vous': rdv_jour,
                'est_aujourdhui': jour == date.today(),
            })

        context = {
            'medecin': medecin,
            'jours_semaine': jours_semaine,
            'lundi': lundi,
            'dimanche': dimanche,
            'semaine_precedente': (lundi - timedelta(days=7)).isoformat(),
            'semaine_suivante': (lundi + timedelta(days=7)).isoformat(),
        }
        return render(request, 'medecins/medecin_agenda.html', context)