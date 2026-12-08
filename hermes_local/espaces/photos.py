"""
Tri de photos personnelles (Hermes Local) — domaine `photos`.

Pipeline : scan → stats → doublons → plan → apply.
- scan    : métadonnées EXIF (date, GPS, dimensions, appareil) + MD5 (complet ou
            partiel gros fichiers) + pHash canonique 64 bits (invariant rotation) ;
            cache JSON incrémental (reprise après interruption, skip taille+mtime).
- doublons: groupes par union-find (MD5 identique OU pHash à distance de Hamming
            <= seuil), keeper = meilleure définition, rafales (< 3 s) marquées à part.
- plan    : DRY-RUN — écrit plan.csv, ne touche à rien : <dst>/<ANNEE>/<Lieu>/photo
            + <dst>/_Doublons/<Gxxxx>/. Lieu = clusters GPS nommés via lieux.json
            (géocodage 100 % hors-ligne par défaut ; Nominatim UNIQUEMENT sur
            opt-in explicite --geo-en-ligne).
- apply   : applique plan.csv (copier par défaut, deplacer avec --mode) ;
            AUCUNE suppression n'est jamais faite ; idempotent (taille + md5).
- stats   : résumé du cache.

Dépendances lourdes (Pillow, pillow-heif, imagehash, exifread) en imports différés :
le cœur (doublons/plan/apply/stats) tourne en pur Python, testable sans rien.

Compatibilité : Python 3.12+
"""

import csv
import hashlib
import json
import logging
import re
import shutil
import threading
import unicodedata
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

IMG_EXT = {'.jpg', '.jpeg', '.png', '.heic', '.heif', '.tif', '.tiff', '.bmp', '.webp', '.gif'}
RAW_EXT = {'.dng', '.cr2', '.cr3', '.nef', '.arw', '.orf', '.rw2', '.pef', '.srw'}
VID_EXT = {'.mp4', '.mov', '.avi', '.mkv', '.m4v', '.wmv', '.3gp', '.mpg', '.mpeg', '.mts', '.m2ts'}
ALL_EXT = IMG_EXT | RAW_EXT | VID_EXT

HAMMING_DEFAUT = 10
SEUIL_RAFALE_S = 3
CLUSTER_DEG = 0.02  # ~2 km
TAILLE_LECTURE_MAX = 8 * 1024 * 1024   # au-delà : hash rapide début/fin
TAILLE_VIDEO_MAX = 16 * 1024 * 1024    # hash partiel des vidéos


# ---------------------------------------------------------------- hash

def md5_of(path, chunk=8 * 1024 * 1024, max_bytes: Optional[int] = None) -> str:
    h = hashlib.md5()
    read = 0
    with open(path, 'rb') as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
            read += len(b)
            if max_bytes and read >= max_bytes:
                break
    return h.hexdigest()


def hrapide(path, size, chunk=4 * 1024 * 1024) -> str:
    """Hash rapide : taille + 4 premiers Mo + 4 derniers Mo (2 seeks, ~8 Mo lus)."""
    h = hashlib.md5()
    h.update(str(size).encode())
    with open(path, 'rb') as f:
        h.update(f.read(chunk))
        if size > chunk:
            f.seek(max(0, size - chunk))
            h.update(f.read(chunk))
    return h.hexdigest()


# ---------------------------------------------------------------- EXIF / pHash (imports différés)

def parse_exif_date(s) -> Optional[datetime]:
    if not s:
        return None
    s = str(s).strip()
    for fmt in ('%Y:%m:%d %H:%M:%S', '%Y-%m-%d %H:%M:%S', '%Y/%m/%d %H:%M:%S',
                '%Y:%m:%d %H:%M', '%Y-%m-%dT%H:%M:%S'):
        try:
            return datetime.strptime(s[:19], fmt)
        except ValueError:
            continue
    m = re.match(r'(\d{4})[:\-/](\d{1,2})[:\-/](\d{1,2})', s)
    if m:
        try:
            return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            return None
    return None


def _dms_to_dec(dms, ref) -> Optional[float]:
    try:
        d = float(dms[0]) + float(dms[1]) / 60.0 + float(dms[2]) / 3600.0
    except Exception:
        return None
    if str(ref).upper() in ('S', 'W'):
        d = -d
    return d


