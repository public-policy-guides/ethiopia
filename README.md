# Guide des politiques publiques — Ethiopia

Recueil multi-volumes (en) sur les politiques sociales et fiscales : Ethiopia,
rangé selon la séquence des comptes nationaux (gabarit `sequence-comptes`).

Site : <https://public-policy-guides.github.io/ethiopia/> · sources : <https://github.com/public-policy-guides/ethiopia>.

Volumes : `income-tax`, `pension-contributions`.

## Rendu

```bash
uv sync --extra site
uv run ppg-structure --manifest structure-en.yml --root site
uv run ppg-assemble --manifest structure-en.yml --root site
```

Le site assemblé est dans `local_site/`.

## Organisation

- `structure-<langue>.yml` : manifeste d'une édition (parties, volumes, chapitres).
- `site/<langue>/<volume>/` : un livre Quarto par volume.
- `glossaire.yml` : glossaire du recueil (annexes et infobulles des volumes).
- `docs/notes/backlog.md` : suivi des actions.

## Historique

Dossier ouvert le 26/12/2026 (reconnaissance MOD-16, `docs/notes/reconnaissance-ethiopia.md`), puis guide court
(impôt sur les salaires et cotisations de retraite) décidé par l'auteur le même jour.
