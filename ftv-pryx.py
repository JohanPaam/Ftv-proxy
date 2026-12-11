from flask import Flask, Response, request, abort, redirect, render_template_string
import requests
import urllib.parse
import re
import time

app = Flask(__name__)

# --- CONFIGURATION DES CHAINES ---
CHANNELS = {
    "reunion1": {
        "uuid": "5e959b18-89d2-458b-8db7-1f1fba23b98f",
        "content_id": "8194098"
    },
    "fr2": {
        "uuid": "006194ea-117d-4bcf-94a9-153d999c59ae",
        "content_id": "8634266"
    },
    "fr3": {
        "uuid": "29bdf749-7082-4426-a4f3-595cc436aa0d",
        "content_id": "436731"
    },
    "fr4": {
        "uuid": "9a6a7670-dde9-4264-adbc-55b89558594b",
        "content_id": "6540839"
    },
    "fr5": {
        "uuid": "45007886-f3ff-4b3e-9706-1ef1014c5a60",
        "content_id": "8613602"
    },
    "frinfo": {
        "uuid": "35be22fb-1569-43ff-857c-99bf81defa2e",
        "content_id": "8641716"
    },
    "lcp": {
        "uuid": "733d60e7-914f-40ed-b296-0ddbc4b6d414",
        "content_id": "8419842"
    },
    "arte": {
        "uuid": "7e3d129e-9c17-4d49-a25e-5e913ba91e35",
        "content_id": "7864173"
    },
    "lequipe": {
        "provider": "dailymotion",
        "uuid": "x2lefik",
        "content_id": "dailymotion_live"
    },
    "sportenfrance": {
        "provider": "dailymotion",
        "uuid": "x8sayn8",
        "content_id": "dailymotion_live"
    },
    "journaldugolf": {
        "provider": "dailymotion",
        "uuid": "x6qdjk7",
        "content_id": "dailymotion_live"
    },
    "equidia": {
        "provider": "equidia",
        "uuid": "live2",
        "content_id": "equidia_live"
    },
    "rmcdecouverte": {
        "provider": "rmc",
        "master_host": "live-cdn-rmcdeco-rmcbfm-fr-euw1.rmc.bct.nextradiotv.com",
        "content_id": "rmc_live"
    },
    "rmcstory": {
        "provider": "rmc",
        "master_host": "A_REMPLACER_PAR_LE_BON_HOST", # EX: live-cdn-numero23...
        "content_id": "rmc_live"
    },
    "bfmtv": {
        "provider": "rmc",
        "master_host": "A_REMPLACER_PAR_LE_BON_HOST", # EX: live-cdn-bfmtv...
        "content_id": "rmc_live"
    },
    "fr3paris-idf": {
        "uuid": "df2fbe9f-a666-4af2-bfd6-3213189c2078",
        "content_id": "8643051"
    },
    "fr3alpes": {
        "uuid": "1746574b-ad9b-4484-883d-847cc0051460",
        "content_id": "8841894"
    },
    "fr3auvergne": {
        "uuid": "0d44f768-753a-49c3-8ff1-7d9fdeca4dc6",
        "content_id": "8634983"
    },
    "fr3bretagne": {
        "uuid": "feb87a79-eccb-4091-bfe4-bdb1d07c585b",
        "content_id": "8618255"
    },
    "fr3bourgogne": {
        "uuid": "ce576715-5360-43a9-a11a-6a0f76b09050",
        "content_id": "8621495"
    },
    "fr3franche-comte": {
        "uuid": "b00cb1d6-3792-4fc1-8ccb-0d65cc2167a0",
        "content_id": "8621957"
    },
    "fr3centre-val-de-loire": {
        "uuid": "8abdcdea-e644-4c17-841a-8d838dc9ec02",
        "content_id": "8634155"
    },
    "fr3corse": {
        "uuid": "84591f36-2cc3-4ebb-9aba-4192295c4055",
        "content_id": "5373612"
    },
    "fr3alsace": {
        "uuid": "5eb38bef-8cdb-40aa-b5ca-02d2c79b3055",
        "content_id": "8629184"
    },
    "fr3loraine": {
        "uuid": "7e5cbdf4-1c89-48bd-bbf1-d8144bdb5d02",
        "content_id": "8633999"
    },
    "fr3champagne-ardenne": {
        "uuid": "fdb92cee-b9df-4ea3-9f6f-0a683b4fb9a5",
        "content_id": "8628953"
    },
    "fr3cote-dazur": {
        "uuid": "a540113e-a0e0-45fd-a7a8-5d0ccee6f2ba",
        "content_id": "8631635"
    }
}

