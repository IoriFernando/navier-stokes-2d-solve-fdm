"""Reexecuta os seis ensaios físicos com vorticidade e escalar passivo."""

from experiments.solver.comum.passive_scalar_common import CASES, ROOT, run_case


def main():
    for label in CASES:
        result = run_case(label)
        rows = result["records"]
        print(f"{label}: {result['n_steps']} passos; dt={result['dt']:.9g}; "
              f"CFL={max(r['cfl'] for r in rows):.6g}; "
              f"div={max(r['div_max'] for r in rows):.3g}; "
              f"deriva massa={max(abs(r['chi_mass_drift']) for r in rows):.3g}; "
              f"saída={ROOT / CASES[label][0]}", flush=True)


if __name__ == "__main__":
    main()
