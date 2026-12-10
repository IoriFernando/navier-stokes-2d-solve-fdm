"""Equivalência do Poisson periódico por FFT2: Python × Fortran (microetapa 10.8).

Os testes de execução exigem build/debug e build/release com run_component. Sem
eles, são ignorados: um teste ignorado não valida a implementação Fortran.
"""

import unittest

import numpy as np

from experiments.fortran.comum import ponte
from experiments.fortran.validacao import valida_poisson as vc


class InfraestruturaTests(unittest.TestCase):
    def test_rhs_de_validacao_sao_compativeis(self):
        """Os RHS usados na comparação têm média nula dentro de 64 eps."""
        grid = vc.create_grid(0.7, 1.3, 17, 23)
        for rhs in vc.rhs_casos(grid).values():
            self.assertLessEqual(abs(np.mean(rhs / np.max(np.abs(rhs)))),
                                 64 * np.finfo(np.float64).eps)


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