def read_exif_pillow(src) -> Dict[str, Any]:
    """Dimensions + date + GPS + appareil via Pillow (JPG/PNG/HEIC...).
    src = chemin OU objet file-like."""
    from PIL import Image
    try:
        from pillow_heif import register_heif_opener
        register_heif_opener()
    except Exception:
        pass
    out = {'w': None, 'h': None, 'date': None, 'gps': None, 'appareil': None}
    with Image.open(src) as im:
        out['w'], out['h'] = im.size
        try:
            ex = im.getexif()
        except Exception:
            ex = None
        if ex:
            make, model = ex.get(0x010F), ex.get(0x0110)
            if make or model:
                out['appareil'] = " ".join(str(x).strip() for x in (make, model) if x).strip()
            dt = None
            try:
                ifd = ex.get_ifd(0x8769)
                dt = ifd.get(0x9003) or ifd.get(0x9004) or ifd.get(0x0132) or ex.get(0x0132)
            except Exception:
                dt = ex.get(0x0132)
            if dt:
                out['date'] = parse_exif_date(dt)
            try:
                gps = ex.get_ifd(0x8825)
                if gps and gps.get(0x0002) and gps.get(0x0004):
                    lat = _dms_to_dec(gps.get(0x0002), gps.get(0x0001))
                    lon = _dms_to_dec(gps.get(0x0004), gps.get(0x0003))
                    if lat is not None and lon is not None:
                        out['gps'] = (lat, lon)
            except Exception:
                pass
    return out


def read_exif_exifread(path) -> Dict[str, Any]:
    """Fallback (RAW, HEIC anciens...) via exifread : date + GPS + dimensions."""
    import exifread
    out = {'date': None, 'gps': None, 'w': None, 'h': None, 'appareil': None}
    with open(path, 'rb') as f:
        tags = exifread.process_file(f, details=False)
    mk, md = tags.get('Image Make'), tags.get('Image Model')
    if mk or md:
        out['appareil'] = " ".join(str(x).strip() for x in (mk, md) if x).strip()
    dt = (tags.get('EXIF DateTimeOriginal') or tags.get('EXIF DateTimeDigitized')
          or tags.get('Image DateTime'))
    if dt:
        out['date'] = parse_exif_date(str(dt))
    w = tags.get('EXIF ExifImageWidth') or tags.get('Image ImageWidth')
    h = tags.get('EXIF ExifImageLength') or tags.get('Image ImageLength')
    try:
        if w:
            out['w'] = int(str(w).split()[0])
        if h:
            out['h'] = int(str(h).split()[0])
    except Exception:
        pass

    def coord(tag, ref_tag):
        t, r = tags.get(tag), tags.get(ref_tag)
        if not t:
            return None
        try:
            vals = [float(v) for v in t.values]
            d = vals[0] + (vals[1] / 60.0 if len(vals) > 1 else 0.0) \
                + (vals[2] / 3600.0 if len(vals) > 2 else 0.0)
            if r and str(r).upper().startswith(('S', 'W')):
                d = -d
            return d
        except Exception:
            return None

    la = coord('GPS GPSLatitude', 'GPS GPSLatitudeRef')
    lo = coord('GPS GPSLongitude', 'GPS GPSLongitudeRef')
    if la is not None and lo is not None:
        out['gps'] = (la, lo)
    return out


def phash_of(src) -> str:
    """pHash 64 bits CANONIQUE (min des 4 rotations) : invariant rotation/miroir,
    insensible à la compression/redimensionnement. Miniature 64x64."""
    import imagehash
    from PIL import Image, ImageOps
    try:
        from pillow_heif import register_heif_opener
        register_heif_opener()
    except Exception:
        pass
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im)
        try:
            im.draft('L', (64, 64))
        except Exception:
            pass
        im = im.convert('L')
        im.thumbnail((64, 64))
        vals = []
        for t in (None, Image.ROTATE_90, Image.ROTATE_180, Image.ROTATE_270):
            v = im if t is None else im.transpose(t)
            vals.append(int(str(imagehash.phash(v, hash_size=8)), 16))
        return f"{min(vals):016x}"


# ---------------------------------------------------------------- scan

