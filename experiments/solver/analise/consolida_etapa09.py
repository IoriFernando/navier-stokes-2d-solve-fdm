"""Audita os dados já calculados da etapa 9 e gera as quatro figuras do livro.

Nenhuma simulação é repetida: o script lê configuracao*.json, diagnosticos*.csv
e campos*.npz de cada pasta de caso. Uso, com a página 283 do capítulo 12
renderizada a 200 dpi (opcional, para medir a Figura 12.8):

    python -m experiments.solver.analise.consolida_etapa09 [p283-200dpi.png]
"""

import csv
import hashlib
import json
import sys
from io import BytesIO
from math import log
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from PIL import Image

from experiments.solver.comum.passive_scalar_common import BOOK_FIGURES, CASES, ROOT, plot_book_figure
from src.python.grid import create_grid
from src.python.operators import vorticity


OUTPUT = ROOT / "consolidacao_etapa09"
VALIDATION = OUTPUT / "validacao_escalar_passivo.json"
TAYLOR_GREEN = Path(__file__).parents[1] / "registros" / "resultado-validacao-taylor-green.csv"
VISUAL_ARCHIVE = ROOT / "resultados_anteriores_etapa09.zip"
ARCHIVED_CASES = {
    "caso1": "kelvin_helmholtz_caso1_completo",
    "caso2": "kelvin_helmholtz_caso2_completo",
    "caso3_001": "vortex_dipole_caso3_completo",
    "caso3_01": "vortex_dipole_caso3_psi01_completo",
    "caso4_001": "vortex_dipole_caso4_completo",
    "caso4_01": "vortex_dipole_caso4_psi01_completo",
}
CFL_REFERENCE = {"caso1": 0.2, "caso2": 0.1}  # Demais configurações: 0,4.
DIV_LIMIT = MEAN_LIMIT = MASS_LIMIT = 1e-10
# Faixas verticais (pixels) dos painéis de vorticidade da p. 283 a 200 dpi.
FIGURE_12_8_PANELS = ((177, 498), (652, 974), (1127, 1450))


def read_diagnostics(path):
    """Lê a série numérica exportada pelo experimento."""
    with path.open(encoding="utf-8", newline="") as file:
        return [{key: (None if value == "" else float(value))
                 for key, value in row.items()} for row in csv.DictReader(file)]


def case_files(label):
    folder, _, _, suffix = CASES[label]
    path = ROOT / folder
    return (path / f"configuracao{suffix}.json", path / f"diagnosticos{suffix}.csv",
            path / f"campos{suffix}.npz")


def audit_case(label):
    """Confere integridade, tempos e critérios numéricos de uma configuração."""
    config_path, diagnostics_path, fields_path = case_files(label)
    config = json.loads(config_path.read_text(encoding="utf-8"))
    rows = read_diagnostics(diagnostics_path)
    nx, ny, count, dt = config["nx"], config["ny"], config["n_steps"], config["dt"]
    assert config["label"] == label and len(rows) == count + 1
    assert all(int(row["step"]) == i for i, row in enumerate(rows))
    assert all(np.isfinite(value) for row in rows for value in row.values() if value is not None)
    assert max(abs(row["time"] - i * dt) for i, row in enumerate(rows)) < 1e-12
    assert abs(rows[-1]["time"] - config["requested_times"][-1]) < 1e-12
    grid = create_grid(config["lx"], config["ly"], nx, ny)
    with np.load(fields_path) as data:
        assert np.array_equal(data["requested_times"], config["requested_times"])
        assert np.allclose(data["times"], config["effective_times"], rtol=0, atol=1e-12)
        for key in ("u", "v", "p", "omega", "chi"):
            assert data[key].shape == (4, nx, ny) and np.isfinite(data[key]).all()
        for i, (requested, effective) in enumerate(zip(data["requested_times"], data["times"])):
            assert abs(float(requested - effective)) <= dt / 2 + 1e-12
            step = int(round(float(effective / dt)))
            # Os campos salvos correspondem aos diagnósticos do mesmo passo.
            assert abs(float(data["chi"][i].sum() * grid["dx"] * grid["dy"])
                       - rows[step]["chi_mass"]) < 1e-12
            assert np.max(np.abs(vorticity(data["u"][i], data["v"][i], grid)
                                 - data["omega"][i])) < 1e-12
    cfl_reference = CFL_REFERENCE.get(label, 0.4)
    cfl_max = max(row["cfl"] for row in rows)
    div_max = max(row["div_max"] for row in rows)
    means_drift = max(abs(row[key] - rows[0][key]) for row in rows for key in ("u_mean", "v_mean"))
    mass_drift = max(abs(row["chi_mass_drift"]) for row in rows)
    numeric_ok = (div_max < DIV_LIMIT and means_drift < MEAN_LIMIT and mass_drift < MASS_LIMIT
                  and cfl_max <= cfl_reference * (1 + 1e-12))
    return dict(configuracao=label, pasta=config_path.parent.name, psi0=config["psi0"],
                lx=config["lx"], ly=config["ly"], nx=nx, ny=ny, re=config["re"], pe=config["pe"],
                cfl_referencia=cfl_reference, cfl_observado=cfl_max, dt=dt, passos=count,
                tempo_final=rows[-1]["time"], divergencia_maxima=div_max,
                deriva_medias_velocidade=means_drift, deriva_massa_escalar=mass_drift,
                energia_inicial=rows[0]["kinetic_energy"], energia_final=rows[-1]["kinetic_energy"],
                enstrofia_inicial=rows[0]["enstrophy"], enstrofia_final=rows[-1]["enstrophy"],
                escalar_minimo=min(row["chi_minimum"] for row in rows),
                escalar_maximo=max(row["chi_maximum"] for row in rows),
                escalar_abaixo_faixa_inicial=max(row["chi_below_initial"] for row in rows),
                escalar_acima_faixa_inicial=max(row["chi_above_initial"] for row in rows),
                validacao_numerica="aprovada" if numeric_ok else "reprovada")


