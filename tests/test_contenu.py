"""Garde-fous minimaux du contenu publié (sans rendu, sans réseau)."""

import json
import re
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parents[1]
PUBLIC = [p for p in (RACINE / "site").rglob("*")
          if p.suffix in {".qmd", ".json"} and "_site" not in p.parts and ".quarto" not in p.parts
          and "_gen" not in p.parts] + sorted((RACINE / "dispositifs").glob("*.yml"))
SECONDAIRES = re.compile(r"southmod|etmod|taxdev|ey global tax news|globaltaxnews\.ey\.com|@ey-", re.I)


def test_dispositifs_lisibles():
    for p in sorted((RACINE / "dispositifs").glob("*.yml")):
        assert isinstance(yaml.safe_load(p.read_text(encoding="utf-8")), dict), p.name


def test_references_valides_et_uniques():
    for p in sorted((RACINE / "site").glob("*/*/references.json")):
        ids = [r["id"] for r in json.loads(p.read_text(encoding="utf-8"))]
        assert len(ids) == len(set(ids)), p


def test_pas_de_source_secondaire_publique():
    fautifs = [str(p.relative_to(RACINE)) for p in PUBLIC if SECONDAIRES.search(p.read_text(encoding="utf-8"))]
    assert not fautifs, fautifs


def _impot(salaire, bareme):
    total = 0.0
    for i, (seuil, taux) in enumerate(bareme):
        haut = bareme[i + 1][0] if i + 1 < len(bareme) else float("inf")
        if salaire > seuil:
            total += (min(salaire, haut) - seuil) * taux
    return total


def test_cas_types_impot_conformes_au_dispositif():
    """Le tableau des cas-types du chapitre suit les barèmes de dispositifs/impot-revenu-salaires.yml."""
    d = yaml.safe_load((RACINE / "dispositifs" / "impot-revenu-salaires.yml").read_text(encoding="utf-8"))
    valeurs = d["parametres"][0]["valeurs"]
    texte = (RACINE / "site" / "en" / "income-tax" / "_income_tax.qmd").read_text(encoding="utf-8")
    for salaire in (2000, 5000, 10000, 20000):
        avant = _impot(salaire, valeurs["2016-07-08"])
        apres = _impot(salaire, valeurs["2025-07-08"])
        ligne = (f"| {salaire:,} | {avant:,.2f} | {avant / salaire:.1%} | {apres:,.2f} | {apres / salaire:.1%} |")
        assert ligne in texte, ligne


def test_cotisations_conformes_au_dispositif():
    d = yaml.safe_load((RACINE / "dispositifs" / "cotisations-retraite.yml").read_text(encoding="utf-8"))
    taux = {p["id"]: p["valeurs"]["2022-03-18"] for p in d["parametres"]}
    texte = (RACINE / "site" / "en" / "pension-contributions" / "_pensions.qmd").read_text(encoding="utf-8")
    for fonds, cle in (("Civil servants", "fonction_publique"), ("Military and police", "militaires_police"),
                       ("Private organisation employees", "prive")):
        e, s = taux[f"taux_employeur_{cle}"], taux[f"taux_salarie_{cle}"]
        assert f"| {fonds} | {e:.0%} | {s:.0%} | {e + s:.0%} |" in texte, fonds


def test_calendrier_2011_conforme_au_dispositif():
    """Le tableau 2011-2022 du chapitre suit les taux datés de dispositifs/cotisations-retraite.yml."""
    d = yaml.safe_load((RACINE / "dispositifs" / "cotisations-retraite.yml").read_text(encoding="utf-8"))
    v = {p["id"]: p["valeurs"] for p in d["parametres"]}
    texte = (RACINE / "site" / "en" / "pension-contributions" / "_pensions.qmd").read_text(encoding="utf-8")

    def taux(cle, date):
        dates = sorted(k for k in v[cle] if k <= date)
        return v[cle][dates[-1]]

    for date, libelle in (("2011-06-24", "24 Jun 2011 – 23 Jun 2012^a^"), ("2012-06-24", "24 Jun 2012 – 23 Jun 2013"),
                          ("2013-06-24", "24 Jun 2013 – 23 Jun 2014"), ("2014-06-24", "24 Jun 2014 – 17 Mar 2022"),
                          ("2022-03-18", "from 18 Mar 2022")):
        prive = max(date, "2011-07-08")  # 715 art. 57(6)(a) : paiement à compter du 08/07/2011
        s, e, m = (taux("taux_salarie_prive", prive), taux("taux_employeur_prive", prive),
                   taux("taux_employeur_militaires_police", date))
        assert taux("taux_employeur_fonction_publique", date) == e
        assert taux("taux_salarie_fonction_publique", date) == s
        assert f"| {libelle} | {s:.0%} | {e:.0%} | {m:.0%} |" in texte, libelle


def test_assiette_sans_deduction_de_la_cotisation_salariale():
    """Le barème s'applique au salaire avant cotisation salariale (979 art. 10(2)-(3), 65(1)(c) ; 286 art. 13(b))."""
    d = yaml.safe_load((RACINE / "dispositifs" / "impot-revenu-salaires.yml").read_text(encoding="utf-8"))
    etape = next(e for e in d["etapes"] if e["id"] == "proc-979-2016")
    assert "aucune déduction de la cotisation salariale" in " ".join(etape["nature"].split())
    texte = (RACINE / "site" / "en" / "income-tax" / "_income_tax.qmd").read_text(encoding="utf-8")
    for cle in ("@et-proc-286-2002, art. 13(b)", "@et-proc-979-2016, art. 10(2)", "@et-proc-979-2016, art. 65(1)(c)"):
        assert cle in texte, cle
    assert "{#sec-eit-pension}" in texte


