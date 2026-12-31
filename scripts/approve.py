import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from gateway.hitl import approve, read_pending  # noqa: E402

rid = sys.argv[1]
if not re.fullmatch(r"[0-9a-f]{64}", rid):
    raise SystemExit("request_id invalide")
print(json.dumps(read_pending(rid), indent=2))
if input("Approuver cette action ? (oui/non) ").strip().lower() == "oui":
    approve(rid)
    print("Approuvé : 5 minutes, une seule fois.")
else:
    print("Refusé.")