def layer_vortices(omega, ly):
    """Conta cristas de vorticidade por camada de cisalhamento (máximos periódicos em x).

    Em cada x toma-se o extremo da camada (positiva em y > Ly/2, negativa abaixo)
    e contam-se os máximos locais acima do ponto médio entre vale e pico.
    """
    ny = omega.shape[1]
    upper = (np.arange(ny) + 0.5) * ly / ny > ly / 2
    counts = []
    for profile in (omega[:, upper].max(axis=1), (-omega[:, ~upper]).max(axis=1)):
        threshold = 0.5 * (profile.min() + profile.max())
        peaks = (profile > np.roll(profile, 1)) & (profile >= np.roll(profile, -1))
        counts.append(int(np.sum(peaks & (profile > threshold))))
    return counts


def physical_comparison(figure_12_8=None):
    """Reúne as métricas físicas calculadas, por figura do livro."""
    result = {}
    for label, wavelength in (("caso1", "lambda_x/Lx = 0,5"), ("caso2", "lambda_x/Lx = 0,25")):
        _, _, fields_path = case_files(label)
        with np.load(fields_path) as data:
            result[label] = dict(referencia=BOOK_FIGURES[label], comprimento_de_onda=wavelength,
                                 tempos=data["times"][1:].tolist(),
                                 vortices_por_camada=[layer_vortices(omega, 1.0)
                                                      for omega in data["omega"][1:]])
    for label in ("caso3_001", "caso3_01"):
        config_path, diagnostics_path, _ = case_files(label)
        config = json.loads(config_path.read_text(encoding="utf-8"))
        rows = read_diagnostics(diagnostics_path)
        steps = [int(round(t / config["dt"])) for t in config["effective_times"][1:]]
        result[label] = dict(tempos=[rows[s]["time"] for s in steps],
                             x_dipolo=[rows[s]["x_dipole"] for s in steps])
    intensity = json.loads((ROOT / "caso3_dipolo" / "investigacao_intensidade.json")
                           .read_text(encoding="utf-8"))
    result["figura_12_7"] = dict(tempos=[item["time"] for item in intensity["figure_12_7"]],
                                 x_dipolo=[item["x_dipole"] for item in intensity["figure_12_7"]])
    for label in ("caso4_001", "caso4_01"):
        config_path, diagnostics_path, _ = case_files(label)
        config = json.loads(config_path.read_text(encoding="utf-8"))
        rows = read_diagnostics(diagnostics_path)
        steps = [int(round(t / config["dt"])) for t in config["effective_times"][1:]]
        result[label] = dict(tempos=[rows[s]["time"] for s in steps], nucleos=[
            {key: (rows[s][f"x_{key}"], rows[s][f"y_{key}"])
             for key in ("positive_1", "positive_2", "negative_1", "negative_2")}
            for s in steps])
    if figure_12_8 is not None:
        result["figura_12_8"] = measure_figure_12_8(figure_12_8)
    return result


