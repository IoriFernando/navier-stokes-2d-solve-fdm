"""Refinamento de malha (etapa 11): transferência, retomada, protocolo e resultados.

Testa só as rotinas criadas na etapa 11. A integração de Taylor–Green em 16^2
usa uma pasta temporária e exige build/release com run_component; sem o
executável, o teste é ignorado (um teste ignorado não valida o Fortran).
"""

import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from experiments.fortran.comum import ponte
from experiments.refinamento.casos import casos_fisicos as cf
from experiments.refinamento.casos import taylor_green as ctg
from experiments.refinamento.comum import execucoes, protocolo
from experiments.refinamento.comum.transferencia import TIPOS, normas, restringir, restringir_para
from src.python.grid import create_grid

RESULTADOS = Path(__file__).parents[1] / "experiments" / "refinamento" / "resultados"


class TransferenciaTests(unittest.TestCase):
    def setUp(self):
        self.fina = create_grid(2.0, 1.0, 16, 16)
        self.grossa = create_grid(2.0, 1.0, 8, 8)

    def _amostra(self, grid, funcao, posicao):
        x, y = grid[posicao]
        return funcao(x[:, None], y[None, :])

    def test_restricao_exata_para_funcao_linear_na_direcao_media(self):
        # A média de dois pontos é exata para funções lineares na direção da média.
        def funcao(x, y):
            return 3.0 * x - 2.0 * y + 0.5
        for campo, posicao in (("u", "u"), ("v", "v"), ("p", "p")):
            with self.subTest(campo=campo):
                fino = self._amostra(self.fina, funcao, posicao)
                esperado = self._amostra(self.grossa, funcao, posicao)
                np.testing.assert_allclose(restringir(fino, TIPOS[campo]), esperado, rtol=0, atol=1e-14)

    def test_injecao_nos_vertices(self):
        x, y = self.fina["x_primary"], self.fina["y_primary"]
        fino = np.sin(x)[:, None] * np.cos(3 * y)[None, :]
        xg, yg = self.grossa["x_primary"], self.grossa["y_primary"]
        np.testing.assert_array_equal(restringir(fino, "vertice"), np.sin(xg)[:, None] * np.cos(3 * yg)[None, :])

    def test_media_dos_centros_e_fluxo_nas_faces(self):
        campo = np.random.default_rng(11).standard_normal((16, 16))
        self.assertAlmostEqual(float(np.mean(restringir(campo, "centro"))), float(np.mean(campo)), places=14)
        # Fluxo pela face grossa (H = 2h) = soma dos fluxos das duas faces finas.
        np.testing.assert_allclose(2 * restringir(campo, "u"), campo[0::2, 0::2] + campo[0::2, 1::2], atol=1e-15)
        np.testing.assert_allclose(2 * restringir(campo, "v"), campo[0::2, 0::2] + campo[1::2, 0::2], atol=1e-15)

    def test_restricoes_sucessivas_e_entradas_invalidas(self):
        campo = np.random.default_rng(3).standard_normal((32, 32))
        for tipo in ("centro", "u", "v", "vertice"):
            np.testing.assert_array_equal(restringir_para(campo, tipo, 8), restringir(restringir(campo, tipo), tipo))
        with self.assertRaises(ValueError):
            restringir(np.zeros((15, 16)), "centro")
        with self.assertRaises(ValueError):
            restringir(np.zeros((16, 16)), "aresta")
        with self.assertRaises(ValueError):
            restringir_para(np.zeros((24, 24)), "centro", 16)

    def test_normas(self):
        e = np.full((4, 4), 2.0)
        r = np.ones((4, 4))
        medida = normas(e, r, 0.5, 0.25)
        self.assertAlmostEqual(medida["l2"], np.sqrt(0.125) * 8.0)
        self.assertEqual(medida["linf"], 2.0)
        self.assertAlmostEqual(medida["l2_rel"], 2.0)
        self.assertEqual(normas(e, r, 0.5, 0.25, media_nula=True)["l2"], 0.0)
        self.assertIsNone(normas(e, np.zeros((4, 4)), 1.0, 1.0)["l2_rel"])


