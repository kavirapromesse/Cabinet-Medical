import io
from django.views import View
from django.views.generic import ListView, DetailView
from django.urls import reverse_lazy
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib import messages
from comptes.mixins import ConnexionRequise, MedecinRequis
from .models import Ordonnance
from .forms import OrdonnanceForm, OrdonnanceAdminForm, LignePrescriptionFormSet


def get_role(user):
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


class OrdonnanceListView(ConnexionRequise, ListView):
    model = Ordonnance
    template_name = 'ordonnances/ordonnance_list.html'
    context_object_name = 'ordonnances'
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
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        role = get_role(self.request.user)
        context['est_medecin'] = role in ('medecin', 'admin')
        context['est_admin'] = role == 'admin'
        return context


class OrdonnanceDetailView(ConnexionRequise, DetailView):
    model = Ordonnance
    template_name = 'ordonnances/ordonnance_detail.html'
    context_object_name = 'ordonnance'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['lignes'] = self.object.lignes.all()
        role = get_role(self.request.user)
        context['est_medecin'] = role in ('medecin', 'admin')
        context['est_admin'] = role == 'admin'
        return context


class OrdonnanceCreateView(MedecinRequis, View):
    def get(self, request):
        role = get_role(request.user)
        if role == 'admin':
            form = OrdonnanceAdminForm()
        else:
            form = OrdonnanceForm()
        formset = LignePrescriptionFormSet()
        patient_id = request.GET.get('patient')
        if patient_id:
            form.initial['patient'] = patient_id
        return render(request, 'ordonnances/ordonnance_form.html', {
            'form': form, 'formset': formset, 'titre': 'Nouvelle Ordonnance',
        })

    def post(self, request):
        role = get_role(request.user)
        if role == 'admin':
            form = OrdonnanceAdminForm(request.POST)
        else:
            form = OrdonnanceForm(request.POST)
        formset = LignePrescriptionFormSet(request.POST)

        if form.is_valid() and formset.is_valid():
            ordonnance = form.save(commit=False)
            if role != 'admin':
                ordonnance.medecin = request.user.profil.medecin_lie
            ordonnance.save()
            formset.instance = ordonnance
            formset.save()
            messages.success(request, "Ordonnance creee.")
            return redirect('ordonnances:ordonnance_detail', pk=ordonnance.pk)

        return render(request, 'ordonnances/ordonnance_form.html', {
            'form': form, 'formset': formset, 'titre': 'Nouvelle Ordonnance',
        })


class OrdonnanceUpdateView(MedecinRequis, View):
    def get(self, request, pk):
        ordonnance = get_object_or_404(Ordonnance, pk=pk)
        role = get_role(request.user)

        if role == 'medecin' and ordonnance.medecin != request.user.profil.medecin_lie:
            messages.error(request, "Cette ordonnance ne vous appartient pas.")
            return redirect('ordonnances:ordonnance_list')

        if role == 'admin':
            form = OrdonnanceAdminForm(instance=ordonnance)
        else:
            form = OrdonnanceForm(instance=ordonnance)
        formset = LignePrescriptionFormSet(instance=ordonnance)

        return render(request, 'ordonnances/ordonnance_form.html', {
            'form': form, 'formset': formset,
            'titre': 'Modifier ordonnance N' + str(ordonnance.pk),
        })

    def post(self, request, pk):
        ordonnance = get_object_or_404(Ordonnance, pk=pk)
        role = get_role(request.user)

        if role == 'admin':
            form = OrdonnanceAdminForm(request.POST, instance=ordonnance)
        else:
            form = OrdonnanceForm(request.POST, instance=ordonnance)
        formset = LignePrescriptionFormSet(request.POST, instance=ordonnance)

        if form.is_valid() and formset.is_valid():
            ordonnance = form.save(commit=False)
            if role != 'admin':
                ordonnance.medecin = request.user.profil.medecin_lie
            ordonnance.save()
            formset.save()
            messages.success(request, "Ordonnance modifiee.")
            return redirect('ordonnances:ordonnance_detail', pk=ordonnance.pk)

        return render(request, 'ordonnances/ordonnance_form.html', {
            'form': form, 'formset': formset,
            'titre': 'Modifier ordonnance N' + str(ordonnance.pk),
        })


class OrdonnanceDeleteView(ConnexionRequise, View):
    def get(self, request, pk):
        role = get_role(request.user)
        if role == 'patient':
            messages.error(request, "Acces refuse.")
            return redirect('ordonnances:ordonnance_list')

        ordonnance = get_object_or_404(Ordonnance, pk=pk)
        if role == 'medecin' and ordonnance.medecin != request.user.profil.medecin_lie:
            messages.error(request, "Cette ordonnance ne vous appartient pas.")
            return redirect('ordonnances:ordonnance_list')

        return render(request, 'ordonnances/ordonnance_confirm_delete.html', {
            'ordonnance': ordonnance,
        })

    def post(self, request, pk):
        role = get_role(request.user)
        ordonnance = get_object_or_404(Ordonnance, pk=pk)

        if role == 'medecin' and ordonnance.medecin != request.user.profil.medecin_lie:
            messages.error(request, "Cette ordonnance ne vous appartient pas.")
            return redirect('ordonnances:ordonnance_list')

        ordonnance.delete()
        messages.success(request, "Ordonnance supprimee.")
        return redirect('ordonnances:ordonnance_list')