HEADERS_FTV = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:160.0) Gecko/20100101 Firefox/160.0",
    "Referer": "https://www.france.tv/",
    "Accept": "*/*",
    "Accept-Language": "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7",
    "Origin": "https://www.france.tv"
}

HEADERS_DM = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:160.0) Gecko/20100101 Firefox/160.0",
    "Referer": "https://geo.dailymotion.com/",
    "Accept": "*/*",
    "Accept-Language": "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7",
    "Origin": "https://geo.dailymotion.com"
}

HEADERS_EQUIDIA = {
    "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 27_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.2 Mobile/15E148 Safari/604.1",
    "Referer": "https://www.equidia.fr/",
    "Accept": "*/*",
    "Accept-Language": "fr-FR",
    "Origin": "https://www.equidia.fr"
}

HEADERS_RMC = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:160.0) Gecko/20100101 Firefox/160.0",
    "Referer": "https://www.rmcplus.fr/",
    "Accept": "*/*",
    "Accept-Language": "fr-FR",
    "Origin": "https://www.rmcplus.fr"
}

HTTP_SESSION_FTV = requests.Session()
HTTP_SESSION_FTV.headers.update(HEADERS_FTV)

HTTP_SESSION_DM = requests.Session()
HTTP_SESSION_DM.headers.update(HEADERS_DM)

HTTP_SESSION_EQUIDIA = requests.Session()
HTTP_SESSION_EQUIDIA.headers.update(HEADERS_EQUIDIA)

HTTP_SESSION_RMC = requests.Session()
HTTP_SESSION_RMC.headers.update(HEADERS_RMC)

TOKEN_CACHE = {}


def is_dailymotion_url(url):
    return any(domain in url for domain in ("dailymotion.com", "dmcdn.net", "dmxleo.com"))

def is_equidia_url(url):
    return any(domain in url for domain in ("equidia.fr", "hexaglobe.net"))

def is_rmc_url(url):
    return any(domain in url for domain in ("rmcplus.fr", "nextradiotv.com", "bfmtv.com"))


def send_raw_request(url, timeout=8, stream=False, allow_redirects=True):
    if is_dailymotion_url(url):
        session = HTTP_SESSION_DM
        headers = HEADERS_DM
    elif is_equidia_url(url):
        session = HTTP_SESSION_EQUIDIA
        headers = HEADERS_EQUIDIA
    elif is_rmc_url(url):
        session = HTTP_SESSION_RMC
        headers = HEADERS_RMC
    else:
        session = HTTP_SESSION_FTV
        headers = HEADERS_FTV

    req = requests.Request('GET', url, headers=headers)
    prep = session.prepare_request(req)
    prep.url = url
    return session.send(prep, timeout=timeout, stream=stream, allow_redirects=allow_redirects)


def append_token(target_url, token_qs):
    if not token_qs:
        return target_url
    if any(k in token_qs for k in ("hdnea=", "userid=", "sessionid=", "bpkio_sessionid=")):
        if "hdnea=" in token_qs and "hdnea=" in target_url: return target_url
        if "userid=" in token_qs and "userid=" in target_url: return target_url
        if "bpkio_sessionid=" in token_qs and "bpkio_sessionid=" in target_url: return target_url
            
        separator = "&" if "?" in target_url else "?"
        return f"{target_url}{separator}{token_qs}"
    return target_url


