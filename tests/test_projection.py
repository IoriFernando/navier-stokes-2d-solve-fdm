import unittest
from unittest.mock import patch

import numpy as np

from experiments.projection.validation import (
    CASOS, MALHAS, campos, compatibilidade, executar_caso, preparar,
)
from src.python.grid import create_grid
from src.python.projection import project_velocity


class TestProjectionNumerical(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grids = {nome: create_grid(*parametros) for nome, parametros in MALHAS.items()}
        cls.preparados = {nome: preparar(grid) for nome, grid in cls.grids.items()}

    def verificar_casos(self, teste, adicionais=()):
        for config in (caso for caso in CASOS if caso[0] == teste):
            malha = config[1]
            linhas = executar_caso(config, self.grids[malha], self.preparados[malha])
            for linha in linhas:
                if linha["teste"] in (teste, *adicionais):
                    with self.subTest(teste=linha["teste"], malha=malha,
                                      caso=linha["caso"], solver=linha["solver"]):
                        self.assertEqual(linha["status"], "aprovado", linha["observacoes"])

    def test_t01_compatibilidade_dos_operadores(self):
        for malha in ("M02", "M03"):
            linha = compatibilidade(malha)
            with self.subTest(malha=malha):
                self.assertLessEqual(linha["erro_operadores"], linha["limite_erro_operadores"])

    def test_t02_constante_e_entradas_preservadas(self):
        grid = self.grids["M01"]
        entradas, referencias, _ = campos("constante", grid, 0.01, 100.0)
        copias = [campo.copy() for campo in entradas]
        for campo in entradas:
            campo.setflags(write=False)
        for preparado in self.preparados["M01"]:
            with self.subTest(solver=type(preparado).__name__):
                saidas = project_velocity(*entradas, grid, 0.01, 100.0, preparado)
                for atual, esperado in zip(saidas, referencias):
                    np.testing.assert_array_equal(atual, esperado)
                for atual, original in zip(entradas, copias):
                    np.testing.assert_array_equal(atual, original)
        self.verificar_casos("T02")

    def test_t03_campo_solenoidal_em_malha_impar(self):
        self.verificar_casos("T03")

    def test_t04_manufaturado_t08_residuo_t09_comparacao_t10_idempotencia(self):
        self.verificar_casos("T04", ("T09", "T10"))

    def test_t05_gradiente_puro(self):
        self.verificar_casos("T05")

    def test_t06_modo_constante_em_x(self):
        self.verificar_casos("T06", ("T09",))

    def test_t07_pressao_contra_autovalor_discreto(self):
        self.verificar_casos("T07")

    def test_t11_malhas_alongadas_e_espacamentos_anisotropicos(self):
        self.verificar_casos("T11", ("T09",))


class TestProjectionContract(unittest.TestCase):
    def setUp(self):
        self.grid = create_grid(2.3, 1.7, 11, 9)
        self.preparados = preparar(self.grid)
        self.entradas, _, _ = campos("misto", self.grid, 0.01, 100.0)
        self.argumentos = dict(zip(("u_star", "v_star", "p"), self.entradas))
        self.argumentos.update(grid=self.grid, dt=0.01, re=100.0, prepared=self.preparados[0])

    def test_dt_e_re_devem_ser_escalares_reais_positivos_e_finitos(self):
        for nome, mensagem in (("dt", "passo temporal"), ("re", "número de Reynolds")):
            for valor in (0, -1, np.nan, np.inf, 1j, [1.0], None):
                with self.subTest(nome=nome, valor=valor):
                    with self.assertRaisesRegex(ValueError, mensagem):
                        project_velocity(**dict(self.argumentos, **{nome: valor}))

    def test_forma_finitude_e_tipo_dos_campos(self):
        for nome, campo in zip(("u_star", "v_star", "p"), self.entradas):
            for valor, mensagem in ((campo.T, "forma"), (campo.astype(complex), "reais"),
                                    (np.full_like(campo, np.inf), "finitos")):
                with self.subTest(nome=nome, requisito=mensagem):
                    with self.assertRaisesRegex(ValueError, mensagem):
                        project_velocity(**dict(self.argumentos, **{nome: valor}))

    def test_preparacao_invalida_ou_incompativel(self):
        with self.assertRaisesRegex(ValueError, "requer uma preparação"):
            project_velocity(**dict(self.argumentos, prepared=None))
        for grid in (create_grid(2.3, 1.7, 12, 9), create_grid(2.4, 1.7, 11, 9)):
            for preparado in preparar(grid):
                with self.subTest(preparado=type(preparado).__name__, nx=grid["nx"], dx=grid["dx"]):
                    with self.assertRaisesRegex(ValueError, "incompatível com a malha"):
                        project_velocity(**dict(self.argumentos, prepared=preparado))

    def test_saidas_em_precisao_dupla_e_entradas_nao_constantes_preservadas(self):
        entradas = self.entradas[0].astype(np.float32), *self.entradas[1:]
        copias = [campo.copy() for campo in entradas]
        for campo in entradas:
            campo.setflags(write=False)
        for preparado in self.preparados:
            with self.subTest(solver=type(preparado).__name__):
                saidas = project_velocity(*entradas, self.grid, 0.01, 100.0, preparado)
                self.assertEqual(len(saidas), 4)
                for campo in saidas:
                    self.assertEqual(campo.dtype, np.dtype(np.float64))
                    self.assertEqual(campo.shape, entradas[0].shape)
                    self.assertTrue(np.isfinite(campo).all())
                for campo, copia in zip(entradas, copias):
                    np.testing.assert_array_equal(campo, copia)

    def test_media_acima_do_limite_de_arredondamento_continua_rejeitada(self):
        # Um divergente constante não nulo simula uma violação da periodicidade.
        divergente_incompativel = np.ones_like(self.entradas[0])
        with patch("src.python.projection.divergence", return_value=divergente_incompativel):
            for preparado in self.preparados:
                with self.subTest(solver=type(preparado).__name__):
                    with self.assertRaisesRegex(ValueError, "RHS incompatível"):
                        project_velocity(**dict(self.argumentos, prepared=preparado))


if __name__ == "__main__":
    unittest.main()
