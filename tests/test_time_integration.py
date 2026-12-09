import unittest

import numpy as np

from experiments.operadores.valida_ab2 import convergencia
from src.python.time_integration import adams_bashforth


class TestAdamsBashforth(unittest.TestCase):
    def test_inicializacao_sem_historico(self):
        atual = np.array([[2.0, -1.0], [0.5, 4.0]])
        np.testing.assert_array_equal(adams_bashforth(atual), atual)

    def test_campos_nulos(self):
        zero = np.zeros((4, 3))
        np.testing.assert_array_equal(adams_bashforth(zero, zero), zero)

    def test_campos_constantes_no_tempo(self):
        limite = np.finfo(np.float64).max
        atual = np.array([[0.1, -2.1], [limite, -limite]])
        np.testing.assert_array_equal(adams_bashforth(atual, atual), atual)

    def test_campos_distintos_com_resultado_conhecido(self):
        atual = np.array([[2.0, -1.0], [0.0, 4.0]])
        anterior = np.array([[0.0, 3.0], [-2.0, 2.0]])
        esperado = np.array([[3.0, -3.0], [1.0, 5.0]])
        np.testing.assert_array_equal(adams_bashforth(atual, anterior), esperado)

    def test_integracao_de_funcao_linear_com_historico_exato(self):
        dt = 0.125
        anterior = 2.0 + dt
        q = 0.0
        for n in range(8):
            atual = 2.0 - n * dt
            q += dt * adams_bashforth(atual, anterior).item()
            tempo = (n + 1) * dt
            with self.subTest(tempo=tempo):
                self.assertEqual(q, 2.0 * tempo - 0.5 * tempo**2)
            anterior = atual

    def test_dimensoes_incompativeis(self):
        atual = np.zeros((3, 4))
        for dimensoes in ((4, 3), (3, 1), (4,), ()):
            with self.subTest(dimensoes=dimensoes):
                with self.assertRaisesRegex(ValueError, "mesma forma"):
                    adams_bashforth(atual, np.zeros(dimensoes))

    def test_valores_nao_finitos(self):
        for valor in (np.nan, np.inf, -np.inf):
            for atual, anterior in (([valor], None), ([valor], [0.0]), ([0.0], [valor])):
                with self.subTest(atual=atual, anterior=anterior):
                    with self.assertRaisesRegex(ValueError, "finitos"):
                        adams_bashforth(atual, anterior)

    def test_precisao_float64_e_retorno_escalar_como_array(self):
        for atual, anterior in ((np.float32(0.5), None), (1, np.float32(0.5)),
                               (np.ones(3, dtype=np.float32), np.zeros(3, dtype=int))):
            with self.subTest(forma=np.shape(atual), anterior=anterior):
                resultado = adams_bashforth(atual, anterior)
                self.assertIsInstance(resultado, np.ndarray)
                self.assertEqual(resultado.dtype, np.float64)
                self.assertEqual(resultado.shape, np.shape(atual))

    def test_preserva_entradas_e_retorna_array_independente(self):
        atual = np.arange(12, dtype=np.float64)[::2]
        anterior = np.arange(12, dtype=np.float64)[1::2]
        original_atual, original_anterior = atual.copy(), anterior.copy()
        atual.setflags(write=False)
        anterior.setflags(write=False)
        for historico in (None, anterior):
            resultado = adams_bashforth(atual, historico)
            self.assertFalse(np.shares_memory(resultado, atual))
            self.assertFalse(np.shares_memory(resultado, anterior))
            resultado[0] = -10.0
            np.testing.assert_array_equal(atual, original_atual)
            np.testing.assert_array_equal(anterior, original_anterior)

    def test_convergencia_temporal_de_segunda_ordem(self):
        for resultado in convergencia():
            with self.subTest(dt=resultado["dt"]):
                self.assertTrue(np.isfinite(resultado["erros"]).all())
                self.assertGreater(resultado["erros"][-1], 0.0)
                if resultado["ordem"] is not None:
                    self.assertGreater(resultado["ordem"], 1.9)


if __name__ == "__main__":
    unittest.main()
