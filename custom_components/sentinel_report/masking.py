"""Masquage des données personnelles ou secrètes avant qu'elles quittent Sentinel Report.

Sentinel nomme certains éléments d'après le titre du compte surveillé, et ce titre peut
être une adresse e-mail. Le rapport, ses archives, le panneau et les notifications
recopient ces noms tels quels : tout passe donc par ``mask_text`` avant d'être écrit,
affiché ou envoyé.

Masqués : adresses e-mail, URL avec identifiants, jetons et clés d'API (JWT, jetons GitHub,
« Bearer », « token=… », « password: … »), adresses IPv4 et IPv6, adresses MAC et
identifiants matériels de 6 à 8 octets (EUI-48, EUI-64), coordonnées GPS, numéros de
téléphone.

Jamais masqués, volontairement : les adresses Zigbee « 0x… » (identifiants d'appareil,
utiles pour retrouver l'élément), les identifiants de registre (32 caractères
hexadécimaux), les noms d'entités et d'appareils, les dates et les versions.

Aucun import de Home Assistant : le module est testable seul.
"""

from __future__ import annotations

import re

MASK_EMAIL = "[e-mail masqué]"
MASK_IP = "[IP masquée]"
MASK_MAC = "[MAC masquée]"
MASK_GPS = "[GPS masqué]"
MASK_PHONE = "[téléphone masqué]"
MASK_SECRET = "[secret masqué]"

_OCTET = r"(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)"

# Ordre important : les motifs les plus spécifiques d'abord.
_URL_CREDENTIALS = re.compile(r"(?P<scheme>\b[a-zA-Z][a-zA-Z0-9+.-]*://)[^/\s:@]+:[^/\s@]+@")
_JWT = re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b")
_PREFIXED_TOKEN = re.compile(
    r"\b(?:github_pat_[A-Za-z0-9_]{20,}|gh[pousr]_[A-Za-z0-9]{20,}"
    r"|xox[baprs]-[A-Za-z0-9-]{10,}|sk-[A-Za-z0-9_-]{20,}|AIza[A-Za-z0-9_-]{30,})\b"
)
_BEARER = re.compile(r"(?i)\b(?P<k>bearer)\s+[A-Za-z0-9._~+/=-]{12,}")
_KEY_VALUE = re.compile(
    r"(?i)(?P<k>\b(?:access[_-]?token|refresh[_-]?token|id[_-]?token|auth[_-]?token|token"
    r"|api[_-]?key|apikey|secret|client[_-]?secret|password|passwd|passphrase"
    r"|authorization)\b[\"']?\s*[:=]\s*)(?:[\"'][^\"'\s]+[\"']|[^\s,;&\"']+)"
)
_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
# 6 à 8 octets séparés par « : » ou « - » (MAC, EUI-64 avec séparateurs).
_MAC = re.compile(r"(?<![0-9A-Fa-f:-])(?:[0-9A-Fa-f]{2}[:-]){5,7}[0-9A-Fa-f]{2}(?![0-9A-Fa-f:-])")
_IPV4 = re.compile(rf"(?<![\w.]){_OCTET}(?:\.{_OCTET}){{3}}(?![\w.])")
# IPv6 : au moins 4 groupes (une heure « 22:23:37 » n'en a que 3), ou forme compressée « :: ».
_IPV6_FULL = re.compile(
    r"(?<![\w:])(?:[0-9A-Fa-f]{1,4}:){3,7}[0-9A-Fa-f]{1,4}(?![\w:])"
)
_IPV6_COMPRESSED = re.compile(
    r"(?<![\w:])(?:[0-9A-Fa-f]{1,4}:){1,6}:(?:[0-9A-Fa-f]{1,4}(?::[0-9A-Fa-f]{1,4}){0,5})?"
    r"(?![\w:])|(?<![\w:])::(?:[0-9A-Fa-f]{1,4}(?::[0-9A-Fa-f]{1,4}){0,6})(?![\w:])"
)
_GPS_PAIR = re.compile(r"(?<![\d.])-?\d{1,3}\.\d{4,}\s*[,;]\s*-?\d{1,3}\.\d{4,}(?![\d.])")
_GPS_KEY = re.compile(
    r"(?i)(?P<k>\b(?:latitude|longitude|lat|lon|lng)\b[\"']?\s*[:=]\s*)-?\d{1,3}(?:\.\d+)?"
)
# Téléphones : « +33 6 12 34 56 78 », « 0033 6… », « 06 12 34 56 78 », « 06.12.34.56.78 ».
_PHONE_INTL = re.compile(
    r"(?<![\w+])(?:\+|00)\d{1,3}[\s.-]?(?:\(0\)[\s.-]?)?\d(?:[\s.-]?\d{2}){3,4}(?![\w])"
)
_PHONE_FR = re.compile(r"(?<![\w.+-])0\d(?:[\s.-]?\d{2}){4}(?![\w])")


def mask_text(text: str) -> str:
    """Retourne ``text`` sans données personnelles ni secrets (voir le docstring du module)."""
    if not text:
        return text
    text = _URL_CREDENTIALS.sub(lambda m: f"{m.group('scheme')}{MASK_SECRET}@", text)
    text = _JWT.sub(MASK_SECRET, text)
    text = _PREFIXED_TOKEN.sub(MASK_SECRET, text)
    text = _BEARER.sub(lambda m: f"{m.group('k')} {MASK_SECRET}", text)
    text = _KEY_VALUE.sub(lambda m: f"{m.group('k')}{MASK_SECRET}", text)
    text = _EMAIL.sub(MASK_EMAIL, text)
    text = _MAC.sub(MASK_MAC, text)
    text = _IPV4.sub(MASK_IP, text)
    text = _IPV6_FULL.sub(MASK_IP, text)
    text = _IPV6_COMPRESSED.sub(MASK_IP, text)
    text = _GPS_PAIR.sub(MASK_GPS, text)
    text = _GPS_KEY.sub(lambda m: f"{m.group('k')}{MASK_GPS}", text)
    text = _PHONE_INTL.sub(MASK_PHONE, text)
    return _PHONE_FR.sub(MASK_PHONE, text)
