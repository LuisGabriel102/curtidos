# -*- coding: utf-8 -*-
"""Busca as respostas da página 'Por que eu curti?' (o ntfy.sh guarda só 12 h) e junta em respostas.json, que fica aqui.
Uso: python -I ler_respostas.py          -> atualiza e mostra o resumo
     python -I ler_respostas.py --todas  -> lista cada resposta
"""
import sys, json, os, urllib.request, collections
sys.stdout.reconfigure(encoding="utf-8")
PASTA = os.path.dirname(os.path.abspath(__file__))
TOPICO = "https://ntfy.sh/curtidos-151da271a685e6f3/json?poll=1&since=all"
ARQ = os.path.join(PASTA, "respostas.json")

banco = json.load(open(ARQ, encoding="utf-8")) if os.path.exists(ARQ) else {}
req = urllib.request.Request(TOPICO, headers={"User-Agent": "leitor-curtidos"})
novas = 0
for linha in urllib.request.urlopen(req, timeout=30).read().decode("utf-8").splitlines():
    m = json.loads(linha)
    if m.get("event") != "message":
        continue
    try:
        d = json.loads(m["message"])
    except Exception:
        continue
    k = d.get("k")
    if not k:
        continue
    if k not in banco or d["t"] >= banco[k]["t"]:
        if k not in banco or d["t"] > banco[k]["t"]:
            novas += 1
        banco[k] = {"n": d.get("n", ""), "r": d.get("r", []), "c": d.get("c", ""), "t": d["t"]}
json.dump(banco, open(ARQ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

ativos = {k: v for k, v in banco.items() if v["r"] or v["c"].strip()}
print(f"{novas} novas/atualizadas · {len(ativos)} respondidas no total "
      f"({sum(k.startswith('c:') for k in ativos)} canais, {sum(k.startswith('v:') for k in ativos)} vídeos)")
print("Motivos mais marcados:", collections.Counter(m for v in ativos.values() for m in v["r"]).most_common())
if "--todas" in sys.argv:
    for k, v in sorted(ativos.items(), key=lambda x: x[1]["t"]):
        print(f"- {v['n']} | {', '.join(v['r'])} | {v['c']}")
