from django.shortcuts import redirect
from django.contrib import messages


class ConnexionRequise:
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Vous devez etre connecte pour acceder a cette page.")
            return redirect('comptes:connexion')
        return super().dispatch(request, *args, **kwargs)


class MedecinRequis(ConnexionRequise):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Vous devez etre connecte pour acceder a cette page.")
            return redirect('comptes:connexion')
        if request.user.is_superuser:
            return super(ConnexionRequise, self).dispatch(request, *args, **kwargs)
        try:
            profil = request.user.profil
            if profil.est_medecin():
                return super(ConnexionRequise, self).dispatch(request, *args, **kwargs)
        except Exception:
            pass
        messages.error(request, "Acces reserve aux medecins.")
        return redirect('home')