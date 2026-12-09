"""Integração do escalar após o solver sem realimentação hidrodinâmica."""

import unittest

import numpy as np

from experiments.solver.comum import kelvin_helmholtz_common as kh
from experiments.solver.comum import passive_scalar_common as full
from experiments.solver.simulacao import simula_kelvin_helmholtz_caso1 as case1
from experiments.solver.simulacao import simula_vortex_dipole_caso3 as case3


class PassiveScalarIntegrationTests(unittest.TestCase):
    def test_hidrodinamica_identica_no_caso_kh(self):
        complete = full.simulate_case("caso1", nx=32, ny=32)
        reference = kh.simulate_case(case1.CONFIG, nx=32, ny=32,
                                     steps_per_interval=complete["per_interval"])
        for time in complete["snapshots"]:
            for field in ("u", "v", "p", "omega"):
                np.testing.assert_array_equal(complete["snapshots"][time][field],
                                              reference["snapshots"][time][field])

    def test_hidrodinamica_identica_no_caso_dipolo(self):
        complete = full.simulate_case("caso3_01", nx=32, ny=32)
        reference = case3.simulate_case(nx=32, ny=32, n_steps=complete["n_steps"], psi0=0.1)
        for time in complete["snapshots"]:
            for field in ("u", "v", "p", "omega"):
                np.testing.assert_array_equal(complete["snapshots"][time][field],
                                              reference["snapshots"][time][field])

    def test_massa_e_tempos_dos_seis_casos(self):
        for label in full.CASES:
            with self.subTest(label=label):
                result = full.simulate_case(label, nx=32, ny=32)
                self.assertEqual(len(result["snapshots"]), 4)
                self.assertLess(max(abs(row["chi_mass_drift"]) for row in result["records"]),
                                1e-12)
                self.assertLess(max(row["div_max"] for row in result["records"]), 1e-10)
                self.assertTrue(all(np.isfinite(item["chi"]).all()
                                    for item in result["snapshots"].values()))


if __name__ == "__main__":
    unittest.main()