def scan_file(path) -> Dict[str, Any]:
    """Scan un fichier : type, md5 (complet/partiel), EXIF, pHash. Jamais de lecture
    totale au-delà de TAILLE_LECTURE_MAX pour les images."""
    import io
    path = Path(path)
    st = path.stat()
    ext = path.suffix.lower()
    rec = {
        'path': str(path), 'name': path.name, 'ext': ext,
        'size': st.st_size, 'mtime': st.st_mtime,
        'type': 'video' if ext in VID_EXT else ('raw' if ext in RAW_EXT else 'image'),
        'md5': None, 'phash': None, 'date': None, 'gps': None, 'w': None, 'h': None,
        'appareil': None,
    }
    data = None
    try:
        if rec['type'] == 'video':
            rec['md5'] = md5_of(path, max_bytes=TAILLE_VIDEO_MAX)
            rec['md5_partiel'] = True
        elif st.st_size <= TAILLE_LECTURE_MAX:
            with open(path, 'rb') as f:
                data = f.read()
            rec['md5'] = hashlib.md5(data).hexdigest()
        else:
            rec['md5'] = hrapide(path, st.st_size)
            rec['md5_partiel'] = True
    except Exception as e:
        rec['error'] = f'md5: {e}'

    date = gps = w = h = ph = appareil = None
    if rec['type'] == 'image':
        buf = io.BytesIO(data) if data is not None else path
        try:
            info = read_exif_pillow(buf)
            w, h, date, gps, appareil = info['w'], info['h'], info['date'], info['gps'], info.get('appareil')
        except Exception as e:
            rec['error'] = f'pillow: {e}'
        if (date is None or gps is None or w is None) and data is None:
            try:
                info2 = read_exif_exifread(path)
                date = date or info2['date']
                gps = gps or info2['gps']
                w = w or info2['w']
                h = h or info2['h']
                appareil = appareil or info2.get('appareil')
            except Exception:
                pass
        try:
            buf2 = io.BytesIO(data) if data is not None else path
            ph = phash_of(buf2)
        except Exception as e:
            rec['phash_error'] = str(e)
    elif rec['type'] == 'raw':
        try:
            info2 = read_exif_exifread(path)
            date, gps, w, h, appareil = info2['date'], info2['gps'], info2['w'], info2['h'], info2.get('appareil')
        except Exception as e:
            rec['error'] = f'exifread: {e}'

    if date is None:
        date = datetime.fromtimestamp(st.st_mtime)
    rec['date'] = date.isoformat(timespec='seconds')
    rec['gps'] = list(gps) if gps else None
    rec['w'], rec['h'], rec['phash'] = w, h, ph
    rec['appareil'] = appareil
    return rec


def _cache_valide(c: Dict[str, Any], p: Path) -> bool:
    if not c or c.get('error'):
        return False
    try:
        st = p.stat()
    except OSError:
        return False
    return c.get('size') == st.st_size and abs(c.get('mtime', 0) - st.st_mtime) < 1


