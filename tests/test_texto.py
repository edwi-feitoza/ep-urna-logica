"""Testes das primitivas de formatação de texto."""

import unittest

from urna.ui import texto


class TestLargura(unittest.TestCase):
    def test_largura_visivel_ignora_ansi(self):
        colorido = "\x1b[32mverde\x1b[0m"
        self.assertEqual(texto.largura_visivel(colorido), 5)
        self.assertEqual(len(colorido), 14)

    def test_texto_sem_ansi(self):
        self.assertEqual(texto.largura_visivel("abc"), 3)


class TestEncurtar(unittest.TestCase):
    def test_nao_encurta_o_que_cabe(self):
        self.assertEqual(texto.encurtar("abc", 5), "abc")

    def test_encurta_com_reticencias(self):
        self.assertEqual(texto.encurtar("abcdefgh", 6), "abc...")
        self.assertEqual(len(texto.encurtar("abcdefgh", 6)), 6)

    def test_largura_zero(self):
        self.assertEqual(texto.encurtar("abc", 0), "")

    def test_largura_menor_que_reticencias(self):
        self.assertEqual(texto.encurtar("abcdef", 2), "ab")


class TestQuebrar(unittest.TestCase):
    def test_texto_curto_fica_em_uma_linha(self):
        self.assertEqual(texto.quebrar("ola mundo", 40), ["ola mundo"])

    def test_quebra_por_palavra(self):
        linhas = texto.quebrar("um dois três quatro cinco seis", 12)
        self.assertTrue(all(len(linha) <= 12 for linha in linhas))
        self.assertEqual(" ".join(linhas), "um dois três quatro cinco seis")

    def test_respeita_quebra_explicita(self):
        self.assertEqual(texto.quebrar("a\nb", 10), ["a", "b"])

    def test_paragrafo_vazio(self):
        self.assertEqual(texto.quebrar("", 10), [""])

    def test_palavra_maior_que_a_largura_e_cortada(self):
        linhas = texto.quebrar("abcdefghij", 4)
        self.assertTrue(all(len(linha) <= 4 for linha in linhas))
        self.assertEqual("".join(linhas), "abcdefghij")

    def test_linha_vazia_entre_paragrafos(self):
        self.assertEqual(texto.quebrar("a\n\nb", 10), ["a", "", "b"])

    def test_largura_invalida(self):
        with self.assertRaises(ValueError):
            texto.quebrar("a", 0)

    def test_acentos_nao_sao_cortados(self):
        linhas = texto.quebrar("seção informação autenticação", 15)
        self.assertTrue(all(len(linha) <= 15 for linha in linhas))
        self.assertIn("seção informação", " ".join(linhas))


class TestParagrafo(unittest.TestCase):
    def test_aplica_recuo(self):
        linhas = texto.paragrafo("texto curto", largura=40, recuo=4)
        self.assertTrue(linhas[0].startswith("    "))

    def test_linha_vazia_nao_recebe_recuo(self):
        linhas = texto.paragrafo("a\n\nb", largura=20, recuo=2)
        self.assertEqual(linhas[1], "")


class TestCentralizar(unittest.TestCase):
    def test_centraliza(self):
        resultado = texto.centralizar("abc", 9)
        self.assertEqual(resultado, "   abc")

    def test_texto_maior_que_a_largura(self):
        self.assertEqual(texto.centralizar("abcdef", 3), "abcdef")


class TestCaixa(unittest.TestCase):
    def test_caixa_com_titulo(self):
        linhas = texto.caixa("T", ["conteudo"], largura=20)
        self.assertEqual(len(linhas), 5)  # topo, titulo, divisor, conteudo, base
        self.assertTrue(linhas[0].startswith("┌"))
        self.assertIn("T", linhas[1])
        self.assertIn("conteudo", linhas[3])

    def test_todas_as_linhas_tem_a_mesma_largura(self):
        linhas = texto.caixa("Titulo", ["a", "bb", ""], largura=30)
        larguras = {texto.largura_visivel(linha) for linha in linhas}
        self.assertEqual(len(larguras), 1, larguras)
        self.assertEqual(larguras.pop(), 30)

    def test_caixa_sem_titulo(self):
        linhas = texto.caixa("", ["x"], largura=10)
        self.assertEqual(len(linhas), 3)

    def test_conteudo_longo_e_encurtado(self):
        linhas = texto.caixa("", ["x" * 100], largura=20)
        self.assertTrue(all(texto.largura_visivel(linha) == 20 for linha in linhas))

    def test_borda_ascii(self):
        linhas = texto.caixa("T", ["x"], largura=10, borda="ascii")
        self.assertTrue(linhas[0].startswith("+"))
        self.assertNotIn("┌", "\n".join(linhas))


