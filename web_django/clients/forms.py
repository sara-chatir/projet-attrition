from django import forms

ON = [('No', 'Non'), ('Yes', 'Oui')]
OPT = [('No', 'Non'), ('Yes', 'Oui'), ('No internet service', 'Pas d internet')]

class ClientForm(forms.Form):
    gender = forms.ChoiceField(label='Genre', choices=[('Female', 'Femme'), ('Male', 'Homme')])
    SeniorCitizen = forms.TypedChoiceField(label='Senior (65 ans et +)', choices=[(0, 'Non'), (1, 'Oui')], coerce=int)
    Partner = forms.ChoiceField(label='Partenaire', choices=ON)
    Dependents = forms.ChoiceField(label='Personnes a charge', choices=ON)
    tenure = forms.IntegerField(label='Anciennete (mois)', min_value=0, max_value=120, initial=2)
    PhoneService = forms.ChoiceField(label='Service telephone', choices=ON, initial='Yes')
    MultipleLines = forms.ChoiceField(label='Lignes multiples', choices=ON + [('No phone service', 'Pas de telephone')])
    InternetService = forms.ChoiceField(label='Internet', choices=[('Fiber optic', 'Fibre'), ('DSL', 'ADSL'), ('No', 'Aucun')])
    OnlineSecurity = forms.ChoiceField(label='Securite en ligne', choices=OPT)
    OnlineBackup = forms.ChoiceField(label='Sauvegarde en ligne', choices=OPT)
    DeviceProtection = forms.ChoiceField(label='Protection appareil', choices=OPT)
    TechSupport = forms.ChoiceField(label='Support technique', choices=OPT)
    StreamingTV = forms.ChoiceField(label='Streaming TV', choices=OPT)
    StreamingMovies = forms.ChoiceField(label='Streaming films', choices=OPT)
    Contract = forms.ChoiceField(label='Contrat', choices=[('Month-to-month', 'Mensuel'), ('One year', '1 an'), ('Two year', '2 ans')])
    PaperlessBilling = forms.ChoiceField(label='Facture electronique', choices=ON, initial='Yes')
    PaymentMethod = forms.ChoiceField(label='Paiement', choices=[
        ('Electronic check', 'Cheque electronique'), ('Mailed check', 'Cheque postal'),
        ('Bank transfer (automatic)', 'Virement automatique'), ('Credit card (automatic)', 'Carte bancaire automatique')])
    MonthlyCharges = forms.FloatField(label='Facture mensuelle ($)', min_value=0, max_value=500, initial=95.5, localize=True)
    TotalCharges = forms.FloatField(label='Total deja paye ($)', min_value=0, max_value=20000, initial=190, localize=True)
