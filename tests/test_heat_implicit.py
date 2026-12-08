import unittest
from unittest.mock import patch

import numpy as np

from experiments.calor.caso_periodico import amplitude_discreta, create_heat_case
from src.python.adi import prepare_adi, solve_adi
from src.python.heat_implicit import heat_step, solve_heat


class TestHeatImplicit(unittest.TestCase):
    def setUp(self):
        self.grid, self.initial, self.source, self.mode = create_heat_case(20, 50)
        self.dt = 2 / 41
        self.prepared = prepare_adi(self.grid, self.dt)

    def test_primeiro_passo_a_partir_de_zero(self):
        with patch("src.python.heat_implicit.solve_adi", wraps=solve_adi) as solve:
            result = heat_step(self.initial, self.source, self.grid, self.dt, self.prepared)

        solve.assert_called_once()
        np.testing.assert_array_equal(solve.call_args.args[0], self.dt * self.source)
        expected = amplitude_discreta(0.0, self.grid, self.dt) * self.mode
        np.testing.assert_allclose(result, expected, rtol=0, atol=1e-12)

    def test_passo_com_campo_nao_nulo_e_entradas_preservadas(self):
        initial = 0.25 * self.mode
        initial_copy = initial.copy()
        source_copy = self.source.copy()

        result = heat_step(initial, self.source, self.grid, self.dt, self.prepared)

        self.assertEqual(result.shape, initial.shape)
        self.assertEqual(result.dtype, np.dtype(np.float64))
        expected = amplitude_discreta(0.25, self.grid, self.dt) * self.mode
        np.testing.assert_allclose(result, expected, rtol=0, atol=1e-12)
        np.testing.assert_array_equal(initial, initial_copy)
        np.testing.assert_array_equal(self.source, source_copy)

    def test_formas_incompativeis_e_campos_nao_finitos(self):
        invalid_shape = self.initial.T
        invalid_value = self.initial.copy()
        invalid_value[0, 0] = np.nan
        for u, source, message in (
            (invalid_shape, self.source, "forma"),
            (self.initial, invalid_shape, "forma"),
            (invalid_value, self.source, "finitos"),
            (self.initial, invalid_value, "finitos"),
            (self.initial, np.full(self.initial.shape, 1j), "reais"),
        ):
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    heat_step(u, source, self.grid, self.dt, self.prepared)

    def test_passo_temporal_invalido(self):
        for dt in (0.0, -self.dt, np.inf, np.nan):
            with self.subTest(dt=dt):
                with self.assertRaisesRegex(ValueError, "passo temporal"):
                    heat_step(self.initial, self.source, self.grid, dt, self.prepared)

    def test_estouro_na_montagem_do_lado_direito(self):
        field = np.full_like(self.initial, np.finfo(np.float64).max)
        with self.assertRaises(FloatingPointError):
            heat_step(field, self.source, self.grid, self.dt, self.prepared)


    def test_parametros_incompativeis_com_a_preparacao(self):
        for grid, dt, kappa in (
            (self.grid, self.dt / 2, 1.0),
            (dict(self.grid, dx=2 * self.grid["dx"]), self.dt, 1.0),
            (dict(self.grid, dy=2 * self.grid["dy"]), self.dt, 1.0),
            (self.grid, self.dt, 0.25),
        ):
            with self.subTest(dt=dt, dx=grid["dx"], dy=grid["dy"], kappa=kappa):
                with self.assertRaisesRegex(ValueError, "preparação.*incompatível"):
                    heat_step(self.initial, self.source, grid, dt, self.prepared, kappa=kappa)

    def test_difusividade_nao_unitaria_e_nula(self):
        initial = 0.25 * self.mode
        for kappa in (0.25, 0.0):
            with self.subTest(kappa=kappa):
                prepared = prepare_adi(self.grid, self.dt, kappa=kappa)
                result = heat_step(initial, self.source, self.grid, self.dt, prepared, kappa=kappa)
                amplitude = amplitude_discreta(0.25, self.grid, self.dt, kappa=kappa)
                np.testing.assert_allclose(result, amplitude * self.mode, rtol=0, atol=1e-12)


