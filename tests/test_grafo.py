"""Testes do grafo por lista de adjacência."""

import unittest

from urna.core.grafo import Aresta, Grafo


def grafo_pequeno() -> Grafo:
    """A-B, A-C, B-D, C-D, C-E, D-F, E-F (o prototipo da seção 7.1)."""
    g = Grafo()
    for vertice in "ABCDEF":
        g.adicionar_vertice(vertice)
    for origem, destino in [
        ("A", "B"),
        ("A", "C"),
        ("B", "D"),
        ("C", "D"),
        ("C", "E"),
        ("D", "F"),
        ("E", "F"),
    ]:
        g.adicionar_aresta(origem, destino)
    return g


class TestConstrucao(unittest.TestCase):
    def test_grafo_vazio(self):
        g = Grafo()
        self.assertEqual(g.num_vertices, 0)
        self.assertEqual(g.num_arestas, 0)
        self.assertEqual(len(g), 0)
        self.assertEqual(g.vertices(), [])

    def test_adicionar_vertice(self):
        g = Grafo()
        self.assertTrue(g.adicionar_vertice("A", {"nome": "Central"}))
        self.assertEqual(g.num_vertices, 1)
        self.assertIn("A", g)
        self.assertEqual(g.meta("A")["nome"], "Central")

    def test_vertice_duplicado_e_ignorado(self):
        g = Grafo()
        g.adicionar_vertice("A")
        self.assertFalse(g.adicionar_vertice("A"))
        self.assertEqual(g.num_vertices, 1)

    def test_meta_de_vertice_inexistente_devolve_dicionario_vazio(self):
        self.assertEqual(Grafo().meta("Z"), {})

    def test_aresta_entre_vertices_inexistentes_e_recusada(self):
        g = Grafo()
        g.adicionar_vertice("A")
        self.assertFalse(g.adicionar_aresta("A", "B"))
        self.assertEqual(g.num_arestas, 0)

    def test_aresta_duplicada_e_ignorada(self):
        g = grafo_pequeno()
        self.assertFalse(g.adicionar_aresta("A", "B"))
        self.assertEqual(g.num_arestas, 7)

    def test_peso_negativo_e_recusado(self):
        g = Grafo()
        g.adicionar_vertice("A")
        g.adicionar_vertice("B")
        with self.assertRaises(ValueError):
            g.adicionar_aresta("A", "B", -1)


class TestNaoDirigido(unittest.TestCase):
    def test_a_aresta_funciona_nos_dois_sentidos(self):
        g = grafo_pequeno()
        self.assertIn("B", g.vizinhos_de("A"))
        self.assertIn("A", g.vizinhos_de("B"))

    def test_num_arestas_conta_cada_par_uma_vez(self):
        self.assertEqual(grafo_pequeno().num_arestas, 7)

    def test_arestas_nao_repete_o_par(self):
        g = grafo_pequeno()
        pares = {tuple(sorted((a.origem, a.destino))) for a in g.arestas()}
        self.assertEqual(len(g.arestas()), 7)
        self.assertEqual(len(pares), 7)

    def test_peso_consulta_nos_dois_sentidos(self):
        g = Grafo()
        for vertice in "AB":
            g.adicionar_vertice(vertice)
        g.adicionar_aresta("A", "B", 3)
        self.assertEqual(g.peso("A", "B"), 3)
        self.assertEqual(g.peso("B", "A"), 3)
        self.assertIsNone(g.peso("A", "C"))


class TestDirigido(unittest.TestCase):
    def test_aresta_dirigida_so_existe_em_um_sentido(self):
        g = Grafo(dirigido=True)
        for vertice in "AB":
            g.adicionar_vertice(vertice)
        g.adicionar_aresta("A", "B")
        self.assertIn("B", g.vizinhos_de("A"))
        self.assertNotIn("A", g.vizinhos_de("B"))
        self.assertEqual(g.num_arestas, 1)
        self.assertEqual(len(g.arestas()), 1)


class TestVizinhos(unittest.TestCase):
    def test_vizinhos_preservam_a_ordem_de_insercao(self):
        """A ordem deterministica e o que torna a ordem de visita testável."""
        g = grafo_pequeno()
        self.assertEqual(g.vizinhos_de("A"), ["B", "C"])
        self.assertEqual(g.vizinhos_de("C"), ["A", "D", "E"])

    def test_vizinhos_de_vertice_inexistente(self):
        self.assertEqual(grafo_pequeno().vizinhos("Z"), [])

    def test_vizinhos_devolve_copias(self):
        g = grafo_pequeno()
        lista = g.vizinhos("A")
        lista.clear()
        self.assertEqual(len(g.vizinhos("A")), 2)

    def test_grau(self):
        g = grafo_pequeno()
        self.assertEqual(g.grau("A"), 2)
        self.assertEqual(g.grau("C"), 3)
        self.assertEqual(g.grau("F"), 2)


class TestAnalise(unittest.TestCase):
    def test_bifurcacoes(self):
        self.assertEqual(sorted(grafo_pequeno().bifurcacoes()), ["C", "D"])

    def test_bifurcacoes_com_limite_customizado(self):
        self.assertEqual(sorted(grafo_pequeno().bifurcacoes(minimo=4)), [])

    def test_isolados(self):
        g = grafo_pequeno()
        g.adicionar_vertice("Z")
        self.assertEqual(g.isolados(), ["Z"])

    def test_alcancaveis(self):
        g = grafo_pequeno()
        self.assertEqual(g.alcancaveis("A"), set("ABCDEF"))

    def test_alcancaveis_com_vertice_isolado(self):
        g = grafo_pequeno()
        g.adicionar_vertice("Z")
        self.assertEqual(g.alcancaveis("Z"), {"Z"})
        self.assertNotIn("Z", g.alcancaveis("A"))

    def test_alcancaveis_de_vertice_inexistente(self):
        self.assertEqual(grafo_pequeno().alcancaveis("Z"), set())


class TestAresta(unittest.TestCase):
    def test_aresta_e_imutavel(self):
        aresta = Aresta("A", "B", 2)
        with self.assertRaises(Exception):
            aresta.peso = 5

    def test_peso_padrao(self):
        self.assertEqual(Aresta("A", "B").peso, 1)


if __name__ == "__main__":
    unittest.main()
