"""Taylor–Green com o solver Fortran (microetapa 10.13).

Repete os critérios de tests/test_taylor_green.py no mesmo caso reduzido
(32x32, Re = 10, dt = 0,01, 50 passos, registros em 0, 25 e 50), integrado
pelo Fortran. A igualdade exata dos diagnósticos com o Python é substituída
pelo critério 4 da 10.1 com G = 1 (64 N eps, mais estrito que com G medido),
porque a FFT (fftpack × pocketfft) impede a identidade bit a bit.

Os testes exigem build/debug e build/release com run_component. Sem eles, são
ignorados: um teste ignorado não valida a implementação Fortran.
"""

import math
import unittest

import numpy as np

from experiments.fortran.comum import ponte
from experiments.fortran.validacao import valida_taylor_green as vtg
from experiments.projection.validation import _l2
from experiments.solver.validacao.valida_taylor_green import TOLERANCIA_DIV, VELOCIDADES, erros_l2, solucao_analitica
from src.python.navier_stokes import solve_navier_stokes

EPS = ponte.EPS


class _TaylorGreenFortran:
    perfil = None

    @classmethod
    def setUpClass(cls):
        if not ponte.executavel("run_component", cls.perfil).exists():
            raise unittest.SkipTest(f"build/{cls.perfil} sem run_component: compile o perfil "
                                    f"{cls.perfil}. Teste ignorado não valida o Fortran.")
        cls.caso = vtg.executar_fortran(cls.perfil, "teste", 32, 10, 0.01, 50, registros={0, 25, 50})
        cls.grid = cls.caso["grid"]

    def test_evolucao_das_velocidades(self):
        inicial, final = (self.caso["medidas"][passo] for passo in (0, 50))
        for nome in VELOCIDADES:
            self.assertLess(final["erro"][nome], 1e-3)
            self.assertLess(_l2(final["numerico"][nome], self.grid), _l2(inicial["numerico"][nome], self.grid))

    def test_pressao_com_referencia_de_media_nula(self):
        final = self.caso["final"]
        self.assertLess(final["erro"]["p"], 1e-2)
        self.assertLessEqual(self.caso["resumo"]["media_p"], self.caso["resumo"]["limite_p"])

    def test_decaimento_da_energia(self):
        energia = np.array([dado["energia_cinetica"] for dado in self.caso["diagnosticos"]])
        self.assertTrue(np.all(np.diff(energia) < 0))
        self.assertLess(np.max(self.caso["erro_energia"]), 1e-3)

    def test_conservacao_da_quantidade_de_movimento(self):
        resumo = self.caso["resumo"]
        for eixo in ("x", "y"):
            self.assertLessEqual(resumo[f"desvio_m{eixo}"], resumo["limite_momento"])
            self.assertLess(abs(self.caso["diagnosticos"][0][f"momento_{eixo}"]), 1e-14)

    def test_incompressibilidade_apos_avancos(self):
        resumo = self.caso["resumo"]
        self.assertLessEqual(resumo["div_norm"], TOLERANCIA_DIV)
        self.assertGreater(resumo["div_star"], 100 * resumo["div_max"])
        self.assertLess(resumo["div_max"], 1e-10)

    def test_instantaneos_e_contagem(self):
        self.assertEqual(tuple(self.caso["medidas"]), (0, 25, 50))
        self.assertEqual(self.caso["medidas"][25]["tempo"], 0.25)
        self.assertEqual([dado["iteracao"] for dado in self.caso["diagnosticos"]], list(range(51)))
        self.assertIsNone(self.caso["diagnosticos"][0]["residuo_poisson"])

    def test_proximidade_do_python(self):
        iniciais = solucao_analitica(self.grid, 0, 10)
        estado, dados = solve_navier_stokes(iniciais["u"], iniciais["v"], iniciais["p"], self.grid, 0.01, 10, 50)
        limite = 64 * 50 * EPS
        for nome in ("u", "v", "p"):
            referencia = estado[nome]
            relativo = np.max(np.abs(self.caso["final"]["numerico"][nome] - referencia)) / np.max(np.abs(referencia))
            self.assertLessEqual(relativo, limite, nome)
        for fortran, python in zip(self.caso["diagnosticos"], dados):
            self.assertEqual((fortran["iteracao"], fortran["tempo"]), (python["iteracao"], python["tempo"]))
            for chave in ("energia_cinetica", "cfl", "u_max", "v_max"):
                self.assertLessEqual(abs(fortran[chave] - python[chave]), limite * abs(python[chave]), chave)

    def test_convergencia_espacial(self):
        grosso, fino = (vtg.executar_fortran(self.perfil, "teste", n, 10, 0.005, 100)["final"]["erro"]
                        for n in (16, 32))
        for nome in (*VELOCIDADES, "omega"):
            self.assertGreater(math.log2(grosso[nome] / fino[nome]), 1.9)

    def test_convergencia_temporal_das_velocidades(self):
        casos = [vtg.executar_fortran(self.perfil, "teste", 16, 10, 1 / passos, passos) for passos in (10, 20, 320)]
        referencia = casos[-1]["final"]["numerico"]
        e1, e2 = [erros_l2(caso["final"]["numerico"], referencia, caso["grid"], VELOCIDADES) for caso in casos[:2]]
        for nome in VELOCIDADES:
            self.assertGreater(math.log2(e1[nome] / e2[nome]), 1.9)


class InfraestruturaTests(unittest.TestCase):
    def test_resolver_python_restaurado(self):
        if not ponte.executavel("run_component", "release").exists():
            self.skipTest("build/release sem run_component.")
        original = vtg.tg._resolver
        with self.assertRaises(AssertionError):
            vtg.executar_fortran("release", "teste", 8, 10, 0.01, -1)
        self.assertIs(vtg.tg._resolver, original)

    def test_none_em_t0(self):
        tabela = np.array([[0, 0.0, np.nan, np.nan] + [1.0] * 9])
        dado = vtg._dados(tabela)[0]
        self.assertIsNone(dado["divergencia_intermediaria"])
        self.assertIs(type(dado["iteracao"]), int)
        self.assertEqual(list(dado), list(vtg.DIAGNOSTICOS))


class TaylorGreenDebugTests(_TaylorGreenFortran, unittest.TestCase):
    perfil = "debug"


class TaylorGreenReleaseTests(_TaylorGreenFortran, unittest.TestCase):
    perfil = "release"


if __name__ == "__main__":
    unittest.main()