class TestTabela(unittest.TestCase):
    def test_tabela_simples(self):
        linhas = texto.tabela(["a", "b"], [["1", "2"], ["33", "44"]])
        self.assertIn("a", linhas[0])
        self.assertEqual(len(linhas), 4)  # cabecalho, regua, 2 linhas

    def test_alinhamento_a_direita(self):
        linhas = texto.tabela(["n"], [["1"], ["100"]], alinhamentos=["r"])
        self.assertTrue(linhas[2].endswith("1"))
        self.assertTrue(linhas[3].endswith("100"))
        self.assertTrue(linhas[2].startswith(" "))

    def test_nada_estoura_a_largura(self):
        linhas = texto.tabela(
            ["coluna um", "coluna dois", "coluna três"],
            [["valor bem comprido aqui", "outro valor comprido", "mais um"]],
            largura=40,
        )
        for linha in linhas:
            self.assertLessEqual(texto.largura_visivel(linha), 40, linha)

    def test_cabecalho_vazio(self):
        self.assertEqual(texto.tabela([], []), [])

    def test_linha_menor_que_o_cabecalho_e_completada(self):
        linhas = texto.tabela(["a", "b", "c"], [["1"]])
        self.assertEqual(len(linhas), 3)

    def test_alinhamentos_com_tamanho_errado(self):
        with self.assertRaises(ValueError):
            texto.tabela(["a", "b"], [], alinhamentos=["r"])


class TestBarra(unittest.TestCase):
    def test_barra_cheia(self):
        self.assertEqual(texto.barra(4, 4, 8), "########")

    def test_barra_vazia(self):
        self.assertEqual(texto.barra(0, 4, 8), "........")

    def test_barra_pela_metade(self):
        self.assertEqual(texto.barra(2, 4, 8), "####....")

    def test_total_zero(self):
        self.assertEqual(texto.barra(1, 0, 5), ".....")

    def test_valor_acima_do_total_nao_estoura(self):
        self.assertEqual(len(texto.barra(10, 4, 8)), 8)
        self.assertEqual(texto.barra(10, 4, 8), "########")

    def test_valor_negativo_nao_estoura(self):
        self.assertEqual(texto.barra(-5, 4, 8), "........")


class TestListaMarcada(unittest.TestCase):
    def test_marca_cada_item(self):
        linhas = texto.lista_marcada(["um", "dois"])
        self.assertEqual(linhas, ["  - um", "  - dois"])

    def test_recuo_customizado(self):
        self.assertEqual(texto.lista_marcada(["x"], recuo=0), ["- x"])


class TestPlural(unittest.TestCase):
    def test_singular(self):
        self.assertEqual(texto.plural(1, "estado"), "estado")

    def test_plural_automatico(self):
        self.assertEqual(texto.plural(2, "estado"), "estados")
        self.assertEqual(texto.plural(0, "estado"), "estados")

    def test_plural_irregular(self):
        self.assertEqual(texto.plural(2, "rotacao", "rotacoes"), "rotacoes")


class TestItensMarcados(unittest.TestCase):
    def test_item_curto_fica_em_uma_linha(self):
        linhas = texto.itens_marcados(["curto"], largura=40, recuo=2)
        self.assertEqual(linhas, ["  - curto"])

    def test_item_longo_quebra_com_recuo_pendente(self):
        linhas = texto.itens_marcados(["palavra " * 10], largura=30, recuo=2)
        self.assertGreater(len(linhas), 1)
        for linha in linhas:
            self.assertLessEqual(len(linha), 30)
        for linha in linhas[1:]:
            self.assertTrue(linha.startswith("    "), linha)

    def test_todas_as_linhas_comecam_com_o_marcador_ou_alinhamento(self):
        linhas = texto.itens_marcados(["um dois três quatro cinco"], largura=20, recuo=0)
        self.assertTrue(linhas[0].startswith("- "))
        for linha in linhas[1:]:
            self.assertTrue(linha.startswith("  "), linha)

    def test_lista_vazia(self):
        self.assertEqual(texto.itens_marcados([], largura=20), [])


class TestRegua(unittest.TestCase):
    def test_comprimento(self):
        self.assertEqual(len(texto.regua(10)), 10)

    def test_caractere_customizado(self):
        self.assertEqual(texto.regua(3, "="), "===")


if __name__ == "__main__":
    unittest.main()
