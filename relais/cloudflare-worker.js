// Relais Genkan pour la tablette Acer A200 (Firefox 52).
// Le serveur PRIM n'accepte plus que des connexions récentes (TLS 1.3), que Firefox 52 ne sait pas faire.
// Ce relais, hébergé gratuitement chez Cloudflare, parle « ancien » avec la tablette et « récent » avec PRIM.
// À coller dans un Worker Cloudflare, puis indiquer dans Genkan › Réglages › Relais CORS :
//   https://NOM-DU-WORKER.VOTRE-COMPTE.workers.dev/?url={url}

// Seuls ces sites peuvent passer par le relais (pour qu'il ne serve à rien d'autre).
const ALLOWED = [
  "prim.iledefrance-mobilites.fr",
  "velib-metropole-opendata.smovengo.cloud",
  "api.open-meteo.com",
  "opendata.paris.fr",
];

const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, OPTIONS",
  "Access-Control-Allow-Headers": "apikey, accept, content-type",
  "Access-Control-Max-Age": "86400",
};

export default {
  async fetch(request) {
    if (request.method === "OPTIONS") return new Response(null, { headers: CORS });
    if (request.method !== "GET") return new Response("Méthode refusée", { status: 405, headers: CORS });

    let target;
    try {
      target = new URL(new URL(request.url).searchParams.get("url"));
    } catch (e) {
      return new Response("Relais Genkan en ligne. Paramètre ?url= manquant.", { status: 400, headers: CORS });
    }
    if (target.protocol !== "https:" || !ALLOWED.includes(target.hostname)) {
      return new Response("Site non autorisé par le relais", { status: 403, headers: CORS });
    }

    const headers = new Headers({ Accept: request.headers.get("accept") || "application/json" });
    const key = request.headers.get("apikey");
    if (key) headers.set("apikey", key);

    let upstream;
    try {
      upstream = await fetch(target.toString(), { headers });
    } catch (e) {
      return new Response("Le relais n'a pas pu joindre " + target.hostname + " : " + e, { status: 502, headers: CORS });
    }
    const response = new Response(upstream.body, upstream);
    for (const [k, v] of Object.entries(CORS)) response.headers.set(k, v);
    response.headers.set("Cache-Control", "no-store");
    return response;
  },
};
