"""Erro e convergência (etapa 12): normas, ordens, regressão e consistência das tabelas.

Testa só as rotinas criadas na etapa 12. Os testes de resultados leem os CSVs
gerados por `analisa_convergencia` e são ignorados se eles não existirem.
"""

import csv
import math
import unittest
from pathlib import Path

import numpy as np

from experiments.convergencia.comum import metricas as m
from experiments.refinamento.comum.transferencia import restringir_para

RESULTADOS = Path(__file__).parents[1] / "experiments" / "convergencia" / "resultados"


class NormasTests(unittest.TestCase):
    def test_valores_conhecidos(self):
        e = np.array([[3.0, -4.0], [0.0, 0.0]])
        r = np.ones((2, 2))
        medida = m.normas(e, r, 0.5, 2.0)  # área da célula 1
        self.assertEqual((medida["l1"], medida["l2"], medida["linf"]), (7.0, 5.0, 4.0))
        self.assertEqual((medida["l1_rel"], medida["l2_rel"], medida["linf_rel"]), (7.0 / 4, 2.5, 4.0))

    def test_l2_coincide_com_a_definicao_da_etapa_9(self):
        from experiments.projection.validation import _l2
        from src.python.grid import create_grid

        grid = create_grid(2 * math.pi, 2 * math.pi, 16, 16)
        e = np.random.default_rng(5).standard_normal((16, 16))
        self.assertAlmostEqual(m.normas(e, e, grid["dx"], grid["dy"])["l2"], _l2(e, grid), places=14)

    def test_media_nula_referencia_nula_e_dados_invalidos(self):
        e = np.full((3, 3), 2.0)
        self.assertEqual(m.normas(e, e, 1.0, 1.0, media_nula=True)["l2"], 0.0)
        self.assertIsNone(m.normas(e, np.zeros((3, 3)), 1.0, 1.0)["l2_rel"])
        with self.assertRaises(FloatingPointError):
            m.normas(np.array([[np.nan]]), np.ones((1, 1)), 1.0, 1.0)
        with self.assertRaises(ValueError):
            m.normas(np.zeros((2, 2)), np.zeros((3, 3)), 1.0, 1.0)


class OrdensTests(unittest.TestCase):
    def test_ordem_local_razao_dois_e_generalizada(self):
        self.assertAlmostEqual(m.ordem_local(4.0, 1.0, 0.2, 0.1), 2.0)
        self.assertAlmostEqual(m.ordem_local(9.0, 1.0, 0.3, 0.1), 2.0)  # razão 3
        self.assertAlmostEqual(m.ordem_local(1.5**2, 1.0, 1.5, 1.0), 2.0)  # razão não inteira

    def test_erros_nulos_ou_nao_finitos_nao_tem_ordem(self):
        for e1, e2 in ((0.0, 1.0), (1.0, 0.0), (math.nan, 1.0), (1.0, math.inf), (None, 1.0)):
            self.assertIsNone(m.ordem_local(e1, e2, 0.2, 0.1))
        with self.assertRaises(ValueError):
            m.ordem_local(1.0, 1.0, 0.1, 0.1)
        self.assertEqual(m.ordens_locais([0.4, 0.2, 0.1], [16.0, 0.0, 1.0]), [None, None])

    def test_regressao_loglog(self):
        h = [0.4, 0.2, 0.1, 0.05]
        reg = m.regressao_loglog(h, [3 * x**2 for x in h])
        self.assertTrue(reg["suficiente"])
        self.assertAlmostEqual(reg["inclinacao"], 2.0, places=12)
        self.assertAlmostEqual(reg["r2"], 1.0, places=12)
        self.assertAlmostEqual(math.exp(reg["intercepto"]), 3.0, places=10)
        ruido = m.regressao_loglog(h, [3 * x**2 * f for x, f in zip(h, (1.0, 1.3, 0.8, 1.1))])
        self.assertLess(ruido["r2"], 1.0)

    def test_regressao_com_dados_insuficientes_ou_invalidos(self):
        reg = m.regressao_loglog([0.2, 0.1], [4.0, 1.0])
        self.assertFalse(reg["suficiente"])
        self.assertIsNone(reg["inclinacao"])
        reg = m.regressao_loglog([0.4, 0.2, 0.1, 0.05], [16.0, math.nan, 1.0, 0.0])
        self.assertEqual((reg["n_pontos"], reg["descartados"], reg["suficiente"]), (2, 2, False))

    def test_ordem_aparente_de_tres_malhas(self):
        # f_h = 1 + h^2 em h = 0,4; 0,2; 0,1.
        res = m.ordem_aparente(1.16, 1.04, 1.01)
        self.assertEqual(res["classificacao"], "monotônica")
        self.assertAlmostEqual(res["ordem"], 2.0, places=12)
        self.assertAlmostEqual(res["R"], 0.25, places=12)
        self.assertEqual(m.ordem_aparente(1.0, 1.1, 1.05)["classificacao"], "oscilatória")
        self.assertEqual(m.ordem_aparente(1.0, 1.1, 1.3)["classificacao"], "divergente")
        self.assertEqual(m.ordem_aparente(0.5, 0.5, 0.6)["classificacao"], "diferença nula")
        self.assertEqual(m.ordem_aparente(1.0, math.nan, 1.0)["classificacao"], "dado não finito")
        self.assertIsNone(m.ordem_aparente(1.0, 1.1, 1.05)["ordem"])


