"""Tests du domaine photos (tri local) et visages (clustering) — sans dépendances lourdes.

Le cœur (doublons/plan/apply/stats/clustering) est pur Python : testé avec des
enregistrements synthétiques. Le scan est testé avec scan_file simulé (monkeypatch).
"""

import csv
import json
from types import SimpleNamespace

import pytest

from hermes_local.espaces import photos, visages
from hermes_local import cli_photos


def _rec(path, md5=None, phash=None, date="2024-06-01T10:00:00", gps=None,
         w=4000, h=3000, size=5_000_000, type_="image"):
    return {"path": path, "name": path.split("/")[-1], "ext": ".jpg", "size": size,
            "mtime": 1.0, "type": type_, "md5": md5, "phash": phash, "date": date,
            "gps": gps, "w": w, "h": h, "appareil": None}


# ---------------------------------------------------------------- doublons

def test_build_groups_md5_et_phash_keeper_et_types():
    a = _rec("a.jpg", md5="m1", phash="f" * 16, size=1_000_000)
    b = _rec("b.jpg", md5="m1", phash="f" * 16, size=9_000_000)   # même contenu, plus gros
    c = _rec("c.jpg", md5="m2", phash="f" * 15 + "e", date="2024-06-01T10:00:01")  # hamming 1
    d = _rec("d.jpg", md5="m3", phash="f" * 16, date="2024-06-01T10:00:02")  # rafale avec a/b
    e = _rec("e.jpg", md5="m4", phash="8" * 16, date="2020-01-01T00:00:00")  # isolé
    groups, p2g = photos.build_groups([a, b, c, d, e], k=10)
    assert len(groups) == 1
    g = groups[0]
    assert {r["path"] for r in g} == {"a.jpg", "b.jpg", "c.jpg", "d.jpg"}
    assert photos.keeper_of(g)["path"] == "b.jpg"  # plus gros fichier
    assert photos.group_kind(g) in ("rafale", "similaires", "doublon")
    assert p2g["a.jpg"] == "G0001" and "e.jpg" not in p2g


def test_group_kind_doublon_vs_rafale():
    r1 = _rec("x1.jpg", md5="m", phash="a" * 16, date="2024-01-01T00:00:00")
    r2 = _rec("x2.jpg", md5="m", phash="a" * 16, date="2024-01-01T00:00:01")
    assert photos.group_kind([r1, r2]) == "doublon"
    r3 = _rec("x3.jpg", md5="n", phash="b" * 16, date="2024-01-01T00:00:02")
    assert photos.group_kind([r1, r3]) == "rafale"
    r4 = _rec("x4.jpg", md5="o", phash="c" * 16, date="2030-01-01T00:00:00")
    assert photos.group_kind([r1, r4]) == "similaires"


# ---------------------------------------------------------------- plan / apply

def test_plan_annee_lieu_doublons_et_collision(tmp_path):
    lieu = {"cluster:2450,80": "Lyon, France"}
    ck = photos.cluster_key([49.0, 4.0])
    lieu = {f"cluster:{ck[0]},{ck[1]}": "Lyon, France"}
    a = _rec("s/a.jpg", md5="m1", phash="f" * 16, gps=[49.0, 4.0])
    b = _rec("s/b.jpg", md5="m1", phash="f" * 16, gps=[49.0, 4.0], size=9_000_000)  # keeper (plus gros)
    c = _rec("s/c.jpg", md5="m9", phash="1" * 16, gps=None, w=None, h=None)
    c["name"] = "a.jpg"  # même nom -> collision de destination
    records = [a, b, c]
    rows = photos.planifier(records, str(tmp_path / "dst"), lieu)
    by_src = {r["src"]: r for r in rows}
    assert by_src["s/b.jpg"]["action"] == "CONSERVER"  # keeper = plus gros fichier
    assert "2024" in by_src["s/b.jpg"]["dst"] and "Lyon, France" in by_src["s/b.jpg"]["dst"]
    assert by_src["s/a.jpg"]["action"] == "DOUBLON" and "_Doublons" in by_src["s/a.jpg"]["dst"]
    assert by_src["s/c.jpg"]["annee"] == "2024" and "Sans lieu GPS" in by_src["s/c.jpg"]["lieu"]
    # collision de nom gérée (_1)
    dsts = [r["dst"] for r in rows if r["action"] == "CONSERVER"]
    assert len(dsts) == len(set(dsts))


