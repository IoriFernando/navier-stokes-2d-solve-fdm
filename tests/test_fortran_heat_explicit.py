"""Equivalência do calor explícito: Python × Fortran (microetapa 10.6).

Os testes de execução exigem build/debug e build/release com run_component. Sem
eles, são ignorados: um teste ignorado não valida a implementação Fortran.
"""

import unittest

import numpy as np

from experiments.fortran.comum import ponte
from experiments.fortran.validacao import valida_calor_explicito as vc


class InfraestruturaTests(unittest.TestCase):
    def test_limite_e_64_eps(self):
        self.assertEqual(vc.LIMITE, 64 * np.finfo(np.float64).eps)


class ExecucaoFortranTests(unittest.TestCase):
    def _verificar(self, perfil):
        if not ponte.executavel("run_component", perfil).exists():
            self.skipTest(f"build/{perfil} sem run_component: compile o perfil {perfil}. "
                          "Teste ignorado não valida o Fortran.")
        linhas, _ = vc.executar((perfil,))
        reprovadas = [linha for linha in linhas if not linha["aprovado"]]
        self.assertEqual(reprovadas, [], "\n".join(str(linha) for linha in reprovadas))

    def test_debug_equivale_ao_python(self):
        self._verificar("debug")

    def test_release_equivale_ao_python(self):
        self._verificar("release")


if __name__ == "__main__":
    unittest.main()
