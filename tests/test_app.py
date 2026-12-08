"""Testes do console e da aplicação interativa, com entrada roteirizada.

Nada aqui abre um terminal: `ConsoleMudo` alimenta respostas de uma lista e
guarda tudo o que teria sido escrito. Assim a partida inteira roda em teste e o
que aparece na tela pode ser verificado.
"""

import unittest

from urna.core.config import Config
from urna.core.jogo import Jogo
from urna.ui.app import App
from urna.ui.console import ConsoleMudo


def rodar(entradas, config=None):
    """Executa o app com as entradas dadas e devolve o console."""
    console = ConsoleMudo(entradas)
    App(Jogo(config or Config()), console).executar()
    return console


class TestConsoleMudo(unittest.TestCase):
    def test_registra_a_saida(self):
        console = ConsoleMudo()
        console.escrever("oi")
        self.assertIn("oi", console.saida)

    def test_le_as_respostas_em_ordem(self):
        console = ConsoleMudo(["a", "b"])
        self.assertEqual(console.ler(), "a")
        self.assertEqual(console.ler(), "b")

    def test_sinaliza_fim_da_entrada(self):
        console = ConsoleMudo([])
        self.assertFalse(console.eof)
        console.ler()
        self.assertTrue(console.eof)

    def test_nao_usa_cor(self):
        self.assertFalse(ConsoleMudo().usa_cor)

    def test_caixa_e_tabela_escrevem(self):
        console = ConsoleMudo()
        console.caixa("T", ["x"])
        console.tabela(["a"], [["1"]])
        self.assertIn("x", console.saida)


class TestMenu(unittest.TestCase):
    def test_opcao_invalida_nao_derruba(self):
        console = rodar(["abc", "99", "5"])
        self.assertIn("Opção inválida", console.saida)

    def test_sair_encerra(self):
        console = rodar(["5"])
        self.assertIn("Até a próxima investigação", console.saida)

    def test_fim_da_entrada_encerra_sem_erro(self):
        console = rodar([])
        self.assertTrue(console.eof)

    def test_instrucoes_mostram_as_regras(self):
        console = rodar(["3", "", "5"])
        self.assertIn("INSTRUÇÕES", console.saida)
        self.assertIn("Cinco fases", console.saida.replace("cinco", "Cinco"))

    def test_resultados_mostram_os_selos(self):
        console = rodar(["4", "", "5"])
        self.assertIn("RESULTADOS", console.saida)
        self.assertIn("Selo da Ordem", console.saida)

    def test_menu_mostra_as_cinco_opcoes(self):
        console = rodar(["5"])
        for opcao in ("Jogar", "Resolver", "Instruções", "Resultados", "Sair"):
            self.assertIn(opcao, console.saida)


class TestEscolhaDeFase(unittest.TestCase):
    def test_fase_bloqueada_nao_abre(self):
        console = rodar(["1", "3", "", "5"])
        self.assertIn("bloqueada", console.saida)

    def test_voltar_ao_menu(self):
        console = rodar(["1", "v", "5"])
        self.assertIn("Até a próxima investigação", console.saida)

    def test_modo_avaliacao_libera(self):
        console = rodar(["1", "3"], Config(liberar_fases=True))
        self.assertIn("FASE 3", console.saida)


class TestFase1(unittest.TestCase):
    def test_o_padrao_nao_vence_sozinho(self):
        """Regressão: o padrão era a resposta certa, e [3] vencia sem pensar."""
        console = rodar(["1", "1", "3", "", "v", "5"])
        self.assertIn("recusado", console.saida)
        self.assertNotIn("Selo da Ordem conquistado", console.saida)

    def test_escolher_o_criterio_composto_resolve(self):
        # [1] criterio -> 6 (Zona -> Secao -> Horario) -> [3] executar
        console = rodar(["1", "1", "1", "6", "3", "", "5"])
        self.assertIn("Lote aceito pela auditoria", console.saida)
        self.assertIn("Selo da Ordem conquistado", console.saida)

    def test_criterio_errado_e_recusado_com_explicacao(self):
        console = rodar(["1", "1", "1", "5", "", "3", "", "5"])
        self.assertIn("Primeiro ponto incorreto", console.saida)

    def test_reiniciar_a_fase(self):
        console = rodar(["1", "1", "r", "", "v", "5"])
        self.assertIn("reiniciada", console.saida)

    def test_ajuda_da_fase(self):
        console = rodar(["1", "1", "?", "", "v", "5"])
        self.assertIn("Regras da Fase 1", console.saida)

    def test_comparacao_indisponivel_antes_do_selo(self):
        console = rodar(["1", "1", "4", "", "v", "5"])
        self.assertIn("depois que o lote for aceito", console.saida)

    def test_comparacao_disponivel_depois_do_selo(self):
        console = rodar(["1", "1", "1", "6", "3", "", "1", "1", "4", "", "v", "5"])
        self.assertIn("Comparação dos três algoritmos", console.saida)


