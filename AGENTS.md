# Consignes pour les agents — repères socio-fiscaux : Ethiopia

Renvois et particularités du pays seulement : les règles générales sont dans `~/.pi/agent/AGENTS.md` (tâches,
questions à l'auteur via `roadmap/decisions.yml`, délégation, mémoire, `~/data`, mode autonome, reprise) et dans
les conventions de core (`../core/docs/conventions/`, notamment `rediger-un-chapitre-court.md`,
`core-et-surcharges.md`, `donnees.md`, `chiffrement.md`).

- **Démarrer une session** : `uv run ppg-session start .` (réglages : `[session]` de `socle.toml`).
- **Backlog** : `docs/notes/backlog.md`. Relais : `.claude/reprise.md`.
- **Voisins** : `ghana`, `uganda` (même gabarit anglais) ; dépôt de sources
  `${POLICY_GUIDES_SOURCES}/ethiopia` (corpus `corpus/official-gazettes`, `corpus/mof`, catalogue `corpus/provenance.csv`).
- **Fiche données** (enquêtes, catalogues, conditions d'accès) : dans le dépôt privé roadmap,
  `docs/notes/donnees/ethiopia/` (décision Q134 a), pas ici.
- **Agents** : déclarés dans `socle.toml`, configurés par `ppg-agents --configure .` ; ne jamais éditer les fichiers
  générés (`.claude/agents/`, `opencode.json`, `.pi/settings.json`).

## Particularités du pays

- **Édition anglaise seule** (`structure-en.yml` ; `ppg-structure` engendre les `_quarto.yml`). Termes amhariques :
  propositions à faire relire par un locuteur, rien sans texte officiel.
- **Dépôt GitHub public depuis le 28/12/2026 (Q264 a)** : site https://public-policy-guides.github.io/ethiopia/en/,
  CI Pages (`.github/workflows/pages.yml`, engendré par `ppg-deploy install`) ; une PR se fusionne si la CI est verte.
  Tout ce qui est poussé est public : notes de travail sous `docs/notes/` seulement (chiffré).
- **`docs/notes/` chiffré (git-crypt)** ; un worktree sans clé se crée avec
  `git -c filter.git-crypt.smudge=cat -c filter.git-crypt.clean=cat worktree add …`.
- **Pas de source secondaire dans le contenu public** (test `test_pas_de_source_secondaire_publique`) : on cite le
  Proclamation, Regulation ou Directive (Federal Negarit Gazeta, Ministry of Justice, Ministry of Finance).
- **Calendrier** : année budgétaire éthiopienne (8 juillet – 7 juillet) et dates du calendrier éthiopien (E.C.) à
  convertir dans les intitulés de période.
