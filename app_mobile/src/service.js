// Couche service : toute la communication avec l'API est ici, et nulle part ailleurs.
export class ErreurService extends Error {}

const MESSAGES = {
  401: 'Application non autorisee (cle API refusee).',
  429: 'Trop de demandes, patientez une minute.',
};

export async function predire(api, client, delaiMs = 8000) {
  const controle = new AbortController();
  const minuteur = setTimeout(() => controle.abort(), delaiMs);   // delai d'attente
  let r;
  try {
    r = await fetch(`${api.url}/v1/predict`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-API-Key': api.cle },
      body: JSON.stringify(client),
      signal: controle.signal,
    });
  } catch (e) {
    throw new ErreurService(e.name === 'AbortError'
      ? 'Le service ne repond pas, reessayez.' : 'Pas de connexion au service.');
  } finally {
    clearTimeout(minuteur);
  }
  if (r.ok) return r.json();   // { score_risque, niveau, raisons, version_modele, id_requete }
  if (r.status === 422) {
    const d = await r.json();
    throw new ErreurService('Donnees invalides : ' + d.detail.map(e => e.loc[e.loc.length - 1]).join(', '));
  }
  throw new ErreurService(MESSAGES[r.status] ?? `Erreur du service (${r.status}).`);
}
