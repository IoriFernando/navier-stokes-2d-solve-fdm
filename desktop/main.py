"""Shell Windows para o aplicativo científico."""

import atexit
import json
import queue
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from backend.api import Api, probe_fortran
from backend.simulation_manager import SimulationManager
from backend.history_repository import HistoryRepository


def resource_path(relative):
    root = Path(sys._MEIPASS) if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
    return root / relative


def ensure_local_page(window):
    """Recarrega a interface se a primeira navegação falhou.

    O pywebview inicia o servidor HTTP local em uma thread e devolve o endereço sem
    aguardar o bind; se o WebView2 navegar antes, mostra a página de erro do Chromium.
    Aguarda o servidor responder (sem proxies do ambiente) e navega de novo.
    """
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for attempt in range(3):
        href = window.evaluate_js("location.href") or ""
        if not href.startswith("chrome-error"):
            return attempt
        for _ in range(40):
            try:
                opener.open(window.real_url, timeout=1).close()
                break
            except OSError:
                time.sleep(0.25)
        window.load_url(window.real_url)
    raise RuntimeError("A interface local não carregou após três tentativas.")


def main():
    # --dev: interface servida pelo Vite (sem npm run build); só no código-fonte.
    dev = "--dev" in sys.argv[1:]
    if dev:
        if getattr(sys, "frozen", False):
            raise SystemExit("--dev só está disponível ao executar pelo código-fonte.")
        sys.argv.remove("--dev")
    if len(sys.argv) == 3 and sys.argv[1] == "--python-solver":
        from backend.python_runner import run
        run(sys.argv[2])
        return
    if sys.argv[1:] == ["--probe-fortran"]:
        print(json.dumps(probe_fortran()))
        return
    if sys.argv[1:] == ["--probe-live"]:
        with tempfile.TemporaryDirectory(prefix="ns-sim-live-") as directory:
            manager = SimulationManager(runs_root=directory)
            run_id = manager.start(dict(n=16, re=10, dt=0.01, steps=5, stride=1))["id"]
            for _ in range(120):
                status = manager.status(run_id)
                if status["status"] != "running":
                    break
                time.sleep(0.1)
            else:
                manager.cancel(run_id)
                raise RuntimeError("Probe ao vivo excedeu o tempo limite.")
            if status["status"] != "completed" or status["frames"] != list(range(6)):
                raise RuntimeError(f"Probe ao vivo falhou: {status}")
            frame = manager.frame(run_id, 5)
            if frame["step"] != 5 or abs(frame["time"] - 0.05) > 1e-12:
                raise RuntimeError("Snapshot final inválido.")
        print(json.dumps({"status": "completed", "frames": 6}))
        return
    if sys.argv[1:] == ["--probe-compare-physical"]:
        with tempfile.TemporaryDirectory(prefix="ns-sim-compare-") as directory:
            from backend.comparison_manager import ComparisonManager
            manager = ComparisonManager(runs_root=directory)
            run_id = manager.start({"case": "caso3_001"})["id"]
            for _ in range(300):
                status = manager.status(run_id)
                if status["status"] != "running":
                    break
                time.sleep(0.1)
            else:
                manager.cancel(run_id)
                raise RuntimeError("Comparação física excedeu o tempo limite.")
            if status["status"] != "completed" or status["aligned_frames"] != [0, 1, 18, 40]:
                raise RuntimeError(f"Comparação física falhou: {status}")
            for field in ("u", "v", "p", "omega"):
                if not manager.frame(run_id, 40, field)["within_tolerance"]:
                    raise RuntimeError(f"Campo {field} fora da tolerância.")
        print(json.dumps({"status": "completed", "case": "caso3_001"}))
        return
    probe_gui = sys.argv[1:] in (["--probe-gui"], ["--probe-gui-live"], ["--probe-gui-compare"],
                                  ["--probe-gui-history"], ["--probe-gui-validations"], ["--probe-gui-home"],
                                  ["--probe-gui-presentation"])
    probe_gui_live = sys.argv[1:] == ["--probe-gui-live"]
    probe_gui_compare = sys.argv[1:] == ["--probe-gui-compare"]
    probe_gui_history = sys.argv[1:] == ["--probe-gui-history"]
    probe_gui_validations = sys.argv[1:] == ["--probe-gui-validations"]
    probe_gui_home = sys.argv[1:] == ["--probe-gui-home"]
    probe_gui_presentation = sys.argv[1:] == ["--probe-gui-presentation"]
    if len(sys.argv) > 1 and not probe_gui:
        raise SystemExit("uso: NS-Sim.exe [--dev] [--probe-fortran|--probe-live|--probe-compare-physical|--probe-gui|--probe-gui-live|--probe-gui-compare|--probe-gui-history|--probe-gui-validations|--probe-gui-home|--probe-gui-presentation]")

    import webview

    if dev:
        from dev_server import DEV_URL, start_vite, stop_vite
        atexit.register(stop_vite, start_vite())
        page = DEV_URL
    else:
        page = resource_path(Path("frontend") / "dist" / "index.html")
        if not page.is_file():
            raise FileNotFoundError(f"Frontend não compilado: {page}")
    outcome = queue.SimpleQueue()
    presentation_run = {}

    def startup():
        try:
            recovered = ensure_local_page(window)
        except Exception as error:
            if not probe_gui:
                raise
            outcome.put(error)
            window.destroy()
            return
        if probe_gui:
            check_window(recovered)

    def check_window(recovered):
        try:
            if recovered:
                print(json.dumps({"page_reloaded": recovered}), file=sys.stderr)
            title = window.evaluate_js("document.title")
            bridge = None
            for _ in range(40):
                bridge = window.evaluate_js('document.querySelector("[data-testid=bridge-status]")?.textContent')
                if bridge == "Ponte local conectada":
                    break
                time.sleep(0.25)
            if title != "NS-Sim" or bridge != "Ponte local conectada":
                # Diagnóstico da abertura: estado do documento, raiz React e recursos carregados.
                page_state = window.evaluate_js(
                    'JSON.stringify({ready: document.readyState, href: location.href, '
                    'root: document.getElementById("root")?.childElementCount, '
                    'pywebview: Boolean(window.pywebview), '
                    'resources: performance.getEntriesByType("resource").map(e => '
                    '[e.name.split("/").pop(), Math.round(e.duration), e.transferSize, e.responseStatus])})')
                raise RuntimeError(f"Shell ou ponte indisponível: {title!r}, {bridge!r}, {page_state}")
            if probe_gui_live:
                window.evaluate_js('document.querySelector("[data-page=simular]")?.click()')
                window.evaluate_js('Array.from(document.querySelectorAll(".sim-actions button")).find(b => b.textContent.includes("Prévia"))?.click()')
                for _ in range(40):
                    if window.evaluate_js('document.querySelector(".vorticity-plot .main-svg") !== null'):
                        break
                    time.sleep(0.25)
                else:
                    raise RuntimeError("Prévia de vorticidade não apareceu.")
                window.evaluate_js('Array.from(document.querySelectorAll(".sim-actions button")).find(b => b.textContent.includes("Executar"))?.click()')
                for _ in range(80):
                    state = window.evaluate_js('document.querySelector(".slim-card")?.textContent')
                    if state and "Concluída" in state:
                        break
                    time.sleep(0.25)
                else:
                    raise RuntimeError(f"Execução não concluiu na interface: {state!r}")
                heading = window.evaluate_js('document.querySelector(".viewer-card .section-heading")?.textContent')
                if not heading or "Passo 100" not in heading:
                    raise RuntimeError(f"Campo final não apareceu: {heading!r}")
            if probe_gui_compare:
                window.evaluate_js('document.querySelector("[data-page=simular]")?.click()')
                window.evaluate_js('Array.from(document.querySelectorAll("[role=tab]")).find(b => b.textContent.includes("Python"))?.click()')
                for _ in range(40):
                    if window.evaluate_js('document.querySelector("[data-testid=compare-start]")?.disabled === false'):
                        break
                    time.sleep(0.25)
                else:
                    raise RuntimeError("Casos de comparação não foram carregados.")
                window.evaluate_js('document.querySelector("[data-testid=compare-start]")?.click()')
                for _ in range(80):
                    result = window.evaluate_js('document.querySelector(".compare-metrics")?.textContent')
                    if result and "Dentro do limite" in result:
                        break
                    time.sleep(0.25)
                else:
                    raise RuntimeError(f"Comparação não apareceu: {result!r}")
                charts = window.evaluate_js('Array.from(document.querySelectorAll(".compare-grid .vorticity-plot")).filter(e => e.querySelector(".main-svg")).length')
                if charts != 3:
                    raise RuntimeError(f"Mapas de comparação incompletos: {charts}")
                for _ in range(80):
                    state = window.evaluate_js('document.querySelector(".compare-controls > span:not(.mode-badge)")?.textContent')
                    heading = window.evaluate_js('document.querySelector(".compare-metrics h2")?.textContent')
                    if state and "Python: completed" in state and "Fortran: completed" in state and heading and "Passo 100" in heading:
                        break
                    time.sleep(0.25)
                else:
                    raise RuntimeError(f"Comparação final não apareceu: {state!r}, {heading!r}")
                window.evaluate_js('const field = document.querySelector(".compare-controls select"); field.value = "p"; field.dispatchEvent(new Event("change", {bubbles: true}))')
                for _ in range(40):
                    pressure = window.evaluate_js('document.querySelector(".compare-metrics")?.textContent')
                    if pressure and "pressão com referência de média zero" in pressure:
                        break
                    time.sleep(0.25)
                else:
                    raise RuntimeError(f"Seletor de pressão não atualizou: {pressure!r}")
            if probe_gui_history:
                window.evaluate_js('document.querySelector("[data-page=historico]")?.click()')
                for _ in range(40):
                    if window.evaluate_js('document.querySelector(".history-item") !== null'):
                        break
                    time.sleep(0.25)
                else:
                    raise RuntimeError("Execução salva não apareceu no histórico.")
                window.evaluate_js('document.querySelector(".history-item")?.click()')
                for _ in range(40):
                    if window.evaluate_js('document.querySelector(".history-chart .vorticity-plot .main-svg") !== null'):
                        break
                    time.sleep(0.25)
                else:
                    raise RuntimeError("Replay salvo não apareceu.")
                window.evaluate_js('Array.from(document.querySelectorAll(".history-controls button")).find(b => b.textContent.includes("Reproduzir"))?.click()')
                for _ in range(35):
                    label = window.evaluate_js('document.querySelector(".history-chart .vorticity-plot")?.getAttribute("aria-label")')
                    if label and "passo 5" in label:
                        break
                    time.sleep(0.25)
                else:
                    raise RuntimeError(f"Playback não alcançou o último frame: {label!r}")
                window.evaluate_js('const slider = document.querySelector(".history-slider input"); Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value").set.call(slider, "0"); slider.dispatchEvent(new Event("input", {bubbles: true}))')
                for _ in range(40):
                    label = window.evaluate_js('document.querySelector(".history-chart .vorticity-plot")?.getAttribute("aria-label")')
                    if label and "passo 0" in label:
                        break
                    time.sleep(0.25)
                else:
                    raise RuntimeError(f"Scrub não retornou ao primeiro frame: {label!r}")
                window.evaluate_js('document.querySelector(".history-detail .sim-actions .button.secondary")?.click()')
                for _ in range(40):
                    exported = window.evaluate_js('document.querySelector(".history-message")?.textContent')
                    if exported and "Exportado:" in exported:
                        break
                    time.sleep(0.25)
                else:
                    raise RuntimeError("Exportação do histórico não concluiu.")
                window.evaluate_js('window.confirm = () => true; document.querySelector(".history-detail .button.danger")?.click()')
                for _ in range(40):
                    empty = window.evaluate_js('document.querySelector(".history-list")?.textContent')
                    if empty and "Histórico vazio" in empty and not window.evaluate_js('document.querySelector(".history-item") !== null'):
                        break
                    time.sleep(0.25)
                else:
                    raise RuntimeError("Exclusão confirmada não atualizou o histórico.")
            if probe_gui_validations:
                window.evaluate_js('document.querySelector("[data-page=validacoes]")?.click()')
                for _ in range(40):
                    count = window.evaluate_js('document.querySelectorAll(".validation-item").length')
                    if count >= 8:
                        break
                    time.sleep(0.25)
                else:
                    raise RuntimeError(f"Catálogo de validações incompleto: {count}")
                window.evaluate_js('document.querySelector(".validation-item")?.click()')
                for _ in range(40):
                    title = window.evaluate_js('document.querySelector(".validation-detail h2")?.textContent')
                    if title:
                        break
                    time.sleep(0.25)
                else:
                    raise RuntimeError("Ficha de validação não abriu.")
                status = window.evaluate_js('document.querySelector(".validation-detail .section-heading span")?.textContent')
                if status != "Verificado":
                    raise RuntimeError(f"Status da ficha inesperado: {status!r}")
                window.evaluate_js('document.querySelector(".validation-detail .button.secondary")?.click()')
                for _ in range(40):
                    exported = window.evaluate_js('document.querySelector(".validation-detail .history-message")?.textContent')
                    if exported and "Exportado:" in exported:
                        break
                    time.sleep(0.25)
                else:
                    raise RuntimeError("Exportação da ficha não concluiu.")
            if probe_gui_home:
                home = window.evaluate_js('document.querySelector(".home-title")?.textContent')
                flow = window.evaluate_js('document.querySelectorAll(".flow-step").length')
                panel = window.evaluate_js('document.querySelector(".context-panel") !== null')
                if not home or flow != 5 or panel:
                    raise RuntimeError(f"Início incompleto: {home!r}, fluxo={flow}, painel={panel}")
                for _ in range(40):
                    thumbs = window.evaluate_js('Array.from(document.querySelectorAll(".case-gif")).filter(i => i.complete && i.naturalWidth > 0).length')
                    if thumbs == 3:
                        break
                    time.sleep(0.25)
                else:
                    raise RuntimeError(f"GIFs registrados não carregaram: {thumbs}")
                # "Carregar Caso" de Kelvin–Helmholtz abre a comparação com o caso já selecionado.
                window.evaluate_js('Array.from(document.querySelectorAll(".case-card")).find(c => c.textContent.includes("Kelvin"))?.querySelector(".case-load")?.click()')
                for _ in range(40):
                    selected = window.evaluate_js('document.querySelector("[data-testid=compare-start]")?.closest(".sim-form")?.querySelector("select")?.value')
                    tab = window.evaluate_js('document.querySelector("[role=tab][aria-selected=true]")?.textContent')
                    if selected == "caso1" and tab and "Python" in tab:
                        break
                    time.sleep(0.25)
                else:
                    raise RuntimeError(f"Carregar Caso não abriu a comparação: {selected!r}, {tab!r}")
                window.evaluate_js('document.querySelector("[data-page=sobre]")?.click()')
                for _ in range(40):
                    about = window.evaluate_js('document.querySelector(".about-card h2")?.textContent')
                    versions = window.evaluate_js('document.querySelectorAll(".version-grid div").length')
                    if about and versions >= 5:
                        break
                    time.sleep(0.25)
                else:
                    raise RuntimeError("Sobre não carregou o ambiente e a integridade.")
            if probe_gui_presentation:
                # Ensaio de demonstração: executa ao vivo, alterna o modo durante o laço e navega no tempo.
                def wait_for(expression, expected, attempts=120):
                    value = None
                    for _ in range(attempts):
                        value = window.evaluate_js(expression)
                        if expected(value):
                            return value
                        time.sleep(0.25)
                    raise RuntimeError(f"Condição não atingida: {expression} -> {value!r}")

                def wait_fullscreen(expected):
                    for _ in range(40):
                        if api._fullscreen == expected:
                            return
                        time.sleep(0.25)
                    note = window.evaluate_js('document.querySelector(".presentation-note")?.textContent ?? ""')
                    raise RuntimeError(f"Tela cheia não ficou em {expected}: {note!r}")

                def set_value(selector, value, event):
                    window.evaluate_js(
                        f'const e = document.querySelector("{selector}"); '
                        f'Object.getOwnPropertyDescriptor(Object.getPrototypeOf(e), "value").set.call(e, "{value}"); '
                        f'e.dispatchEvent(new Event("{event}", {{bubbles: true}}))')

                window.evaluate_js('document.querySelector("[data-page=simular]")?.click()')
                set_value(".sim-inputs label:nth-child(1) select", 64, "change")
                set_value(".sim-inputs label:nth-child(4) input", 500, "input")
                set_value(".sim-inputs label:nth-child(5) input", 25, "input")
                window.evaluate_js('Array.from(document.querySelectorAll(".sim-actions button")).find(b => b.textContent.includes("Executar"))?.click()')
                wait_for('document.querySelector(".slim-card")?.textContent', lambda v: v and "Em execução" in v)
                window.evaluate_js('document.querySelector("[data-testid=presentation-enter]")?.click()')
                wait_for('document.querySelector("[data-testid=presentation-layout]") !== null', bool, 40)
                wait_fullscreen(True)
                hidden = window.evaluate_js('document.querySelector(".sidebar") === null && document.querySelector(".context-panel") === null')
                if not hidden:
                    raise RuntimeError("Moldura continua visível no modo apresentação.")
                live_seen = wait_for('document.querySelector(".viewer-card [data-testid=view-mode]")?.textContent + " | " + document.querySelector(".slim-card")?.textContent',
                                     lambda v: v and ("Ao vivo" in v or "Concluída" in v)).startswith("Ao vivo")
                if not live_seen:
                    raise RuntimeError("Execução em andamento não foi identificada como ao vivo.")
                state = wait_for('document.querySelector(".slim-card")?.textContent', lambda v: v and "Concluída" in v, 400)
                if "500 / 500" not in state:
                    raise RuntimeError(f"Execução não chegou ao passo final: {state!r}")
                run_id = window.evaluate_js('document.querySelector(".run-id")?.textContent').removeprefix("ID: ")
                # O campo final com modo apresentação deve coincidir com uma execução sem interface.
                reference = SimulationManager(runs_root=Path(profile) / "reference")
                reference_id = reference.start(dict(n=64, re=10, dt=0.01, steps=500, stride=25))["id"]
                for _ in range(600):
                    if reference.status(reference_id)["status"] == "completed":
                        break
                    time.sleep(.1)
                else:
                    reference.cancel(reference_id)
                    raise RuntimeError("Execução de referência não concluiu.")
                gui_frames = api.simulations.status(run_id)["frames"]
                same_steps = gui_frames == reference.status(reference_id)["frames"]
                same_field = api.simulations.frame(run_id, 500)["z"] == reference.frame(reference_id, 500)["z"]
                presentation_run.update(live_badge_seen=live_seen, frames=len(gui_frames),
                                        same_snapshot_steps=same_steps, final_omega_identical=same_field)
                if not (same_steps and same_field):
                    raise RuntimeError(f"Execução com modo apresentação difere da referência: {presentation_run}")
                wait_for('document.querySelector(".viewer-card .section-heading > span")?.textContent', lambda v: v and "Passo 500" in v)
                mode = window.evaluate_js('document.querySelector(".viewer-card [data-testid=view-mode]")?.textContent')
                if mode != "Reprodução":
                    raise RuntimeError(f"Execução concluída não identificada como reprodução: {mode!r}")
                set_value(".viewer-card .time-navigator input", 0, "input")
                wait_for('document.querySelector(".viewer-card .section-heading > span")?.textContent', lambda v: v and "Passo 0 " in v)
                window.evaluate_js('window.dispatchEvent(new KeyboardEvent("keydown", {key: "Escape"}))')
                wait_for('document.querySelector(".sidebar") !== null && document.querySelector("[data-testid=presentation-layout]") === null', bool, 40)
                wait_fullscreen(False)
                window.evaluate_js('document.querySelector("[data-testid=presentation-enter]")?.click()')
                wait_for('document.querySelector("[data-testid=presentation-layout]") !== null', bool, 40)
                window.evaluate_js('document.querySelector("[data-testid=presentation-exit]")?.click()')
                wait_for('document.querySelector(".sidebar") !== null', bool, 40)
                wait_fullscreen(False)
                kept = window.evaluate_js('document.querySelector(".viewer-card .section-heading > span")?.textContent')
                if not kept or "Passo 0 " not in kept:
                    raise RuntimeError(f"Estado da visualização perdido ao sair: {kept!r}")
            outcome.put(True)
        except Exception as error:
            outcome.put(error)
        finally:
            window.destroy()

    with tempfile.TemporaryDirectory(prefix="ns-sim-webview-", ignore_cleanup_errors=True) as profile:
        api = Api()
        if probe_gui_live or probe_gui_presentation:
            api.simulations.runs_root = Path(profile) / "runs"
        if probe_gui_compare:
            api.comparisons.root = Path(profile) / "runs"
            api.comparisons.fortran.runs_root = Path(profile) / "runs"
        if probe_gui_history:
            runs_root = Path(profile) / "runs"
            seed = SimulationManager(runs_root=runs_root)
            seed_id = seed.start(dict(n=16, re=10, dt=0.01, steps=5, stride=1))["id"]
            for _ in range(120):
                if seed.status(seed_id)["status"] == "completed":
                    break
                time.sleep(.1)
            else:
                seed.cancel(seed_id)
                raise RuntimeError("Execução de teste para histórico não concluiu.")
            api.history = HistoryRepository(runs_root, Path(profile) / "exports")
        window = webview.create_window("NS-Sim", str(page), js_api=api, width=1100, height=720,
                                       min_size=(800, 560), background_color="#101620")
        webview.start(startup, gui="edgechromium",
                      private_mode=True, storage_path=profile)
        for run_id in list(api.simulations.runs):
            api.simulations.cancel(run_id)
        for run_id in list(api.comparisons.runs):
            api.comparisons.cancel(run_id)
    if probe_gui:
        result = outcome.get_nowait()
        if presentation_run:
            print(json.dumps(presentation_run))
        if result is not True:
            raise result


if __name__ == "__main__":
    main()