class ComparacaoEntreMalhasTests(unittest.TestCase):
    def test_diferencas_sucessivas_de_segunda_ordem(self):
        # Campo com erro de amostragem conhecido: média 2x2 de f suave em centros.
        def centros(n):
            x = (np.arange(n) + 0.5) / n
            return np.sin(2 * np.pi * x)[:, None] * np.cos(2 * np.pi * x)[None, :]
        campos = {n: centros(n) for n in (16, 32, 64, 128)}
        d = []
        for n in (16, 32, 64):
            fino = restringir_para(campos[2 * n], "centro", n)
            d.append(m.normas(campos[n] - fino, fino, 1 / n, 1 / n)["l2"])
        ordens = m.ordens_locais([1 / 16, 1 / 32, 1 / 64], d)
        for p in ordens:
            self.assertAlmostEqual(p, 2.0, delta=0.02)


@unittest.skipUnless((RESULTADOS / "tg_erros.csv").exists(), "resultados da etapa 12 ausentes")
class TabelasTests(unittest.TestCase):
    @staticmethod
    def _ler(nome):
        with (RESULTADOS / nome).open(encoding="utf-8", newline="") as arquivo:
            return list(csv.DictReader(arquivo))

    def test_ordens_espaciais_recalculadas_dos_erros(self):
        erros = self._ler("tg_erros.csv")
        for o in self._ler("tg_ordens_espaciais.csv"):
            if o["ordem"] == "":
                continue
            par = {int(e["n"]): float(e[o["norma"]]) for e in erros
                   if (e["serie"], e["linguagem"], e["campo"]) == (o["serie"], o["linguagem"], o["campo"])
                   and int(e["n"]) in (int(o["n_grossa"]), int(o["n_fina"]))}
            esperado = math.log2(par[int(o["n_grossa"])] / par[int(o["n_fina"])])
            self.assertAlmostEqual(float(o["ordem"]), esperado, places=12)

    def test_auditoria_sem_reprovacao(self):
        self.assertTrue(all(l["aprovado"] == "True" for l in self._ler("auditoria.csv")))

    def test_velocidades_de_segunda_ordem_e_pressao_bruta_sem_regime(self):
        regs = {(r["serie"], r["linguagem"], r["campo"], r["norma"], r["intervalo"]): r
                for r in self._ler("tg_regressoes_espaciais.csv")}
        for linguagem in ("python", "fortran"):
            for campo in ("u", "v", "omega", "p_alinhada"):
                r = regs[("protocolo", linguagem, campo, "l2", "16-256")]
                self.assertAlmostEqual(float(r["inclinacao"]), 2.0, delta=0.01)
                self.assertGreater(float(r["r2"]), 0.9999)
            self.assertLess(float(regs[("protocolo", linguagem, "p_bruta", "l2", "64-256")]["inclinacao"]), 1.0)

    def test_chi_do_dipolo_excluido_e_kh_python_ate_64(self):
        dif = self._ler("casos_diferencas.csv")
        self.assertFalse([d for d in dif if d["caso"] == "caso3_01" and d["campo"] == "chi"])
        self.assertEqual(max(int(d["n_comparada"]) for d in dif if d["caso"] == "caso1" and d["linguagem"] == "python"), 64)


if __name__ == "__main__":
    unittest.main()
