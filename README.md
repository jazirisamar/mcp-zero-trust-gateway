# MCP Zero-Trust Security Gateway

Passerelle placée entre un assistant de code et des serveurs MCP (fichiers, Git, SQL, shell).
Tout appel d'outil est vérifié, et refusé par défaut.

## Pipeline

1. Identité : JWT (`gateway/auth.py`)
2. Validation : JSON Schema (`gateway/schemas.py`)
3. Normalisation des chemins, du SQL et du shell (`gateway/normalize.py`)
4. Décision : OPA / Rego (`policies/`)
5. Approbation humaine à usage unique (`gateway/hitl.py`)
6. Épinglage des outils aval (`gateway/pinning.py`)
7. Journal chaîné par hash (`gateway/audit.py`)

## Lancer les tests (Windows)

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
# Terminal 1
opa run --server --addr=127.0.0.1:8181 policies
# Terminal 2
$env:OPA_BIN="chemin\vers\opa.exe"
.\scripts\check.ps1
```

## Démonstration avec Docker

Créer un fichier `.env` contenant `GATEWAY_APPROVAL_SECRET=` suivi d'au moins 32 caractères.

```powershell
docker compose up -d --build
docker compose exec gateway python scripts/demo.py
# Second terminal, pendant la pause de la démo
docker compose exec gateway python scripts/approve.py <request_id>
```

Résultat attendu : refusé, accepté après approbation, puis refusé.

## Limites connues

- Mode `stdio` seulement : pas d'authentification par client sur le réseau.
- Effacer les dernières lignes du journal n'est détecté que si l'empreinte finale est conservée ailleurs.
- Un argument malveillant qui respecte toutes les règles n'est pas bloqué.
- Un fichier peut changer entre la vérification du chemin et son utilisation.
- Les arguments (hors contenu de fichier) sont journalisés sans masquage.

Les serveurs de `downstream/` sont volontairement non protégés : ils servent de cibles.