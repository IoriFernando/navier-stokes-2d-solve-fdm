"""Equivalência das propriedades numéricas Fortran × NumPy (microetapa 10.2).

Os testes de execução exigem os executáveis de build/debug e build/release.
Sem eles, são ignorados: um teste ignorado não valida a implementação Fortran.
"""

import unittest

import numpy as np

from experiments.fortran.validacao import valida_precisao as vp


def _saida_sintetica(**trocas):
    """Monta a saída esperada do Fortran a partir das referências do NumPy."""
    linhas = []
    for chave, valor in vp.referencias_numpy().items():
        valor = trocas.get(chave, valor)
        if chave in vp.REAIS:
            bits = int(np.float64(valor).view(np.int64))
            linhas.append(f"{chave} {valor!r} {bits}")
        elif chave in vp.LOGICOS:
            linhas.append(f"{chave} {'T' if valor else 'F'}")
        else:
            linhas.append(f"{chave} {valor}")
    return "\n".join(linhas)


class InterpretacaoTests(unittest.TestCase):
    def test_saida_consistente_e_aprovada(self):
        valores = vp.interpretar(_saida_sintetica())
        self.assertTrue(all(c["aprovada"] for c in vp.comparar(valores)))

    def test_rejeita_saida_incompleta_nao_finita_ou_bits_divergentes(self):
        with self.assertRaisesRegex(ValueError, "incompleta"):
            vp.interpretar("radix 2")
        with self.assertRaisesRegex(ValueError, "não finito"):
            vp.interpretar(_saida_sintetica(huge=float("inf")))
        texto = _saida_sintetica().replace(
            f"epsilon {float(np.finfo(np.float64).eps)!r}", "epsilon 2.3e-16")
        with self.assertRaisesRegex(ValueError, "padrão de bits"):
            vp.interpretar(texto)

    def test_detecta_propriedade_diferente(self):
        valores = vp.interpretar(_saida_sintetica(digits=24))
        reprovadas = [c["propriedade"] for c in vp.comparar(valores) if not c["aprovada"]]
        self.assertEqual(reprovadas, ["digits"])


class ExecucaoFortranTests(unittest.TestCase):
    def _verificar(self, perfil):
        if not vp.executavel(perfil).exists():
            self.skipTest(f"build/{perfil} sem test_precision: compile o perfil "
                          f"{perfil}. Teste ignorado não valida o Fortran.")
        resultado = vp.executar(perfil)
        self.assertEqual(resultado["codigo_saida"], 0, f"test_precision ({perfil}) falhou.")
        reprovadas = [f"{c['propriedade']}: Fortran {c['fortran']!r}, NumPy {c['numpy']!r}"
                      for c in resultado["comparacoes"] if not c["aprovada"]]
        self.assertEqual(reprovadas, [], "\n".join(reprovadas))

    def test_debug_corresponde_ao_numpy(self):
        self._verificar("debug")

    def test_release_corresponde_ao_numpy(self):
        self._verificar("release")


if __name__ == "__main__":
    unittest.main()
