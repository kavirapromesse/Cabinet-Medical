from django.views.generic import ListView, DetailView
from django.views import View
from django.urls import reverse_lazy
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from comptes.mixins import ConnexionRequise, MedecinRequis
from .models import RendezVous
from .forms import RendezVousForm, RendezVousPatientForm, RendezVousAdminForm


def get_role(user):
    """Retourne le role : admin, medecin ou patient."""
    if user.is_superuser:
        return 'admin'
    try:
        profil = user.profil
        if profil.est_medecin():
            return 'medecin'
        if profil.est_patient():
            return 'patient'
    except Exception:
        pass
    return 'autre'


class RendezVousListView(ConnexionRequise, ListView):
    model = RendezVous
    template_name = 'rendez_vous/rendezvous_list.html'
    context_object_name = 'rendez_vous_list'
    paginate_by = 20

    def get_queryset(self):
        queryset = super().get_queryset()
        role = get_role(self.request.user)

        if role == 'patient':
            try:
                queryset = queryset.filter(patient=self.request.user.profil.patient_lie)
            except Exception:
                return queryset.none()
        elif role == 'medecin':
            try:
                queryset = queryset.filter(medecin=self.request.user.profil.medecin_lie)
            except Exception:
                return queryset.none()

        statut = self.request.GET.get('statut', '')
        if statut:
            queryset = queryset.filter(statut=statut)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        role = get_role(self.request.user)
        context['statut_filtre'] = self.request.GET.get('statut', '')
        context['statuts'] = RendezVous.STATUT_CHOICES
        context['est_medecin'] = role in ('medecin', 'admin')
        context['est_admin'] = role == 'admin'
        context['role'] = role
        return context


class RendezVousDetailView(ConnexionRequise, DetailView):
    model = RendezVous
    template_name = 'rendez_vous/rendezvous_detail.html'
    context_object_name = 'rdv'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        role = get_role(self.request.user)
        context['est_medecin'] = role in ('medecin', 'admin')
        context['est_admin'] = role == 'admin'
        return context


class RendezVousCreateView(ConnexionRequise, View):
    def get(self, request):
        role = get_role(request.user)
        context = {'titre': 'Nouveau Rendez-vous'}

        if role == 'admin':
            form = RendezVousAdminForm()
        elif role == 'medecin':
            medecin = request.user.profil.medecin_lie
            form = RendezVousForm(medecin=medecin)
            patient_id = request.GET.get('patient')
            if patient_id:
                form.initial['patient'] = patient_id
        else:
            form = RendezVousPatientForm()

        context['form'] = form
        return render(request, 'rendez_vous/rendezvous_form.html', context)

    def post(self, request):
        role = get_role(request.user)
        context = {'titre': 'Nouveau Rendez-vous'}

        if role == 'admin':
            form = RendezVousAdminForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "RDV cree.")
                return redirect('rendez_vous:rendezvous_list')
        elif role == 'medecin':
            medecin = request.user.profil.medecin_lie
            form = RendezVousForm(request.POST, medecin=medecin)
            if form.is_valid():
                rdv = form.save(commit=False)
                rdv.medecin = medecin
                rdv.save()
                messages.success(request, "RDV cree.")
                return redirect('rendez_vous:rendezvous_list')
        else:
            form = RendezVousPatientForm(request.POST)
            if form.is_valid():
                rdv = form.save(commit=False)
                try:
                    rdv.patient = request.user.profil.patient_lie
                except Exception:
                    messages.error(request, "Profil patient introuvable.")
                    context['form'] = form
                    return render(request, 'rendez_vous/rendezvous_form.html', context)
                rdv.save()
                messages.success(request, "RDV demande avec succes !")
                return redirect('rendez_vous:rendezvous_list')

        context['form'] = form
        return render(request, 'rendez_vous/rendezvous_form.html', context)


class RendezVousUpdateView(ConnexionRequise, View):
    def get(self, request, pk):
        rdv = get_object_or_404(RendezVous, pk=pk)
        role = get_role(request.user)

        if role == 'patient':
            messages.error(request, "Vous ne pouvez pas modifier un RDV.")
            return redirect('rendez_vous:rendezvous_list')

        if role == 'admin':
            form = RendezVousAdminForm(instance=rdv)
        else:
            medecin = request.user.profil.medecin_lie
            if rdv.medecin != medecin:
                messages.error(request, "Ce RDV ne vous appartient pas.")
                return redirect('rendez_vous:rendezvous_list')
            form = RendezVousForm(instance=rdv, medecin=medecin)

        return render(request, 'rendez_vous/rendezvous_form.html', {
            'form': form, 'titre': 'Modifier le RDV',
        })

    def post(self, request, pk):
        rdv = get_object_or_404(RendezVous, pk=pk)
        role = get_role(request.user)

        if role == 'admin':
            form = RendezVousAdminForm(request.POST, instance=rdv)
        else:
            medecin = request.user.profil.medecin_lie
            form = RendezVousForm(request.POST, instance=rdv, medecin=medecin)

        if form.is_valid():
            if role != 'admin':
                obj = form.save(commit=False)
                obj.medecin = request.user.profil.medecin_lie
                obj.save()
            else:
                form.save()
            messages.success(request, "RDV modifie.")
            return redirect('rendez_vous:rendezvous_detail', pk=rdv.pk)

        return render(request, 'rendez_vous/rendezvous_form.html', {
            'form': form, 'titre': 'Modifier le RDV',
        })


class RendezVousDeleteView(ConnexionRequise, View):
    def get(self, request, pk):
        role = get_role(request.user)
        if role == 'patient':
            messages.error(request, "Vous ne pouvez pas supprimer un RDV.")
            return redirect('rendez_vous:rendezvous_list')

        rdv = get_object_or_404(RendezVous, pk=pk)
        if role == 'medecin' and rdv.medecin != request.user.profil.medecin_lie:
            messages.error(request, "Ce RDV ne vous appartient pas.")
            return redirect('rendez_vous:rendezvous_list')

        return render(request, 'rendez_vous/rendezvous_confirm_delete.html', {'rdv': rdv})

    def post(self, request, pk):
        role = get_role(request.user)
        rdv = get_object_or_404(RendezVous, pk=pk)

        if role == 'medecin' and rdv.medecin != request.user.profil.medecin_lie:
            messages.error(request, "Ce RDV ne vous appartient pas.")
            return redirect('rendez_vous:rendezvous_list')

        rdv.delete()
        messages.success(request, "RDV supprime.")
        return redirect('rendez_vous:rendezvous_list')