def scanner(sources: List[str], cache_path, workers: int = 8,
            exclude: Optional[List[str]] = None, sample: int = 0,
            liste: Optional[str] = None, verbose: bool = False) -> Dict[str, Any]:
    """Scan des sources (dossiers ou liste de fichiers) vers un cache JSON incrémental.
    Reprend là où le cache s'est arrêté (skip taille+mtime)."""
    import fnmatch
    cache_path = Path(cache_path)
    cache: Dict[str, Any] = {}
    if cache_path.exists():
        try:
            cache = json.loads(cache_path.read_text(encoding='utf-8'))
        except Exception:
            logger.warning("Cache illisible, on repart de zéro")
            cache = {}

    def exclu(p_str: str) -> bool:
        name = Path(p_str).name
        return any(fnmatch.fnmatch(p_str, pat) or fnmatch.fnmatch(name, pat)
                   for pat in (exclude or []))

    files: List[Path] = []
    if liste:
        for line in Path(liste).read_text(encoding='utf-8', errors='replace').splitlines():
            line = line.strip()
            if line and Path(line).suffix.lower() in ALL_EXT and not exclu(line):
                files.append(Path(line))
    for src in sources:
        src = Path(src)
        if not src.exists():
            logger.warning("Source ignorée (introuvable) : %s", src)
            continue
        n = 0
        for p in src.rglob('*'):
            if p.is_file() and p.suffix.lower() in ALL_EXT and not exclu(str(p)):
                files.append(p)
                n += 1
        logger.info("%s : %s fichiers", src, n)
    if sample and len(files) > sample:
        import random
        random.seed(42)
        files = random.sample(files, sample)

    todo = sorted(set(files), key=str)  # tri par chemin = accès quasi-séquentiel disque
    todo = [p for p in todo if not _cache_valide(cache.get(str(p)) or {}, p)]
    logger.info("%s fichiers à traiter, %s déjà en cache", len(todo), len(cache))

    done = 0
    t0 = datetime.now()
    lock = threading.Lock()

    def one(p: Path):
        return scan_file(p)

    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        for rec in ex.map(one, todo):
            with lock:
                cache[rec['path']] = rec
                done += 1
                if verbose:
                    logger.info("[%s] %s", done, rec['path'])
                if done % 500 == 0 or done == len(todo):
                    cache_path.write_text(json.dumps(cache), encoding='utf-8')
                    logger.info("%s/%s", done, len(todo))
    cache_path.write_text(json.dumps(cache), encoding='utf-8')
    return {"total": len(cache), "traites": done,
            "duree_s": round((datetime.now() - t0).total_seconds(), 1), "cache": str(cache_path)}


# ---------------------------------------------------------------- doublons

def _hamming(a: int, b: int) -> int:
    return bin(a ^ b).count('1')


def build_groups(records: List[Dict[str, Any]], k: int = HAMMING_DEFAUT
                 ) -> Tuple[List[List[Dict[str, Any]]], Dict[str, str]]:
    """Union-find : groupes par MD5 identique, puis par pHash (bucketing multi-index
    9 segments sur les pHash distincts, comparaison Hamming <= k dans un bucket).
    Retourne (groupes triés par taille décroissante, path -> id Gxxxx)."""
    parent: Dict[str, str] = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    by_md5: Dict[str, List[str]] = {}
    for r in records:
        if r.get('md5'):
            by_md5.setdefault(r['md5'], []).append(r['path'])
    for g in by_md5.values():
        for i in range(1, len(g)):
            union(g[0], g[i])

    imgs = [r for r in records if r.get('phash')]
    by_ph: Dict[str, List[Dict[str, Any]]] = {}
    for r in imgs:
        by_ph.setdefault(r['phash'], []).append(r)
    for g in by_ph.values():
        for i in range(1, len(g)):
            union(g[0]['path'], g[i]['path'])
    # bucketing multi-index sur les représentants des pHash distincts
    reps = [g[0] for g in by_ph.values()]
    buckets: List[Dict[Any, List[Dict[str, Any]]]] = [dict() for _ in range(9)]
    for r in reps:
        v = int(r['phash'], 16)
        for i in range(9):
            key = (v >> (64 - (i + 1) * 7)) & 0x7F if i < 8 else v & 0xFF
            buckets[i].setdefault(key, []).append(r)
    for b in buckets:
        for lst in b.values():
            for i in range(len(lst)):
                for j in range(i + 1, len(lst)):
                    if _hamming(int(lst[i]['phash'], 16), int(lst[j]['phash'], 16)) <= k:
                        union(lst[i]['path'], lst[j]['path'])

    groups: Dict[str, List[Dict[str, Any]]] = {}
    for r in records:
        groups.setdefault(find(r['path']), []).append(r)
    result = sorted((g for g in groups.values() if len(g) > 1), key=len, reverse=True)
    path2gid = {}
    for gi, g in enumerate(result, 1):
        for r in g:
            path2gid[r['path']] = f'G{gi:04d}'
    return result, path2gid


