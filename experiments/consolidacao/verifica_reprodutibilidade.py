"""Verificação de reprodutibilidade a partir das evidências gravadas (microetapa 14.3).

Uso: .venv\\Scripts\\python.exe -B -X utf8 -m experiments.consolidacao.verifica_reprodutibilidade

Regenera, em um diretório temporário, os resultados consolidados das etapas 12
(erro e convergência) e 13 (desempenho) a partir das execuções e medições já
gravadas, e compara cada arquivo, byte a byte, com o arquivo do repositório.
Nenhuma simulação nem benchmark é refeito: a gravação de uma execução nova é
bloqueada (`execucoes.salvar`) e falharia a verificação. As figuras não são
comparadas (o PNG depende da versão do Matplotlib e de metadados).

Grava `resultados/reprodutibilidade.csv`.
"""

import csv
import filecmp
import tempfile
from pathlib import Path

from experiments.refinamento.comum import execucoes

PASTA = Path(__file__).parent / "resultados"
ETAPA12 = Path(__file__).parents[1] / "convergencia" / "resultados"
ETAPA13 = Path(__file__).parents[1] / "desempenho" / "resultados"
ARQUIVOS12 = ("auditoria.csv", "tg_erros.csv", "tg_ordens_espaciais.csv", "tg_regressoes_espaciais.csv",
              "tg_temporal_autoconvergencia.csv", "tg_ordens_temporais.csv", "tg_regressoes_temporais.csv",
              "tg_temporal_tres_niveis.csv", "casos_diferencas.csv", "casos_ordens_aparentes.csv",
              "casos_regressoes.csv", "casos_escalares.csv", "casos_ordens_escalares.csv",
              "kelvin_helmholtz_resolucao.csv", "python_fortran_erros_ordens.csv", "convergencia.json",
              "tabelas_resultados.md")
ARQUIVOS13 = ("estatisticas.csv", "comparacao.csv", "escalabilidade.csv", "desempenho.json",
              "tabelas_desempenho.md")


def _bloquear_execucoes_novas():
    def recusar(identificador, *args, **kwargs):
        raise AssertionError(f"{identificador}: a verificação não pode executar simulações novas.")
    execucoes.salvar = recusar


def regenerar_etapa12(destino):
    from experiments.convergencia.analise import analisa_convergencia as ac

    original = ac.SAIDA
    ac.SAIDA = destino
    try:
        ac.main()
    finally:
        ac.SAIDA = original


def regenerar_etapa13(destino):
    from experiments.desempenho.analise import analisa_desempenho as ad
    from experiments.desempenho.comum import protocolo as pr

    original = pr.RESULTADOS
    pr.RESULTADOS = destino
    try:
        ad.main()
    finally:
        pr.RESULTADOS = original


def comparar(etapa, nomes, gerado, gravado):
    linhas = []
    for nome in nomes:
        novo, antigo = gerado / nome, gravado / nome
        existe = novo.exists() and antigo.exists()
        linhas.append(dict(etapa=etapa, arquivo=str(antigo.relative_to(Path(__file__).parents[2])).replace("\\", "/"),
                           regenerado=novo.exists(), identico=existe and filecmp.cmp(novo, antigo, shallow=False)))
    return linhas


def main():
    _bloquear_execucoes_novas()
    linhas = []
    with tempfile.TemporaryDirectory(prefix="reproducao_") as pasta:
        pasta = Path(pasta)
        for etapa, nomes, gravado, regenerar in ((12, ARQUIVOS12, ETAPA12, regenerar_etapa12),
                                                 (13, ARQUIVOS13, ETAPA13, regenerar_etapa13)):
            destino = pasta / f"etapa{etapa}"
            destino.mkdir()
            regenerar(destino)
            linhas += comparar(etapa, nomes, destino, gravado)
    PASTA.mkdir(parents=True, exist_ok=True)
    with (PASTA / "reprodutibilidade.csv").open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(linhas[0]))
        escritor.writeheader()
        escritor.writerows(linhas)
    iguais = sum(l["identico"] for l in linhas)
    print(f"{iguais}/{len(linhas)} arquivos regenerados idênticos.")
    for l in linhas:
        if not l["identico"]:
            print(f"  diferente ou ausente: {l['arquivo']}")


if __name__ == "__main__":
    main()