def test_indemnites_conformes_au_dispositif():
    """Le tableau des indemnités exonérées suit dispositifs/indemnites-exonerees.yml (Directive 200/2013)."""
    d = yaml.safe_load((RACINE / "dispositifs" / "indemnites-exonerees.yml").read_text(encoding="utf-8"))
    v = {p["id"]: p["valeurs"]["2019-04-09"] for p in d["parametres"]}
    texte = (RACINE / "site" / "en" / "income-tax" / "_income_tax.qmd").read_text(encoding="utf-8")
    assert (f"a quarter of the monthly salary, at most {v['transport_mobile_plafond']:,} birr a month"
            in texte) and v["transport_mobile_part_salaire"] == 0.25
    assert f"| {v['transport_domicile_travail']} birr a month |" in texte
    assert f"| {v['per_diem_birr']} birr or {v['per_diem_part_salaire']:.0%} of salary, whichever is higher |" in texte


def test_avantages_en_nature_conformes_au_dispositif():
    """Le tableau et l'exemple du véhicule suivent dispositifs/avantages-en-nature.yml (Règlement 410/2017)."""
    d = yaml.safe_load((RACINE / "dispositifs" / "avantages-en-nature.yml").read_text(encoding="utf-8"))
    v = {p["id"]: p["valeurs"]["2016-07-08"] for p in d["parametres"]}
    texte = " ".join((RACINE / "site" / "en" / "income-tax" / "_income_tax.qmd").read_text(encoding="utf-8").split())
    assert f"{v['vehicule_taux_annuel']:.0%} a year of its cost (A × {v['vehicule_taux_annuel']:.0%} / 12)" in texte
    cout = 2_400_000
    mois = cout * v["vehicule_taux_annuel"] / 12
    assert (f"cost the employer {cout:,} birr thus adds {mois:,.0f} birr a month to employment income, and "
            f"{mois * v['vehicule_abattement_plus_5_ans']:,.0f} birr after five years") in texte
    assert f"| {v['biens_services_part_prix']:.0%} of the normal selling price |" in texte
    assert f"may not exceed {v['plafond_impot_part_salaire']:.0%} of the salary" in texte
    assert "{#sec-eit-fringe}" in texte


def test_ancres_du_glossaire_connues_et_sourcees():
    """Chaque [terme](#g-id) renvoie à une entrée de glossaire.yml dont la source est dans le volume."""
    entrees = {e["id"]: e for e in yaml.safe_load((RACINE / "glossaire.yml").read_text(encoding="utf-8"))["entries"]}
    for vol in sorted(p for p in (RACINE / "site" / "en").iterdir() if (p / "references.json").exists()):
        ids = {r["id"] for r in json.loads((vol / "references.json").read_text(encoding="utf-8"))}
        for q in [q for q in vol.glob("_*.qmd") if not q.name.startswith("_glossaire")]:
            for a in re.findall(r"\(#g-([a-z0-9-]+)\)", q.read_text(encoding="utf-8")):
                assert a in entrees, (q.name, a)
                assert entrees[a]["source_definition"]["ref"] in ids, (vol.name, a)


def test_taux_2003_conformes_au_dispositif():
    """Les taux de la Proclamation 345/2003 cités au chapitre suivent dispositifs/cotisations-retraite.yml."""
    d = yaml.safe_load((RACINE / "dispositifs" / "cotisations-retraite.yml").read_text(encoding="utf-8"))
    v = {p["id"]: p["valeurs"].get("2003-06-08") for p in d["parametres"]}
    texte = " ".join((RACINE / "site" / "en" / "pension-contributions" / "_pensions.qmd").read_text(
        encoding="utf-8").split())
    assert (f"employer paid {v['taux_employeur_fonction_publique']:.0%} of the salary and the public servant "
            f"{v['taux_salarie_fonction_publique']:.0%} [@et-proc-345-2003, art. 5]") in texte
    assert (f"employer paid {v['taux_employeur_militaires_police']:.0%} and the member of the defence force or the "
            f"police {v['taux_salarie_militaires_police']:.0%} [@et-proc-345-2003, art. 6]") in texte


def test_seuil_tva_conforme_au_dispositif():
    d = yaml.safe_load((RACINE / "dispositifs" / "tva.yml").read_text(encoding="utf-8"))
    par = {p["id"]: p["valeurs"] for p in d["parametres"]}
    texte = (RACINE / "site" / "en" / "vat" / "_vat.qmd").read_text(encoding="utf-8")
    for texte_loi, date in (("Proclamation 285/2002, art. 16(1)-(2)", "2003-01-15"),
                            ("Proclamation 1341/2024, art. 12(2)", "2024-08-21")):
        assert f"| {texte_loi} | {par['seuil_immatriculation'][date]:,} |" in texte, texte_loi
    assert {f"{v:.0%}" for v in par["taux_normal"].values()} == {"15%"}
    assert "is 15% in that of 2024" in texte


def test_regles_psnp5_conformes_au_dispositif():
    d = yaml.safe_load((RACINE / "dispositifs" / "psnp.yml").read_text(encoding="utf-8"))
    par = {p["id"]: p["valeurs"] for p in d["parametres"]}
    texte = (RACINE / "site" / "en" / "psnp" / "_psnp.qmd").read_text(encoding="utf-8")
    kg = par["transfert_cereales_kg"]["2021"]
    assert f"| {kg} kg of wheat or its price | {kg} kg of wheat or its price |" in texte
    pw, pds = par["duree_travaux_publics_mois"]["2021"], par["duree_soutien_direct_permanent_mois"]["2021"]
    assert f"| {pw} | {pds} | [@et-moa-psnp5-pim-payment-2020] |" in texte
