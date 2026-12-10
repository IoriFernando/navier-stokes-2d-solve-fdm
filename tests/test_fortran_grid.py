"""Equivalência da malha e dos índices periódicos: Python × Fortran (microetapa 10.4).

Os testes de execução exigem build/debug e build/release com run_component. Sem
eles, são ignorados: um teste ignorado não valida a implementação Fortran.
"""

import unittest

from experiments.fortran.comum import ponte
from experiments.fortran.validacao import valida_grid as vg


class InfraestruturaTests(unittest.TestCase):
    def test_namelist_preserva_float64_por_repr(self):
        texto = ponte.namelist("componente", dict(nome="grid", lx=0.1, nx=3))
        self.assertEqual(texto, "&componente nome='grid', lx=0.1, nx=3 /\n")

    def test_casos_cobrem_malhas_do_projeto(self):
        validos, invalidos = vg.casos_malha()
        self.assertIn((2.0, 1.0, 64, 64), validos)
        self.assertIn((1.0, 1.0, 64, 64), validos)
        self.assertEqual({caso[-1] for caso in invalidos}, {"dimensao", "dominio", "espacamento"})


class ExecucaoFortranTests(unittest.TestCase):
    def _verificar(self, perfil):
        if not ponte.executavel("run_component", perfil).exists():
            self.skipTest(f"build/{perfil} sem run_component: compile o perfil {perfil}. "
                          "Teste ignorado não valida o Fortran.")
        validos, invalidos = vg.casos_malha()
        linhas = [vg.validar_malha(*caso, perfil) for caso in validos]
        linhas += [vg.validar_invalida(*caso, perfil) for caso in invalidos]
        linhas.append(vg.validar_indices(perfil))
        reprovadas = [linha for linha in linhas if not linha["aprovado"]]
        self.assertEqual(reprovadas, [], "\n".join(str(linha) for linha in reprovadas))

    def test_debug_equivale_ao_python(self):
        self._verificar("debug")

    def test_release_equivale_ao_python(self):
        self._verificar("release")


if __name__ == "__main__":
    unittest.main()
