# 📺 IPTV Live Proxy (HLS / M3U8)

Un serveur proxy léger développé en **Python (Flask)** permettant de récupérer, réécrire et redistribuer des flux vidéo en direct (<Expansion term="HLS">HTTP Live Streaming, protocole de diffusion vidéo segmenté utilisant des listes de lecture `.m3u8`.</Expansion>) issus de plusieurs diffuseurs français (France Télévisions, Dailymotion, Equidia, groupe RMC/BFM) afin de les rendre compatibles avec des lecteurs multimédias externes comme **VLC**, **Kodi** ou **TiviMate**.

---

## ✨ Fonctionnalités principales

* **Multi-fournisseurs :** Gestion transparente des authentifications, jetons (<Expansion term="tokens Akamai">Jetons de sécurité temporaires `hdnea=` ajoutés aux URL pour autoriser l'accès au flux.</Expansion>) et en-têtes HTTP (`Referer`, `Origin`, `User-Agent`) propres à chaque diffuseur.
* **Mise en cache intelligente :** Cache des URL maîtresses et renouvellement automatique des sessions expirées (erreurs `401`, `403`, `410`).
* **Réécriture dynamique des manifestes :** Proxification complète des playlists maîtresses, des variantes de qualité, des segments vidéo (`.ts`, `.m4s`, `.mp4`), des pistes audio (`.aac`) et des clés de chiffrement <Expansion term="AES">Advanced Encryption Standard, norme de chiffrement utilisée pour protéger les segments vidéo.</Expansion>.
* **Compatibilité VLC optimisée :** Tri des flux vidéo par bande passante et correction forcée des types MIME (`video/mp4` pour les flux <Expansion term="fMP4">Fragmented MP4, format de conteneur vidéo segmenté utilisé notamment par les flux RMC/BFM.</Expansion>).
* **Interface d'administration intégrée :** Tableau de bord web en thème sombre pour visualiser les chaînes actives, copier les liens individuels ou télécharger une playlist `.m3u` globale.

---

## 📋 Chaînes préconfigurées

| Fournisseur | Chaînes disponibles |
| :--- | :--- |
| **France Télévisions** | France 2 (`fr2`), France 3 (`fr3` + 12 décrochages régionaux), France 4 (`fr4`), France 5 (`fr5`), Franceinfo (`frinfo`), LCP (`lcp`), Arte (`arte`), Réunion La 1ère (`reunion1`) |
| **Dailymotion Live** | L'Équipe (`lequipe`), Sport en France (`sportenfrance`), Journal du Golf (`journaldugolf`) |
| **Equidia** | Equidia Live (`equidia`) avec gestion automatique du handshake Hexaglobe / Apple HLS |
| **Groupe RMC / BFM** | RMC Découverte (`rmcdecouverte`), RMC Story (`rmcstory` *à configurer*), BFM TV (`bfmtv` *à configurer*) |

---

## 🚀 Installation et démarrage

### 1. Prérequis
* **Python 3.8+**
* `pip` (gestionnaire de paquets Python)

### 2. Installation des dépendances
Installez Flask et Requests via votre terminal :

```bash
pip install flask requests