class TestComparacaoNaFase1(unittest.TestCase):
    def test_a_comparacao_aparece_ao_conquistar_o_selo(self):
        """Achado no fluxo real: antes era preciso reentrar na fase para ver.

        A comparacao e a evidencia de desempenho pedida na secao 5.2 do
        enunciado, entao deve aparecer na hora, sem depender de o jogador
        descobrir a opcao [4].
        """
        console = rodar(["1", "1", "1", "6", "3", "", "5"])
        self.assertIn("Selo da Ordem conquistado", console.saida)
        self.assertIn("Comparação dos três algoritmos", console.saida)

    def test_a_comparacao_mostra_os_tres_algoritmos(self):
        console = rodar(["1", "1", "1", "6", "3", "", "5"])
        for algoritmo in ("Bubble Sort", "Merge Sort", "Quick Sort"):
            self.assertIn(algoritmo, console.saida)

    def test_a_comparacao_vem_depois_do_anuncio_do_selo(self):
        console = rodar(["1", "1", "1", "6", "3", "", "5"])
        posicao_selo = console.saida.index("Selo da Ordem conquistado")
        posicao_tabela = console.saida.index("Comparação dos três algoritmos")
        self.assertLess(posicao_selo, posicao_tabela)

    def test_a_comparacao_vem_antes_do_enter_continuar(self):
        console = rodar(["1", "1", "1", "6", "3", "", "5"])
        posicao_tabela = console.saida.index("Comparação dos três algoritmos")
        posicao_pausa = console.saida.index("[enter] continuar")
        self.assertLess(posicao_tabela, posicao_pausa)

    def test_o_rotulo_da_opcao_muda_depois_do_selo(self):
        antes = rodar(["1", "1", "v", "5"])
        self.assertIn("disponível após o selo", antes.saida)

        depois = rodar(["1", "1", "1", "6", "3", "", "1", "1", "v", "5"])
        self.assertIn("Rever a comparação", depois.saida)

    def test_nao_mostra_a_comparacao_quando_o_lote_e_recusado(self):
        console = rodar(["1", "1", "3", "", "v", "5"])
        self.assertIn("recusado", console.saida)
        self.assertNotIn("Comparação dos três algoritmos", console.saida)


class TestFase2(unittest.TestCase):
    # comandos: 1=F>P, 2=F>L(E2), 3=F>D(E3), 2=F>L(E4), 3=F>D(E5), 4=P>L(E1), 2=F>L(E6)
    ROTEIRO = ["1", "", "2", "", "3", "", "2", "", "3", "", "4", "", "2", ""]

    def _console(self):
        return rodar(["1", "1", "1", "6", "3", "", "1", "2"] + self.ROTEIRO + ["5"])

    def test_sequencia_correta_resolve(self):
        console = self._console()
        self.assertIn("Selo da Custódia conquistado", console.saida)

    def test_custodia_correta_aparece_na_tela(self):
        console = self._console()
        self.assertIn("E2 -> E4 -> E1 -> E6", console.saida)

    def test_jogada_invalida_explica_a_regra(self):
        # 2 = aceitar E1, que depende de E4
        console = rodar(["1", "1", "1", "6", "3", "", "1", "2", "2", "", "v", "5"])
        self.assertIn("depende de E4", console.saida)

    def test_desfazer_pelo_menu(self):
        console = rodar(["1", "1", "1", "6", "3", "", "1", "2", "1", "", "d", "", "v", "5"])
        self.assertIn("Desfeito", console.saida)

    def test_ajuda_da_fase(self):
        console = rodar(["1", "1", "1", "6", "3", "", "1", "2", "?", "", "v", "5"])
        self.assertIn("Regras da Fase 2", console.saida)


class TestFase3(unittest.TestCase):
    # caminho A-C-E-C-D-F, indices na lista de disponiveis
    def _console(self):
        return rodar(
            ["1", "1", "3", "", "1", "2", "1", "", "1", "3", "1", "2", "", "1", "4"]
            + ["5"]
        )

    def test_dica_do_solver(self):
        console = rodar(["1", "3", "a", "", "v", "5"], Config(liberar_fases=True))
        self.assertIn("Dica", console.saida)

    def test_ajuda_da_fase(self):
        console = rodar(["1", "3", "?", "", "v", "5"], Config(liberar_fases=True))
        self.assertIn("Regras da Fase 3", console.saida)

    def test_mover_para_local_valido(self):
        console = rodar(["1", "3", "1", "", "v", "5"], Config(liberar_fases=True))
        self.assertIn("Você avançou", console.saida)

    def test_desfazer_movimento(self):
        console = rodar(["1", "3", "1", "", "d", "", "v", "5"], Config(liberar_fases=True))
        self.assertIn("Movimento desfeito", console.saida)


