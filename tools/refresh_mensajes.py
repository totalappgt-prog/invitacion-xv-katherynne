"""Descarga TODAS las confirmaciones de Netlify Forms y regenera mensajes-data.json."""
import io, json, os, urllib.request, datetime, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

with io.open(os.path.join(HERE, "secrets.json"), encoding="utf-8") as f:
    CFG = json.load(f)

TOKEN = CFG["netlifyToken"]
FORM_ID = CFG["formId"]
OUT = os.path.join(ROOT, "mensajes-data.json")

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def api(url):
    req = urllib.request.Request(url, headers={
        "Authorization": "Bearer " + TOKEN,
        "User-Agent": "album-invitacion",
        "Accept": "application/json",
    })
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    items = []
    seen = set()
    for page in range(1, 51):
        url = ("https://api.netlify.com/api/v1/forms/%s/submissions?per_page=100&page=%d"
               % (FORM_ID, page))
        chunk = api(url)
        if not isinstance(chunk, list) or not chunk:
            break
        for s in chunk:
            sid = s.get("id")
            if sid and sid in seen:
                continue
            if sid:
                seen.add(sid)
            items.append(s)
        if len(chunk) < 100:
            break

    out = []
    for s in items:
        d = s.get("data") or {}
        nombre = (d.get("nombre") or "").strip()
        mensaje = (d.get("mensaje") or "").strip()
        if not nombre and not mensaje:
            continue
        out.append({"nombre": nombre, "mensaje": mensaje, "fecha": s.get("created_at")})

    out.sort(key=lambda x: x.get("fecha") or "", reverse=True)

    data = {
        "count": len(out),
        "updated": datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z"),
        "items": out,
    }
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=1))

    print("mensajes:", len(out))


if __name__ == "__main__":
    main()
