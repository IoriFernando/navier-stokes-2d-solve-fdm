"""Equivalência dos operadores de diferenças finitas: Python × Fortran (microetapa 10.5).

Os testes de execução exigem build/debug e build/release com run_component. Sem
eles, são ignorados: um teste ignorado não valida a implementação Fortran.
"""

import unittest

import numpy as np

from experiments.fortran.comum import ponte
from experiments.fortran.validacao import valida_operadores as vo
from src.python.grid import create_grid


class InfraestruturaTests(unittest.TestCase):
    def test_campos_deterministicos(self):
        grid = create_grid(0.7, 1.3, 17, 23)
        primeiro, segundo = vo.campos(grid), vo.campos(grid)
        for chave in primeiro:
            for a, b in zip(primeiro[chave], segundo[chave]):
                np.testing.assert_array_equal(a, b)

    def test_limite_e_64_eps(self):
        self.assertEqual(vo.LIMITE, 64 * np.finfo(np.float64).eps)


class ExecucaoFortranTests(unittest.TestCase):
    def _verificar(self, perfil):
        if not ponte.executavel("run_component", perfil).exists():
            self.skipTest(f"build/{perfil} sem run_component: compile o perfil {perfil}. "
                          "Teste ignorado não valida o Fortran.")
        reprovadas = [linha for linha in vo.executar((perfil,)) if not linha["aprovado"]]
        self.assertEqual(reprovadas, [], "\n".join(str(linha) for linha in reprovadas))

    def test_debug_equivale_ao_python(self):
        self._verificar("debug")

    def test_release_equivale_ao_python(self):
        self._verificar("release")


if __name__ == "__main__":
    unittest.main()
