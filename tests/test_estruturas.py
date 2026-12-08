"""Testes das estruturas lineares: pilha, fila e lista duplamente ligada.

Cobrem os casos mínimos da seção 15: estrutura vazia, um elemento, multiplas
operações, consulta sem remoção, tentativa de remoção em estrutura vazia e
inserção e remoção no inicio, no meio e no fim.
"""

import unittest

from urna.core.estruturas import Fila, ListaLigada, Pilha


class TestPilha(unittest.TestCase):
    def test_pilha_vazia(self):
        p = Pilha()
        self.assertTrue(p.esta_vazia())
        self.assertEqual(p.tamanho, 0)
        self.assertEqual(len(p), 0)
        self.assertFalse(p)
        self.assertIsNone(p.topo())

    def test_desempilhar_vazia_devolve_none_sem_falhar(self):
        """A seção 6.4 exige tratar remoção em estrutura vazia sem falha inesperada."""
        p = Pilha()
        self.assertIsNone(p.desempilhar())
        self.assertIsNone(p.desempilhar())
        self.assertTrue(p.esta_vazia())

    def test_um_elemento(self):
        p = Pilha()
        p.empilhar("a")
        self.assertEqual(p.tamanho, 1)
        self.assertEqual(p.topo(), "a")
        self.assertEqual(p.tamanho, 1, "consultar o topo não remove")
        self.assertEqual(p.desempilhar(), "a")
        self.assertTrue(p.esta_vazia())

    def test_ordem_lifo(self):
        p = Pilha()
        for valor in ("a", "b", "c"):
            p.empilhar(valor)
        self.assertEqual([p.desempilhar() for _ in range(3)], ["c", "b", "a"])

    def test_multiplos_push_e_pop_intercalados(self):
        p = Pilha()
        p.empilhar(1)
        p.empilhar(2)
        self.assertEqual(p.desempilhar(), 2)
        p.empilhar(3)
        self.assertEqual(p.topo(), 3)
        self.assertEqual(p.para_lista(), [3, 1])

    def test_para_lista_vai_do_topo_para_a_base(self):
        p = Pilha([1, 2, 3])  # empilha 1, depois 2, depois 3
        self.assertEqual(p.para_lista(), [3, 2, 1])

    def test_iteracao_vai_do_topo_para_a_base(self):
        self.assertEqual(list(Pilha([1, 2, 3])), [3, 2, 1])

    def test_limpar(self):
        p = Pilha([1, 2, 3])
        p.limpar()
        self.assertTrue(p.esta_vazia())
        self.assertIsNone(p.topo())

    def test_aceita_valores_repetidos(self):
        p = Pilha()
        p.empilhar(7)
        p.empilhar(7)
        self.assertEqual(p.tamanho, 2)
        self.assertEqual(p.desempilhar(), 7)


class TestFila(unittest.TestCase):
    def test_fila_vazia(self):
        f = Fila()
        self.assertTrue(f.esta_vazia())
        self.assertEqual(f.tamanho, 0)
        self.assertIsNone(f.primeiro())

    def test_desenfileirar_vazia_devolve_none_sem_falhar(self):
        f = Fila()
        self.assertIsNone(f.desenfileirar())
        self.assertTrue(f.esta_vazia())

    def test_um_elemento(self):
        f = Fila()
        f.enfileirar("a")
        self.assertEqual(f.primeiro(), "a")
        self.assertEqual(f.tamanho, 1, "consultar o primeiro não remove")
        self.assertEqual(f.desenfileirar(), "a")
        self.assertTrue(f.esta_vazia())

    def test_ordem_fifo(self):
        f = Fila()
        for valor in ("a", "b", "c"):
            f.enfileirar(valor)
        self.assertEqual([f.desenfileirar() for _ in range(3)], ["a", "b", "c"])

    def test_reenfileirar_apos_esvaziar(self):
        """Regressão: o ponteiro de fim precisa ser limpo ao esvaziar."""
        f = Fila()
        f.enfileirar(1)
        f.desenfileirar()
        f.enfileirar(2)
        self.assertEqual(f.tamanho, 1)
        self.assertEqual(f.desenfileirar(), 2)
        self.assertTrue(f.esta_vazia())

    def test_multiplos_enqueue_e_dequeue_intercalados(self):
        f = Fila()
        f.enfileirar(1)
        f.enfileirar(2)
        self.assertEqual(f.desenfileirar(), 1)
        f.enfileirar(3)
        self.assertEqual(f.para_lista(), [2, 3])

    def test_devolver_ao_inicio(self):
        """Operação exclusiva do desfazer: reverte um dequeue."""
        f = Fila([1, 2, 3])
        self.assertEqual(f.desenfileirar(), 1)
        f.devolver_ao_inicio(1)
        self.assertEqual(f.para_lista(), [1, 2, 3])

    def test_devolver_ao_inicio_em_fila_vazia(self):
        f = Fila()
        f.devolver_ao_inicio("x")
        self.assertEqual(f.para_lista(), ["x"])

    def test_para_lista_do_primeiro_ao_ultimo(self):
        self.assertEqual(Fila([1, 2, 3]).para_lista(), [1, 2, 3])

    def test_limpar(self):
        f = Fila([1, 2])
        f.limpar()
        self.assertTrue(f.esta_vazia())
        f.enfileirar(9)
        self.assertEqual(f.para_lista(), [9])


