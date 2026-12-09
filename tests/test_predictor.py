import unittest
from unittest.mock import patch

import numpy as np

from experiments.operadores.valida_preditor import (
    RE, TOLERANCIA_RESIDUO, caso_adi, difusao, fatoracao, matrizes_direcionais, referencia_rhs,
)
from src.python.adi import prepare_adi, solve_adi
from src.python.convection import convective_terms
from src.python.grid import create_grid
from src.python.predictor import predictor


class TestVelocityPredictor(unittest.TestCase):
    def setUp(self):
        self.grid, self.fields, self.history = caso_adi()
        self.dt = 0.05
        self.zero = np.zeros((self.grid["nx"], self.grid["ny"]))

    def test_velocidades_nulas_com_pressao_constante(self):
        results = predictor(self.zero, self.zero, self.zero + 2, None, None, self.grid, self.dt, RE)
        for result in results:
            np.testing.assert_array_equal(result, self.zero)

    def test_velocidades_uniformes_preservadas(self):
        u, v = self.zero + 1.25, self.zero - 0.75
        results = predictor(u, v, self.zero, self.zero, self.zero, self.grid, self.dt, RE)
        for actual, expected in zip(results, (u, v, self.zero, self.zero)):
            np.testing.assert_array_equal(actual, expected)

    def test_inicializacao_sem_historico(self):
        termos = convective_terms(*self.fields[:2], self.grid)
        matrizes = matrizes_direcionais(self.grid)
        referencia = referencia_rhs(self.fields, termos, (None, None), self.grid, matrizes, self.dt, RE)
        with patch("src.python.predictor.solve_adi", wraps=solve_adi) as solver:
            results = predictor(*self.fields, None, None, self.grid, self.dt, RE)
        self.assertEqual(solver.call_count, 2)
        for call, rhs in zip(solver.call_args_list, referencia):
            np.testing.assert_allclose(call.args[0], rhs, rtol=0, atol=1e-14)
        for actual, expected in zip(results[2:], termos):
            np.testing.assert_array_equal(actual, expected)

    def test_aplicacao_do_ab2_e_retorno_dos_termos_atuais(self):
        # Com u=v=p=0, o único termo do RHS vem da metade negativa do histórico.
        hu, hv = self.zero + 2, self.zero - 4
        results = predictor(self.zero, self.zero, self.zero, hu, hv, self.grid, self.dt, RE)
        for actual, expected in zip(results, (self.zero - self.dt, self.zero + 2 * self.dt,
                                              self.zero, self.zero)):
            np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-15)

    def test_influencia_do_gradiente_de_pressao_nas_faces(self):
        x_p = self.grid["p"][0][:, None]
        lx, dx, nx = self.grid["lx"], self.grid["dx"], self.grid["nx"]
        wave = 2 * np.pi / lx
        p = np.broadcast_to(np.sin(wave * x_p), self.zero.shape)
        gx = (np.sin(wave * x_p) - np.sin(wave * (x_p - dx))) / dx
        eigenvalue = -4 * np.sin(np.pi / nx)**2 / dx**2
        expected = np.broadcast_to(-self.dt * gx / (1 - self.dt * eigenvalue / (2 * RE)), p.shape)
        u_star, v_star, _, _ = predictor(self.zero, self.zero, p, None, None, self.grid, self.dt, RE)
        np.testing.assert_allclose(u_star, expected, rtol=0, atol=1e-14)
        np.testing.assert_array_equal(v_star, self.zero)

    def test_lados_direitos_independentes_e_preparacao_compartilhada(self):
        termos = convective_terms(*self.fields[:2], self.grid)
        matrizes = matrizes_direcionais(self.grid)
        referencia = referencia_rhs(self.fields, termos, self.history, self.grid, matrizes, self.dt, RE)
        with patch("src.python.predictor.prepare_adi", wraps=prepare_adi) as preparar, patch(
            "src.python.predictor.solve_adi", wraps=solve_adi
        ) as solver:
            predictor(*self.fields, *self.history, self.grid, self.dt, RE)
        preparar.assert_called_once_with(self.grid, self.dt, kappa=1 / RE)
        self.assertEqual(solver.call_count, 2)
        self.assertIs(solver.call_args_list[0].args[1], solver.call_args_list[1].args[1])
        for call, expected in zip(solver.call_args_list, referencia):
            np.testing.assert_allclose(call.args[0], expected, rtol=0, atol=1e-14)

    def test_sistema_fatorado_contra_referencia_densa(self):
        matrizes = matrizes_direcionais(self.grid)
        dxx, dyy = matrizes
        alpha = self.dt / (2 * RE)
        ax = np.eye(self.grid["nx"]) - alpha * dxx
        ay = np.eye(self.grid["ny"]) - alpha * dyy
        matriz = np.kron(ay, ax)
        termos = convective_terms(*self.fields[:2], self.grid)
        rhs = referencia_rhs(self.fields, termos, self.history, self.grid, matrizes, self.dt, RE)
        preparado = prepare_adi(self.grid, self.dt, kappa=1 / RE)
        with patch("src.python.predictor.prepare_adi") as preparar:
            results = predictor(*self.fields, *self.history, self.grid, self.dt, RE, prepared=preparado)
        preparar.assert_not_called()
        for star, field, b in zip(results[:2], self.fields[:2], rhs):
            delta = np.linalg.solve(matriz, b.ravel(order="F")).reshape(b.shape, order="F")
            np.testing.assert_allclose(star, field + delta, rtol=0, atol=1e-14)

    def test_residuos_do_adi_e_identidade_do_termo_misto(self):
        anteriores = {}
        for caso in fatoracao():
            componente = caso["componente"]
            with self.subTest(dt=caso["dt"], componente=componente):
                self.assertGreater(caso["rhs"], 0.0)
                self.assertLessEqual(caso["fatorado"] / caso["rhs"], TOLERANCIA_RESIDUO)
                self.assertLessEqual(caso["identidade"] / caso["rhs"], TOLERANCIA_RESIDUO)
                self.assertGreater(caso["helmholtz"], caso["fatorado"])
                if componente in anteriores:
                    self.assertLess(caso["helmholtz"], anteriores[componente])
            anteriores[componente] = caso["helmholtz"]

    def test_preservacao_dos_campos_e_historicos(self):
        entradas = (*self.fields, *self.history)
        originais = [campo.copy() for campo in entradas]
        for campo in entradas:
            campo.setflags(write=False)
        for result in predictor(*entradas, self.grid, self.dt, RE):
            self.assertFalse(any(np.shares_memory(result, campo) for campo in entradas))
        for campo, original in zip(entradas, originais):
            np.testing.assert_array_equal(campo, original)

    def test_dimensoes_dados_e_parametros_invalidos(self):
        entradas = (*self.fields, *self.history)
        for i in range(len(entradas)):
            for invalid, error in ((self.zero.T, "forma"), (self.zero + np.inf, "finitos")):
                dados = list(entradas)
                dados[i] = invalid
                with self.subTest(campo=i, error=error):
                    with self.assertRaisesRegex(ValueError, error):
                        predictor(*dados, self.grid, self.dt, RE)
        for dt, re in ((0.0, RE), (np.inf, RE), (self.dt, -1), (self.dt, np.nan),
                       (0.1j, RE), (self.dt, [RE])):
            with self.subTest(dt=dt, re=re):
                with self.assertRaisesRegex(ValueError, "dt e Re"):
                    predictor(*entradas, self.grid, dt, re)
        for hist in ((None, self.zero), (self.zero, None)):
            with self.assertRaisesRegex(ValueError, "ambos os históricos"):
                predictor(*self.fields, *hist, self.grid, self.dt, RE)

        preparados = (object(), prepare_adi(self.grid, self.dt * 2, kappa=1 / RE),
                      prepare_adi(self.grid, self.dt, kappa=2 / RE),
                      prepare_adi(create_grid(2.3, 2.1, 8, 6), self.dt, kappa=1 / RE))
        for preparado in preparados:
            with self.subTest(preparado=type(preparado).__name__):
                with self.assertRaisesRegex(ValueError, "preparação do ADI é incompatível"):
                    predictor(*entradas, self.grid, self.dt, RE, prepared=preparado)

    def test_precisao_dupla_nas_quatro_saidas(self):
        entradas = tuple(campo.astype(np.float32) for campo in (*self.fields, *self.history))
        results = predictor(*entradas, self.grid, self.dt, RE)
        self.assertEqual(len(results), 4)
        for result in results:
            self.assertEqual(result.dtype, np.float64)
            self.assertEqual(result.shape, self.zero.shape)
            self.assertTrue(np.isfinite(result).all())

    def test_convergencia_temporal_em_difusao_isolada(self):
        for caso in difusao():
            with self.subTest(dt=caso["dt"]):
                self.assertTrue(np.isfinite(caso["erro_h"]))
                self.assertGreater(caso["erro_h"], 0.0)
                self.assertLessEqual(caso["v_max"], 1e-12)
                if caso["ordem"] is not None:
                    self.assertGreater(caso["ordem"], 1.9)


if __name__ == "__main__":
    unittest.main()
