"""Equivalência do ADI e do calor implícito: Python × Fortran (microetapa 10.7).

Os testes de execução exigem build/debug e build/release com run_component. Sem
eles, são ignorados: um teste ignorado não valida a implementação Fortran.
"""

import unittest

import numpy as np

from experiments.fortran.comum import ponte
from experiments.fortran.validacao import valida_adi as vc


class InfraestruturaTests(unittest.TestCase):
    def test_operador_fatorado_de_referencia(self):
        """aplicar_fatorado reproduz a matriz kron(My, Mx) de caso_fatorado."""
        grid, dt, matriz, esperado = vc.caso_fatorado()
        aplicado = vc.aplicar_fatorado(esperado, grid, dt, 1.0)
        np.testing.assert_allclose(aplicado.ravel(order="F"), matriz @ esperado.ravel(order="F"),
                                   rtol=0, atol=1e-14)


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