class OrdonnancePDFView(ConnexionRequise, View):
    def get(self, request, pk):
        ordonnance = get_object_or_404(Ordonnance, pk=pk)
        lignes = ordonnance.lignes.all()

        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.units import cm
            from reportlab.pdfgen import canvas
            from reportlab.lib import colors

            buffer = io.BytesIO()
            page_width = A4[0]
            page_height = A4[1]
            p = canvas.Canvas(buffer, pagesize=A4)

            p.setFont("Helvetica-Bold", 18)
            p.drawCentredString(page_width / 2, page_height - 2 * cm, "CABINET MEDICAL")
            p.setFont("Helvetica", 10)
            p.drawCentredString(page_width / 2, page_height - 2.8 * cm, "123 Rue de la Sante - 75000 Paris")
            p.drawCentredString(page_width / 2, page_height - 3.4 * cm, "Tel: 01 23 45 67 89")

            p.setStrokeColor(colors.HexColor('#2c5f8a'))
            p.setLineWidth(2)
            p.line(2 * cm, page_height - 4 * cm, page_width - 2 * cm, page_height - 4 * cm)

            y = page_height - 5 * cm
            p.setFont("Helvetica-Bold", 12)
            p.drawString(2 * cm, y, ordonnance.medecin.nom_complet())
            p.setFont("Helvetica", 10)
            y -= 0.6 * cm
            if ordonnance.medecin.specialite:
                p.drawString(2 * cm, y, "Specialite : " + str(ordonnance.medecin.specialite))
                y -= 0.5 * cm

            date_str = ordonnance.date_creation.strftime('%d/%m/%Y')
            p.drawRightString(page_width - 2 * cm, page_height - 5 * cm, "Date : " + date_str)

            y -= 1.5 * cm
            p.setFont("Helvetica-Bold", 11)
            p.drawString(2 * cm, y, "Patient :")
            p.setFont("Helvetica", 11)
            y -= 0.6 * cm
            p.drawString(2 * cm, y, ordonnance.patient.nom_complet())
            y -= 0.5 * cm
            p.drawString(2 * cm, y, "Ne(e) le : " + ordonnance.patient.date_naissance.strftime('%d/%m/%Y'))

            y -= 1.5 * cm
            p.setStrokeColor(colors.HexColor('#2c5f8a'))
            p.setLineWidth(1)
            p.line(2 * cm, y, page_width - 2 * cm, y)
            y -= 0.8 * cm
            p.setFont("Helvetica-Bold", 14)
            p.drawCentredString(page_width / 2, y, "ORDONNANCE MEDICALE")
            y -= 0.5 * cm
            p.line(2 * cm, y, page_width - 2 * cm, y)

            y -= 1 * cm
            p.setFont("Helvetica-Bold", 10)
            p.drawString(2 * cm, y, "Diagnostic :")
            p.setFont("Helvetica", 10)
            y -= 0.5 * cm
            for diag_line in ordonnance.diagnostic.split('\n'):
                p.drawString(2.5 * cm, y, diag_line.strip())
                y -= 0.5 * cm

            y -= 0.5 * cm
            p.setFont("Helvetica-Bold", 11)
            p.drawString(2 * cm, y, "Prescription :")
            y -= 0.8 * cm

            for i, ligne in enumerate(lignes, 1):
                if y < 4 * cm:
                    p.showPage()
                    y = page_height - 2 * cm
                p.setFont("Helvetica-Bold", 10)
                p.drawString(2.5 * cm, y, str(i) + ". " + ligne.medicament + " - " + ligne.dosage)
                y -= 0.5 * cm
                p.setFont("Helvetica", 10)
                p.drawString(3 * cm, y, "Posologie : " + ligne.posologie)
                y -= 0.5 * cm
                p.drawString(3 * cm, y, "Duree : " + ligne.duree)
                y -= 0.5 * cm
                if ligne.instructions:
                    p.setFont("Helvetica-Oblique", 9)
                    p.drawString(3 * cm, y, "Instructions : " + ligne.instructions)
                    y -= 0.5 * cm
                y -= 0.3 * cm

            if ordonnance.notes:
                y -= 0.5 * cm
                p.setFont("Helvetica-Bold", 10)
                p.drawString(2 * cm, y, "Notes :")
                y -= 0.5 * cm
                p.setFont("Helvetica-Oblique", 9)
                for note_line in ordonnance.notes.split('\n'):
                    p.drawString(2.5 * cm, y, note_line.strip())
                    y -= 0.4 * cm

            y -= 1.5 * cm
            if y < 3 * cm:
                p.showPage()
                y = page_height - 3 * cm
            p.setFont("Helvetica", 10)
            p.setFillColor(colors.black)
            p.drawRightString(page_width - 2 * cm, y, "Signature du medecin")
            y -= 0.5 * cm
            p.drawRightString(page_width - 2 * cm, y, ordonnance.medecin.nom_complet())

            p.setFont("Helvetica", 7)
            p.setFillColor(colors.grey)
            p.drawCentredString(page_width / 2, 1 * cm, "Ordonnance N" + str(ordonnance.pk))

            p.showPage()
            p.save()
            buffer.seek(0)

            response = HttpResponse(buffer, content_type='application/pdf')
            response['Content-Disposition'] = 'inline; filename="ordonnance_' + str(ordonnance.pk) + '.pdf"'
            return response

        except ImportError:
            return HttpResponse(
                "<h1>Erreur</h1><p>Installez reportlab : <code>pip install reportlab</code></p>",
                content_type='text/html'
            )