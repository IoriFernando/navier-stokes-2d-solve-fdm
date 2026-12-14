"""Servidor de desenvolvimento do Vite para abrir a interface sem compilar (opção --dev).

A janela do pywebview carrega o endereço do Vite em vez de frontend/dist; a ponte
js_api é injetada em qualquer página da janela, e o Vite recarrega o React ao salvar.
"""

import hashlib
import shutil
import subprocess
import time
import urllib.request
from pathlib import Path

DEV_URL = "http://127.0.0.1:5173/"
CHECKOUT_URL = f"{DEV_URL}__ns_sim_checkout"
FRONTEND = Path(__file__).resolve().parent / "frontend"
PORTABLE_NODE = FRONTEND.parents[1] / "build" / "tools" / "node-v26.13.0-win-x64" / "node.exe"


def node_executable():
    """Node do PATH ou, na falta dele, o Node portátil usado nos marcos."""
    found = shutil.which("node")
    if found:
        return found
    if PORTABLE_NODE.is_file():
        return str(PORTABLE_NODE)
    raise FileNotFoundError(f"Node.js não encontrado no PATH nem em {PORTABLE_NODE}.")


def responding(url=DEV_URL, expected=None):
    # Sem proxies do ambiente: o servidor é local.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(url, timeout=1) as response:
            return expected is None or (
                response.geturl() == url and response.read(len(expected) + 1) == expected
            )
    except OSError:
        return False


def start_vite(timeout=60):
    """Inicia o Vite ou reaproveita a instância deste checkout."""
    # Mesmo formato de caminho usado no vite.config.ts no Windows.
    root = FRONTEND.as_posix().lower().encode("utf-8")
    checkout = hashlib.sha256(root).hexdigest().encode("ascii")
    if responding(CHECKOUT_URL, checkout):
        return None
    if responding():
        raise RuntimeError(
            "A porta 5173 está em uso por outro servidor. Feche-o e execute novamente com --dev."
        )
    vite = FRONTEND / "node_modules" / "vite" / "bin" / "vite.js"
    if not vite.is_file():
        raise FileNotFoundError("Dependências do frontend ausentes: execute npm install em desktop/frontend.")
    process = subprocess.Popen([node_executable(), str(vite), "--host", "127.0.0.1",
                                "--port", "5173", "--strictPort"], cwd=FRONTEND)
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"O Vite encerrou com código {process.returncode}.")
        if responding(CHECKOUT_URL, checkout):
            return process
        time.sleep(0.25)
    stop_vite(process)
    raise TimeoutError(f"O Vite não respondeu em {timeout} s.")


def stop_vite(process):
    if process is not None and process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