def test_apply_copier_idempotent_et_jamais_de_suppression(tmp_path):
    src = tmp_path / "src"
    src.mkdir()
    f = src / "p.jpg"
    f.write_bytes(b"x" * 1000)
    plan = tmp_path / "plan.csv"
    with open(plan, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=["action", "src", "dst", "groupe", "annee",
                                           "lieu", "date", "resolution", "taille_Mo"])
        w.writeheader()
        w.writerow({"action": "CONSERVER", "src": str(f),
                    "dst": str(tmp_path / "dst" / "2024" / "Lyon" / "p.jpg"),
                    "groupe": "", "annee": "2024", "lieu": "Lyon", "date": "",
                    "resolution": "-", "taille_Mo": 0})
    r1 = photos.appliquer(plan, mode="copier")
    assert r1["ok"] == 1 and r1["err"] == 0
    assert f.exists()  # source intacte : aucune suppression
    assert (tmp_path / "dst" / "2024" / "Lyon" / "p.jpg").read_bytes() == b"x" * 1000
    r2 = photos.appliquer(plan, mode="copier")  # idempotent (taille + md5)
    assert r2["ok"] == 1 and r2["err"] == 0


def test_stats_cache():
    st = photos.stats_cache({"a": _rec("a.jpg", phash="f" * 16),
                              "b": _rec("b.mp4", type_="video")})
    assert st["fichiers"] == 2 and st["par_type"] == {"image": 1, "video": 1}
    assert st["avec_phash"] == 1


def test_scanner_avec_scan_file_simule(tmp_path, monkeypatch):
    (tmp_path / "x.jpg").write_bytes(b"img")
    (tmp_path / "y.txt").write_text("texte")  # non scanné (extension)
    monkeypatch.setattr(photos, "scan_file",
                        lambda p: _rec(str(p), md5="m-" + Path(p).name))
    from pathlib import Path
    res = photos.scanner([str(tmp_path)], tmp_path / "cache.json", workers=2)
    assert res["traites"] == 1 and res["total"] == 1
    cache = json.loads((tmp_path / "cache.json").read_text(encoding="utf-8"))
    assert len(cache) == 1
    # rescan : rien à retraiter (skip taille+mtime via cache valide)
    monkeypatch.setattr(photos, "_cache_valide", lambda c, p: True)
    res2 = photos.scanner([str(tmp_path)], tmp_path / "cache.json", workers=2)
    assert res2["traites"] == 0


# ---------------------------------------------------------------- visages

def test_cosine_distance():
    assert visages.cosine_distance([1, 0], [1, 0]) == pytest.approx(0.0)
    assert visages.cosine_distance([1, 0], [0, 1]) == pytest.approx(1.0)


def test_cluster_visages_deux_personnes_et_bruit():
    # deux grappes serrées (personne A / B) + un isolé ; vecteurs 8-D déterministes
    base_a = [1.0, 0.1, 0.0, 0.2, 0.0, 0.1, 0.0, 0.0]
    base_b = [0.0, 0.0, 1.0, 0.1, 0.2, 0.0, 0.1, 0.0]
    cache = {
        "a1.jpg": {"embeddings": [base_a]},
        "a2.jpg": {"embeddings": [[x + 0.01 for x in base_a]]},
        "b1.jpg": {"embeddings": [base_b]},
        "b2.jpg": {"embeddings": [[x - 0.01 for x in base_b]]},
        "solo.jpg": {"embeddings": [[-1.0, 0, 0, 0, 0, 0, 0, 0]]},
        "sansvisage.jpg": {"embeddings": []},
    }
    clusters, p2c = visages.cluster_visages(cache, seuil=0.6)
    assert len(clusters) == 2
    tailles = sorted(len(c) for c in clusters)
    assert tailles == [2, 2]
    assert p2c["a1.jpg"] == p2c["a2.jpg"]
    assert p2c["b1.jpg"] == p2c["b2.jpg"]
    assert p2c["a1.jpg"] != p2c["b1.jpg"]
    assert "solo.jpg" not in p2c


def test_ecrire_clusters_avec_noms(tmp_path):
    out = visages.ecrire_clusters([["a.jpg", "b.jpg"]], {"P0001": "Alice"},
                                  str(tmp_path / "clusters.json"))
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["clusters"][0]["nom"] == "Alice" and len(data["clusters"][0]["membres"]) == 2


# ---------------------------------------------------------------- CLI

