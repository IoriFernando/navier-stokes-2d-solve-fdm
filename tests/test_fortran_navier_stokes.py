"""Equivalência do solver de Navier–Stokes: Python × Fortran (microetapa 10.11).

Os testes de execução exigem build/debug e build/release com run_component. Sem
eles, são ignorados: um teste ignorado não valida a implementação Fortran.
"""

import unittest

import numpy as np

from experiments.fortran.comum import ponte
from experiments.fortran.validacao import valida_navier_stokes as vn


class InfraestruturaTests(unittest.TestCase):
    def test_casos_incluem_zero_passos_e_configuracoes_fisicas(self):
        casos = vn.casos()
        nomes = [caso[0] for caso in casos]
        self.assertEqual(len(nomes), 6)
        self.assertIn("acoplado 8x6 N=0", nomes)
        self.assertIn("caso1 64x64 N=20", nomes)
        self.assertEqual([caso[-1] for caso in casos], [0, 1, 20, 50, 20, 20])

    def test_referencia_registra_nan_onde_o_python_tem_none(self):
        _, grid, u, v, p, dt, re, _ = vn.casos()[0]
        campos, tabela = vn._referencia(grid, u, v, p, dt, re, 0)
        self.assertEqual(tabela.shape, (1, len(vn.DIAGNOSTICOS)))
        self.assertTrue(np.isnan(tabela[0, 2]) and np.isnan(tabela[0, 3]))
        self.assertFalse(campos[3].any())


class ExecucaoFortranTests(unittest.TestCase):
    def _verificar(self, perfil):
        if not ponte.executavel("run_component", perfil).exists():
            self.skipTest(f"build/{perfil} sem run_component: compile o perfil {perfil}. "
                          "Teste ignorado não valida o Fortran.")
        linhas = vn.executar((perfil,))
        reprovadas = [linha for linha in linhas if not linha["aprovado"]]
        self.assertEqual(reprovadas, [], "\n".join(str(linha) for linha in reprovadas))

    def test_debug_equivale_ao_python(self):
        self._verificar("debug")

    def test_release_equivale_ao_python(self):
        self._verificar("release")


if __name__ == "__main__":
    unittest.main()
