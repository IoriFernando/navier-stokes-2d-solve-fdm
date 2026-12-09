"""Verificação integrada de Taylor–Green com refinamentos pequenos."""

import math
import unittest

import numpy as np

from experiments.projection.validation import _l2
from experiments.solver.validacao.valida_taylor_green import (
    CAMPOS, PERIODO, TOLERANCIA_DIV, VELOCIDADES, energia_exata, erros_l2, executar, solucao_analitica,
)
from src.python.grid import create_grid
from src.python.navier_stokes import solve_navier_stokes
from src.python.operators import divergence, vorticity


class TestTaylorGreen(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.caso = executar("teste", 32, 10, 0.01, 50, registros={0, 25, 50})
        cls.grid = cls.caso["grid"]

    def test_inicializacao_analitica(self):
        campos = solucao_analitica(self.grid, 0, 10)
        for nome in CAMPOS:
            self.assertEqual(campos[nome].shape, (32, 32))
            self.assertEqual(campos[nome].dtype, np.float64)
        self.assertAlmostEqual(campos["u"][8, 0], math.cos(math.pi / 32))
        self.assertAlmostEqual(campos["v"][0, 8], -math.cos(math.pi / 32))
        self.assertAlmostEqual(campos["p"][0, 0], 0.5 * math.cos(math.pi / 16))
        self.assertAlmostEqual(campos["omega"][8, 8], 2)
        self.assertAlmostEqual(energia_exata(0, 10), math.pi**2)

    def test_posicoes_escalonadas(self):
        n, tempo, re = 16, 0.7, 20
        grid = create_grid(PERIODO, PERIODO, n, n)
        campos = solucao_analitica(grid, tempo, re)
        h, a = 2 * math.pi / n, math.exp(-2 * tempo / re)
        for i, j in ((0, 0), (2, 5), (n - 1, n - 1)):
            x, y = i * h, j * h
            xc, yc = (i + 0.5) * h, (j + 0.5) * h
            esperado = (a * math.sin(x) * math.cos(yc), -a * math.cos(xc) * math.sin(y),
                        a**2 * (math.cos(2 * xc) + math.cos(2 * yc)) / 4,
                        2 * a * math.sin(x) * math.sin(y))
            for nome, valor in zip(CAMPOS, esperado):
                self.assertAlmostEqual(campos[nome][i, j], valor, places=14)

    def test_divergencia_discreta_inicial(self):
        for n in (16, 32, 64):
            with self.subTest(n=n):
                grid = create_grid(PERIODO, PERIODO, n, n)
                campos = solucao_analitica(grid, 0, 10)
                u, v = campos["u"], campos["v"]
                escala = np.max(np.abs(u)) / grid["dx"] + np.max(np.abs(v)) / grid["dy"]
                self.assertLessEqual(np.max(np.abs(divergence(u, v, grid))) / escala, TOLERANCIA_DIV)

    def test_evolucao_das_velocidades(self):
        inicial, final = (self.caso["medidas"][passo] for passo in (0, 50))
        for nome in VELOCIDADES:
            self.assertLess(final["erro"][nome], 1e-3)
            self.assertLess(_l2(final["numerico"][nome], self.grid), _l2(inicial["numerico"][nome], self.grid))

    def test_pressao_com_referencia_de_media_nula(self):
        final = self.caso["final"]
        self.assertLess(final["erro"]["p"], 1e-2)
        self.assertLessEqual(self.caso["resumo"]["media_p"], self.caso["resumo"]["limite_p"])
        deslocada = {"p": final["numerico"]["p"] + 2.0}
        self.assertAlmostEqual(erros_l2(deslocada, final["exato"], self.grid, ("p",))["p"],
                               final["erro"]["p"], places=14)

    def test_vorticidade_nos_vertices(self):
        analitico = solucao_analitica(self.grid, 0, 10)
        discreto = vorticity(analitico["u"], analitico["v"], self.grid)
        meio_h = self.grid["dx"] / 2
        np.testing.assert_allclose(discreto, np.sin(meio_h) / meio_h * analitico["omega"],
                                   atol=1e-14, rtol=0)

    def test_decaimento_da_energia(self):
        dados = self.caso["diagnosticos"]
        energia = np.array([dado["energia_cinetica"] for dado in dados])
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

    def test_convergencia_espacial(self):
        grosso, fino = (executar("teste", n, 10, 0.005, 100)["final"]["erro"] for n in (16, 32))
        for nome in (*VELOCIDADES, "omega"):
            self.assertGreater(math.log2(grosso[nome] / fino[nome]), 1.9)

    def test_convergencia_temporal_das_velocidades(self):
        casos = [executar("teste", 16, 10, 1 / passos, passos) for passos in (10, 20, 320)]
        referencia = casos[-1]["final"]["numerico"]
        e1, e2 = [erros_l2(caso["final"]["numerico"], referencia, caso["grid"], VELOCIDADES) for caso in casos[:2]]
        for nome in VELOCIDADES:
            self.assertGreater(math.log2(e1[nome] / e2[nome]), 1.9)

    def test_integridade_e_continuidade_dos_instantaneos(self):
        iniciais = solucao_analitica(self.grid, 0, 10)
        estado, dados = solve_navier_stokes(iniciais["u"], iniciais["v"], iniciais["p"], self.grid, 0.01, 10, 50)
        self.assertEqual(self.caso["diagnosticos"], dados)
        self.assertEqual(tuple(self.caso["medidas"]), (0, 25, 50))
        self.assertEqual(self.caso["medidas"][25]["tempo"], 0.25)
        for medida in self.caso["medidas"].values():
            for campo in medida["numerico"].values():
                self.assertTrue(np.isfinite(campo).all())
        for nome in ("u", "v", "p"):
            np.testing.assert_array_equal(self.caso["final"]["numerico"][nome], estado[nome])


if __name__ == "__main__":
    unittest.main()
