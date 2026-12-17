"""Compara o erro de velocidade em Taylor–Green com Ferrari e Dumbser."""

import csv
import math

from experiments.convergencia.comum.metricas import ordem_local
from experiments.fortran.validacao.valida_taylor_green import SAIDA, executar_fortran

CSV = SAIDA / "comparacao_literatura.csv"
PERFIL = "release"
REYNOLDS = 10
TEMPO_FINAL = 0.1
# Células por direção, passos do projeto e erro L2 de u publicado na Tabela 1.
# Ferrari e Dumbser (2024), DOI 10.1007/s42967-024-00367-0.
CONFIGURACOES = (
    (50, 10, 8.8420e-3),
    (100, 20, 2.4232e-3),
    (200, 40, 6.5442e-4),
    (400, 80, 1.7394e-4),
)


def _medir(n, passos):
    caso = executar_fortran(PERFIL, "comparacao-literatura", n, REYNOLDS,
                            TEMPO_FINAL / passos, passos)
    tempo = caso["diagnosticos"][-1]["tempo"]
    if not math.isclose(tempo, TEMPO_FINAL, rel_tol=0.0, abs_tol=1e-12):
        raise ValueError(f"Tempo final inesperado para N={n}, passos={passos}: {tempo}.")
    erro = caso["final"]["erro"]["u"]
    if not math.isfinite(erro) or erro <= 0:
        raise ValueError(f"Erro L2 inválido para N={n}, passos={passos}: {erro}.")
    return caso["grid"]["dx"], erro, caso["resumo"]["div_norm"]


def comparar():
    """Retorna uma linha por malha com o erro nas duas resoluções temporais."""
    linhas = []
    for n, passos, erro_literatura in CONFIGURACOES:
        h, erro, divergencia = _medir(n, passos)
        _, erro_dt_meio, divergencia_dt_meio = _medir(n, 2 * passos)
        linha = dict(
            n=n, h=h, re=REYNOLDS, tempo_final=TEMPO_FINAL,
            passos=passos, dt=TEMPO_FINAL / passos,
            passos_dt_meio=2 * passos, dt_meio=TEMPO_FINAL / (2 * passos),
            erro_l2_fortran=erro, erro_l2_dt_meio=erro_dt_meio,
            variacao_relativa_dt=abs(erro_dt_meio - erro) / erro,
            divergencia_normalizada_max=divergencia,
            divergencia_normalizada_max_dt_meio=divergencia_dt_meio,
            erro_l2_literatura=erro_literatura,
            ordem_fortran=None, ordem_literatura=None,
        )
        if linhas:
            anterior = linhas[-1]
            linha["ordem_fortran"] = ordem_local(anterior["erro_l2_fortran"], erro,
                                                anterior["h"], h)
            linha["ordem_literatura"] = ordem_local(anterior["erro_l2_literatura"],
                                                   erro_literatura, anterior["h"], h)
        linhas.append(linha)
        print(f"{n} × {n}: erro L2 = {erro:.6e} · variação com δt/2 = "
              f"{linha['variacao_relativa_dt']:.4%}", flush=True)
    return linhas


def main():
    linhas = comparar()
    CSV.parent.mkdir(parents=True, exist_ok=True)
    with CSV.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=linhas[0], lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(linhas)
    print(f"{len(linhas)} malhas gravadas em {CSV.name}.")


if __name__ == "__main__":
    main()
