import { useState } from 'react';
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from 'react-native';
import { API } from './src/config';
import { predire } from './src/service';

const ON = [['No', 'Non'], ['Yes', 'Oui']];
const OPT = [['No', 'Non'], ['Yes', 'Oui'], ['No internet service', 'Sans internet']];
const SECTIONS = [
  ['Profil', [
    ['gender', 'Genre', [['Female', 'Femme'], ['Male', 'Homme']]],
    ['SeniorCitizen', 'Senior (65 ans et +)', [[0, 'Non'], [1, 'Oui']]],
    ['Partner', 'Partenaire', ON],
    ['Dependents', 'Personnes a charge', ON],
    ['tenure', 'Anciennete (mois)', 'nombre'],
  ]],
  ['Services', [
    ['PhoneService', 'Service telephone', ON],
    ['MultipleLines', 'Lignes multiples', [...ON, ['No phone service', 'Sans telephone']]],
    ['InternetService', 'Internet', [['Fiber optic', 'Fibre'], ['DSL', 'ADSL'], ['No', 'Aucun']]],
    ['OnlineSecurity', 'Securite en ligne', OPT],
    ['OnlineBackup', 'Sauvegarde en ligne', OPT],
    ['DeviceProtection', 'Protection appareil', OPT],
    ['TechSupport', 'Support technique', OPT],
    ['StreamingTV', 'Streaming TV', OPT],
    ['StreamingMovies', 'Streaming films', OPT],
  ]],
  ['Contrat et facturation', [
    ['Contract', 'Contrat', [['Month-to-month', 'Mensuel'], ['One year', '1 an'], ['Two year', '2 ans']]],
    ['PaperlessBilling', 'Facture electronique', ON],
    ['PaymentMethod', 'Paiement', [['Electronic check', 'Cheque electronique'], ['Mailed check', 'Cheque postal'],
      ['Bank transfer (automatic)', 'Virement auto'], ['Credit card (automatic)', 'Carte auto']]],
    ['MonthlyCharges', 'Facture mensuelle ($)', 'nombre'],
    ['TotalCharges', 'Total deja paye ($)', 'nombre'],
  ]],
];
const DEPART = {
  gender: 'Female', SeniorCitizen: 0, Partner: 'No', Dependents: 'No', tenure: '2',
  PhoneService: 'Yes', MultipleLines: 'No', InternetService: 'Fiber optic', OnlineSecurity: 'No',
  OnlineBackup: 'No', DeviceProtection: 'No', TechSupport: 'No', StreamingTV: 'No', StreamingMovies: 'No',
  Contract: 'Month-to-month', PaperlessBilling: 'Yes', PaymentMethod: 'Electronic check',
  MonthlyCharges: '95.5', TotalCharges: '190',
};
const NOMBRES = ['tenure', 'MonthlyCharges', 'TotalCharges'];
const COULEURS = { faible: '#147d64', moyen: '#b44d12', eleve: '#b42318' };

