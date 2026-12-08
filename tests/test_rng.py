"""Testes do gerador pseudoaleatorio.

Os valores esperados foram obtidos executando o mulberry32 original em
JavaScript (Node) e colando a saida aqui. Se estes testes passarem, o gerador
em Python e bit a bit equivalente ao algoritmo de referência, o que sustenta a
promessa de reprodutibilidade do enunciado.
"""

import unittest

from urna.core.rng import MASCARA, Rng, criar_rng


class TestRng(unittest.TestCase):
    # Saida do mulberry32 original (JavaScript) para a semente 2042.
    ESPERADO_2042 = (
        0.859895337373,
        0.586550895125,
        0.187558595790,
        0.004848142387,
        0.933167753043,
    )

    # Saida do mulberry32 original para a semente 0.
    ESPERADO_0 = (0.118871727027, 0.190134990960)

    def test_reproduz_o_algoritmo_de_referencia(self):
        rng = criar_rng(2042)
        for esperado in self.ESPERADO_2042:
            self.assertAlmostEqual(rng(), esperado, places=12)

    def test_reproduz_o_algoritmo_de_referencia_para_semente_zero(self):
        rng = criar_rng(0)
        for esperado in self.ESPERADO_0:
            self.assertAlmostEqual(rng(), esperado, places=12)

    def test_mesma_semente_produz_mesma_sequencia(self):
        a = criar_rng(7)
        b = criar_rng(7)
        self.assertEqual([a() for _ in range(50)], [b() for _ in range(50)])

    def test_sementes_diferentes_produzem_sequencias_diferentes(self):
        a = criar_rng(7)
        b = criar_rng(8)
        self.assertNotEqual([a() for _ in range(20)], [b() for _ in range(20)])

    def test_valores_ficam_no_intervalo_unitario(self):
        rng = criar_rng(123)
        valores = [rng() for _ in range(2000)]
        self.assertTrue(all(0.0 <= v < 1.0 for v in valores))

    def test_distribuicao_minimamente_uniforme(self):
        """Sanidade: 10 faixas com 10.000 amostras não devem ficar muito desiguais."""
        rng = criar_rng(2042)
        faixas = [0] * 10
        for _ in range(10000):
            faixas[min(int(rng() * 10), 9)] += 1
        self.assertTrue(all(700 < qtd < 1300 for qtd in faixas), faixas)

    def test_inteiro_respeita_os_limites(self):
        rng = criar_rng(99)
        for _ in range(500):
            valor = rng.inteiro(3, 7)
            self.assertGreaterEqual(valor, 3)
            self.assertLessEqual(valor, 7)

    def test_inteiro_inclui_as_duas_pontas(self):
        rng = criar_rng(99)
        vistos = {rng.inteiro(1, 3) for _ in range(300)}
        self.assertEqual(vistos, {1, 2, 3})

    def test_inteiro_recusa_intervalo_invertido(self):
        rng = criar_rng(1)
        with self.assertRaises(ValueError):
            rng.inteiro(5, 1)

    def test_escolher_devolve_elemento_da_sequencia(self):
        rng = criar_rng(4)
        sequencia = ["a", "b", "c"]
        for _ in range(100):
            self.assertIn(rng.escolher(sequencia), sequencia)

    def test_escolher_recusa_sequencia_vazia(self):
        rng = criar_rng(4)
        with self.assertRaises(ValueError):
            rng.escolher([])

    def test_semente_negativa_e_normalizada(self):
        """Semente negativa não deve quebrar: e mascarada para 32 bits."""
        rng = Rng(-1)
        self.assertEqual(rng._estado, MASCARA)
        self.assertTrue(0.0 <= rng() < 1.0)


if __name__ == "__main__":
    unittest.main()