def convert_equidia_to_apple_hls(url):
    base = url.split('?')[0]
    qs = url.split('?')[1] if '?' in url else ''
    base = re.sub(r'/(manifest\.mpd|playlist\.m3u8|master\.m3u8)$', '/playlist_apple.m3u8', base)
    return f"{base}?{qs}" if qs else base


def perform_equidia_handshake(raw_apple_url):
    apple_url = convert_equidia_to_apple_hls(raw_apple_url)
    try:
        resp = send_raw_request(apple_url, timeout=6)
        if resp.status_code == 200 and len(resp.content) > 50 and "#EXTM3U" in resp.text:
            return resp.url

        userid = HTTP_SESSION_EQUIDIA.cookies.get("userid")
        sessionid = HTTP_SESSION_EQUIDIA.cookies.get("sessionid")
        if not userid or not sessionid:
            set_cookie_hdr = resp.headers.get("Set-Cookie", "")
            u_match = re.search(r'userid=([^;\s,]+)', set_cookie_hdr)
            s_match = re.search(r'sessionid=([^;\s,]+)', set_cookie_hdr)
            if u_match: userid = u_match.group(1)
            if s_match: sessionid = s_match.group(1)

        parsed_init_qs = urllib.parse.parse_qs(urllib.parse.urlparse(resp.url).query)
        if not userid and 'userid' in parsed_init_qs: userid = parsed_init_qs['userid'][0]
        if not sessionid and 'sessionid' in parsed_init_qs: sessionid = parsed_init_qs['sessionid'][0]

        if userid and sessionid and "userid=" not in apple_url:
            HTTP_SESSION_EQUIDIA.cookies.set('userid', userid, domain='.hexaglobe.net')
            HTTP_SESSION_EQUIDIA.cookies.set('sessionid', sessionid, domain='.hexaglobe.net')
            cmcd_param = urllib.parse.quote(f'ot=m,sf=h,sid="\\"{sessionid}\\"",su', safe='=,')
            signed_url = f"{apple_url.split('?')[0]}?userid={userid}&sessionid={sessionid}&CMCD={cmcd_param}"
            resp2 = send_raw_request(signed_url, timeout=6)
            if resp2.status_code == 200 and len(resp2.content) > 50:
                return signed_url
        return resp.url if resp.url else apple_url
    except Exception as e:
        print(f"[ERREUR] Handshake Equidia échoué : {e}")
        return apple_url


def extract_url_from_stream_info(info_resp):
    if "#EXTM3U" in info_resp.text: return info_resp.url
    try:
        data = info_resp.json()
        if isinstance(data, dict):
            for key in ("url", "hls", "stream", "src", "playlist", "apple", "m3u8"):
                val = data.get(key)
                if isinstance(val, str) and val.startswith("http"): return val
                elif isinstance(val, dict):
                    for subkey in ("url", "src", "hls"):
                        if isinstance(val.get(subkey), str) and val[subkey].startswith("http"):
                            return val[subkey]
    except Exception: pass

    text = info_resp.text.replace('\\/', '/')
    m3u8_match = re.search(r'(https?://[^\s"\'<>]+hexaglobe\.net[^\s"\'<>]+(?:playlist_apple\.m3u8|\.m3u8|\.smil[^\s"\'<>]*))', text)
    if m3u8_match:
        url = m3u8_match.group(1)
        if url.endswith(".smil") or url.endswith(".smil/"): url = url.rstrip("/") + "/playlist_apple.m3u8"
        return url
    return None


