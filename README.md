# 📺 Proxy IPTV Live (HLS / M3U8)

Proxy léger en Python (**Flask**) permettant de relayer et réécrire des flux HLS en direct (**France TV**, **Dailymotion Live**, **Equidia**, **RMC/BFM**) vers n'importe quel lecteur IPTV (VLC, Kodi, TiviMate, etc.).

## ✨ Fonctionnalités

- 📡 **Multi-sources :** France 2/3/4/5, franceinfo, Réunion 1ère, LCP, Arte, L'Équipe, Sport en France, Journal du Golf, Equidia et RMC Découverte.
- 🔑 **Gestion des jetons :** Mise en cache (`TOKEN_CACHE`) et renouvellement automatique des tokens/cookies (Akamai, Equidia CMCD, etc.).
- 🎬 **Compatibilité VLC :** Réécriture complète des manifestes `.m3u8`, clés AES et segments (`.ts`, `.m4s`, `.mp4`), tri des résolutions et filtrage des sous-titres bloquants.
- 🖥️ **Interface Web (`/admin`) :** Liste des chaînes, copie des liens en un clic et export de la playlist globale `.m3u`.

## 🚀 Installation & Lancement

```bash
pip install flask requests
python ftv-pryx.py
```

Le serveur démarre sur `http://0.0.0.0:5000`. Accédez à **`http://localhost:5000/admin`** pour récupérer la playlist M3U ou copier les flux.

## ⚙️ Configuration

Les chaînes sont définies dans le dictionnaire `CHANNELS` :
- **France TV** *(défaut)* : `uuid` + `content_id`
- **Dailymotion** (`"provider": "dailymotion"`) : `uuid` (ID vidéo)
- **Equidia** (`"provider": "equidia"`) : `uuid` (ex. `"live2"`)
- **RMC / BFM** (`"provider": "rmc"`) : `master_host` *(remplacer `A_REMPLACER_PAR_LE_BON_HOST` pour RMC Story et BFMTV)*

## 🔗 Routes principales

- `GET /admin` : Interface d'administration.
- `GET /download_m3u` : Téléchargement de `playlist_iptv_live.m3u`.
- `GET /stream/<chaîne>.m3u8` : Lien du flux HLS d'une chaîne.

## ⚠️ Avertissement

Projet à usage personnel et éducatif uniquement. Respectez les conditions d'utilisation et les restrictions géographiques des diffuseurs.
La plupart des chaines ne sont pas accessibles depuis des serveurs hébergés, l'utilisation d'une IP résidentielle (Orange, Free, Bouygues et SFR) est nécessaire
