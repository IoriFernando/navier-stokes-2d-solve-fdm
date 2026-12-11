"""Medição externa de um processo: tempo de parede, CPU e pico de memória (13.4-13.5).

O processo é lançado por `subprocess.Popen`; o tempo total é o intervalo de
`time.perf_counter` entre o lançamento e o fim de `wait()`. Depois do término,
e antes de o identificador do processo ser fechado, a API do Windows informa:
- PeakWorkingSetSize (GetProcessMemoryInfo): pico da memória residente;
- PeakPagefileUsage: pico da memória privada comprometida;
- PageFaultCount: número de falhas de página (usado no diagnóstico de 13.7);
- tempos de usuário e de núcleo (GetProcessTimes).
A consulta ocorre após o fim do processo; não há amostragem durante a execução,
de modo que a medição de memória não interfere no tempo.
"""

import ctypes
import os
import subprocess
import sys
import time
from ctypes import wintypes


class _PROCESS_MEMORY_COUNTERS(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]


def _contadores(handle):
    if sys.platform != "win32":
        raise OSError("A medição externa de memória foi implementada para o Windows.")
    contadores = _PROCESS_MEMORY_COUNTERS()
    contadores.cb = ctypes.sizeof(contadores)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]
    if not psapi.GetProcessMemoryInfo(wintypes.HANDLE(int(handle)), ctypes.byref(contadores),
                                      contadores.cb):
        raise ctypes.WinError(ctypes.get_last_error())
    tempos = [wintypes.FILETIME() for _ in range(4)]
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    if not kernel32.GetProcessTimes(wintypes.HANDLE(int(handle)), *(ctypes.byref(t) for t in tempos)):
        raise ctypes.WinError(ctypes.get_last_error())

    def segundos(t):  # FILETIME em unidades de 100 ns
        return ((t.dwHighDateTime << 32) | t.dwLowDateTime) * 1e-7

    return dict(pico_memoria_residente_bytes=int(contadores.PeakWorkingSetSize),
                pico_memoria_privada_bytes=int(contadores.PeakPagefileUsage),
                falhas_de_pagina=int(contadores.PageFaultCount),
                cpu_nucleo_s=segundos(tempos[2]), cpu_usuario_s=segundos(tempos[3]))


def executar(argumentos, ambiente, cwd, timeout=3600):
    """Executa o processo e devolve as medidas e a saída padrão.

    Falha se o código de saída for diferente de zero: uma execução sem sucesso
    não é uma medição válida.
    """
    env = dict(os.environ, **ambiente)
    inicio = time.perf_counter()
    processo = subprocess.Popen(argumentos, cwd=cwd, env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True)
    try:
        saida, erros = processo.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        processo.kill()
        processo.communicate()
        raise
    fim = time.perf_counter()
    medidas = _contadores(processo._handle)
    if processo.returncode != 0:
        raise RuntimeError(f"{argumentos[0]} terminou com código {processo.returncode}: "
                           f"{saida.strip()} {erros.strip()}")
    medidas["tempo_total_s"] = fim - inicio
    medidas["cpu_total_s"] = medidas["cpu_nucleo_s"] + medidas["cpu_usuario_s"]
    return medidas, saida


def valor(saida, chave):
    """Valor numérico de uma linha "chave valor" da saída padrão (None se ausente)."""
    for linha in saida.splitlines():
        partes = linha.split()
        if len(partes) == 2 and partes[0] == chave:
            return float(partes[1])
    return None
