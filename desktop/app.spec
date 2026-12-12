"""Build onedir do NS-Sim (Marco 1; release offline no Marco 9)."""

import shutil
import json
from pathlib import Path


root = Path(SPECPATH).resolve().parent
desktop = root / "desktop"
binary = root / "build" / "release" / "run_case.exe"
component = root / "build" / "release" / "run_component.exe"
compiler = shutil.which("gfortran")
if not binary.is_file() or not component.is_file() or compiler is None:
    raise RuntimeError("Compile run_case e run_component em build/release e disponibilize gfortran no PATH.")
runtime = Path(compiler).parent
dll_names = ("libgfortran-5.dll", "libquadmath-0.dll", "libgcc_s_seh-1.dll", "libwinpthread-1.dll")
binaries = [(str(binary), "bin"), (str(component), "bin")]
for name in dll_names:
    dll = runtime / name
    if not dll.is_file():
        raise FileNotFoundError(dll)
    binaries.append((str(dll), "bin"))

case_configs = (
    "caso1_kelvin_helmholtz/configuracao.json",
    "caso3_dipolo/configuracao_psi001.json",
    "caso4_colisao/configuracao_psi001.json",
)
datas = [(str(desktop / "frontend" / "dist"), "frontend/dist")]
datas.append((str(desktop / "frontend" / "package.json"), "desktop/frontend"))
for relative in case_configs:
    folder, _ = relative.split("/", 1)
    datas.append((str(root / "experiments" / "solver" / "resultados" / relative),
                  f"experiments/solver/resultados/{folder}"))
datas.append((str(root / "experiments" / "fortran" / "resultados" / "calibracao_trajetoria" / "calibracao_trajetoria.json"),
              "experiments/fortran/resultados/calibracao_trajetoria"))
manifest_path = desktop / "validation_manifest.json"
datas.append((str(manifest_path), "desktop"))
for item in json.loads(manifest_path.read_text(encoding="utf-8"))["validations"]:
    for relative in item["artifacts"]:
        artifact = root / relative
        if artifact.is_file():
            datas.append((str(artifact), relative.replace("/", "\\").rsplit("\\", 1)[0]))

analysis = Analysis(
    [str(desktop / "main.py")], pathex=[str(root), str(desktop)],
    binaries=binaries, datas=datas,
    hiddenimports=[], hookspath=[], hooksconfig={}, runtime_hooks=[], excludes=[], noarchive=False,
)
pyz = PYZ(analysis.pure)
exe = EXE(pyz, analysis.scripts, [], exclude_binaries=True, name="NS-Sim",
          debug=False, bootloader_ignore_signals=False, strip=False, upx=False, console=False)
coll = COLLECT(exe, analysis.binaries, analysis.zipfiles, analysis.datas,
               strip=False, upx=False, name="NS-Sim")

# Instruções e avisos de terceiros na raiz do pacote, visíveis ao usuário final.
for name in ("LEIAME.md", "LICENCAS-TERCEIROS.md"):
    shutil.copy2(desktop / name, Path(DISTPATH) / "NS-Sim" / name)