class TestListaLigada(unittest.TestCase):
    def test_lista_vazia(self):
        lista = ListaLigada()
        self.assertTrue(lista.esta_vazia())
        self.assertEqual(lista.tamanho, 0)
        self.assertIsNone(lista.inicio())
        self.assertIsNone(lista.fim())
        self.assertEqual(lista.para_lista(), [])

    def test_remover_de_lista_vazia_devolve_none(self):
        lista = ListaLigada()
        self.assertIsNone(lista.remover_inicio())
        self.assertIsNone(lista.remover_fim())

    def test_inserir_no_inicio(self):
        lista = ListaLigada()
        for valor in (3, 2, 1):
            lista.inserir_inicio(valor)
        self.assertEqual(lista.para_lista(), [1, 2, 3])
        self.assertEqual(lista.inicio(), 1)

    def test_inserir_no_fim(self):
        lista = ListaLigada()
        for valor in (1, 2, 3):
            lista.inserir_fim(valor)
        self.assertEqual(lista.para_lista(), [1, 2, 3])
        self.assertEqual(lista.fim(), 3)

    def test_inserir_no_meio(self):
        lista = ListaLigada([1, 3])
        lista.inserir_em(1, 2)
        self.assertEqual(lista.para_lista(), [1, 2, 3])

    def test_inserir_em_posicoes_extremas(self):
        lista = ListaLigada([2])
        lista.inserir_em(0, 1)
        lista.inserir_em(lista.tamanho, 3)
        self.assertEqual(lista.para_lista(), [1, 2, 3])

    def test_inserir_em_indice_invalido(self):
        lista = ListaLigada([1, 2])
        with self.assertRaises(IndexError):
            lista.inserir_em(5, 9)
        with self.assertRaises(IndexError):
            lista.inserir_em(-5, 9)

    def test_remover_do_inicio(self):
        lista = ListaLigada([1, 2, 3])
        self.assertEqual(lista.remover_inicio(), 1)
        self.assertEqual(lista.para_lista(), [2, 3])
        self.assertEqual(lista.inicio(), 2)

    def test_remover_do_fim(self):
        lista = ListaLigada([1, 2, 3])
        self.assertEqual(lista.remover_fim(), 3)
        self.assertEqual(lista.para_lista(), [1, 2])
        self.assertEqual(lista.fim(), 2)

    def test_remover_do_meio(self):
        lista = ListaLigada([1, 2, 3])
        self.assertEqual(lista.remover_em(1), 2)
        self.assertEqual(lista.para_lista(), [1, 3])

    def test_remover_ate_esvaziar(self):
        lista = ListaLigada([1])
        self.assertEqual(lista.remover_fim(), 1)
        self.assertTrue(lista.esta_vazia())
        self.assertIsNone(lista.inicio())
        self.assertIsNone(lista.fim())
        lista.inserir_fim(2)
        self.assertEqual(lista.para_lista(), [2])

    def test_busca_por_predicado(self):
        lista = ListaLigada(["a", "b", "c"])
        self.assertEqual(lista.buscar(lambda v: v == "b"), 1)
        self.assertIsNone(lista.buscar(lambda v: v == "z"))

    def test_remover_por_predicado(self):
        lista = ListaLigada([1, 2, 3, 2])
        self.assertEqual(lista.remover(lambda v: v == 2), 2)
        self.assertEqual(lista.para_lista(), [1, 3, 2])

    def test_remover_por_predicado_sem_acerto(self):
        lista = ListaLigada([1, 2])
        self.assertIsNone(lista.remover(lambda v: v == 9))
        self.assertEqual(lista.para_lista(), [1, 2])

    def test_acesso_indexado_inclui_negativos(self):
        lista = ListaLigada([10, 20, 30])
        self.assertEqual(lista.obter(0), 10)
        self.assertEqual(lista.obter(2), 30)
        self.assertEqual(lista.obter(-1), 30)

    def test_indice_fora_do_intervalo(self):
        lista = ListaLigada([1, 2])
        with self.assertRaises(IndexError):
            lista.obter(2)

    def test_percorrer(self):
        lista = ListaLigada([1, 2, 3])
        vistos = []
        lista.percorrer(vistos.append)
        self.assertEqual(vistos, [1, 2, 3])

    def test_iteracao_do_inicio_ao_fim(self):
        self.assertEqual(list(ListaLigada([1, 2, 3])), [1, 2, 3])

    def test_limpar(self):
        lista = ListaLigada([1, 2, 3])
        lista.limpar()
        self.assertTrue(lista.esta_vazia())
        self.assertIsNone(lista.inicio())
        self.assertIsNone(lista.fim())


if __name__ == "__main__":
    unittest.main()
