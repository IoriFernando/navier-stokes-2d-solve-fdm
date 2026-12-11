"""Inventário das evidências experimentais (microetapa 14.4).

Uso: .venv\\Scripts\\python.exe -B -X utf8 -m experiments.consolidacao.inventario

Lista cada arquivo de `experiments/` (exceto caches e o próprio inventário),
com a etapa do roteiro, o tipo, o tamanho e o SHA-256, e resume por etapa.
O hash permite verificar depois que nenhuma evidência foi alterada.

Grava `resultados/inventario_evidencias.csv` e `resultados/inventario_resumo.csv`.
"""

import csv
import hashlib
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).parents[2]
PASTA = Path(__file__).parent / "resultados"
# Diretório de primeiro nível em experiments/ -> etapa(s) do roteiro.
ETAPAS = {"tomas": "1-2", "operadores": "3", "calor": "4-5", "poisson": "6", "projection": "7",
          "solver": "8-9", "fortran": "10", "refinamento": "11", "convergencia": "12",
          "desempenho": "13", "consolidacao": "14"}
TIPOS = {".py": "script", ".md": "registro", ".csv": "dados", ".json": "dados", ".npz": "dados",
         ".png": "figura", ".gif": "figura", ".pdf": "figura", ".txt": "relatorio",
         ".log": "relatorio"}
EXCLUIDOS = ("inventario_evidencias.csv", "inventario_resumo.csv")


def _sha256(caminho):
    h = hashlib.sha256()
    with caminho.open("rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def inventariar():
    linhas = []
    for caminho in sorted((ROOT / "experiments").rglob("*")):
        if not caminho.is_file() or "__pycache__" in caminho.parts or caminho.name in EXCLUIDOS:
            continue
        relativo = caminho.relative_to(ROOT)
        etapa = ETAPAS.get(relativo.parts[1], "geral" if len(relativo.parts) == 2 else "?")
        linhas.append(dict(etapa=etapa, caminho=relativo.as_posix(),
                           tipo=TIPOS.get(caminho.suffix.lower(), "outro"), bytes=caminho.stat().st_size,
                           sha256=_sha256(caminho)))
    return linhas


def resumir(linhas):
    resumo = defaultdict(lambda: defaultdict(int))
    for l in linhas:
        resumo[l["etapa"]][l["tipo"]] += 1
        resumo[l["etapa"]]["bytes"] += l["bytes"]
    tipos = sorted({l["tipo"] for l in linhas})
    return [dict(etapa=e, **{t: resumo[e].get(t, 0) for t in tipos}, bytes=resumo[e]["bytes"])
            for e in sorted(resumo, key=lambda e: [int(x) for x in e.split("-")] if e[0].isdigit() else [99])]


def _gravar(caminho, linhas):
    with caminho.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(linhas[0]))
        escritor.writeheader()
        escritor.writerows(linhas)


def main():
    linhas = inventariar()
    PASTA.mkdir(parents=True, exist_ok=True)
    _gravar(PASTA / "inventario_evidencias.csv", linhas)
    _gravar(PASTA / "inventario_resumo.csv", resumir(linhas))
    print(f"{len(linhas)} arquivos inventariados.")


if __name__ == "__main__":
    main()