def get_equidia_hls_url(stream_id="live2"):
    api_url = f"https://api.equidia.fr/api/public/racing/directs/{stream_id}/hls"
    try:
        resp = HTTP_SESSION_EQUIDIA.get(api_url, timeout=6)
        resp.raise_for_status()
        stream_info_url = resp.json().get("url")
        if not stream_info_url: return None
        if ".m3u8" in stream_info_url or ".mpd" in stream_info_url: return perform_equidia_handshake(stream_info_url)
        info_resp = send_raw_request(stream_info_url, timeout=6)
        info_resp.raise_for_status()
        cdn_url = extract_url_from_stream_info(info_resp)
        if cdn_url: return perform_equidia_handshake(cdn_url)
    except Exception as e:
        print(f"[ERREUR] Échec du workflow API Equidia ({api_url}) : {e}")
    return None


def get_active_master_url(channel_name):
    current_time = time.time()
    if channel_name in TOKEN_CACHE:
        if current_time < TOKEN_CACHE[channel_name]['expires_at']:
            return TOKEN_CACHE[channel_name]['master_url']

    channel_info = CHANNELS[channel_name]
    provider = channel_info.get("provider", "ftv")

    # --- LOGIQUE RMC ---
    if provider == "rmc":
        host = channel_info.get("master_host")
        if not host or host.startswith("A_REMPLACER"):
            print(f"[ERREUR] Le nom de domaine master pour {channel_name} n'est pas encore configuré.")
            return None
            
        base_url = f"https://{host}/master.m3u8"
        try:
            resp = send_raw_request(base_url, timeout=5, allow_redirects=False)
            final_url = resp.url
            if resp.status_code in (301, 302, 307, 308) and 'Location' in resp.headers:
                final_url = urllib.parse.urljoin(base_url, resp.headers['Location'])
            elif resp.status_code == 200:
                final_url = resp.url
                
            TOKEN_CACHE[channel_name] = {
                "master_url": final_url,
                "expires_at": current_time + 3600
            }
            return final_url
        except Exception as e:
            print(f"[ERREUR] RMC ({channel_name}) : {e}")
        return None

    # --- LOGIQUE EQUIDIA LIVE ---
    if provider == "equidia":
        stream_id = channel_info.get("uuid", "live2")
        stream_url = get_equidia_hls_url(stream_id)
        if stream_url:
            TOKEN_CACHE[channel_name] = {
                "master_url": stream_url,
                "expires_at": current_time + 600
            }
            return stream_url
        return None

    # --- LOGIQUE DAILYMOTION ---
    if provider == "dailymotion":
        video_id = channel_info['uuid']
        metadata_url = f"https://www.dailymotion.com/player/metadata/video/{video_id}"
        try:
            resp = HTTP_SESSION_DM.get(metadata_url, timeout=5)
            resp.raise_for_status()
            auto_qualities = resp.json().get("qualities", {}).get("auto", [])
            stream_url = None
            for q in auto_qualities:
                if q.get("url"):
                    stream_url = q["url"]
                    break
            if stream_url:
                TOKEN_CACHE[channel_name] = {
                    "master_url": stream_url,
                    "expires_at": current_time + 480
                }
                return stream_url
        except Exception as e:
            print(f"[ERREUR] Dailymotion ({channel_name}) : {e}")
        return None

    # --- LOGIQUE FRANCE TV ---
    api_url = f"https://k7.ftven.fr/videos/{channel_info['uuid']}"
    params = {
        "country_code": "FR", "w": "1605", "h": "903",
        "player_version": "5.168.1", "screen_w": "2560", "screen_h": "1440",
        "domain": "www.france.tv", "device_type": "desktop",
        "browser": "firefox", "browser_version": "160.0",
        "os": "windows", "os_version": "10.0",
        "diffusion_mode": "live_with_zapping", "gmt": "+0100",
        "content_id": channel_info['content_id'],
        "app_version": "web_develop",
        "capabilities": "drm2 spr dai qmd mlt p2p"
    }

    try:
        response = HTTP_SESSION_FTV.get(api_url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()
        if 'video' in data and 'url' in data['video']:
            base_url = data['video']['url']
            token_api = data['video'].get('token', {}).get('akamai') if isinstance(data['video'].get('token'), dict) else None
            stream_url = base_url
            if token_api:
                token_request_url = f"{token_api}&url={urllib.parse.quote(base_url, safe='')}"
                token_response = HTTP_SESSION_FTV.get(token_request_url, timeout=5)
                if token_response.status_code == 200:
                    stream_url = token_response.json().get('url', base_url)
            exp_match = re.search(r'exp=(\d+)', stream_url)
            if exp_match: safe_expiration = int(exp_match.group(1)) - 180
            else: safe_expiration = current_time + 1800
            TOKEN_CACHE[channel_name] = {
                "master_url": stream_url,
                "expires_at": safe_expiration
            }
            return stream_url
    except Exception as e:
        print(f"[ERREUR] France TV ({channel_name}) : {e}")
    return None


ADMIN_TEMPLATE = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>Proxy Admin - IPTV Live</title>
    <style>
        body { font-family: Arial, sans-serif; background: #121212; color: #e0e0e0; margin: 0; padding: 20px; }
        h1, h2 { color: #ffffff; }
        table { width: 100%; border-collapse: collapse; background: #1e1e1e; margin-bottom: 20px; }
        th, td { padding: 12px; border: 1px solid #333; text-align: left; }
        th { background: #2c2c2c; }
        .btn { padding: 10px 20px; background: #28a745; color: #fff; border: none; cursor: pointer; text-decoration: none; display: inline-block; font-weight: bold; border-radius: 4px; }
        .btn:hover { background: #218838; }
        .btn-copy { padding: 6px 12px; background: #007bff; color: #fff; border: none; cursor: pointer; border-radius: 3px; font-size: 12px; }
        .btn-copy:hover { background: #0056b3; }
        code { color: #4dabf7; }
    </style>
</head>
<body>
    <h1>Administration - Proxy Live</h1>
    <a href="/download_m3u" class="btn">📥 Télécharger la Playlist M3U globale</a>
    
    <h2>Chaînes configurées ({{ channels|length }})</h2>
    <table>
        <tr>
            <th>Nom technique</th>
            <th>UUID / Video ID / Hôte</th>
            <th>Actions / Lien M3U8</th>
        </tr>
        {% for name, info in channels.items() %}
        <tr>
            <td><strong>{{ name }}</strong></td>
            <td><code>{{ info.uuid or info.master_host }}</code></td>
            <td>
                <a href="/stream/{{ name }}.m3u8" target="_blank" style="color: #4dabf7; margin-right: 15px;">Ouvrir</a>
                <button class="btn-copy" onclick="copyStreamLink('{{ name }}')">📋 Copier le lien</button>
            </td>
        </tr>
        {% endfor %}
    </table>

    <script>
        function copyStreamLink(channelName) {
            const baseUrl = window.location.protocol + '//' + window.location.host;
            const link = baseUrl + '/stream/' + channelName + '.m3u8';
            navigator.clipboard.writeText(link).then(function() {
                alert('Lien copié : ' + link);
            });
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return redirect('/admin')

@app.route('/admin')
def admin_panel():
    return render_template_string(ADMIN_TEMPLATE, channels=CHANNELS)

@app.route('/download_m3u')
def download_m3u():
    host = request.host_url
    m3u_content = "#EXTM3U\n"
    for name in CHANNELS.keys():
        display_name = name.upper()
        m3u_content += f'#EXTINF:-1 tvg-id="{name}" tvg-name="{display_name}" group-title="IPTV Live", {display_name}\n'
        m3u_content += f'{host}stream/{name}.m3u8\n'
    return Response(m3u_content, mimetype="audio/x-mpegurl", headers={"Content-Disposition": "attachment; filename=playlist_iptv_live.m3u"})


@app.route('/stream/<channel_name>.m3u8')
def stream_proxy(channel_name):
    if channel_name not in CHANNELS: abort(404, description="Chaîne non configurée")
    master_url = get_active_master_url(channel_name)
    if not master_url: return "Erreur lors de la récupération du flux", 500

    try:
        m3u8_response = send_raw_request(master_url, timeout=6)
        if CHANNELS[channel_name].get("provider") == "equidia" and len(m3u8_response.content) == 0:
            master_url = perform_equidia_handshake(master_url)
            if channel_name in TOKEN_CACHE: TOKEN_CACHE[channel_name]['master_url'] = master_url
            m3u8_response = send_raw_request(master_url, timeout=6)

        if m3u8_response.status_code in (401, 403, 410):
            TOKEN_CACHE.pop(channel_name, None)
            master_url = get_active_master_url(channel_name)
            m3u8_response = send_raw_request(master_url, timeout=6)

        m3u8_response.raise_for_status()
        original_m3u8_content = m3u8_response.text

        effective_master_url = m3u8_response.url
        parsed_master = urllib.parse.urlparse(effective_master_url)
        token_qs = ""
        # On inclut bpkio_sessionid pour RMC
        if any(k in parsed_master.query for k in ("hdnea=", "userid=", "sessionid=", "bpkio_sessionid=")):
            token_qs = parsed_master.query
        else:
            orig_qs = urllib.parse.urlparse(master_url).query
            if any(k in orig_qs for k in ("hdnea=", "userid=", "sessionid=", "bpkio_sessionid=")): token_qs = orig_qs

        if channel_name in TOKEN_CACHE:
            TOKEN_CACHE[channel_name]['effective_master_url'] = effective_master_url
            TOKEN_CACHE[channel_name]['token_qs'] = token_qs

        proxy_base_url = f"{request.host_url}playlist/{channel_name}/variant.m3u8?file="

        output_lines = ["#EXTM3U", "#EXT-X-VERSION:5"]
        media_lines = []
        video_blocks = []

        lines = original_m3u8_content.splitlines()
        current_inf = None

        for line in lines:
            line_stripped = line.strip()
            if not line_stripped: continue
            
            if line_stripped.startswith('#EXT-X-INDEPENDENT-SEGMENTS'):
                if line_stripped not in output_lines: output_lines.append(line_stripped)
                
            elif line_stripped.startswith('#EXT-X-MEDIA:'):
                if 'TYPE=SUBTITLES' in line_stripped: continue
                match = re.search(r'URI="([^"]+)"', line_stripped)
                if match:
                    original_uri = match.group(1)
                    encoded_uri = urllib.parse.quote(original_uri, safe="")
                    new_line = line_stripped.replace(f'URI="{original_uri}"', f'URI="{proxy_base_url}{encoded_uri}"')
                    if new_line not in media_lines: media_lines.append(new_line)
                else:
                    if line_stripped not in media_lines: media_lines.append(line_stripped)
                    
            elif line_stripped.startswith('#EXT-X-STREAM-INF'):
                cleaned_inf = re.sub(r',?SUBTITLES="[^"]*"', '', line_stripped)
                current_inf = cleaned_inf
                
            elif current_inf and not line_stripped.startswith('#'):
                bw_match = re.search(r'BANDWIDTH=(\d+)', current_inf)
                bw = int(bw_match.group(1)) if bw_match else 0
                encoded_uri = urllib.parse.quote(line_stripped, safe="")
                uri = f"{proxy_base_url}{encoded_uri}"
                video_blocks.append((bw, current_inf, uri))
                
                if channel_name in TOKEN_CACHE and CHANNELS[channel_name].get("provider") == "dailymotion":
                    TOKEN_CACHE[channel_name].setdefault("dm_variants", {})[bw] = line_stripped
                current_inf = None
                
        output_lines.extend(media_lines)
        
        # On restitue TOUTES les résolutions (triées) pour que VLC ne bugue pas sur la sélection du décodeur vidéo
        if video_blocks:
            video_blocks.sort(key=lambda x: x[0], reverse=True)
            for bw, current_inf, uri in video_blocks:
                output_lines.append(current_inf)
                output_lines.append(uri)
                
        return Response("\n".join(output_lines) + "\n", mimetype='application/vnd.apple.mpegurl')

    except Exception as e:
        print(f"[ERREUR] Master proxy ({channel_name}) : {e}")
        return "Erreur interne", 500

def refresh_dailymotion_variant_url(channel_name, old_target_file):
    TOKEN_CACHE.pop(channel_name, None)
    master_url = get_active_master_url(channel_name)
    if not master_url: return None
    m3u8_response = send_raw_request(master_url, timeout=5)
    m3u8_response.raise_for_status()
    target_filename = old_target_file.split('/')[-1].split('?')[0]
    best_fallback = None
    max_bw = -1
    current_bw = 0
    for line in m3u8_response.text.splitlines():
        line_stripped = line.strip()
        if line_stripped.startswith('#EXT-X-STREAM-INF'):
            bw_match = re.search(r'BANDWIDTH=(\d+)', line_stripped)
            current_bw = int(bw_match.group(1)) if bw_match else 0
        elif line_stripped and not line_stripped.startswith('#'):
            if target_filename and target_filename in line_stripped:
                return urllib.parse.urljoin(m3u8_response.url, line_stripped)
            if current_bw > max_bw:
                max_bw = current_bw
                best_fallback = urllib.parse.urljoin(m3u8_response.url, line_stripped)
    return best_fallback

@app.route('/playlist/<channel_name>')
@app.route('/playlist/<channel_name>/variant.m3u8')
def playlist_proxy(channel_name):
    if channel_name not in CHANNELS: abort(404)
    target_file = request.args.get('file')
    if not target_file: abort(400, description="Fichier manquant")

    provider = CHANNELS[channel_name].get("provider", "ftv")
    master_url = get_active_master_url(channel_name)
    if not master_url: return "Erreur", 500

    cache_entry = TOKEN_CACHE.get(channel_name, {})
    base_master_url = cache_entry.get('effective_master_url', master_url)
    token_qs = cache_entry.get('token_qs', '')

    variant_url = urllib.parse.urljoin(base_master_url, target_file)
    variant_url = append_token(variant_url, token_qs)

    try:
        resp = send_raw_request(variant_url, timeout=5)
        if resp.status_code in (401, 403, 410):
            if provider == "dailymotion":
                new_variant_url = refresh_dailymotion_variant_url(channel_name, target_file)
                if new_variant_url:
                    variant_url = new_variant_url
                    resp = send_raw_request(variant_url, timeout=5)
            else:
                TOKEN_CACHE.pop(channel_name, None)
                master_url = get_active_master_url(channel_name)
                orig_qs = urllib.parse.urlparse(master_url).query
                token_qs = orig_qs if any(k in orig_qs for k in ("hdnea=", "userid=", "sessionid=", "bpkio_sessionid=")) else ""
                variant_url = append_token(urllib.parse.urljoin(master_url, target_file), token_qs)
                resp = send_raw_request(variant_url, timeout=5)
        resp.raise_for_status()

        effective_variant_url = resp.url
        rewritten_lines = []
        for line in resp.text.splitlines():
            line_stripped = line.strip()
            if line_stripped and not line_stripped.startswith('#'):
                absolute_segment_url = urllib.parse.urljoin(effective_variant_url, line_stripped)
                absolute_segment_url = append_token(absolute_segment_url, token_qs)
                
                parsed_seg_path = urllib.parse.urlparse(absolute_segment_url).path
                ext = ".ts"
                if parsed_seg_path.endswith(".m4s"): ext = ".m4s"
                elif parsed_seg_path.endswith((".mp4", ".cmfv", ".cmfa")): ext = ".mp4"
                elif parsed_seg_path.endswith(".aac"): ext = ".aac"
                
                proxied_segment_url = f"{request.host_url}segment/chunk{ext}?url={urllib.parse.quote(absolute_segment_url, safe='')}"
                rewritten_lines.append(proxied_segment_url)
                
            elif line_stripped.startswith('#EXT-X-KEY:'):
                match = re.search(r'URI="([^"]+)"', line_stripped)
                if match:
                    original_uri = match.group(1)
                    absolute_key_uri = urllib.parse.urljoin(effective_variant_url, original_uri)
                    absolute_key_uri = append_token(absolute_key_uri, token_qs)
                    proxied_key_url = f"{request.host_url}key/aes.key?url={urllib.parse.quote(absolute_key_uri, safe='')}"
                    new_line = line_stripped.replace(f'URI="{original_uri}"', f'URI="{proxied_key_url}"')
                    rewritten_lines.append(new_line)
                else: rewritten_lines.append(line_stripped)
                
            elif line_stripped.startswith('#EXT-X-MAP:'):
                match = re.search(r'URI="([^"]+)"', line_stripped)
                if match:
                    original_uri = match.group(1)
                    absolute_map_uri = urllib.parse.urljoin(effective_variant_url, original_uri)
                    absolute_map_uri = append_token(absolute_map_uri, token_qs)
                    proxied_map_url = f"{request.host_url}segment/init.mp4?url={urllib.parse.quote(absolute_map_uri, safe='')}"
                    new_line = line_stripped.replace(f'URI="{original_uri}"', f'URI="{proxied_map_url}"')
                    rewritten_lines.append(new_line)
                else: rewritten_lines.append(line_stripped)
                
            else: rewritten_lines.append(line_stripped)
            
        return Response("\n".join(rewritten_lines) + "\n", mimetype='application/vnd.apple.mpegurl')
    except Exception as e:
        print(f"[ERREUR] Variant proxy ({channel_name} - {target_file}) : {e}")
        return "Erreur", 500

@app.route('/key')
@app.route('/key/<path:filename>')
def key_proxy(filename=None):
    target_url = request.args.get('url')
    if not target_url: abort(400, description="URL de clé manquante")
    try:
        resp = send_raw_request(target_url, timeout=5)
        resp.raise_for_status()
        return Response(resp.content, mimetype='application/octet-stream', headers={"Content-Length": str(len(resp.content))})
    except Exception as e:
        print(f"[ERREUR] Échec téléchargement clé AES : {e}")
        return "Erreur clé", 500

@app.route('/segment')
@app.route('/segment/<path:filename>')
def segment_proxy(filename=None):
    target_url = request.args.get('url')
    if not target_url: abort(400, description="URL de segment manquante")
    try:
        resp = send_raw_request(target_url, timeout=10, stream=False)
        resp.raise_for_status()
        data = resp.content
        
        # Correction vitale pour les flux fMP4 (RMC) lus par VLC
        content_type = resp.headers.get('Content-Type', '')
        target_lower = target_url.lower()
        if '.mp4' in target_lower or '.m4s' in target_lower:
            content_type = 'video/mp4'
        elif '.ts' in target_lower:
            content_type = 'video/MP2T'
        elif '.aac' in target_lower:
            content_type = 'audio/aac'
        elif not content_type:
            content_type = 'video/MP2T'

        return Response(
            data, 
            status=200, 
            mimetype=content_type, 
            headers={
                "Content-Length": str(len(data)), 
                "Accept-Ranges": "bytes", 
                "Cache-Control": "no-cache"
            }
        )
    except Exception as e:
        print(f"[ERREUR] Échec téléchargement segment ({target_url}) : {e}")
        return "Erreur segment", 502

if __name__ == '__main__':
    print("[DÉMARRAGE] Serveur IPTV en écoute sur http://0.0.0.0:5000/admin")
    app.run(host='0.0.0.0', port=5000, threaded=True)
