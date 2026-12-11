"""Desempenho computacional (etapa 13): estatísticas, medição, protocolo e equivalência.

Testa só os componentes criados na etapa 13. Os testes que executam processos
usam malhas e números de passos pequenos. Os testes de resultados leem os CSVs
gerados pelos benchmarks e por `analisa_desempenho` e são ignorados se eles
não existirem.
"""

import csv
import math
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

from experiments.desempenho.comum import estatisticas as est
from experiments.desempenho.comum import medicao, protocolo as pr

RESULTADOS = Path(__file__).parents[1] / "experiments" / "desempenho" / "resultados"


def _ler(nome):
    caminho = RESULTADOS / nome
    if not caminho.exists():
        raise unittest.SkipTest(f"{nome} ainda não foi gerado.")
    with caminho.open(encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


class EstatisticasTests(unittest.TestCase):
    def test_resumo_valores_conhecidos(self):
        r = est.resumo([1.0, 2.0, 3.0, 4.0, 10.0])
        self.assertEqual((r["n"], r["mediana"], r["minimo"], r["maximo"]), (5, 3.0, 1.0, 10.0))
        self.assertAlmostEqual(r["media"], 4.0)
        self.assertAlmostEqual(r["desvio"], math.sqrt(12.5))  # desvio amostral (ddof = 1)
        self.assertAlmostEqual(r["cv"], math.sqrt(12.5) / 4.0)

    def test_resumo_recusa_amostra_vazia_ou_nao_finita(self):
        for amostra in ([], [1.0, math.nan]):
            with self.assertRaises(ValueError):
                est.resumo(amostra)

    def test_speedup_e_reducao(self):
        self.assertEqual(est.razao(6.0, 2.0), 3.0)
        self.assertAlmostEqual(est.reducao_percentual(4.0, 1.0), 75.0)
        self.assertAlmostEqual(est.reducao_percentual(1.0, 2.0), -100.0)
        with self.assertRaises(ValueError):
            est.razao(1.0, 0.0)

    def test_razoes_pareadas(self):
        r = est.razoes_pareadas({0: 4.0, 1: 9.0}, {0: 2.0, 1: 3.0})
        self.assertEqual((r["minimo"], r["maximo"], r["mediana"]), (2.0, 3.0, 2.5))
        with self.assertRaises(ValueError):
            est.razoes_pareadas({0: 1.0}, {1: 1.0})

    def test_expoente_de_escala(self):
        celulas = [256, 1024, 4096, 16384]
        e = est.expoente_escala(celulas, [c ** 1.5 for c in celulas])
        for alfa in e["locais"]:
            self.assertAlmostEqual(alfa, 1.5)
        self.assertAlmostEqual(e["regressao"]["inclinacao"], 1.5)


class MedicaoTests(unittest.TestCase):
    def test_leitura_do_tempo_nas_duas_formatacoes(self):
        saida = "stat 0\ntempo_solver_s   8.8242000000000008E-03\n"
        self.assertEqual(medicao.valor(saida, "tempo_solver_s"), 8.8242000000000008e-03)
        self.assertEqual(medicao.valor("tempo_solver_s 1.5e+00", "tempo_solver_s"), 1.5)
        self.assertIsNone(medicao.valor(saida, "ausente"))

    @unittest.skipUnless(sys.platform == "win32", "medição de memória implementada para o Windows")
    def test_processo_externo_mede_tempo_cpu_e_memoria(self):
        # Aloca ~80 MiB e os toca: o pico residente deve refletir a alocação.
        codigo = "import numpy as np; a = np.ones(10_000_000); print(a.sum())"
        medidas, texto = medicao.executar([str(pr.PYTHON), "-c", codigo], pr.ambiente("python"), pr.ROOT)
        self.assertEqual(float(texto), 1e7)
        self.assertGreater(medidas["pico_memoria_residente_bytes"], 80e6)
        self.assertGreater(medidas["tempo_total_s"], 0.0)
        self.assertGreaterEqual(medidas["cpu_total_s"], 0.0)

    @unittest.skipUnless(sys.platform == "win32", "medição de memória implementada para o Windows")
    def test_processo_com_falha_nao_e_medicao_valida(self):
        with self.assertRaises(RuntimeError):
            medicao.executar([str(pr.PYTHON), "-c", "raise SystemExit(3)"], pr.ambiente("python"), pr.ROOT)


class ProtocoloTests(unittest.TestCase):
    def test_configuracoes_vem_da_etapa_11(self):
        for caso, malhas in pr.MALHAS.items():
            for n in malhas:
                _, registro = pr.registro_etapa11(caso, n)
                fisico = pr.configuracao(caso, n, "tempo_fisico")
                fixo = pr.configuracao(caso, n, "passos_fixos")
                self.assertEqual(fisico["dt"], registro["parametros"]["dt"])
                self.assertEqual(fixo["dt"], fisico["dt"])
                self.assertEqual(fixo["n_passos"], pr.PASSOS_FIXOS)
                self.assertEqual(fixo["passos_armazenados"], [pr.PASSOS_FIXOS])
                chave = "passos" if caso == "taylor_green" else "n_passos"
                self.assertEqual(fisico["n_passos"], registro["parametros"][chave])

    def test_malhas_pedidas(self):
        self.assertEqual(pr.MALHAS["taylor_green"], (16, 32, 64, 128, 256))
        self.assertEqual(pr.MALHAS["caso1"], (16, 32, 64))
        self.assertEqual(pr.MALHAS["caso3_01"], (32, 64, 128, 256))
        self.assertEqual((pr.AQUECIMENTOS, pr.REPETICOES), (3, 10))

    def test_execucao_serial(self):
        for variavel in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
            self.assertEqual(pr.AMBIENTE[variavel], "1")


@unittest.skipUnless(sys.platform == "win32", "medição de memória implementada para o Windows")
class EquivalenciaDosProcessosTests(unittest.TestCase):
    """Os processos medidos das duas linguagens fazem o mesmo cálculo (passos curtos)."""

    def _executar(self, config):
        from experiments.desempenho.benchmarks import executa_benchmarks as eb
        from experiments.fortran.comum import ponte

        if not ponte.executavel("run_case", pr.PERFIL).exists():
            self.skipTest("build Release ausente")
        with tempfile.TemporaryDirectory() as pasta:
            pasta = Path(pasta)
            comandos = eb.preparar(config, pasta)
            saidas, tempos = {}, {}
            for ling in pr.LINGUAGENS:
                saidas[ling] = pasta / f"saida_{ling}.bin"
                medidas, texto = medicao.executar(comandos[ling](saidas[ling]), pr.ambiente(ling), pr.ROOT)
                tempos[ling] = medicao.valor(texto, "tempo_solver_s")
                self.assertLess(tempos[ling], medidas["tempo_total_s"])
            linhas = eb.verificar(config, saidas)
            campos_f, registros_f = eb.ler_saida(config, saidas["fortran"])
            _, registros_p = eb.ler_saida(config, saidas["python"])
        for linha in linhas:
            self.assertLess(linha["dif_rel_max_python_fortran"], 1e-12, linha)
        self.assertEqual(registros_f.shape, registros_p.shape)
        self.assertEqual(registros_f.shape[0], config["n_passos"] + 1)
        return campos_f

    def test_taylor_green(self):
        config = dict(pr.configuracao("taylor_green", 16, "passos_fixos"), n_passos=5, passos_armazenados=[5])
        campos = self._executar(config)
        self.assertEqual(campos["u"].shape, (1, 16, 16))

    def test_kelvin_helmholtz(self):
        config = dict(pr.configuracao("caso1", 16, "passos_fixos"), n_passos=5, passos_armazenados=[0, 5])
        campos = self._executar(config)
        self.assertEqual(campos["chi"].shape, (2, 16, 16))


class ResultadosTests(unittest.TestCase):
    def test_medicoes_completas_e_preservadas(self):
        linhas = _ler("medicoes_brutas.csv")
        contagem = {}
        for l in linhas:
            if l["tipo"] == "medicao":
                contagem.setdefault((l["configuracao"], l["linguagem"]), set()).add(int(l["repeticao"]))
        esperadas = {pr.identificador(c) for c in pr.configuracoes()} | {"base_base_n000"}
        self.assertEqual({c for c, _ in contagem}, esperadas)
        for chave, reps in contagem.items():
            self.assertEqual(reps, set(range(pr.REPETICOES)), chave)
        self.assertTrue(any(l["tipo"] == "aquecimento" for l in linhas))

    def test_tempo_do_solver_dentro_do_tempo_total(self):
        for l in _ler("medicoes_brutas.csv"):
            if l["tempo_solver_s"]:
                self.assertLess(float(l["tempo_solver_s"]), float(l["tempo_total_s"]), l["configuracao"])

    def test_equivalencia_numerica_das_configuracoes_medidas(self):
        linhas = _ler("equivalencia.csv")
        self.assertEqual({l["configuracao"] for l in linhas}, {pr.identificador(c) for c in pr.configuracoes()})
        for l in linhas:
            self.assertLess(float(l["dif_rel_max_python_fortran"]), 1e-10, l)
            if l["referencia_etapa11"] != "não aplicável":
                for chave in ("fortran_bits_iguais_etapa11", "python_bits_iguais_etapa11",
                              "registros_iguais_etapa11"):
                    self.assertEqual(l[chave], "True", (l["configuracao"], chave))

    def test_comparacao_consistente_com_estatisticas(self):
        stats = {(l["configuracao"], l["linguagem"]): l for l in _ler("estatisticas.csv")}
        for c in _ler("comparacao.csv"):
            p, f = stats[(c["configuracao"], "python")], stats[(c["configuracao"], "fortran")]
            esperado = float(p["tempo_total_s_mediana"]) / float(f["tempo_total_s_mediana"])
            self.assertAlmostEqual(float(c["speedup_tempo_total"]), esperado, places=12)
            self.assertLessEqual(float(c["speedup_tempo_total_pares_min"]), float(c["speedup_tempo_total_pares_max"]))
        for s in stats.values():
            for m in ("tempo_total_s", "pico_memoria_residente_bytes"):
                self.assertLessEqual(float(s[f"{m}_minimo"]), float(s[f"{m}_mediana"]))
                self.assertLessEqual(float(s[f"{m}_mediana"]), float(s[f"{m}_maximo"]))

    def test_gargalos_somam_um(self):
        linhas = [l for l in _ler("perfil/gargalos.csv") if l["tipo"] == "exclusivo"]
        totais = {}
        for l in linhas:
            chave = (l["configuracao"], l["linguagem"])
            totais[chave] = totais.get(chave, 0.0) + float(l["fracao"])
        self.assertTrue(totais)
        for chave, total in totais.items():
            self.assertTrue(np.isclose(total, 1.0), chave)


if __name__ == "__main__":
    unittest.main()