class TestFase4(unittest.TestCase):
    def test_ajuda_da_fase(self):
        console = rodar(["1", "4", "?", "", "v", "5"], Config(liberar_fases=True))
        self.assertIn("Regras da Fase 4", console.saida)

    def test_classificar_um_par(self):
        # c -> par 1 -> "2" (distintos)
        console = rodar(["1", "4", "c", "1", "2", "", "v", "5"], Config(liberar_fases=True))
        self.assertIn("Distintos", console.saida)

    def test_classificacao_errada_explica(self):
        # c -> par 1 -> "1" (equivalentes): errado
        console = rodar(["1", "4", "c", "1", "1", "", "v", "5"], Config(liberar_fases=True))
        self.assertIn("Classificação incorreta", console.saida)

    def test_inserir_sequencia_de_rotacao(self):
        console = rodar(["1", "4", "r", "", "v", "5"], Config(liberar_fases=True))
        self.assertIn("Rotação", console.saida)
        self.assertIn("Antes", console.saida)
        self.assertIn("Depois", console.saida)

    def test_busca_com_arvore_vazia_e_recusada(self):
        console = rodar(["1", "4", "b", "", "v", "5"], Config(liberar_fases=True))
        self.assertIn("árvore está vazia", console.saida)


class TestFase5(unittest.TestCase):
    def test_passo_automatico_conclui_a_fase(self):
        entradas = ["1", "5"] + ["r", ""] * 5 + ["5"]
        console = rodar(entradas, Config(liberar_fases=True))
        self.assertIn("Relatório de consistência", console.saida)

    def test_etapa_1_exige_selecao_antes(self):
        console = rodar(["1", "5", "1", "", "v", "5"], Config(liberar_fases=True))
        self.assertIn("Lote selecionado", console.saida)

    def test_ajuda_da_fase(self):
        console = rodar(["1", "5", "?", "", "v", "5"], Config(liberar_fases=True))
        self.assertIn("Regras da Fase 5", console.saida)


class TestSolver(unittest.TestCase):
    def test_resolver_o_mapa_com_bfs(self):
        # [2] resolver -> [1] mapa -> [2] mapa oficial -> [1] bfs -> n arvore -> pause -> v -> sair
        console = rodar(["2", "1", "2", "1", "n", "", "v", "5"])
        self.assertIn("solução encontrada", console.saida)
        self.assertIn("estados expandidos", console.saida)

    def test_comparar_as_tres_estrategias(self):
        console = rodar(["2", "c", "1", "", "v", "5"])
        self.assertIn("Comparação das estrategias", console.saida)
        self.assertIn("bfs", console.saida)

    def test_resolver_a_custodia(self):
        console = rodar(["2", "2", "1", "n", "", "v", "5"])
        self.assertIn("solução encontrada", console.saida)

    def test_arvore_de_busca_quando_pedida(self):
        console = rodar(["2", "1", "2", "1", "s", "", "v", "5"])
        self.assertIn("Árvore de busca", console.saida)

    def test_estrategia_aceita_letra(self):
        """O menu anuncia números, mas a letra também funciona."""
        console = rodar(["2", "1", "2", "b", "n", "", "v", "5"])
        self.assertIn("bfs", console.saida)
        self.assertIn("solução encontrada", console.saida)

    def test_estrategia_invalida_repergunta(self):
        console = rodar(["2", "1", "2", "x", "2", "n", "", "v", "5"])
        self.assertIn("Escolha 1 (BFS)", console.saida)
        self.assertIn("solução encontrada", console.saida)

    def test_opcao_invalida_no_resolver(self):
        console = rodar(["2", "z", "v", "5"])
        self.assertIn("Opção inválida", console.saida)


class TestPartidaCompleta(unittest.TestCase):
    def test_fases_1_e_2_pelo_menu(self):
        """Joga as duas primeiras fases pela interface, do menu ao selo."""
        roteiro = (
            ["1", "1", "1", "6", "3", ""]              # fase 1: criterio composto
            + ["1", "2"]                               # fase 2
            + ["1", "", "2", "", "3", "", "2", "", "3", "", "4", "", "2", ""]
        )
        console = rodar(roteiro + ["5"])
        self.assertIn("Selo da Ordem conquistado", console.saida)
        self.assertIn("Selo da Custódia conquistado", console.saida)

    def test_o_jogo_permanece_utilizavel_depois_da_partida(self):
        console = ConsoleMudo(["1", "1", "1", "6", "3", "", "5"])
        jogo = Jogo(Config(seed=2042))
        App(jogo, console).executar()
        self.assertEqual(jogo.selos, {1})
        self.assertEqual(jogo.fase1.seed, 2042)


if __name__ == "__main__":
    unittest.main()
