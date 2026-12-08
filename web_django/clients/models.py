from django.db import models

class Verification(models.Model):
    date = models.DateTimeField(auto_now_add=True)
    contrat = models.CharField(max_length=20)
    anciennete = models.IntegerField()
    internet = models.CharField(max_length=20)
    score = models.FloatField()
    niveau = models.CharField(max_length=10)
    raisons = models.TextField()
    version_modele = models.CharField(max_length=10)
    id_requete = models.CharField(max_length=20)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f'{self.id_requete} : {self.score:.0%}'
