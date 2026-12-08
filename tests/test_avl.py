"""Testes da árvore AVL.

A Fase 4 e a seção 8 do enunciado pedem busca, inserção, rejeição de duplicada,
as quatro rotações, altura e fator de balanceamento. Todos esses pontos tem
teste aqui.
"""

import math
import random
import unittest

from urna.core.estruturas.avl import AVL, No


class TestArvoreVazia(unittest.TestCase):
    def test_arvore_vazia(self):
        avl = AVL()
        self.assertEqual(avl.tamanho, 0)
        self.assertEqual(avl.altura, 0)
        self.assertIsNone(avl.raiz)
        self.assertEqual(avl.em_ordem(), [])
        self.assertEqual(avl.para_texto(), "(árvore vazia)")

    def test_busca_em_arvore_vazia(self):
        resultado = AVL().buscar("x")
        self.assertFalse(resultado.encontrado)
        self.assertEqual(resultado.caminho, [])
        self.assertIsNone(resultado.valor)


class TestInsercaoEBusca(unittest.TestCase):
    def test_inserir_um_elemento(self):
        avl = AVL()
        self.assertTrue(avl.inserir(10).inserido)
        self.assertEqual(avl.tamanho, 1)
        self.assertEqual(avl.altura, 1)
        self.assertEqual(avl.rotacoes, {"LL": 0, "RR": 0, "LR": 0, "RL": 0})

    def test_em_ordem_devolve_as_chaves_ordenadas(self):
        avl = AVL()
        chaves = [50, 20, 70, 10, 30, 60, 80, 25]
        for chave in chaves:
            avl.inserir(chave)
        self.assertEqual(avl.em_ordem(), sorted(chaves))

    def test_busca_encontra_chave_existente(self):
        avl = AVL()
        for chave in (40, 20, 60):
            avl.inserir(chave, valor=chave * 2)
        resultado = avl.buscar(20)
        self.assertTrue(resultado.encontrado)
        self.assertEqual(resultado.valor, 40)
        self.assertEqual(resultado.caminho[0], 40, "o caminho começa na raiz")
        self.assertEqual(resultado.caminho[-1], 20)
        self.assertEqual(resultado.comparacoes, len(resultado.caminho))

    def test_busca_nao_encontra_chave_inexistente(self):
        avl = AVL()
        for chave in (40, 20, 60):
            avl.inserir(chave)
        resultado = avl.buscar(25)
        self.assertFalse(resultado.encontrado)
        self.assertIsNone(resultado.valor)
        self.assertTrue(resultado.caminho, "o caminho percorrido e registrado mesmo sem achar")

    def test_chave_duplicada_e_rejeitada_sem_alterar_a_arvore(self):
        avl = AVL()
        avl.inserir(10)
        avl.inserir(20)
        antes = avl.para_dicionario()
        resultado = avl.inserir(10)
        self.assertFalse(resultado.inserido)
        self.assertEqual(avl.duplicadas, 1)
        self.assertEqual(avl.tamanho, 2)
        self.assertEqual(avl.para_dicionario(), antes)

    def test_contem_e_operador_in(self):
        avl = AVL()
        avl.inserir("chave")
        self.assertTrue(avl.contem("chave"))
        self.assertIn("chave", avl)
        self.assertNotIn("outra", avl)

    def test_minimo_e_maximo(self):
        avl = AVL()
        for chave in (50, 20, 70, 10, 90):
            avl.inserir(chave)
        self.assertEqual(avl.minimo(), 10)
        self.assertEqual(avl.maximo(), 90)

    def test_minimo_e_maximo_em_arvore_vazia(self):
        avl = AVL()
        self.assertIsNone(avl.minimo())
        self.assertIsNone(avl.maximo())


