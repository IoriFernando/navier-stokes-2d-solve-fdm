"""Casos físicos da etapa 9: Python × Fortran (microetapa 10.14).

Integra as seis configurações com `run_case` e compara com os resultados
salvos da etapa 9, pelos critérios de `valida_casos_fisicos.py`. Não escreve
arquivos. Os testes de execução exigem build/debug e build/release com
run_case. Sem eles, são ignorados: um teste ignorado não valida o Fortran.
"""

import unittest

from experiments.fortran.comum import ponte
from experiments.fortran.validacao import valida_casos_fisicos as vcf
from experiments.solver.comum import passive_scalar_common as psc


class InfraestruturaTests(unittest.TestCase):
    def test_agenda_reproduz_configuracao_salva(self):
        for label in psc.CASES:
            with self.subTest(label=label):
                config, campos, linhas = vcf.referencia(label)
                _, _, _, passos = vcf.agenda(label, config)
                self.assertEqual(len(passos), len(campos["times"]))
                self.assertEqual(passos[0], 0)
                self.assertEqual(passos[-1], config["n_steps"])
                self.assertEqual(len(linhas), config["n_steps"] + 1)
                for passo, tempo in zip(passos, campos["times"]):
                    self.assertEqual(float(linhas[passo]["time"]), float(tempo))

    def test_parametros_do_namelist(self):
        config, _, _ = vcf.referencia("caso1")
        grid, re, _, passos = vcf.agenda("caso1", config)
        nml = vcf.parametros("caso1", grid, re, config, passos)
        self.assertEqual((nml["caso"], nml["n_steps"], nml["dt"]), (1, 420, 0.0025))
        self.assertEqual(nml["lambda_x"], psc.case1.CONFIG.lambda_x)
        config, _, _ = vcf.referencia("caso4_01")
        grid, re, _, passos = vcf.agenda("caso4_01", config)
        nml = vcf.parametros("caso4_01", grid, re, config, passos)
        self.assertEqual((nml["caso"], nml["psi0"], nml["pe"]), (4, 0.1, 1000.0))


class ExecucaoFortranTests(unittest.TestCase):
    def _exigir(self, perfil):
        if not ponte.executavel("run_case", perfil).exists():
            self.skipTest(f"build/{perfil} sem run_case: compile o perfil {perfil}. "
                          "Teste ignorado não valida o Fortran.")

    def _verificar(self, perfil):
        self._exigir(perfil)
        resumos, _, _, _ = vcf.executar((perfil,))
        self.assertEqual(len(resumos), 6)
        reprovados = [r["configuracao"] for r in resumos if not r["aprovado"]]
        self.assertEqual(reprovados, [])
        for r in resumos:
            with self.subTest(configuracao=r["configuracao"]):
                self.assertLessEqual(r["dif_rel_max"], r["limite"])
                self.assertLessEqual(r["condicao_inicial_rel_max"], 64 * ponte.EPS)
                self.assertLess(r["absolutos"]["div_max"], 1e-10)
                self.assertLess(r["absolutos"]["deriva_massa_chi"], 1e-10)
                self.assertTrue(r["nucleos_iguais"])

    def test_debug_equivale_ao_python(self):
        self._verificar("debug")

    def test_release_equivale_ao_python(self):
        self._verificar("release")

    def test_entradas_invalidas(self):
        self._exigir("release")
        base = dict(caso=3, lx=1.0, ly=1.0, nx=64, ny=64, re=1000.0, pe=1000.0, dt=0.05, n_steps=2,
                    psi0=0.01, n_snapshots=1, snapshot_steps=[0])
        for alteracao, esperado in ((dict(caso=5), 1), (dict(n_steps=-1), 1),
                                    (dict(snapshot_steps=[3]), 1), (dict(psi0=-0.1), 2),
                                    (dict(lx=2.0), 2)):
            with self.subTest(alteracao=alteracao):
                stat, _ = ponte.executar("run_case", "release", dict(base, **alteracao),
                                         grupo="caso_fisico")
                self.assertEqual(stat, esperado)


if __name__ == "__main__":
    unittest.main()