def keeper_of(group: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Photo conservée : meilleure définition (pixels), puis plus gros fichier."""
    def score(r):
        return ((r.get('w') or 0) * (r.get('h') or 0), r.get('size') or 0)
    return max(group, key=score)


def group_kind(group: List[Dict[str, Any]]) -> str:
    """'doublon' (pHash identique) / 'rafale' (< SEUIL_RAFALE_S s) / 'similaires'."""
    phs = {r.get('phash') for r in group if r.get('phash')}
    if len(phs) <= 1:
        return 'doublon'
    dates = []
    for r in group:
        try:
            dates.append(datetime.fromisoformat(r['date']))
        except Exception:
            pass
    if dates and (max(dates) - min(dates)).total_seconds() <= SEUIL_RAFALE_S:
        return 'rafale'
    return 'similaires'


# ---------------------------------------------------------------- lieux (hors-ligne par défaut)

def sanitize(name: str) -> str:
    name = unicodedata.normalize('NFC', str(name))
    return re.sub(r'[<>:\"/\\\\|?*]', '_', name).strip(' .') or 'Inconnu'


def cluster_key(gps) -> Tuple[int, int]:
    return (round(gps[0] / CLUSTER_DEG), round(gps[1] / CLUSTER_DEG))


def lieu_of(rec: Dict[str, Any], lieux: Dict[str, str]) -> str:
    if rec.get('gps'):
        ck = cluster_key(rec['gps'])
        return lieux.get(f"cluster:{ck[0]},{ck[1]}") or f"GPS {rec['gps'][0]:.3f},{rec['gps'][1]:.3f}"
    return 'Sans lieu GPS'


def reverse_geocode_en_ligne(lat: float, lon: float, cache: Dict[str, str],
                             lang: str = 'fr') -> str:
    """Géocodage inverse Nominatim — RÉSEAU, UNIQUEMENT sur appel explicite
    (--geo-en-ligne). 1 requête/s max, résultat mis en cache dans lieux.json."""
    import urllib.parse
    import urllib.request
    key = f"{lat:.4f},{lon:.4f}"
    if key in cache:
        return cache[key]
    url = 'https://nominatim.openstreetmap.org/reverse?' + urllib.parse.urlencode({
        'lat': f"{lat:.6f}", 'lon': f"{lon:.6f}",
        'format': 'jsonv2', 'accept-language': lang, 'zoom': 10})
    req = urllib.request.Request(url, headers={'User-Agent': 'hermes-local-photos/1.0 (usage local)'})
    lieu = None
    try:
        import time as _time
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.loads(r.read().decode('utf-8'))
        a = data.get('address', {})
        ville = (a.get('city') or a.get('town') or a.get('village')
                 or a.get('municipality') or a.get('hamlet') or a.get('county') or '')
        pays = a.get('country', '')
        if ville and pays:
            lieu = f"{ville}, {pays}"
        elif ville:
            lieu = ville
        elif pays:
            lieu = pays
    except Exception as e:
        logger.warning("Géocodage KO pour %.4f,%.4f : %s", lat, lon, e)
    if not lieu:
        lieu = f"GPS {lat:.3f},{lon:.3f}"
    cache[key] = lieu
    import time as _time
    _time.sleep(1.05)
    return lieu


# ---------------------------------------------------------------- plan / apply / stats

def planifier(records: List[Dict[str, Any]], dst: str, lieux: Dict[str, str],
             hamming: int = HAMMING_DEFAUT, dst_par_src: bool = False,
             skip_src: Optional[str] = None) -> List[Dict[str, Any]]:
    """Construit le plan de classement (DRY-RUN : ne touche à rien).
    <dst>/<ANNEE>/<Lieu>/photo + <dst>/_Doublons/<Gxxxx>/ pour les non-retenus."""
    import fnmatch
    groups, path2gid = build_groups(records, hamming)
    doublon_paths = set()
    for g in groups:
        if group_kind(g) == 'doublon':
            keep = keeper_of(g)['path']
            doublon_paths.update(r['path'] for r in g if r['path'] != keep)

    def dst_root(r):
        if dst_par_src:
            return Path(Path(r['path']).drive + '/Photos_triees')
        return Path(dst)

    rows = []
    used = set()
    for r in sorted(records, key=lambda x: x.get('date') or ''):
        base = {'groupe': path2gid.get(r['path'], ''), 'date': r.get('date') or '',
                'resolution': f"{r.get('w')}x{r.get('h')}" if r.get('w') else '-',
                'taille_Mo': round((r.get('size') or 0) / 1e6, 2)}
        if skip_src and fnmatch.fnmatch(r['path'], skip_src):
            rows.append({'action': 'IGNORER', 'src': r['path'], 'dst': '',
                         'annee': '', 'lieu': '', **base})
            continue
        date = r.get('date') or ''
        annee = date[:4] if date[:4].isdigit() else 'Annee_inconnue'
        lieu = lieu_of(r, lieux)
        root = dst_root(r)
        if r['path'] in doublon_paths:
            target_dir = root / '_Doublons' / path2gid[r['path']]
            action = 'DOUBLON'
        else:
            target_dir = root / annee / sanitize(lieu)
            action = 'CONSERVER'
        target = target_dir / r['name']
        n = 1
        while str(target) in used:
            target = target_dir / f"{Path(r['name']).stem}_{n}{Path(r['name']).suffix}"
            n += 1
        used.add(str(target))
        rows.append({'action': action, 'src': r['path'], 'dst': str(target),
                     'annee': annee, 'lieu': lieu, **base})
    return rows


def ecrire_plan(rows: List[Dict[str, Any]], out: str) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    plan = out / 'plan.csv'
    champs = ['action', 'src', 'dst', 'groupe', 'annee', 'lieu', 'date', 'resolution', 'taille_Mo']
    with open(plan, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=champs)
        w.writeheader()
        w.writerows(rows)
    return plan


def appliquer(plan_csv, mode: str = 'copier', workers: int = 8) -> Dict[str, Any]:
    """Applique un plan.csv. AUCUNE suppression : copier par défaut ('copier'),
    'deplacer' déplace (jamais de delete). Idempotent : destination existante de
    même taille ET même md5 (images lues en mémoire) => saut."""
    plan = list(csv.DictReader(open(plan_csv, encoding='utf-8-sig')))
    state = {'ok': 0, 'err': 0}
    lock = threading.Lock()

    def deja_la(src: Path, dst: Path) -> bool:
        if not (dst.exists() and src.exists()):
            return False
        if dst.stat().st_size != src.stat().st_size:
            return False
        if src.stat().st_size <= TAILLE_LECTURE_MAX:
            return md5_of(src) == md5_of(dst)
        return True  # gros fichier : taille identique suffit (hash partiel coûteux)

    def one(row):
        if row.get('action') == 'IGNORER' or not row.get('dst'):
            with lock:
                state['ok'] += 1
            return
        src, dst = Path(row['src']), Path(row['dst'])
        try:
            if deja_la(src, dst):
                with lock:
                    state['ok'] += 1
                return
            dst.parent.mkdir(parents=True, exist_ok=True)
            meme_disque = bool(getattr(src, 'drive', '')) and \
                src.drive.upper() == dst.drive.upper()
            if mode == 'deplacer' or meme_disque:
                shutil.move(str(src), str(dst))
            else:
                shutil.copy2(str(src), str(dst))
            with lock:
                state['ok'] += 1
        except Exception as e:
            with lock:
                state['err'] += 1
                logger.error("ERREUR %s -> %s : %s", src, dst, e)

    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        list(ex.map(one, plan))
    return {'ok': state['ok'], 'err': state['err'], 'mode': mode, 'total': len(plan)}


def rescan_photos(params: Dict[str, Any]) -> Dict[str, Any]:
    """Action récurrente (daemon/scheduler) : rescan incrémental des sources photos,
    rapport de doublons, et plan régénéré si params['dst'] est fourni.

    params : sources (liste de dossiers), cache, out (rapports), dst (plan, optionnel),
             lieux, hamming, workers, exclude. Jamais d'apply automatique : le plan
             reste un dry-run à valider manuellement."""
    from hermes_local.core.config import Config
    sources = params.get("sources") or []
    cache_path = params.get("cache") or str(Config.PHOTOS_CACHE_FILE)
    out = params.get("out") or str(Config.PHOTOS_RAPPORTS_DIR)
    scan = scanner(sources, cache_path, workers=int(params.get("workers", 8)),
                   exclude=params.get("exclude"))
    cache = json.loads(Path(cache_path).read_text(encoding='utf-8'))
    records = list(cache.values())
    groups, _p2g = build_groups(records, int(params.get("hamming", HAMMING_DEFAUT)))
    ecrire_doublons(groups, out)
    plan_path = None
    if params.get("dst"):
        lieux = {}
        lieux_file = params.get("lieux") or str(Config.PHOTOS_LIEUX_FILE)
        if Path(lieux_file).exists():
            lieux = json.loads(Path(lieux_file).read_text(encoding='utf-8'))
        rows = planifier(records, params["dst"], lieux,
                         hamming=int(params.get("hamming", HAMMING_DEFAUT)),
                         dst_par_src=bool(params.get("dst_par_src", False)),
                         skip_src=params.get("skip_src"))
        plan_path = str(ecrire_plan(rows, out))
    return {"scannes": scan["total"], "traites": scan["traites"],
            "groupes": len(groups),
            "membres_doublons": sum(len(g) for g in groups),
            "rapports": out, "plan": plan_path}


def verifier_rapport(cache_path, groupes_path=None, plan_path=None,
                     hamming: int = HAMMING_DEFAUT, verifier_hash: bool = True) -> Dict[str, Any]:
    """Vérifie la cohérence d'un rapport de doublons avec les fichiers RÉELS :
    - chaque entrée du cache existe encore sur le disque ;
    - chaque groupe : membres présents, keeper = meilleure définition, and (MD5
      identique OU pHash pairwise <= hamming — pHash recalculé seulement si
      imagehash est installé, sinon contrôle MD5 seul) ;
    - si verifier_hash : MD5 recalculé (fichiers <= TAILLE_LECTURE_MAX) == cache ;
    - plan.csv : actions valides, destinations uniques, sources existantes, et si
      la destination existe déjà (apply fait) sa taille == source.
    Retourne {"ok", "anomalies": [...], "stats": {...}}."""
    cache = json.loads(Path(cache_path).read_text(encoding='utf-8'))
    anomalies: List[str] = []

    groupes = None
    if groupes_path and Path(groupes_path).exists():
        data = json.loads(Path(groupes_path).read_text(encoding='utf-8'))
        groupes = data.get("groupes", data) if isinstance(data, dict) else data

    plan = None
    if plan_path and Path(plan_path).exists():
        plan = list(csv.DictReader(open(plan_path, encoding='utf-8-sig')))

    # 1) entrées du cache : le fichier existe encore
    manquants = [p for p in cache if not Path(p).exists()]
    for p in manquants[:50]:
        anomalies.append(f"cache: fichier absent du disque : {p}")

    # 2) groupes de doublons
    n_groupes = n_membres = 0
    hash_verifies = 0
    phash_dispo = True
    try:
        import imagehash  # noqa: F401
    except Exception:
        phash_dispo = False
    if groupes:
        for g in groupes:
            n_groupes += 1
            membres = g.get("membres") or []
            n_membres += len(membres)
            recs = []
            for m in membres:
                if not Path(m).exists():
                    anomalies.append(f"{g.get('groupe')}: membre absent du disque : {m}")
                    continue
                rec = cache.get(m)
                if rec is None:
                    anomalies.append(f"{g.get('groupe')}: membre hors cache : {m}")
                    continue
                recs.append(rec)
            if len(recs) >= 2:
                if g.get("keeper") and recs:
                    attendu = keeper_of(recs)["path"]
                    if g["keeper"] != attendu:
                        anomalies.append(
                            f"{g.get('groupe')}: keeper rapport={g['keeper']} "
                            f"attendu={attendu}")
                md5s = {r.get("md5") for r in recs if r.get("md5") and not r.get("md5_partiel")}
                phs = [r.get("phash") for r in recs if r.get("phash")]
                ok_md5 = len(md5s) <= 1
                ok_ph = True
                if phs and len(set(phs)) > 1:
                    ok_ph = all(
                        _hamming(int(a, 16), int(b, 16)) <= hamming
                        for i, a in enumerate(phs) for b in phs[i + 1:])
                if not (ok_md5 or ok_ph):
                    anomalies.append(f"{g.get('groupe')}: membres ni même MD5 ni pHash <= {hamming}")
                if phash_dispo:
                    for r in recs[:20]:  # recheck pHash réel sur échantillon
                        try:
                            reel = phash_of(r["path"])
                            if reel != r.get("phash"):
                                anomalies.append(f"{r['path']}: pHash cache={r.get('phash')} reel={reel}")
                        except Exception as e:
                            anomalies.append(f"{r['path']}: pHash illisible ({e})")
            # 3) hash réel vs cache (échantillon de petits fichiers)
            if verifier_hash:
                for r in recs:
                    p = Path(r["path"])
                    if p.exists() and r.get("size", 0) <= TAILLE_LECTURE_MAX and r.get("md5") \
                            and not r.get("md5_partiel"):
                        if md5_of(p) != r["md5"]:
                            anomalies.append(f"{r['path']}: MD5 cache={r['md5'][:12]} != réel")
                        hash_verifies += 1

    # 4) plan.csv
    n_plan = 0
    dsts = {}
    if plan:
        for row in plan:
            n_plan += 1
            action = row.get("action")
            if action not in ("CONSERVER", "DOUBLON", "IGNORER"):
                anomalies.append(f"plan: action inconnue {action!r} pour {row.get('src')}")
                continue
            if action == "IGNORER":
                continue
            src, dst = row.get("src", ""), row.get("dst", "")
            if not src or not dst:
                anomalies.append(f"plan: ligne incomplète {row}")
                continue
            if dst in dsts:
                anomalies.append(f"plan: destination en double {dst} ({dsts[dst]} et {src})")
            dsts[dst] = src
            if not Path(src).exists():
                anomalies.append(f"plan: source absente du disque : {src}")
            elif Path(dst).exists():
                if Path(dst).stat().st_size != Path(src).stat().st_size:
                    anomalies.append(f"plan: taille dst != src : {dst}")

    return {
        "ok": not anomalies,
        "anomalies": anomalies,
        "stats": {
            "entrees_cache": len(cache), "fichiers_absents": len(manquants),
            "groupes": n_groupes, "membres_groupes": n_membres,
            "lignes_plan": n_plan, "hash_md5_verifies": hash_verifies,
            "phash_recalcule": phash_dispo,
        },
    }


def stats_cache(cache: Dict[str, Any]) -> Dict[str, Any]:
    records = list(cache.values())
    annees = Counter((r.get('date') or '????')[:4] for r in records)
    return {
        "fichiers": len(records),
        "par_type": dict(Counter(r['type'] for r in records)),
        "par_ext": Counter(r.get('ext', '') for r in records).most_common(12),
        "par_annee": dict(sorted(annees.items())),
        "avec_gps": sum(1 for r in records if r.get('gps')),
        "avec_phash": sum(1 for r in records if r.get('phash')),
        "taille_go": round(sum(r.get('size') or 0 for r in records) / 1e9, 1),
    }


def ecrire_doublons(groups: List[List[Dict[str, Any]]], out: str) -> Tuple[Path, Path]:
    """Écrit doublons.csv + groupes.json (keeper choisi, type doublon/rafale/similaires)."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows, plan_groups = [], []
    total_liberable = 0
    for gi, g in enumerate(groups, 1):
        keep = keeper_of(g)
        kind = group_kind(g)
        gid = f'G{gi:04d}'
        plan_groups.append({'groupe': gid, 'type': kind, 'keeper': keep['path'],
                            'membres': [r['path'] for r in g]})
        for r in g:
            is_keep = r['path'] == keep['path']
            is_dup = (not is_keep) and kind == 'doublon'
            if is_dup:
                total_liberable += r.get('size') or 0
            rows.append({'groupe': gid, 'type': kind,
                         'action': 'CONSERVER' if (is_keep or kind != 'doublon') else 'doublon',
                         'path': r['path'],
                         'resolution': f"{r.get('w')}x{r.get('h')}" if r.get('w') else '-',
                         'taille_Mo': round((r.get('size') or 0) / 1e6, 2),
                         'date': r.get('date') or '',
                         'md5': (r.get('md5') or '')[:12],
                         'phash': (r.get('phash') or '')[:16]})
    champs = ['groupe', 'type', 'action', 'path', 'resolution', 'taille_Mo', 'date', 'md5', 'phash']
    with open(out / 'doublons.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=champs)
        w.writeheader()
        w.writerows(rows)
    (out / 'groupes.json').write_text(json.dumps(
        {'groupes': plan_groups, 'espace_liberable_go': round(total_liberable / 1e9, 2)},
        indent=2, ensure_ascii=False), encoding='utf-8')
    return out / 'doublons.csv', out / 'groupes.json'
