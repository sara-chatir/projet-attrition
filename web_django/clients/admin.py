from django.contrib import admin
from .models import Verification

@admin.register(Verification)
class VerificationAdmin(admin.ModelAdmin):
    list_display = ('date', 'id_requete', 'score', 'niveau', 'contrat', 'anciennete', 'version_modele')
    list_filter = ('niveau', 'contrat', 'version_modele')
