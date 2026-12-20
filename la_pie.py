"""La Pie · veille locale des petits projets GitHub sous licence MIT."""
import argparse
import sens
import datetime as dt
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from contextlib import contextmanager
from tempfile import NamedTemporaryFile

THEMES = {
    "Agents IA": ("ai-agents", "Tester une mission en lecture seule et vérifier son journal."),
    "Synthèse vocale": ("text-to-speech", "Écouter deux phrases françaises et comparer le rythme."),
    "Vision et Windows": ("windows-automation", "Repérer les contrôles d’une fenêtre de test."),
    "Android et communications": ("android", "Vérifier les permissions et le mode hors connexion."),
    "Mémoire locale": ("vector-search", "Essayer trois recherches sans mots communs."),
    "Restauration photo et vidéo": ("image-restoration", "Comparer le résultat sur une copie d’image bruitée."),
    "Sécurité et chiffrement": ("encryption", "Vérifier les bibliothèques et les formats pris en charge."),
    "OVNI": ("creative-coding", "Chercher un usage inattendu pour le labo."),
    "Reconnaissance vocale": ("speech-recognition language:Python", "Mesurer la latence sur un WAV français."),
    "Ollama": ("ollama language:Python", "Vérifier le fonctionnement avec un modèle local."),
    "Godot": ("godot-addon", "Essayer le module dans un projet Godot vierge."),
}
LIMITS = {"min": (0, 999999), "max": (0, 999999), "jours": (1, 3650), "nombre": (1, 6)}
DEFAULT = dict(min=5, max=999, jours=180, nombre=3, pepite=True, tri="stars",
               priorites=dict.fromkeys(THEMES, 2))


VARIANTS = {
    "Agents IA": ["multi-agent-systems"],
    "Synthèse vocale": ["voice-cloning"],
    "Vision et Windows": ["computer-vision"],
    "Android et communications": ["android-messaging", "webrtc"],
    "Mémoire locale": ["local-rag", "on-device-learning"],
    "Restauration photo et vidéo": ["video-restoration"],
    "Sécurité et chiffrement": ["defensive-security"],
    "OVNI": ["generative-art", "weird"],
}


def validate(conf):
    for k, (low, high) in LIMITS.items():
        if type(conf.get(k)) is not int or not low <= conf[k] <= high:
            raise ValueError(f"{k} doit être compris entre {low} et {high}.")
    if conf["min"] > conf["max"]:
        raise ValueError("Le minimum dépasse le maximum.")
    if conf.get("tri") not in ("stars", "updated", "sens") or type(conf.get("pepite")) is not bool:
        raise ValueError("Tri ou option pépite incorrecte.")
    if not isinstance(conf.get("besoin", ""), str) or len(conf.get("besoin", "")) > 300:
        raise ValueError("Le besoin doit tenir en 300 caractères.")
    weights = conf.get("priorites")
    if not isinstance(weights, dict) or set(weights) != set(THEMES) or any(
            type(n) is not int or not 0 <= n <= 3 for n in weights.values()):
        raise ValueError("Priorités invalides.")
    if not any(weights.values()):
        raise ValueError("Active au moins un thème.")
    return conf


def settings(folder):
    path = folder / "reglages.json"
    if path.exists():
        return validate(json.loads(path.read_text(encoding="utf-8-sig")))
    return validate(dict(DEFAULT, priorites=DEFAULT["priorites"].copy()))


def order(conf, counts):
    weights = conf["priorites"]
    return sorted((t for t in THEMES if weights[t]), key=lambda t: (counts.get(t, 0) + 1) / weights[t])


def candidates(items, seen):
    for item in items:
        name = item["full_name"]
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", name):
            continue
        if name.casefold() in seen or item["fork"] or item["archived"]:
            continue
        if (item.get("license") or {}).get("spdx_id") != "MIT":
            continue
        yield item


def search(query, since, low, high, sort):
    source = query if "in:readme" in query else "topic:" + query
    bounds = "" if high is None else f"stars:{low}..{high}"
    args = dict(q=f"{source} license:mit {bounds} fork:false archived:false pushed:>={since}", per_page=40)
    if sort != "match":
        args.update(sort=sort, order="desc")
    params = urlencode(args)
    req = Request("https://api.github.com/search/repositories?" + params,
                  headers={"User-Agent": "La-Pie-NicoLotteLabs", "Accept": "application/vnd.github+json"})
    with urlopen(req, timeout=25) as response:
        return json.load(response)["items"]


