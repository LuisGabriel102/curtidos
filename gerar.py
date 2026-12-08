# -*- coding: utf-8 -*-
"""Gera index.html da página 'Por que eu curti?' a partir de ..\\_youtube\\curtidos.json."""
import json, os, re, collections

PASTA = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(PASTA, "..", "_youtube", "curtidos.json")
TOPICO = "curtidos-151da271a685e6f3"

CATS = {"1": "🎬 Filmes e animação", "2": "🚗 Carros", "10": "🎵 Música", "15": "🐾 Animais", "17": "⚽ Esportes",
        "19": "✈️ Viagem", "20": "🎮 Jogos", "22": "👤 Pessoas e blogs", "23": "😂 Comédia", "24": "🎭 Entretenimento",
        "25": "📰 Notícias", "26": "🧩 Dicas", "27": "📚 Educação", "28": "🔬 Ciência"}


def dur(iso):
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return ""
    d, h, mi, s = (int(x or 0) for x in m.groups())
    h += d * 24
    return f"{h}:{mi:02d}:{s:02d}" if h else f"{mi}:{s:02d}"


vids = json.load(open(SRC, encoding="utf-8"))
dados = [[v["id"], v["titulo"], v["canal"], dur(v["duracao"]), v["publicado"][:7], CATS.get(v["categoria"], "")] for v in vids]
cont = collections.Counter(v["canal"] for v in vids)
canais = []
for nome, n in cont.most_common():
    if n < 2:
        break
    ids = [v["id"] for v in vids if v["canal"] == nome][:4]
    cid = next(v.get("canal_id", "") for v in vids if v["canal"] == nome)
    canais.append([nome, n, ids, cid])

html = open(os.path.join(PASTA, "modelo.html"), encoding="utf-8").read()
html = (html.replace("__VIDEOS__", json.dumps(dados, ensure_ascii=False))
            .replace("__CANAIS__", json.dumps(canais, ensure_ascii=False))
            .replace("__TOPICO__", TOPICO)
            .replace("__TOTAL__", str(len(dados))))
open(os.path.join(PASTA, "index.html"), "w", encoding="utf-8").write(html)
print(len(dados), "vídeos,", len(canais), "canais com 2+ curtidas")
