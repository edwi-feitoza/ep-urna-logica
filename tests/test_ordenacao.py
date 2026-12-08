"""Testes dos três algoritmos de ordenação.

Cobrem os casos mínimos da seção 15 do enunciado para o modulo de ordenação:
vetor vazio, um elemento, já ordenado, ordem inversa, valores repetidos e chave
composta. Também comparam os três algoritmos entre si e contra `sorted` da
biblioteca padrão, que serve aqui como oraculo independente.
"""

import unittest

from urna.core.ordenacao import (
    ALGORITMOS,
    bubble_sort,
    merge_sort,
    ordenar,
    quick_sort,
)
from urna.core.registros import (
    CRITERIO_AUDITORIA,
    CRITERIOS,
    mesmo_conjunto,
    verificar_ordem,
)
from urna.core.registros import gerar_registros


def cmp_registros(a, b, criterio=CRITERIO_AUDITORIA):
    return criterio.comparar(a, b)


def comparador_de_inteiros(a, b):
    return (a > b) - (a < b)


ALGORITMOS_FUNCOES = {
    "bubble": bubble_sort,
    "merge": merge_sort,
    "quick": quick_sort,
}


class TestCasosLimite(unittest.TestCase):
    def test_vetor_vazio(self):
        for nome, funcao in ALGORITMOS_FUNCOES.items():
            with self.subTest(algoritmo=nome):
                r = funcao([], comparador_de_inteiros)
                self.assertEqual(r.vetor, [])
                self.assertEqual(r.comparacoes, 0)
                self.assertEqual(r.movimentacoes, 0)

    def test_um_elemento(self):
        for nome, funcao in ALGORITMOS_FUNCOES.items():
            with self.subTest(algoritmo=nome):
                r = funcao([42], comparador_de_inteiros)
                self.assertEqual(r.vetor, [42])
                self.assertEqual(r.comparacoes, 0)

    def test_dois_elementos_em_ordem_inversa(self):
        for nome, funcao in ALGORITMOS_FUNCOES.items():
            with self.subTest(algoritmo=nome):
                self.assertEqual(funcao([2, 1], comparador_de_inteiros).vetor, [1, 2])

    def test_valores_repetidos(self):
        dados = [3, 1, 3, 2, 1, 3, 3, 2]
        for nome, funcao in ALGORITMOS_FUNCOES.items():
            with self.subTest(algoritmo=nome):
                self.assertEqual(funcao(dados, comparador_de_inteiros).vetor, sorted(dados))

    def test_todos_os_valores_iguais(self):
        dados = [5] * 30
        for nome, funcao in ALGORITMOS_FUNCOES.items():
            with self.subTest(algoritmo=nome):
                self.assertEqual(funcao(dados, comparador_de_inteiros).vetor, dados)

    def test_ja_ordenado(self):
        dados = list(range(50))
        for nome, funcao in ALGORITMOS_FUNCOES.items():
            with self.subTest(algoritmo=nome):
                self.assertEqual(funcao(dados, comparador_de_inteiros).vetor, dados)

    def test_bubble_sort_aproveita_o_vetor_ja_ordenado(self):
        """Com a bandeira `trocou`, o melhor caso do Bubble e O(n): n-1 comparações."""
        dados = list(range(100))
        r = bubble_sort(dados, comparador_de_inteiros)
        self.assertEqual(r.comparacoes, 99)
        self.assertEqual(r.movimentacoes, 0)

    def test_ordem_inversa(self):
        dados = list(range(50, 0, -1))
        for nome, funcao in ALGORITMOS_FUNCOES.items():
            with self.subTest(algoritmo=nome):
                self.assertEqual(funcao(dados, comparador_de_inteiros).vetor, sorted(dados))


class TestRegistros(unittest.TestCase):
    def test_chave_composta_ordena_o_lote(self):
        registros = gerar_registros(40, 2042)
        for nome, funcao in ALGORITMOS_FUNCOES.items():
            with self.subTest(algoritmo=nome):
                resultado = funcao(registros, cmp_registros)
                self.assertIsNone(verificar_ordem(resultado.vetor, CRITERIO_AUDITORIA))

    def test_nenhum_registro_perdido_ou_duplicado(self):
        registros = gerar_registros(60, 7)
        for nome, funcao in ALGORITMOS_FUNCOES.items():
            with self.subTest(algoritmo=nome):
                self.assertTrue(mesmo_conjunto(registros, funcao(registros, cmp_registros).vetor))

    def test_os_tres_algoritmos_produzem_a_mesma_sequencia(self):
        """Possível porque o critério inclui o id como desempate: a ordem e total."""
        registros = gerar_registros(50, 2042)
        saidas = [
            [r.id for r in funcao(registros, cmp_registros).vetor]
            for funcao in ALGORITMOS_FUNCOES.values()
        ]
        self.assertEqual(saidas[0], saidas[1])
        self.assertEqual(saidas[0], saidas[2])

    def test_concordam_com_a_ordenacao_da_biblioteca_padrao(self):
        registros = gerar_registros(50, 2024)
        esperado = [r.id for r in sorted(registros, key=CRITERIO_AUDITORIA.chave)]
        for nome, funcao in ALGORITMOS_FUNCOES.items():
            with self.subTest(algoritmo=nome):
                self.assertEqual([r.id for r in funcao(registros, cmp_registros).vetor], esperado)

    def test_todos_os_criterios_sao_aceitos_pelos_tres_algoritmos(self):
        registros = gerar_registros(30, 11)
        for criterio_nome, criterio in CRITERIOS.items():
            esperado = [r.id for r in sorted(registros, key=criterio.chave)]
            for nome, funcao in ALGORITMOS_FUNCOES.items():
                with self.subTest(criterio=criterio_nome, algoritmo=nome):
                    saida = funcao(registros, criterio.comparar).vetor
                    self.assertEqual([r.id for r in saida], esperado)