class ExecucoesTests(unittest.TestCase):
    def test_salva_carrega_e_retoma_sem_reexecutar(self):
        with tempfile.TemporaryDirectory() as pasta:
            chamadas = []

            def executar():
                chamadas.append(1)
                return dict(status="concluido"), dict(a=np.arange(3.0))

            p = dict(n=16, dt=0.1)
            r1, a1, reap1 = execucoes.obter("x", p, executar, pasta)
            r2, a2, reap2 = execucoes.obter("x", p, executar, pasta)
            self.assertEqual((len(chamadas), reap1, reap2), (1, False, True))
            np.testing.assert_array_equal(a1["a"], a2["a"])
            self.assertEqual(r2["identificador"], "x")
            with self.assertRaises(ValueError):
                execucoes.carregar("x", dict(n=32, dt=0.1), pasta)
            with self.assertRaises(FileExistsError):
                execucoes.salvar("x", p, {}, dict(a=np.zeros(1)), pasta)

    def test_execucao_interrompida_e_refeita(self):
        with tempfile.TemporaryDirectory() as pasta:
            np.savez(Path(pasta) / "y.npz", a=np.zeros(2))  # npz sem JSON: interrompida
            self.assertIsNone(execucoes.carregar("y", {}, pasta))
            _, arrays, reaproveitada = execucoes.obter("y", {}, lambda: ({}, dict(a=np.ones(2))), pasta)
            self.assertFalse(reaproveitada)
            np.testing.assert_array_equal(arrays["a"], np.ones(2))


class ProtocoloTests(unittest.TestCase):
    def test_cfl_de_taylor_green_preservado_em_256(self):
        # Taxa advectiva inicial 2/h com |u|, |v| <= 1: CFL = dt 2N/(2 pi).
        cfl = {n: protocolo.TG_TEMPO_FINAL / protocolo.TG_PASSOS_BASE[n] * 2 * n / (2 * np.pi)
               for n in protocolo.MALHAS}
        self.assertAlmostEqual(cfl[256], cfl[128])
        self.assertTrue(all(protocolo.TG_PASSOS_BASE[n] == 160 for n in (16, 32, 64, 128)))

    def test_agenda_comum_a_todas_as_malhas_de_cada_caso(self):
        for label, caso in protocolo.CASOS_FISICOS.items():
            with self.subTest(label=label):
                argumento = protocolo.argumento_inicial(label, cf.argumento_minimo(label, max(caso["malhas"])))
                agendas = {n: cf.agenda(label, n, argumento)[2:] for n in caso["malhas"]}
                self.assertEqual(len({(dt, n_passos, tuple(passos)) for dt, n_passos, passos in agendas.values()}), 1)
                self.assertTrue(set(caso["malhas_python"]) <= set(caso["malhas"]))

    def test_dipolo_recusa_16_e_kh_preserva_razao_de_aspecto(self):
        with self.assertRaises(ValueError):
            cf.agenda("caso3_01", 16, 1607)
        grid = cf.agenda("caso1", 32, 120)[0]
        self.assertAlmostEqual(grid["dx"], 2 * grid["dy"])


@unittest.skipUnless(ponte.executavel("run_component", protocolo.PERFIL).exists(),
                     "build/release/run_component ausente")
class TaylorGreenPequenoTests(unittest.TestCase):
    def test_execucao_16_python_e_fortran(self):
        with tempfile.TemporaryDirectory() as pasta:
            rp, ap, _ = ctg.obter("python", 16, 160, pasta)
            rf, af, _ = ctg.obter("fortran", 16, 160, pasta)
        for campo in ("u", "v", "p", "omega"):
            self.assertLess(ponte.diferenca(af[campo], ap[campo])["rel"], 64 * 161 * ponte.EPS)
        # Mesmo erro L2 de u registrado na etapa 9 para 16^2 e dt = 1/160.
        self.assertAlmostEqual(rp["erro_l2_final"]["u"], 0.0065853939284248675, delta=1e-17)
        self.assertEqual(ap["diagnosticos"].shape, (161, 13))


@unittest.skipUnless((RESULTADOS / "refinamento.json").exists(), "resultados da etapa 11 ausentes")
class ResultadosTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dados = json.loads((RESULTADOS / "refinamento.json").read_text(encoding="utf-8"))

    def test_fracao_temporal_de_taylor_green(self):
        for linha in self.dados["taylor_green"]["fracoes"]:
            for campo in ("u", "v", "omega", "p_alinhada"):
                self.assertLess(linha[campo], 0.01, (linha["linguagem"], linha["n"], campo))

    def test_equivalencia_python_fortran_nos_casos(self):
        for linha in self.dados["casos"]["python_fortran"]:
            self.assertTrue(linha["equivalente"], (linha["caso"], linha["n"]))

    def test_criterios_absolutos_e_cfl(self):
        for linha in self.dados["casos"]["diagnosticos"]:
            self.assertLess(linha["div_max"], 1e-10)
            self.assertLess(abs(linha["deriva_massa_chi"]), 1e-10)
            self.assertTrue(linha["cfl_dentro_do_alvo"])


if __name__ == "__main__":
    unittest.main()
