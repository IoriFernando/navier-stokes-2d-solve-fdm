"""Equivalência do escalar passivo e dos diagnósticos: Python × Fortran (microetapa 10.12).

Os testes de execução exigem build/debug e build/release com run_component. Sem
eles, são ignorados: um teste ignorado não valida a implementação Fortran.
"""

import unittest

import numpy as np

from experiments.fortran.comum import ponte
from experiments.fortran.validacao import valida_passive_scalar as vp


class InfraestruturaTests(unittest.TestCase):
    def test_casos_de_avanco_usam_velocidades_de_cada_passo(self):
        casos = vp.casos_avanco()
        self.assertEqual([caso[0] for caso in casos],
                         ["modo uniforme 32x24 N=20", "constante 32x24 N=20",
                          "caso1 64x64 N=20", "caso3_01 64x64 N=20"])
        for _, _, _, velocidades, _ in casos:
            self.assertEqual(len(velocidades), 21)
        _, _, _, velocidades, dt = casos[2]
        self.assertEqual(dt, 0.0025)
        self.assertFalse(np.array_equal(velocidades[0][0], velocidades[20][0]))

    def test_referencia_sem_passos_tem_historico_nulo(self):
        _, grid, chi0, velocidades, dt = vp.casos_avanco()[0]
        campos, tabela = vp._referencia_avanco(grid, chi0, velocidades[:1], dt)
        self.assertEqual(tabela.shape, (1, len(vp.CHAVES_ESCALAR)))
        self.assertFalse(campos[2].any())


class ExecucaoFortranTests(unittest.TestCase):
    def _verificar(self, perfil):
        if not ponte.executavel("run_component", perfil).exists():
            self.skipTest(f"build/{perfil} sem run_component: compile o perfil {perfil}. "
                          "Teste ignorado não valida o Fortran.")
        linhas = vp.executar((perfil,))
        reprovadas = [linha for linha in linhas if not linha["aprovado"]]
        self.assertEqual(reprovadas, [], "\n".join(str(linha) for linha in reprovadas))

    def test_debug_equivale_ao_python(self):
        self._verificar("debug")

    def test_release_equivale_ao_python(self):
        self._verificar("release")


if __name__ == "__main__":
    unittest.main()
