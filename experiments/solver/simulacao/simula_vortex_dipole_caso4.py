"""Executa os dois ensaios completos da colisão frontal do caso 4."""

from experiments.solver.comum.passive_scalar_common import ROOT, CASES, run_case


def main():
    for label in ("caso4_001", "caso4_01"):
        result = run_case(label)
        rows = result["records"]
        print(f"{label}: {result['n_steps']} passos; CFL={max(r['cfl'] for r in rows):.6g}; "
              f"massa: deriva={max(abs(r['chi_mass_drift']) for r in rows):.3g}; "
              f"saída={ROOT / CASES[label][0]}")


if __name__ == "__main__":
    main()