export default function App() {
  const [client, setClient] = useState(DEPART);
  const [enCours, setEnCours] = useState(false);     // etat 2 : chargement
  const [resultat, setResultat] = useState(null);    // etat 3 : resultat
  const [erreur, setErreur] = useState(null);        // etat 4 : erreur
  const changer = (nom, v) => setClient({ ...client, [nom]: v });

  async function calculer() {
    setEnCours(true); setResultat(null); setErreur(null);
    const corps = { ...client };
    NOMBRES.forEach(k => { corps[k] = Number(String(corps[k]).replace(',', '.')); });
    try {
      setResultat(await predire(API, corps));
    } catch (e) {
      setErreur(e.message);
    } finally {
      setEnCours(false);
    }
  }

  const champ = ([nom, libelle, valeurs]) => (
    <View key={nom} style={s.champ}>
      <Text style={s.libelle}>{libelle}</Text>
      {valeurs === 'nombre'
        ? <TextInput style={s.saisie} keyboardType="decimal-pad" value={String(client[nom])}
            onChangeText={v => changer(nom, v)} />
        : <View style={s.choix}>
            {valeurs.map(([v, texte]) => (
              <Pressable key={texte} onPress={() => changer(nom, v)}
                style={[s.puce, client[nom] === v && s.puceActive]}>
                <Text style={[s.textePuce, client[nom] === v && s.texteActif]}>{texte}</Text>
              </Pressable>
            ))}
          </View>}
    </View>
  );

  return (
    <View style={s.ecran}>
      <View style={s.entete}>
        <Text style={s.titre}>Attrition telecom</Text>
        <Text style={s.sousTitre}>Risque de depart d'un client</Text>
      </View>
      <ScrollView contentContainerStyle={s.corps}>
        {SECTIONS.map(([titre, champs]) => (
          <View key={titre} style={s.carte}>
            <Text style={s.section}>{titre}</Text>
            {champs.map(champ)}
          </View>
        ))}

        {resultat && (
          <View style={[s.carte, s.resultat]}>
            <Text style={[s.score, { color: COULEURS[resultat.niveau] }]}>{Math.round(resultat.score_risque * 100)} %</Text>
            <Text style={[s.niveau, { color: COULEURS[resultat.niveau] }]}>RISQUE {resultat.niveau.toUpperCase()}</Text>
            {resultat.raisons.map(r => <Text key={r} style={s.raison}>{r}</Text>)}
            <Text style={s.petit}>modele v{resultat.version_modele} - ref. {resultat.id_requete}</Text>
          </View>
        )}
        {erreur && <View style={[s.carte, s.erreur]}><Text style={s.texteErreur}>{erreur}</Text></View>}

        <Pressable style={[s.bouton, enCours && s.inactif]} disabled={enCours} onPress={calculer}>
          {enCours ? <ActivityIndicator color="#fff" /> : <Text style={s.texteBouton}>Calculer le risque</Text>}
        </Pressable>
      </ScrollView>
    </View>
  );
}

const s = StyleSheet.create({
  ecran: { flex: 1, backgroundColor: '#eef2f6' },
  entete: { backgroundColor: '#1e3a5f', paddingTop: 50, paddingBottom: 14, paddingHorizontal: 20 },
  titre: { color: '#fff', fontSize: 20, fontWeight: 'bold' },
  sousTitre: { color: '#cbd2d9', fontSize: 13, marginTop: 2 },
  corps: { padding: 14, paddingBottom: 40 },
  carte: { backgroundColor: '#fff', borderRadius: 12, padding: 14, marginBottom: 12 },
  section: { color: '#1e3a5f', fontWeight: 'bold', fontSize: 13, letterSpacing: 1, marginBottom: 6 },
  champ: { marginTop: 8 },
  libelle: { color: '#616e7c', fontSize: 13, marginBottom: 6 },
  saisie: { borderWidth: 1, borderColor: '#d9e2ec', borderRadius: 8, padding: 10, fontSize: 16 },
  choix: { flexDirection: 'row', flexWrap: 'wrap', gap: 6 },
  puce: { borderWidth: 1, borderColor: '#d9e2ec', borderRadius: 16, paddingVertical: 6, paddingHorizontal: 12 },
  puceActive: { backgroundColor: '#1e3a5f', borderColor: '#1e3a5f' },
  textePuce: { color: '#1f2933', fontSize: 13 },
  texteActif: { color: '#fff', fontWeight: 'bold' },
  bouton: { backgroundColor: '#1e3a5f', borderRadius: 10, padding: 15, alignItems: 'center', marginTop: 4 },
  inactif: { opacity: 0.6 },
  texteBouton: { color: '#fff', fontSize: 16, fontWeight: 'bold' },
  resultat: { alignItems: 'center' },
  score: { fontSize: 44, fontWeight: 'bold' },
  niveau: { fontWeight: 'bold', letterSpacing: 1, marginBottom: 10 },
  raison: { alignSelf: 'stretch', backgroundColor: '#f0f4f8', borderLeftWidth: 4, borderLeftColor: '#1e3a5f',
    borderRadius: 6, padding: 8, marginBottom: 6 },
  petit: { color: '#616e7c', fontSize: 12, marginTop: 6 },
  erreur: { backgroundColor: '#fef3f2' },
  texteErreur: { color: '#b42318', fontWeight: 'bold' },
});
