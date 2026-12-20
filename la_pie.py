"""La Pie · veille locale des petits projets GitHub sous licence MIT."""
import argparse
import datetime as dt
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

THEMES = {
    "Voix": ("topic:speech-recognition language:Python", "Mesurer la latence sur un WAV français."),
    "IA locale": ("topic:ollama language:Python", "Vérifier le fonctionnement avec un modèle local."),
    "Jeux": ("topic:godot-addon", "Essayer le module dans un projet Godot vierge."),
}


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


def search(query, since):
    params = urlencode(dict(q=f"{query} license:mit stars:5..999 fork:false archived:false pushed:>={since}",
                            sort="stars", order="desc", per_page=40))
    req = Request("https://api.github.com/search/repositories?" + params,
                  headers={"User-Agent": "La-Pie-NicoLotteLabs", "Accept": "application/vnd.github+json"})
    with urlopen(req, timeout=25) as response:
        return json.load(response)["items"]


def clean(text):
    return re.sub(r"([\\`*{}\[\]()<>_#!|])", r"\\\1", " ".join((text or "").split())[:220])


def save(path, text):
    temp = path.with_suffix(".tmp")
    temp.write_text(text, encoding="utf-8")
    temp.replace(path)


def run(folder, today, fetch=search):
    folder.mkdir(parents=True, exist_ok=True)
    history = folder / "vus.json"
    seen = set(json.loads(history.read_text(encoding="utf-8"))) if history.exists() else set()
    since = today - dt.timedelta(days=180)
    lines = [f"# La Pie · {today}", "", "Sélection automatique. Licence MIT déclarée sur GitHub. Code non exécuté.", ""]
    count = 0
    for theme, (query, idea) in THEMES.items():
        item = next(candidates(fetch(query, since), seen), None)
        if item is None:
            continue
        name = item["full_name"]
        seen.add(name.casefold())
        count += 1
        lines.extend([f"## {theme} · [{name}](https://github.com/{name})", "",
                      f"{item['stargazers_count']} étoiles · dernier envoi le {item['pushed_at'][:10]}",
                      "", "> " + clean(item.get("description")), "", "**Essai proposé** — " + idea, ""])
    if not count:
        lines.append("Aucun nouveau dépôt dans les résultats de cette ronde.")
    path = folder / f"{today}-{time.time_ns()}.md"
    save(path, "\n".join(lines))
    save(history, json.dumps(sorted(seen), indent=2))
    print(path.name, count)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sortie", type=Path, default=Path("rapports"))
    try:
        run(parser.parse_args().sortie, dt.date.today())
    except (OSError, ValueError, KeyError) as exc:
        sys.exit(f"Veille interrompue. Vérifier la connexion, le quota GitHub et le dossier de sortie. {exc}")
