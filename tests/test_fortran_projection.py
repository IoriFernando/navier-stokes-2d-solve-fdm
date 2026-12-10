"""Equivalência do projeção: Python × Fortran (microetapa 10.9).

Os testes de execução exigem build/debug e build/release com run_component. Sem
eles, são ignorados: um teste ignorado não valida a implementação Fortran.
"""

import unittest

import numpy as np

from experiments.fortran.comum import ponte
from experiments.fortran.validacao import valida_projecao as vc


class InfraestruturaTests(unittest.TestCase):
    def test_casos_da_microetapa_7_5_e_dos_casos_fisicos(self):
        nomes = [caso[0] for caso in vc.casos()]
        self.assertEqual(len(nomes), 15)
        self.assertIn("T11 M07 anisotropico_xy", nomes)
        self.assertIn("KH aleatorio", nomes)

    def test_escala_de_campo_quase_nulo_vem_da_entrada(self):
        grid = vc.create_grid(1.0, 1.0, 4, 4)
        entradas = (np.full((4, 4), 2.0), np.zeros((4, 4)), np.zeros((4, 4)))
        saidas = (np.zeros((4, 4)),) * 4
        escalas = vc._escalas(saidas, entradas, grid, 0.1)
        self.assertEqual(escalas[0], 2.0)
        self.assertAlmostEqual(escalas[3], 0.1 * 2.0 * 0.25)


class ExecucaoFortranTests(unittest.TestCase):
    def _verificar(self, perfil):
        if not ponte.executavel("run_component", perfil).exists():
            self.skipTest(f"build/{perfil} sem run_component: compile o perfil {perfil}. "
                          "Teste ignorado não valida o Fortran.")
        linhas = vc.executar((perfil,))
        reprovadas = [linha for linha in linhas if not linha["aprovado"]]
        self.assertEqual(reprovadas, [], "\n".join(str(linha) for linha in reprovadas))

    def test_debug_equivale_ao_python(self):
        self._verificar("debug")

    def test_release_equivale_ao_python(self):
        self._verificar("release")


if __name__ == "__main__":
    unittest.main()