class TestRotacoes(unittest.TestCase):
    def test_rotacao_simples_a_direita_caso_ll(self):
        """Inserção crescente à esquerda (30, 20, 10) desbalanceia a raiz para à esquerda."""
        avl = AVL()
        for chave in (30, 20, 10):
            avl.inserir(chave)
        self.assertEqual(avl.rotacoes["LL"], 1)
        self.assertEqual(avl.total_rotacoes, 1)
        self.assertEqual(avl.raiz.chave, 20)
        self.assertEqual(avl.altura, 2)
        avl.verificar_invariantes()

    def test_rotacao_simples_a_esquerda_caso_rr(self):
        """Inserção crescente à direita (10, 20, 30) desbalanceia a raiz para à direita."""
        avl = AVL()
        for chave in (10, 20, 30):
            avl.inserir(chave)
        self.assertEqual(avl.rotacoes["RR"], 1)
        self.assertEqual(avl.raiz.chave, 20)
        self.assertEqual(avl.altura, 2)
        avl.verificar_invariantes()

    def test_rotacao_dupla_esquerda_direita_caso_lr(self):
        """(30, 10, 20): o filho esquerdo esta pesado à direita."""
        avl = AVL()
        for chave in (30, 10, 20):
            avl.inserir(chave)
        self.assertEqual(avl.rotacoes["LR"], 1)
        self.assertEqual(avl.rotacoes["LL"], 0)
        self.assertEqual(avl.raiz.chave, 20)
        self.assertEqual(avl.altura, 2)
        avl.verificar_invariantes()

    def test_rotacao_dupla_direita_esquerda_caso_rl(self):
        """(10, 30, 20): o filho direito esta pesado à esquerda."""
        avl = AVL()
        for chave in (10, 30, 20):
            avl.inserir(chave)
        self.assertEqual(avl.rotacoes["RL"], 1)
        self.assertEqual(avl.rotacoes["RR"], 0)
        self.assertEqual(avl.raiz.chave, 20)
        self.assertEqual(avl.altura, 2)
        avl.verificar_invariantes()

    def test_eventos_registram_o_no_desbalanceado(self):
        avl = AVL()
        for chave in (10, 20, 30):
            avl.inserir(chave)
        self.assertEqual(len(avl.eventos), 1)
        self.assertEqual(avl.eventos[0]["tipo"], "RR")
        self.assertEqual(avl.eventos[0]["no_desbalanceado"], 10)

    def test_resultado_da_insercao_reporta_rotacoes(self):
        avl = AVL()
        avl.inserir(10)
        avl.inserir(20)
        self.assertEqual(avl.inserir(30).rotacoes, 1)


class TestBalanceamento(unittest.TestCase):
    def test_insercao_sequencial_mantem_a_altura_logaritmica(self):
        """Sem balanceamento, 1000 chaves crescentes dariam uma lista de altura 1000."""
        avl = AVL()
        for chave in range(1000):
            avl.inserir(chave)
        limite = 1.44 * math.log2(avl.tamanho + 2)
        self.assertLessEqual(avl.altura, limite)
        self.assertLess(avl.altura, 20)
        avl.verificar_invariantes()

    def test_insercao_aleatoria_mantem_as_invariantes(self):
        """Compara com `random` da biblioteca como fonte independente de ordem."""
        sorteio = random.Random(2042)
        chaves = list(range(300))
        sorteio.shuffle(chaves)
        avl = AVL()
        for chave in chaves:
            avl.inserir(chave)
        avl.verificar_invariantes()
        self.assertEqual(avl.tamanho, 300)
        self.assertEqual(avl.em_ordem(), sorted(chaves))

    def test_fator_de_balanceamento_dentro_do_limite(self):
        avl = AVL()
        for chave in range(50):
            avl.inserir(chave)

        def conferir(no):
            if no is None:
                return
            self.assertLessEqual(abs(no.fator_balanceamento), 1)
            conferir(no.esquerda)
            conferir(no.direita)

        conferir(avl.raiz)

    def test_busca_e_logaritmica_em_altura(self):
        avl = AVL()
        for chave in range(1023):
            avl.inserir(chave)
        # Uma arvore perfeitamente balanceada com 1023 nos tem altura 10.
        self.assertLessEqual(avl.altura, 15)
        self.assertLessEqual(avl.buscar(500).comparacoes, 15)


class TestInspecao(unittest.TestCase):
    def test_para_dicionario_traz_altura_e_fb(self):
        avl = AVL()
        for chave in (20, 10, 30):
            avl.inserir(chave)
        dicionario = avl.para_dicionario()
        self.assertEqual(dicionario["chave"], 20)
        self.assertEqual(dicionario["altura"], 2)
        self.assertEqual(dicionario["fb"], 0)
        self.assertEqual(dicionario["esquerda"]["chave"], 10)

    def test_para_texto_mostra_altura_e_fb(self):
        avl = AVL()
        for chave in (10, 20, 30):
            avl.inserir(chave)
        texto = avl.para_texto()
        self.assertIn("h=", texto)
        self.assertIn("fb=", texto)
        for chave in ("10", "20", "30"):
            self.assertIn(chave, texto)

    def test_para_dicionario_de_arvore_vazia(self):
        self.assertIsNone(AVL().para_dicionario())

    def test_no_expoe_o_fator_de_balanceamento(self):
        no = No("k")
        self.assertEqual(no.altura, 1)
        self.assertEqual(no.fator_balanceamento, 0)


class TestComparadorCustomizado(unittest.TestCase):
    def test_aceita_comparador_proprio(self):
        """A chave do estado e uma string: ordem lexicografica e o esperado."""
        avl = AVL(comparar=lambda a, b: (a > b) - (a < b))
        for chave in ("A|", "B|", "C|"):
            avl.inserir(chave)
        self.assertEqual(avl.em_ordem(), ["A|", "B|", "C|"])
        self.assertTrue(avl.buscar("B|").encontrado)


if __name__ == "__main__":
    unittest.main()
