"""Equivalência de convecção, AB2 e preditor: Python × Fortran (microetapa 10.10).

Os testes de execução exigem build/debug e build/release com run_component. Sem
eles, são ignorados: um teste ignorado não valida a implementação Fortran.
"""

import unittest

from experiments.fortran.comum import ponte
from experiments.fortran.validacao import valida_preditor as vp


class InfraestruturaTests(unittest.TestCase):
    def test_casos_incluem_historico_e_configuracoes_fisicas(self):
        casos = vp.casos_campos()
        nomes = [caso[0] for caso in casos]
        self.assertEqual(len(nomes), 5)
        self.assertIn("caso_adi 8x6 sem historico", nomes)
        self.assertIn("KH 64x64", nomes)
        self.assertIsNone(casos[1][5])
        self.assertEqual(casos[2][7], 1000.0)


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
