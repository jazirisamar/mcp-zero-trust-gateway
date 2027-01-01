import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from gateway.audit import verify  # noqa: E402

ok, message = verify(Path(sys.argv[1]))
print(message)
sys.exit(0 if ok else 1)