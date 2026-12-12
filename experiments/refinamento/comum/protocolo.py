"""Protocolo experimental do refinamento de malha (microetapa 11.2).

Fixa, antes das execuções, as malhas, os passos de tempo, os casos e o perfil
de compilação. Não há cálculo numérico aqui: só parâmetros e a identificação
reproduzível de cada execução.

Malhas: N = 16, 32, 64, 128 e 256 células independentes por direção. Em uma
malha periódica escalonada, N também é o número de pontos da malha primária
por direção e a dimensão dos arrays de u, v, p, omega e chi (sem ponto
repetido na fronteira). No Kelvin–Helmholtz (domínio 2 x 1), Nx = Ny = N
preserva a razão dx = 2 dy das etapas 9 e 10.
"""

import subprocess

from experiments.fortran.comum import ponte

MALHAS = (16, 32, 64, 128, 256)
PERFIL = "release"

# Taylor–Green (protocolo A da etapa 9 estendido a 256^2). Até 128^2, dt = 1/160,
# o mesmo da etapa 9, para reproduzir os erros já registrados. Em 256^2, dt é
# dividido por dois para manter o CFL advectivo de 128^2 (cerca de 0,255). Cada
# malha também é integrada com dt/2 e dt/4, para a pressão alinhada no tempo
# 2 p(dt/2) - p(dt) e para a fração temporal < 1 % da etapa 9.
TG_RE = 10.0
TG_TEMPO_FINAL = 1.0
TG_PASSOS_BASE = {16: 160, 32: 160, 64: 160, 128: 160, 256: 320}
TG_FATORES_DT = (1, 2, 4)

# Casos físicos selecionados (seção 4 do registro 11.2). O passo é o mesmo em
# todas as malhas de um caso: o da política CFL da etapa 9 aplicada à malha
# mais fina admitida. Assim o erro temporal é comum às malhas e as diferenças
# entre malhas medem a discretização espacial. "argumento_64" é o argumento de
# `time_schedule` usado na etapa 9 (passos por intervalo no KH; passos totais
# no dipolo).
#
# No Kelvin–Helmholtz, a etapa 9 (kh.prepare_case) e o run_case exigem
# divergência inicial projetada < 1e-12 em valor absoluto. Esse resíduo de
# arredondamento cresce como 1/h. O Python o atinge a partir de 128^2
# (1,40e-12) e o Fortran em 256^2; o limite não é alterado nesta etapa. Assim,
# o KH usa 16 a 128 no Fortran e 16 a 64 no Python, com o passo decidido em 128^2.
#
# O dipolo começa em 32^2: `vortex_dipole_scalar` define a faixa inicial de chi
# por 21 colunas da malha e recusa nx < 21. Como a largura física da faixa é
# 21 dx, chi(t = 0) muda com a malha; por isso chi do dipolo é comparado só
# entre linguagens e na conservação de massa, não entre malhas
# (CAMPOS_ENTRE_MALHAS).
CASOS_FISICOS = {
    "caso1": dict(argumento_64=60, cfl_alvo=0.2, malhas=(16, 32, 64, 128), malhas_python=(16, 32, 64)),
    "caso3_01": dict(argumento_64=400, cfl_alvo=0.4, malhas=(32, 64, 128, 256),
                     malhas_python=(32, 64, 128, 256)),
}
CAMPOS_ENTRE_MALHAS = {"caso1": ("u", "v", "p", "omega", "chi"),
                       "caso3_01": ("u", "v", "p", "omega")}
TENTATIVAS_CFL = 8


def argumento_inicial(label, minimo):
    """Argumento de `time_schedule` na malha mais fina do caso: o de 64^2 escalado
    pela razão de refinamento, nunca abaixo do mínimo do CFL inicial."""
    caso = CASOS_FISICOS[label]
    return max(caso["argumento_64"] * max(caso["malhas"]) // 64, minimo)


def identificador(*partes):
    """Identificador de uma execução, usado também como nome de arquivo."""
    return "_".join(str(parte) for parte in partes)


def versao_codigo():
    """Commit atual e arquivos do núcleo alterados em relação a ele."""
    def git(*argumentos):
        return subprocess.run(["git", *argumentos], cwd=ponte.ROOT, capture_output=True,
                              text=True, check=True).stdout.strip()
    alterados = [linha.split(maxsplit=1)[1] for linha in git("status", "--porcelain", "--", "src").splitlines()]
    return dict(commit=git("rev-parse", "--short", "HEAD"), src_alterados=alterados)
