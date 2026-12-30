# MCP Zero-Trust Security Gateway

Reverse-proxy MCP placé entre un assistant de code et des serveurs MCP aval (fichiers, Git, SQL, shell).

> **État : étape 1 (passe-plat).** Le pipeline existe mais ses étapes de sécurité sont des stubs
> qui laissent tout passer. Ne pas exposer cette version.

## Pipeline cible

```
Assistant -> Gateway FastMCP
   1. JWT            (gateway/auth.py)       [stub]
   2. JSON Schema    (gateway/schemas.py)    [stub]
   3. Normalisation  (gateway/normalize.py)  [stub]
   4. OPA / Rego     (policies/*.rego)       [stub]
   5. HITL token     (gateway/hitl.py)       [stub]
   6. Appel aval     (gateway/downstream.py) [fait]
   7. Audit chaîné   (gateway/audit.py)      [JSONL simple, pas encore chaîné]
```

## Démarrage

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
pytest tests/unit            # plomberie client -> gateway -> aval
python -m gateway.server     # transport stdio par défaut
```

Docker : `docker compose up --build` (OPA + gateway, transport streamable-http sur :8000).

## Serveurs aval de démo

`downstream/*.py` sont **volontairement naïfs et dangereux** (le shell utilise `shell=True`,
le SQL accepte plusieurs instructions, aucun chemin n'est restreint). C'est la gateway
qui devra les protéger : ils servent de cibles pour les tests adversariaux.

## Notes de version

- `mcp==1.30.0` : la v2 du SDK renomme `FastMCP` en `MCPServer` ; le projet reste sur la 1.x.
