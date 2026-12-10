"""Testes da investigação da intensidade do dipolo do caso 3."""

import unittest

import numpy as np

from experiments.solver.analise import investiga_intensidade_dipolo_caso3 as study
from experiments.solver.simulacao import simula_vortex_dipole_caso3 as case3


class BookTimeStepTests(unittest.TestCase):
    def test_instantes_da_figura_sao_multiplos_inteiros_do_passo(self):
        # psi0 = 0,01: 1, 13 e 29 passos; psi0 = 0,1: 10, 130 e 290 passos.
        # Os rótulos têm cinco algarismos: erro de até 0,00005/dt passos.
        for psi0, expected in ((0.01, (1, 13, 29)), (0.1, (10, 130, 290))):
            dt = study.book_time_step(psi0)
            steps = [t / dt for t in study.FIGURE_TIMES]
            np.testing.assert_allclose(steps, expected, rtol=0, atol=0.00005 / dt)

    def test_passo_de_psi0_publicado(self):
        self.assertAlmostEqual(study.book_time_step(0.01), 0.070821778, delta=1e-9)


class DipoleInitialTests(unittest.TestCase):
    def test_psi0_publicado_reproduz_o_caso_3(self):
        _, _, _, u0, v0, _ = case3.prepare_case(32, 32)
        _, u, v = study.dipole_initial(case3.PSI0, 32)
        np.testing.assert_allclose(u, u0, rtol=0, atol=1e-15)
        np.testing.assert_allclose(v, v0, rtol=0, atol=1e-15)

    def test_hipotese_escala_linearmente_a_velocidade(self):
        _, u1, v1 = study.dipole_initial(0.01, 32)
        _, u2, v2 = study.dipole_initial(0.1, 32)
        np.testing.assert_allclose(u2, 10 * u1, rtol=0, atol=1e-14)
        np.testing.assert_allclose(v2, 10 * v1, rtol=0, atol=1e-14)


if __name__ == "__main__":
    unittest.main()
