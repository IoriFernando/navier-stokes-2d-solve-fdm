import unittest
from math import fsum
from unittest.mock import patch

import numpy as np

from experiments.solver.validacao.valida_integracao import DT, RE, caso_acoplado
from src.python.adi import prepare_adi
from src.python.convection import convective_terms
from src.python.navier_stokes import advance_step, prepare_navier_stokes, solve_navier_stokes
from src.python.operators import divergence, laplacian
from src.python.poisson_fft import prepare_poisson_fft, solve_poisson_fft
from src.python.predictor import predictor
from src.python.projection import project_velocity


class TestNavierStokes(unittest.TestCase):
    def setUp(self):
        self.grid, self.campos = caso_acoplado(8, 6)
        self.zero = np.zeros((8, 6))

    def _estado_inicial(self):
        return solve_navier_stokes(*self.campos, self.grid, DT, RE, 0)[0]

    def _preditor_inicial(self, estado, preparado):
        return predictor(estado["u"], estado["v"], estado["p"], None, None,
                         self.grid, DT, RE, prepared=preparado)

    def test_preserva_estado_de_repouso(self):
        estado, dados = solve_navier_stokes(self.zero, self.zero, self.zero + 3, self.grid, DT, RE, 3)
        for nome in ("u", "v", "p", "Hu_anterior", "Hv_anterior"):
            np.testing.assert_array_equal(estado[nome], self.zero)
        self.assertTrue(all(item["energia_cinetica"] == 0 for item in dados))

    def test_preserva_velocidades_uniformes(self):
        u, v = self.zero + 2, self.zero - 1
        estado, dados = solve_navier_stokes(u, v, self.zero, self.grid, DT, RE, 4)
        np.testing.assert_array_equal(estado["u"], u)
        np.testing.assert_array_equal(estado["v"], v)
        self.assertTrue(all(item["energia_cinetica"] == dados[0]["energia_cinetica"] for item in dados))

    def test_primeiro_avanco_sem_historico_convectivo(self):
        with patch("src.python.navier_stokes.predictor", wraps=predictor) as preditor:
            solve_navier_stokes(*self.campos, self.grid, DT, RE, 1)
        self.assertEqual(preditor.call_count, 1)
        self.assertEqual(preditor.call_args.args[3:5], (None, None))

    def test_historico_armazena_termos_atuais_e_alimenta_ab2(self):
        preparado = prepare_navier_stokes(self.grid, DT, RE)
        inicial = self._estado_inicial()
        primeiro = advance_step(inicial, self.grid, DT, RE, preparado)
        for nome, termo in zip(("Hu_anterior", "Hv_anterior"), convective_terms(*self.campos[:2], self.grid)):
            np.testing.assert_array_equal(primeiro[nome], termo)
        with patch("src.python.navier_stokes.predictor", wraps=predictor) as preditor:
            segundo = advance_step(primeiro, self.grid, DT, RE, preparado)
        self.assertIs(preditor.call_args.args[3], primeiro["Hu_anterior"])
        self.assertIs(preditor.call_args.args[4], primeiro["Hv_anterior"])
        termos = convective_terms(primeiro["u"], primeiro["v"], self.grid)
        for nome, termo in zip(("Hu_anterior", "Hv_anterior"), termos):
            np.testing.assert_array_equal(segundo[nome], termo)

    def test_avanco_concorda_com_composicao_dos_modulos(self):
        preparado = prepare_navier_stokes(self.grid, DT, RE)
        inicial = self._estado_inicial()
        u_star, v_star, _, _ = self._preditor_inicial(inicial, preparado[0])
        u, v, p, _ = project_velocity(u_star, v_star, inicial["p"], self.grid, DT, RE, preparado[1])
        estado = advance_step(inicial, self.grid, DT, RE, preparado)
        for nome, campo in zip(("u", "v", "p"), (u, v, p - np.mean(p))):
            np.testing.assert_allclose(estado[nome], campo, rtol=0, atol=1e-14)

    def test_intermediaria_divergente_e_corrigida_incompressivel(self):
        preparado = prepare_navier_stokes(self.grid, DT, RE)
        inicial = self._estado_inicial()
        u_star, v_star, _, _ = self._preditor_inicial(inicial, preparado[0])
        div_star = np.max(np.abs(divergence(u_star, v_star, self.grid)))
        estado, dados = solve_navier_stokes(*self.campos, self.grid, DT, RE, 1)
        self.assertGreater(div_star, 1e-5)
        self.assertEqual(estado["divergencia_intermediaria"], div_star)
        self.assertLessEqual(dados[1]["divergencia_normalizada"], 1e-12)

    def test_equacao_12_20_com_correcao_difusiva_da_pressao(self):
        preparado = prepare_navier_stokes(self.grid, DT, RE)
        inicial = self._estado_inicial()
        u_star, v_star, _, _ = self._preditor_inicial(inicial, preparado[0])
        rhs = divergence(u_star, v_star, self.grid) / DT
        phi = solve_poisson_fft(rhs, preparado[1])
        termo_viscoso = DT / (2 * RE) * laplacian(phi, self.grid)
        esperado = inicial["p"] + phi - termo_viscoso
        estado = advance_step(inicial, self.grid, DT, RE, preparado)
        self.assertGreater(np.max(np.abs(termo_viscoso)), 1e-5)
        np.testing.assert_allclose(estado["p"], esperado - np.mean(esperado), rtol=0, atol=1e-14)
        self.assertLessEqual(estado["residuo_poisson"], 1e-12 * np.max(np.abs(rhs)))

    def test_pressao_media_nula_inclusive_na_inicializacao(self):
        u, v, p = self.campos
        estado, dados = solve_navier_stokes(u, v, p + 3, self.grid, DT, RE, 3)
        self.assertLessEqual(abs(np.mean(estado["p"])), 1e-14)
        self.assertTrue(all(abs(item["pressao_media"]) <= 1e-14 for item in dados))

    def test_conservacao_global_da_quantidade_de_movimento(self):
        passos = 20
        _, dados = solve_navier_stokes(*self.campos, self.grid, DT, RE, passos)
        escala = self.grid["lx"] * self.grid["ly"] * max(1.0, dados[0]["u_max"], dados[0]["v_max"])
        limite = 64 * np.finfo(np.float64).eps * (passos + 1) * escala
        for chave in ("momento_x", "momento_y"):
            self.assertGreater(abs(dados[0][chave]), 1.0)
            for item in dados:
                self.assertLessEqual(abs(item[chave] - dados[0][chave]), limite)

    def test_preparacoes_reutilizadas_e_um_poisson_por_avanco(self):
        with patch("src.python.navier_stokes.prepare_adi", wraps=prepare_adi) as adi, patch(
            "src.python.navier_stokes.prepare_poisson_fft", wraps=prepare_poisson_fft
        ) as fft, patch("src.python.projection.solve_poisson_fft", wraps=solve_poisson_fft) as poisson, patch(
            "src.python.navier_stokes.predictor", wraps=predictor
        ) as preditor:
            solve_navier_stokes(*self.campos, self.grid, DT, RE, 4)
        adi.assert_called_once_with(self.grid, DT, kappa=1 / RE)
        fft.assert_called_once_with(self.grid["nx"], self.grid["ny"], self.grid["dx"], self.grid["dy"])
        self.assertEqual(poisson.call_count, 4)
        self.assertEqual(preditor.call_count, 4)
        for call in poisson.call_args_list:
            self.assertIs(call.args[1], poisson.call_args_list[0].args[1])
        for call in preditor.call_args_list:
            self.assertIs(call.kwargs["prepared"], preditor.call_args_list[0].kwargs["prepared"])

    def test_diagnosticos_conferidos_com_os_campos(self):
        estado, dados = solve_navier_stokes(*self.campos, self.grid, DT, RE, 2)
        u, v, p = (estado[nome] for nome in ("u", "v", "p"))
        dx, dy = self.grid["dx"], self.grid["dy"]
        d = np.max(np.abs(divergence(u, v, self.grid)))
        escala = np.max(np.abs(u)) / dx + np.max(np.abs(v)) / dy
        esperado = dict(divergencia_max=d, divergencia_normalizada=d / escala,
                        energia_cinetica=0.5 * dx * dy * (fsum((u**2).flat) + fsum((v**2).flat)),
                        momento_x=dx * dy * fsum(u.flat), momento_y=dx * dy * fsum(v.flat),
                        cfl=DT * escala, pressao_media=fsum(p.flat) / p.size)
        for nome, valor in esperado.items():
            with self.subTest(nome=nome):
                self.assertAlmostEqual(dados[-1][nome], valor, delta=2e-14)

    def test_multiplos_passos_com_tempo_e_iteracoes_consistentes(self):
        estado, dados = solve_navier_stokes(*self.campos, self.grid, DT, RE, 12)
        self.assertEqual([item["iteracao"] for item in dados], list(range(13)))
        np.testing.assert_allclose([item["tempo"] for item in dados], DT * np.arange(13), rtol=0, atol=1e-15)
        self.assertEqual(estado["iteracao"], 12)
        self.assertGreater(np.max(np.abs(estado["u"] - self.campos[0])), 1e-5)
        self.assertTrue(all(np.isfinite(valor) for item in dados for valor in item.values() if valor is not None))

    def test_preserva_os_campos_de_entrada(self):
        originais = [campo.copy() for campo in self.campos]
        for campo in self.campos:
            campo.setflags(write=False)
        estado, _ = solve_navier_stokes(*self.campos, self.grid, DT, RE, 4)
        for nome, campo, original in zip(("u", "v", "p"), self.campos, originais):
            np.testing.assert_array_equal(campo, original)
            self.assertFalse(np.shares_memory(estado[nome], campo))

    def test_campos_e_historicos_em_float64(self):
        u, v = self.zero.astype(np.float32) + 1.5, self.zero.astype(np.int32) - 2
        estado, _ = solve_navier_stokes(u, v, self.zero.astype(np.float32), self.grid, DT, RE, 2)
        for nome in ("u", "v", "p", "Hu_anterior", "Hv_anterior"):
            self.assertEqual(estado[nome].dtype, np.float64)

    def test_rejeita_entradas_invalidas_e_campo_inicial_divergente(self):
        for dt, re, passos in ((0, RE, 1), (np.nan, RE, 1), (DT, -1, 1), (DT, np.inf, 1),
                               (DT, RE, -1), (DT, RE, 1.5), (DT, RE, True)):
            with self.subTest(dt=dt, re=re, passos=passos):
                with self.assertRaises(ValueError):
                    solve_navier_stokes(*self.campos, self.grid, dt, re, passos)
        for i in range(3):
            for invalido, mensagem in ((self.zero.T, "forma"), (self.zero + np.nan, "finitos")):
                campos = list(self.campos)
                campos[i] = invalido
                with self.subTest(campo=i, mensagem=mensagem):
                    with self.assertRaisesRegex(ValueError, mensagem):
                        solve_navier_stokes(*campos, self.grid, DT, RE, 1)
        divergente = self.zero.copy()
        divergente[0, 0] = 1
        with self.assertRaisesRegex(ValueError, "velocidades iniciais.*divergência"):
            solve_navier_stokes(divergente, self.zero, self.zero, self.grid, DT, RE, 1)
        with self.assertRaisesRegex(ValueError, "espaçamento"):
            solve_navier_stokes(*self.campos, dict(self.grid, dx=0), DT, RE, 0)

    def test_zero_passos_retorna_so_o_diagnostico_inicial(self):
        u, v, p = self.campos
        with patch("src.python.navier_stokes.prepare_navier_stokes") as preparar:
            estado, dados = solve_navier_stokes(u, v, p + 2, self.grid, DT, RE, 0)
        preparar.assert_not_called()
        self.assertEqual(len(dados), 1)
        self.assertEqual((estado["tempo"], estado["iteracao"]), (0.0, 0))
        self.assertIsNone(estado["Hu_anterior"])
        self.assertIsNone(estado["Hv_anterior"])
        self.assertIsNone(dados[0]["divergencia_intermediaria"])
        self.assertIsNone(dados[0]["residuo_poisson"])
        np.testing.assert_array_equal(estado["u"], u)
        np.testing.assert_array_equal(estado["v"], v)
        np.testing.assert_allclose(estado["p"], p - np.mean(p), rtol=0, atol=1e-14)

    def test_estado_anterior_e_preservado_quando_o_avanco_falha(self):
        preparado = prepare_navier_stokes(self.grid, DT, RE)
        anterior = advance_step(self._estado_inicial(), self.grid, DT, RE, preparado)
        copia = {key: value.copy() if isinstance(value, np.ndarray) else value
                 for key, value in anterior.items()}
        falhas = ({"side_effect": FloatingPointError("Falha de Poisson")},
                  {"return_value": (self.zero + np.nan, self.zero, self.zero, self.zero)})
        for falha in falhas:
            with patch("src.python.navier_stokes.project_velocity", **falha):
                with self.assertRaises(FloatingPointError):
                    advance_step(anterior, self.grid, DT, RE, preparado)
            self.assertEqual(anterior.keys(), copia.keys())
            for nome, valor in copia.items():
                if isinstance(valor, np.ndarray):
                    np.testing.assert_array_equal(anterior[nome], valor)
                else:
                    self.assertEqual(anterior[nome], valor)


if __name__ == "__main__":
    unittest.main()
