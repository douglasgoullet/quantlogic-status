# quantlogic-status

Backup copy of [status.quantlogic.io](https://status.quantlogic.io), served by GitHub Pages.

status.quantlogic.io runs on Cloudflare. On LaLiga match days, Spanish internet providers block
Cloudflare addresses and the page times out from Spain. GitHub Pages is not on Cloudflare, so this
copy still opens. The Status link on quantlogic.io opens it only when status.quantlogic.io does not
answer within about 2 seconds.

- `mirror.py` fetches the three pages (EN, FR, ES), points their links at the copy and adds a
  "backup copy, copied at …" line. Standard library only.
- `.github/workflows/mirror.yml` runs it about every 10 minutes (GitHub may run it a few minutes
  late) and publishes `site/` to Pages. A failed fetch keeps the last good copy.
- Settings → Pages → Source must be "GitHub Actions".
