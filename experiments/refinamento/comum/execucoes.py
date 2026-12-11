"""Armazenamento e retomada das execuções do refinamento (microetapa 11.3).

Cada execução gera dois arquivos em `resultados/execucoes/`: `<id>.npz`, com os
campos e as séries, e `<id>.json`, com parâmetros e registro. O JSON é gravado
por último; sua presença com os mesmos parâmetros indica execução concluída.
Uma execução interrompida deixa no máximo um `.npz` sem JSON e é refeita.
Os arquivos de uma execução concluída nunca são sobrescritos.
"""

import json
import os
from pathlib import Path

import numpy as np

PASTA = Path(__file__).parents[1] / "resultados" / "execucoes"


def _caminhos(identificador, pasta):
    pasta = Path(pasta)
    return pasta / f"{identificador}.npz", pasta / f"{identificador}.json"


def _normalizar(valor):
    """Forma JSON dos parâmetros, para comparar o pedido com o já gravado."""
    return json.loads(json.dumps(valor, default=float))


def carregar(identificador, parametros, pasta=PASTA):
    """Devolve (registro, arrays) de uma execução concluída com os mesmos parâmetros, ou None."""
    npz, meta = _caminhos(identificador, pasta)
    if not (npz.exists() and meta.exists()):
        return None
    registro = json.loads(meta.read_text(encoding="utf-8"))
    if registro.get("parametros") != _normalizar(parametros):
        raise ValueError(f"{identificador}: parâmetros gravados diferem do protocolo; "
                         "a execução anterior não é sobrescrita.")
    with np.load(npz) as dados:
        arrays = {chave: dados[chave] for chave in dados.files}
    return registro, arrays


def salvar(identificador, parametros, registro, arrays, pasta=PASTA):
    """Grava arrays e registro; recusa sobrescrever uma execução concluída."""
    npz, meta = _caminhos(identificador, pasta)
    if meta.exists():
        raise FileExistsError(f"{identificador}: execução concluída já gravada.")
    npz.parent.mkdir(parents=True, exist_ok=True)
    temporario = npz.with_name(npz.stem + ".parcial.npz")
    np.savez_compressed(temporario, **arrays)
    os.replace(temporario, npz)
    registro = dict(registro, identificador=identificador, parametros=_normalizar(parametros))
    texto = json.dumps(registro, ensure_ascii=False, indent=2, default=float) + "\n"
    temporario = meta.with_name(meta.stem + ".parcial.json")
    temporario.write_text(texto, encoding="utf-8")
    os.replace(temporario, meta)
    return json.loads(texto)


def obter(identificador, parametros, executar, pasta=PASTA):
    """Carrega a execução, ou chama `executar()` -> (registro, arrays) e grava.

    Devolve (registro, arrays, reaproveitada).
    """
    existente = carregar(identificador, parametros, pasta)
    if existente is not None:
        return (*existente, True)
    registro, arrays = executar()
    registro = salvar(identificador, parametros, registro, arrays, pasta)
    return registro, arrays, False