def clean(text):
    return re.sub(r"([\\`*{}\[\]()<>_#!|])", r"\\\1", " ".join((text or "").split())[:220])


def save(path, text):
    with NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf-8") as temp:
        temp.write(text)
    Path(temp.name).replace(path)


@contextmanager
def lock(folder):
    with (folder / "ronde.lock").open("a+b") as f:
        f.seek(0)
        try:
            if sys.platform == "win32":
                import msvcrt
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise RuntimeError("Une ronde est déjà en cours.") from exc
        yield


def run(folder, today, fetch=search, small=False):
    folder.mkdir(parents=True, exist_ok=True)
    with lock(folder):
        return collect(folder, today, fetch, small)


def collect(folder, today, fetch, small):
    conf = settings(folder)
    history = folder / "vus.json"
    rotation = folder / "rotation.json"
    seen = set(json.loads(history.read_text(encoding="utf-8"))) if history.exists() else set()
    counts = json.loads(rotation.read_text(encoding="utf-8")) if rotation.exists() else {}
    since = today - dt.timedelta(days=conf["jours"])
    title = "Spéciale moins de 50 étoiles" if small else "Sélection"
    lines = [f"# La Pie · {today} · {title}", "", "Licence MIT déclarée sur GitHub. Code non exécuté.", ""]
    count = 0
    semantic = conf["tri"] == "sens"
    budget = 8
    for attempt, theme in enumerate(order(conf, counts)[:8]):
        query, idea = THEMES[theme]
        variants = [query, *VARIANTS.get(theme, [])]
        query = variants[counts.get(theme, 0) % len(variants)]
        if not budget:
            break
        budget -= 1
        tiny = small or (conf["pepite"] and attempt == 0 and not semantic)
        note = ""
        if semantic:
            keywords, goal = sens.GOALS[theme]
            goal = conf.get("besoin", "").strip() or goal
            items = list(fetch(query, since, 0, 49 if tiny else None, "updated"))
            if budget > conf["nombre"] - count - 1:
                budget -= 1
                items.extend(fetch(keywords + " in:readme", since, 0, 4, "match"))
            pool = {i["full_name"].casefold(): i for i in candidates(items, seen)
                    if not tiny or i["stargazers_count"] < 50}
            try:
                item = sens.best(list(pool.values()), goal)
                note = f"Besoin · {clean(goal)} — {len(pool)} candidats comparés en local."
            except (OSError, ValueError, KeyError) as err:
                item = next(iter(pool.values()), None)
                note = f"Ollama indisponible ({type(err).__name__}) · sélection de secours sans analyse du sens."
        else:
            low, high = (0, 49) if tiny else (conf["min"], conf["max"])
            items = fetch(query, since, low, high, conf["tri"])
            item = next((i for i in candidates(items, seen) if low <= i["stargazers_count"] <= high), None)
        counts[theme] = counts.get(theme, 0) + 1
        if item is None:
            continue
        name = item["full_name"]
        seen.add(name.casefold())
        count += 1
        tag = " · Pépite" if tiny else ""
        lines.extend([f"## {theme}{tag} · [{name}](https://github.com/{name})", "",
                      note, f"{item['stargazers_count']} étoiles · dernier envoi le {item['pushed_at'][:10]}",
                      "", "> " + clean(item.get("description")), "", "**Essai proposé** — " + idea, ""])
        if count >= conf["nombre"]:
            break
    if not count:
        lines.append("Aucun nouveau dépôt dans les résultats de cette ronde.")
    path = folder / f"{today}-{time.time_ns()}.md"
    save(path, "\n".join(lines))
    save(rotation, json.dumps(counts, ensure_ascii=False, indent=2))
    save(history, json.dumps(sorted(seen), indent=2))
    return path, count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sortie", type=Path, default=Path("rapports"))
    parser.add_argument("--pepites", action="store_true", help="Uniquement de 0 à 49 étoiles")
    args = parser.parse_args()
    try:
        path, count = run(args.sortie, dt.date.today(), small=args.pepites)
        print(path.name, count)
    except (OSError, ValueError, KeyError, RuntimeError) as exc:
        sys.exit(f"Veille interrompue. Vérifier la connexion, le quota GitHub et le dossier de sortie. {exc}")
