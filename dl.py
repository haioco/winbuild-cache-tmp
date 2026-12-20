import json, hashlib, os, sys, urllib.request

data = json.load(open("payloads.json"))
payloads = data["payloads"]
print(f"payloads={len(payloads)}")
fails = []
for i, p in enumerate(payloads):
    dest = os.path.join("vslayout", "packages", p["package"], p["fileName"])
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        h = hashlib.sha256(open(dest, "rb").read()).hexdigest()
        if not p.get("sha256") or h.lower() == p["sha256"].lower():
            print(f"[{i+1}/{len(payloads)}] cached {p['fileName']}")
            continue
    ok = False
    for attempt in range(4):
        try:
            req = urllib.request.Request(p["url"], headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=300) as r, open(dest + ".part", "wb") as f:
                while True:
                    chunk = r.read(1 << 20)
                    if not chunk:
                        break
                    f.write(chunk)
            h = hashlib.sha256(open(dest + ".part", "rb").read()).hexdigest()
            if p.get("sha256") and h.lower() != p["sha256"].lower():
                print(f"[{i+1}] sha mismatch {p['fileName']} got {h} want {p['sha256']}")
                continue
            os.replace(dest + ".part", dest)
            ok = True
            break
        except Exception as e:
            print(f"[{i+1}] retry {attempt} {p['fileName']}: {e}")
    if ok:
        print(f"[{i+1}/{len(payloads)}] ok {p['fileName']}")
    else:
        fails.append(p["fileName"])
print(f"DONE fails={len(fails)} {fails[:10]}")
sys.exit(1 if fails else 0)
