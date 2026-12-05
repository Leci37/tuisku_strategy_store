import json
from anadir import RESULTS
p = RESULTS / "e11.json"
d = json.loads(p.read_text(encoding="utf-8"))
for s in d:
    if s["title"].startswith("11.3") and s.get("block"):
        lines = s["block"].splitlines()
        s["block"] = "\n".join(lines[:32] + ["…"])
p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
print([len(s.get("block","").splitlines()) for s in d])