def test_rescan_photos_action_daemon(tmp_path):
    # deux "photos" au même contenu -> 1 groupe de doublons par MD5 (sans Pillow)
    src = tmp_path / "src"
    src.mkdir()
    (src / "a.jpg").write_bytes(b"contenu-photo" * 100)
    (src / "b.jpg").write_bytes(b"contenu-photo" * 100)
    params = {"sources": [str(src)], "cache": str(tmp_path / "cache.json"),
              "out": str(tmp_path / "rap"), "dst": str(tmp_path / "dst")}
    res = photos.rescan_photos(params)
    assert res["scannes"] == 2 and res["traites"] == 2
    assert res["groupes"] == 1 and res["membres_doublons"] == 2
    assert res["plan"] and (tmp_path / "rap" / "plan.csv").exists()
    assert (tmp_path / "rap" / "doublons.csv").exists()


def test_scheduler_rescan_photos_via_run_due(tmp_path):
    from hermes_local.espaces.scheduler import Scheduler, ACTIONS_RECURRENTES
    assert "rescan_photos" in ACTIONS_RECURRENTES
    src = tmp_path / "src"
    src.mkdir()
    (src / "a.jpg").write_bytes(b"x" * 500)
    sc = Scheduler(jobs_file=tmp_path / "jobs.json",
                   notifications_file=tmp_path / "notifs.jsonl")
    sc.add_recurrent("quotidien", "rescan_photos",
                     {"sources": [str(src)], "cache": str(tmp_path / "c.json"),
                      "out": str(tmp_path / "rap")})
    notifs = sc.run_due()
    assert notifs and "Rescan photos" in notifs[0]["titre"]
    assert "scanné" in notifs[0]["message"]


def test_verifier_rapport_coherent_puis_anomalies(tmp_path):
    src = tmp_path / "src"
    src.mkdir()
    f1 = src / "a.jpg"
    f2 = src / "b.jpg"
    f1.write_bytes(b"photo" * 200)
    f2.write_bytes(b"photo" * 200)  # même contenu -> doublon MD5
    rec1 = _rec(str(f1), md5=photos.md5_of(f1), phash="f" * 16, size=f1.stat().st_size)
    rec2 = _rec(str(f2), md5=photos.md5_of(f2), phash="f" * 16, size=f2.stat().st_size)
    cache = {str(f1): rec1, str(f2): rec2}
    cache_file = tmp_path / "cache.json"
    cache_file.write_text(json.dumps(cache), encoding="utf-8")
    groupes_file = tmp_path / "groupes.json"
    groupes, p2g = photos.build_groups(list(cache.values()))
    photos.ecrire_doublons(groupes, str(tmp_path / "rap"))
    # rapport cohérent
    res = photos.verifier_rapport(cache_file, groupes_path=tmp_path / "rap" / "groupes.json")
    assert res["ok"] is True and res["stats"]["groupes"] == 1
    assert res["stats"]["hash_md5_verifies"] == 2
    # anomalie 1 : fichier supprimé du disque
    f2.unlink()
    res2 = photos.verifier_rapport(cache_file, groupes_path=tmp_path / "rap" / "groupes.json")
    assert res2["ok"] is False
    assert any("absent" in a for a in res2["anomalies"])
    # anomalie 2 : keeper falsifié (f2 plus gros = vrai keeper, rapport dit f1)
    f2.write_bytes(b"photo" * 400)
    rec2["size"] = f2.stat().st_size
    rec2["md5"] = photos.md5_of(f2)
    cache_file.write_text(json.dumps(cache), encoding="utf-8")
    data = json.loads((tmp_path / "rap" / "groupes.json").read_text(encoding="utf-8"))
    data["groupes"][0]["keeper"] = str(f1)
    groupes_file.write_text(json.dumps(data), encoding="utf-8")
    res3 = photos.verifier_rapport(cache_file, groupes_path=groupes_file)
    assert res3["ok"] is False
    assert any("keeper" in a for a in res3["anomalies"])


def test_cli_photos_handlers(tmp_path):
    cache = {"a.jpg": _rec("a.jpg", md5="m1"), "b.jpg": _rec("b.jpg", md5="m2")}
    cache_file = tmp_path / "cache.json"
    cache_file.write_text(json.dumps(cache), encoding="utf-8")
    a = SimpleNamespace(cache=str(cache_file), json=True)
    assert cli_photos.cmd_photos_stats(a) == 0
    a2 = SimpleNamespace(cache=str(cache_file), out=str(tmp_path / "rap"), hamming=10)
    assert cli_photos.cmd_photos_doublons(a2) == 0
    assert (tmp_path / "rap" / "doublons.csv").exists()
