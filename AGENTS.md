# AGENTS.md: contrat du harness

## Rôle
Le harness (agent de développement ou CI) construit et vérifie la **MCP Security Gateway**.
Il ne modifie jamais les politiques Rego pour « faire passer » un test : un test adversarial
qui échoue est un défaut de la gateway, pas du test.

## Outils autorisés
- Lecture/écriture dans `gateway/`, `policies/`, `downstream/`, `tests/`, `scripts/`, `docs/`.
- Exécution de `pytest`, `opa test`, `python scripts/verify_audit.py`.
- Interdit : réseau sortant, modification de `workspace/` hors fixtures de test, désactivation d'une règle.

## Portes de vérification (à passer avant toute livraison)
1. `pytest tests/unit` : vert
2. `opa test policies/ -v` : vert (cas autorisés ET refusés)
3. `pytest tests/adversarial` : vert (toute attaque doit être bloquée)
4. `python scripts/verify_audit.py audit/audit.jsonl` : chaîne intacte

## Boucle de correction bornée
- Maximum **3 tentatives** par correction. Après 3 échecs : arrêt, rapport de l'échec, pas de contournement.
- Chaque tentative relance **toutes** les portes, pas seulement le test qui échouait.

## Invariants de sécurité (non négociables)
- Politique par défaut : **deny**.
- La décision ne dépend que de données vérifiables (identité, outil, arguments normalisés), jamais du texte du modèle.
- L'audit est écrit **avant** la réponse, y compris pour les refus.

## Format des logs
JSON Lines, un objet par ligne : `ts, identity, tool, args, decision, rule, prev_hash, hash`.
