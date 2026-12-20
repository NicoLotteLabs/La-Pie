"""Classement local des descriptions publiques. Aucun texte libre envoyé à GitHub."""
import json
import math
from urllib.request import build_opener, ProxyHandler, Request

MODEL = "qwen3-embedding:0.6b"
GOALS = {
    "Agents IA": ("agent orchestration", "Coordonner des agents locaux et reprendre les tâches interrompues."),
    "Synthèse vocale": ("voice synthesis", "Reproduire le timbre, les pauses et la mélodie d’une voix française."),
    "Vision et Windows": ("Windows automation", "Identifier les boutons d’une fenêtre Windows et piloter une application."),
    "Android et communications": ("android messaging", "Piloter des services à distance et recevoir des notifications sur Android."),
    "Mémoire locale": ("semantic search", "Retrouver un document local en décrivant une idée sans connaître son nom."),
    "Restauration photo et vidéo": ("video restoration", "Restaurer des films anciens, réduire le bruit, stabiliser les images."),
    "Sécurité et chiffrement": ("encrypted messaging", "Échanger des messages privés avec un chiffrement de bout en bout."),
    "OVNI": ("interactive experiment", "Détourner un objet du quotidien pour inventer une interface ludique."),
    "Reconnaissance vocale": ("speech recognition", "Transcrire hors ligne une conversation téléphonique en français."),
    "Ollama": ("ollama tools", "Donner à un modèle local des outils pour agir sur un ordinateur."),
    "Godot": ("godot input", "Adapter les touches du clavier à plusieurs jeux et gérer les conflits."),
}


def embed(texts):
    req = Request("http://127.0.0.1:11434/api/embed",
                  data=json.dumps(dict(model=MODEL, input=texts)).encode(),
                  headers={"Content-Type": "application/json"})
    with build_opener(ProxyHandler({})).open(req, timeout=60) as response:
        vectors = json.load(response)["embeddings"]
    if len(vectors) != len(texts):
        raise ValueError("Réponse Ollama incomplète.")
    return vectors


def unit(v):
    norm = math.hypot(*v)
    if not norm or not math.isfinite(norm):
        raise ValueError("Vecteur invalide.")
    return [x / norm for x in v]


def best(items, goal, encode=embed):
    if not items:
        return None
    texts = ["Instruct: Retrieve software projects solving the described problem.\nQuery: " + goal]
    for item in items:
        texts.append(" ".join([item["full_name"], item.get("description") or "",
                               *item.get("topics", [])])[:420])
    query, *docs = map(unit, encode(texts))
    scores = [sum(x*y for x, y in zip(query, doc, strict=True)) for doc in docs]
    return items[max(range(len(scores)), key=scores.__getitem__)]