class TestContratos(unittest.TestCase):
    def test_a_entrada_nao_e_alterada(self):
        registros = gerar_registros(20, 3)
        copia = list(registros)
        for nome, funcao in ALGORITMOS_FUNCOES.items():
            with self.subTest(algoritmo=nome):
                funcao(registros, cmp_registros)
                self.assertEqual(registros, copia)

    def test_o_vetor_devolvido_e_uma_copia(self):
        dados = [3, 1, 2]
        resultado = merge_sort(dados, comparador_de_inteiros).vetor
        resultado[0] = 99
        self.assertEqual(dados, [3, 1, 2])

    def test_metricas_sao_consistentes_e_nao_negativas(self):
        registros = gerar_registros(50, 5)
        for nome, funcao in ALGORITMOS_FUNCOES.items():
            with self.subTest(algoritmo=nome):
                r = funcao(registros, cmp_registros)
                self.assertGreater(r.comparacoes, 0)
                self.assertGreaterEqual(r.movimentacoes, 0)
                self.assertGreaterEqual(r.tempo_ms, 0.0)
                self.assertEqual(r.algoritmo, nome)
                self.assertEqual(r.tamanho, len(registros))

    def test_bubble_faz_mais_comparacoes_que_merge_e_quick(self):
        """Evidência direta da diferença de complexidade, usada no relatório."""
        registros = gerar_registros(200, 2042)
        comparacoes = {nome: funcao(registros, cmp_registros).comparacoes for nome, funcao in ALGORITMOS_FUNCOES.items()}
        self.assertGreater(comparacoes["bubble"], comparacoes["merge"])
        self.assertGreater(comparacoes["bubble"], comparacoes["quick"])

    def test_ordenar_por_id_de_algoritmo(self):
        dados = [3, 1, 2]
        for nome in ALGORITMOS:
            with self.subTest(algoritmo=nome):
                self.assertEqual(ordenar(nome, dados, comparador_de_inteiros).vetor, [1, 2, 3])

    def test_algoritmo_desconhecido_falha_com_mensagem_util(self):
        with self.assertRaises(ValueError) as ctx:
            ordenar("heap", [1], comparador_de_inteiros)
        self.assertIn("desconhecido", str(ctx.exception))
        self.assertIn("bubble", str(ctx.exception))

    def test_registro_de_algoritmos_tem_metadados(self):
        self.assertEqual(set(ALGORITMOS), {"bubble", "merge", "quick"})
        for algoritmo in ALGORITMOS.values():
            self.assertTrue(algoritmo.nome)
            self.assertTrue(algoritmo.complexidade)


class TestEstabilidade(unittest.TestCase):
    def test_merge_sort_e_estavel(self):
        """Empates mantem a ordem de entrada: o que torna o Merge previsível."""
        # Cada item e (chave, marca). O comparador olha apenas a chave.
        dados = [(1, "a"), (0, "b"), (1, "c"), (0, "d"), (1, "e")]
        comparar = lambda x, y: (x[0] > y[0]) - (x[0] < y[0])
        resultado = merge_sort(dados, comparar).vetor
        marcas = [marca for _, marca in resultado if _ == 1]
        self.assertEqual(marcas, ["a", "c", "e"])

    def test_quick_sort_pode_ser_instavel(self):
        """Não e um defeito: esta documentado no relatório.

        O teste apenas registra que o Quick não garante a ordem dos empates,
        por isso o critério de auditoria inclui o id como desempate final.
        """
        dados = [(1, "a"), (0, "b"), (1, "c"), (0, "d"), (1, "e")]
        comparar = lambda x, y: (x[0] > y[0]) - (x[0] < y[0])
        resultado = quick_sort(dados, comparar).vetor
        self.assertEqual([chave for chave, _ in resultado], [0, 0, 1, 1, 1])


if __name__ == "__main__":
    unittest.main()
