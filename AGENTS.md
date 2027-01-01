# AGENTS.md : contrat du harness

## Rôle
Construire et vérifier la gateway. Ne jamais affaiblir une politique ou un test
pour le faire passer.

## Autorisé
- Modifier `gateway/`, `policies/`, `downstream/`, `tests/`, `scripts/`, `docs/`.
- Exécuter `scripts/check.ps1`.

## Interdit
- Lire ou écrire les secrets (`.env`).
- Lancer `scripts/approve.py` ou `scripts/pin_tools.py` : réservés à un humain.

## Porte de vérification
`scripts/check.ps1` doit réussir avant toute livraison.

## Correction
3 tentatives au maximum, puis arrêt et compte rendu de l'échec.

## Invariants
- Refus par défaut.
- La décision ne dépend jamais du texte produit par le modèle.
- Chaque décision est journalisée, refus compris.