def measure_figure_12_8(png_path):
    """Centroides dos pixels saturados de cada núcleo, por quadrante do domínio."""
    image = np.asarray(Image.open(png_path).convert("RGB"), dtype=np.float64) / 255
    red, green, blue = image[..., 0], image[..., 1], image[..., 2]
    colored = np.abs(red - green) + np.abs(green - blue) > 0.15
    masks = {"positivo": (red > 0.55) & (green < 0.15) & (blue < 0.15),
             "negativo": (blue > 0.55) & (green < 0.15) & (red < 0.15)}
    width = image.shape[1]
    panels = []
    for time, (y0, y1) in zip((0.070822, 1.3456, 2.0538), FIGURE_12_8_PANELS):
        cols = np.flatnonzero(colored[y0:y1, :width // 2].any(axis=0))
        xa, xb = cols.min(), cols.max()
        cores = []
        for name, mask in masks.items():
            yy, xx = np.nonzero(mask[y0:y1, xa:xb + 1])
            x, y = xx / (xb - xa), 1 - yy / (y1 - 1 - y0)
            for right in (False, True):
                for top in (False, True):
                    chosen = ((x >= 0.5) == right) & ((y >= 0.5) == top)
                    if chosen.sum() > 50:
                        cores.append(dict(sinal=name, x=float(x[chosen].mean()),
                                          y=float(y[chosen].mean())))
        panels.append(dict(tempo=time, nucleos=cores))
    return panels


def convergence_rows(validation):
    """Erros medidos e ordens p = log(E_h / E_h2) / log 2, só para fator dois."""
    rows = []

    def add(test, quantity, resolution, error, reference, previous):
        order = None
        if previous is not None and abs(previous[0] / resolution - 2) < 1e-12:
            order = log(previous[1] / error) / log(2)
        rows.append(dict(ensaio=test, grandeza=quantity, resolucao=resolution,
                         erro=error, referencia=reference, ordem_observada=order))
        return resolution, error

    with TAYLOR_GREEN.open(encoding="utf-8", newline="") as file:
        tg = list(csv.DictReader(file))
    spatial = [row for row in tg if row["caso"] == "A" and row["erro_espacial_u"]]
    temporal = [row for row in tg if row["caso"] == "B" and row["erro_temporal_u"]]
    for quantity in ("u", "p", "omega"):
        previous = None
        for row in spatial:
            previous = add("Taylor–Green espacial (h)", quantity, 2 * np.pi / int(row["n"]),
                           float(row[f"erro_espacial_{quantity}"]), "solução analítica", previous)
    for quantity in ("u", "p"):
        previous = None
        for row in temporal:
            previous = add("Taylor–Green temporal (dt)", quantity, float(row["dt"]),
                           float(row[f"erro_temporal_{quantity}"]),
                           "solução numérica com passo fino", previous)
    previous = None
    for item in validation["spatial"]:
        previous = add("Escalar espacial (h)", "chi", 2.0 / item["nx"], item["l2"],
                       "solução analítica", previous)
    previous = None
    for item in validation["temporal"]:
        previous = add("Escalar temporal (dt)", "chi", item["dt"], item["l2_to_fine"],
                       "solução numérica com dt = 0,00025", previous)
    return rows


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def draw_book_figures():
    """Gera as quatro figuras de comparação na pasta da consolidação."""
    paths = []
    figure_dir = OUTPUT / "figuras"
    figure_dir.mkdir(parents=True, exist_ok=True)
    for label, filename in BOOK_FIGURES.items():
        config_path, _, fields_path = case_files(label)
        config = json.loads(config_path.read_text(encoding="utf-8"))
        grid = create_grid(config["lx"], config["ly"], config["nx"], config["ny"])
        with np.load(fields_path) as data:
            # O livro mostra os três instantes posteriores a t = 0.
            path = figure_dir / filename
            plot_book_figure(data["times"][1:], data["omega"][1:], data["chi"][1:], grid,
                             path)
        paths.append(path)
    for path in paths:
        with Image.open(path) as image:
            image.verify()
    return paths


def copy_four_snapshot_panels():
    """Disponibiliza os seis painéis preservados, sem recalcular os campos."""
    figure_dir = OUTPUT / "figuras"
    figure_dir.mkdir(parents=True, exist_ok=True)
    if not VISUAL_ARCHIVE.exists():
        # O arquivo anterior é opcional: sem ele, usam-se os painéis já extraídos.
        paths = [figure_dir / f"painel_4_instantes_{label}.png" for label in ARCHIVED_CASES]
        for path in paths:
            with Image.open(path) as image:
                image.verify()
        return paths
    paths = []
    with ZipFile(VISUAL_ARCHIVE) as archive:
        for label, folder in ARCHIVED_CASES.items():
            source = f"resultados/{folder}/figuras/painel_vorticidade_escalar.png"
            content = archive.read(source)
            path = figure_dir / f"painel_4_instantes_{label}.png"
            if path.exists():
                if path.read_bytes() != content:
                    raise AssertionError(f"Painel já existente diverge do arquivo: {path}")
            else:
                path.write_bytes(content)
            with Image.open(path) as image:
                image.verify()
            paths.append(path)
    return paths


def audit_visual_archive():
    """Confere CRC e abertura das figuras e animações preservadas, se existirem."""
    if not VISUAL_ARCHIVE.exists():
        return None
    with ZipFile(VISUAL_ARCHIVE) as archive:
        if archive.testzip() is not None:
            raise AssertionError("Arquivo de preservação com CRC inválido.")
        matched = 0
        for label, folder in ARCHIVED_CASES.items():
            for current, (stem, extension) in zip(case_files(label),
                                                   (("configuracao", ".json"),
                                                    ("diagnosticos", ".csv"),
                                                    ("campos", ".npz"))):
                original = archive.read(f"resultados/{folder}/{stem}{extension}")
                if hashlib.sha256(original).digest() != hashlib.sha256(current.read_bytes()).digest():
                    raise AssertionError(f"Dados atuais divergem do arquivo anterior: {label}, {stem}")
                matched += 1
        names = [name for name in archive.namelist() if "_completo/figuras/" in name]
        panels = [name for name in names if name.endswith("/painel_vorticidade_escalar.png")]
        gifs = [name for name in names if name.endswith(".gif") and "/evolucao_" in name]
        snapshots = [name for name in names if "/vorticidade_t" in name and name.endswith(".png")]
        assert (len(panels), len(gifs), len(snapshots)) == (6, 18, 24)
        frame_counts = []
        for name in panels + gifs + snapshots:
            with Image.open(BytesIO(archive.read(name))) as image:
                if name.endswith(".gif"):
                    frame_counts.append(image.n_frames)
                    image.seek(image.n_frames - 1)
                    image.load()
                else:
                    image.verify()
    assert set(frame_counts) == {41, 80}
    return dict(paineis_4_instantes=len(panels), gifs=len(gifs),
                snapshots_png_vorticidade=len(snapshots),
                quadros_por_gif=sorted(set(frame_counts)),
                arquivos_numericos_identicos=matched, arquivo=VISUAL_ARCHIVE.name)


def inventory_rows():
    """Lista por hash todos os arquivos das pastas de resultados."""
    rows = []
    for path in sorted(ROOT.rglob("*")):
        if path.is_file() and path.name != "inventario_evidencias.csv":
            rows.append(dict(arquivo=path.relative_to(ROOT).as_posix(), bytes=path.stat().st_size,
                             sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    return rows


def main(figure_12_8=None):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    cases = [audit_case(label) for label in CASES]
    convergence = convergence_rows(json.loads(VALIDATION.read_text(encoding="utf-8")))
    figures = draw_book_figures()
    visual_archive = audit_visual_archive()
    panels = copy_four_snapshot_panels()
    physical = physical_comparison(figure_12_8)
    write_csv(OUTPUT / "comparacao_casos.csv", cases)
    write_csv(OUTPUT / "convergencia.csv", convergence)
    summary = dict(
        configuracoes=len(cases),
        validacao_numerica=all(row["validacao_numerica"] == "aprovada" for row in cases),
        divergencia_maxima=max(row["divergencia_maxima"] for row in cases),
        deriva_medias_maxima=max(row["deriva_medias_velocidade"] for row in cases),
        deriva_massa_maxima=max(row["deriva_massa_escalar"] for row in cases),
        figuras=[path.relative_to(ROOT).as_posix() for path in figures],
        paineis_4_instantes=[path.relative_to(ROOT).as_posix() for path in panels],
        evidencias_visuais_arquivadas=visual_archive,
        comparacao_fisica=physical)
    (OUTPUT / "resumo_validacao.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_csv(OUTPUT / "inventario_evidencias.csv", inventory_rows())
    return summary, cases, convergence


if __name__ == "__main__":
    summary, cases, convergence = main(sys.argv[1] if len(sys.argv) > 1 else None)
    for row in cases:
        print(f"{row['configuracao']}: {row['validacao_numerica']}; CFL={row['cfl_observado']:.6g}; "
              f"div={row['divergencia_maxima']:.3g}; chi=[{row['escalar_minimo']:.6g}; "
              f"{row['escalar_maximo']:.6g}]")
    for row in convergence:
        if row["ordem_observada"] is not None:
            print(f"{row['ensaio']} {row['grandeza']} {row['resolucao']:.6g}: "
                  f"p={row['ordem_observada']:.4f}")
    print("Figuras:", ", ".join(summary["figuras"]))
