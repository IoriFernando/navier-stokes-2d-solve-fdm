"""Equivalência do Thomas convencional e periódico: Python × Fortran (microetapa 10.3).

Os testes de execução exigem build/debug e build/release com run_thomas. Sem
eles, são ignorados: um teste ignorado não valida a implementação Fortran.
"""

import unittest

import numpy as np

from experiments.fortran.validacao import valida_thomas as vt
from src.python.thomas import Thomas


class InfraestruturaTests(unittest.TestCase):
    def test_casos_deterministicos(self):
        primeiro, segundo = vt.casos(), vt.casos()
        self.assertEqual([c["nome"] for c in primeiro], [c["nome"] for c in segundo])
        for c1, c2 in zip(primeiro, segundo):
            for chave in ("a", "b", "c", "d"):
                np.testing.assert_array_equal(c1[chave], c2[chave])

    def test_matriz_densa_usa_cantos_do_python(self):
        a = np.array([-0.25, -1.0, -0.75])
        b = np.array([4.0, 5.0, 6.0])
        c = np.array([-0.5, -0.25, -1.0])
        esperada = np.array([[4.0, -0.5, -0.25], [-1.0, 5.0, -0.25], [-1.0, -0.75, 6.0]])
        np.testing.assert_array_equal(vt.matriz_densa("periodico", a, b, c), esperada)
        x = np.array([1.0, 2.0, 3.0])
        np.testing.assert_allclose(Thomas.cyclic_thomas(a, b, c, esperada @ x), x,
                                   rtol=0, atol=1e-12)

    def test_erro_relativo_de_referencia_nula_e_indefinido(self):
        metricas = vt.metricas_erro(np.array([1e-20, 0.0]), np.zeros(2))
        self.assertIsNone(metricas["erro_rel_l2"])
        self.assertEqual(metricas["erro_abs_max"], 1e-20)


class ExecucaoFortranTests(unittest.TestCase):
    def _verificar(self, perfil):
        if not vt.executavel(perfil).exists():
            self.skipTest(f"build/{perfil} sem run_thomas: compile o perfil {perfil}. "
                          "Teste ignorado não valida o Fortran.")
        reprovadas = []
        for caso in vt.casos():
            linhas, _ = vt.validar_caso(caso, perfis=(perfil,))
            reprovadas += [linha for linha in linhas if not linha["aprovado"]]
        self.assertEqual(reprovadas, [], "\n".join(str(linha) for linha in reprovadas))

    def test_debug_equivale_ao_python(self):
        self._verificar("debug")

    def test_release_equivale_ao_python(self):
        self._verificar("release")


if __name__ == "__main__":
    unittest.main()
