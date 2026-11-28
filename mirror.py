"""Copy status.quantlogic.io into site/ for GitHub Pages.

status.quantlogic.io runs on Cloudflare. On LaLiga match days Spanish internet
providers block Cloudflare addresses, so the page times out from Spain. This
copy is served by GitHub Pages (not Cloudflare) and refreshed by the workflow
about every 10 minutes. The quantlogic.io Status link opens it only when
status.quantlogic.io does not answer.

Standard library only. Exits non-zero if any page can't be fetched, so a failed
run never replaces the last good copy.
"""

from __future__ import annotations

import os
import sys
import urllib.request
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

SOURCE = "https://status.quantlogic.io"
LANGS = ("en", "fr", "es")
NOTE = {
    "en": "Backup copy of status.quantlogic.io, refreshed about every 10 minutes. Copied {when} ET.",
    "fr": "Copie de secours de status.quantlogic.io, mise à jour environ toutes les 10 minutes. Copiée le {when} ET.",
    "es": "Copia de respaldo de status.quantlogic.io, actualizada más o menos cada 10 minutos. Copiada el {when} ET.",
}
MONTHS = {
    "en": "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(),
    "fr": "janv. févr. mars avr. mai juin juil. août sept. oct. nov. déc.".split(),
    "es": "ene. feb. mar. abr. may. jun. jul. ago. sept. oct. nov. dic.".split(),
}


def fetch(path: str) -> str:
    req = urllib.request.Request(
        SOURCE + path, headers={"user-agent": "quantlogic-status-mirror"}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        if r.status != 200:
            raise RuntimeError(f"{path}: HTTP {r.status}")
        return r.read().decode("utf-8")


def when(lang: str, now: datetime) -> str:
    et = now.astimezone(ZoneInfo("America/New_York"))
    return f"{et.day} {MONTHS[lang][et.month - 1]} {et.year}, {et:%H:%M}"


def rewrite(html: str, lang: str, now: datetime) -> str:
    up = "" if lang == "en" else "../"
    links = {
        'href="/"': f'href="{up or "./"}"',
        'href="/fr"': f'href="{up}fr/"',
        'href="/es"': f'href="{up}es/"',
        'href="/api/status.json"': f'href="{SOURCE}/api/status.json"',
    }
    for a, b in links.items():
        html = html.replace(a, b)
    html = html.replace(
        '<meta http-equiv="refresh" content="60">',
        '<meta http-equiv="refresh" content="300"><meta name="robots" content="noindex">'
        f'<link rel="canonical" href="{SOURCE}/{"" if lang == "en" else lang}">',
    )
    note = NOTE[lang].format(when=when(lang, now))
    banner = (
        '<div style="background:#1e293b;color:#e2e8f0;font:14px/1.4 system-ui,sans-serif;'
        f'padding:8px 16px;text-align:center">{note}</div>'
    )
    if "<body>" not in html:
        raise RuntimeError(f"{lang}: no <body>")
    return html.replace("<body>", "<body>" + banner, 1)


def main() -> int:
    now = datetime.now(timezone.utc)
    pages = {}
    for lang in LANGS:
        html = fetch("/" if lang == "en" else "/" + lang)
        pages[lang] = rewrite(html, lang, now)
    for lang, html in pages.items():
        d = "site" if lang == "en" else os.path.join("site", lang)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(html)
    # quantlogic.io checks this file to know the copy is there
    with open(os.path.join("site", "ok.txt"), "w") as f:
        f.write(now.isoformat())
    print("copied", now.isoformat())
    return 0


if __name__ == "__main__":
    sys.exit(main())