class TestHeatImplicitLoop(unittest.TestCase):
    def setUp(self):
        self.grid, self.initial, self.source, self.mode = create_heat_case(20, 50)
        self.dt = 2 / 41

    def test_para_por_tolerancia_com_uma_unica_preparacao(self):
        initial_copy = self.initial.copy()
        source_copy = self.source.copy()
        with patch("src.python.heat_implicit.prepare_adi", wraps=prepare_adi) as prepare:
            result = solve_heat(self.initial, self.source, self.grid, self.dt, 1e-6, 1000)

        prepare.assert_called_once_with(self.grid, self.dt, kappa=1.0)
        self.assertEqual(result["stop_reason"], "tolerance")
        self.assertEqual(result["iterations"], 5)
        self.assertLess(result["epsilon"], 1e-6)
        self.assertEqual(len(result["epsilon_history"]), 5)
        self.assertEqual(result["epsilon_history"][-1], result["epsilon"])
        self.assertLess(result["stationary_residual"], 1e-5)

        amplitude = 0.0
        for _ in range(4):
            amplitude = amplitude_discreta(amplitude, self.grid, self.dt)
        final_amplitude = amplitude_discreta(amplitude, self.grid, self.dt)
        previous_field = amplitude * self.mode
        expected = final_amplitude * self.mode
        cell_area = self.grid["dx"] * self.grid["dy"]
        expected_epsilon = np.sqrt(cell_area * np.sum((expected - previous_field) ** 2))

        np.testing.assert_allclose(result["u"], expected, rtol=0, atol=1e-12)
        self.assertAlmostEqual(result["epsilon"], expected_epsilon, delta=1e-12)
        np.testing.assert_array_equal(self.initial, initial_copy)
        np.testing.assert_array_equal(self.source, source_copy)

    def test_para_no_limite_e_retorna_o_ultimo_avanco(self):
        result = solve_heat(self.initial, self.source, self.grid, self.dt, 1e-6, 1)

        self.assertEqual(result["stop_reason"], "max_iter")
        self.assertEqual(result["iterations"], 1)
        self.assertGreaterEqual(result["epsilon"], 1e-6)
        expected = amplitude_discreta(0.0, self.grid, self.dt) * self.mode
        np.testing.assert_allclose(result["u"], expected, rtol=0, atol=1e-12)

    def test_limiar_estrito_e_tolerancia_no_ultimo_passo(self):
        first = solve_heat(self.initial, self.source, self.grid, self.dt, 1e-6, 1)
        epsilon = first["epsilon"]
        equal = solve_heat(self.initial, self.source, self.grid, self.dt, epsilon, 1)
        above = solve_heat(
            self.initial, self.source, self.grid, self.dt, np.nextafter(epsilon, np.inf), 1
        )
        self.assertEqual(equal["stop_reason"], "max_iter")
        self.assertEqual(above["stop_reason"], "tolerance")
        self.assertEqual(above["iterations"], 1)

    def test_incremento_pequeno_com_norma_representavel(self):
        source = np.full_like(self.initial, 1e-200)
        result = solve_heat(self.initial, source, self.grid, self.dt, 1e-210, 1)
        expected = (self.dt * 1e-200) * np.sqrt(self.grid["lx"] * self.grid["ly"])

        self.assertEqual(result["stop_reason"], "max_iter")
        np.testing.assert_allclose(result["epsilon"], expected, rtol=1e-12, atol=0)

    def test_residuo_requerido_impede_parada_prematura(self):
        result = solve_heat(
            self.initial, self.source, self.grid, 1e-9, 1e-6, 2, residual_tol=1e-5
        )
        self.assertEqual(result["stop_reason"], "max_iter")
        self.assertEqual(result["iterations"], 2)
        self.assertLess(result["epsilon"], 1e-6)
        self.assertGreater(result["stationary_residual"], 49)
        self.assertEqual(len(result["epsilon_history"]), 2)

        converged = solve_heat(
            self.initial, self.source, self.grid, self.dt, 1e-6, 5, residual_tol=1e-5
        )
        self.assertEqual(converged["stop_reason"], "tolerance")
        self.assertEqual(converged["iterations"], 5)
        self.assertLessEqual(converged["stationary_residual"], 1e-5)

    def test_tolerancia_de_residuo_invalida(self):
        for residual_tol in (0.0, -1.0, np.inf, np.nan):
            with self.subTest(residual_tol=residual_tol):
                with self.assertRaisesRegex(ValueError, "tolerância do resíduo"):
                    solve_heat(
                        self.initial, self.source, self.grid, self.dt, 1e-6, 1,
                        residual_tol=residual_tol
                    )

    def test_laco_e_residuo_com_difusividade_personalizada(self):
        kappa = 0.25
        result = solve_heat(
            self.initial, self.source, self.grid, self.dt, 1e-8, 200,
            kappa=kappa, residual_tol=1e-7
        )
        self.assertEqual(result["stop_reason"], "tolerance")
        self.assertLessEqual(result["stationary_residual"], 1e-7)

        amplitude = 0.0
        for _ in range(result["iterations"]):
            amplitude = amplitude_discreta(amplitude, self.grid, self.dt, kappa=kappa)
        np.testing.assert_allclose(result["u"], amplitude * self.mode, rtol=0, atol=1e-12)

    def test_parametros_de_parada_invalidos(self):
        for tol in (0.0, -1e-6, np.inf, np.nan):
            with self.subTest(tol=tol):
                with self.assertRaisesRegex(ValueError, "tolerância"):
                    solve_heat(self.initial, self.source, self.grid, self.dt, tol, 1)
        for max_iter in (0, -1, 1.5, True):
            with self.subTest(max_iter=max_iter):
                with self.assertRaisesRegex(ValueError, "limite de passos"):
                    solve_heat(self.initial, self.source, self.grid, self.dt, 1e-6, max_iter)


if __name__ == "__main__":
    unittest.main()
