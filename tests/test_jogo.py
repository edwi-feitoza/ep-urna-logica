"""Testes da partida: selos, desbloqueio de fases e historico."""

import unittest

from urna.core.config import Config
from urna.core.jogo import FASES, Jogo

CAMINHO_DO_MAPA = ["C", "E", "C", "D", "F"]
ACOES_DA_CUSTODIA = ["F>P", "F>L", "F>D", "F>L", "F>D", "P>L", "F>L"]


def jogar_fase1(jogo: Jogo) -> None:
    jogo.fase1.executar("bubble", "composta")


def jogar_fase2(jogo: Jogo) -> None:
    for acao in ACOES_DA_CUSTODIA:
        jogo.fase2.executar(acao)


def jogar_fase3(jogo: Jogo) -> None:
    for destino in CAMINHO_DO_MAPA:
        jogo.fase3.mover(destino)


def jogar_fase4(jogo: Jogo) -> None:
    jogo.fase4.classificar("p1", False)
    jogo.fase4.classificar("p2", True)
    jogo.fase4.classificar("p3", False)
    jogo.fase4.inserir_sequencia_de_rotacao()
    jogo.fase4.tentar_duplicata()
    jogo.fase4.buscar(jogo.fase4.avl.em_ordem()[0])
    jogo.fase4.buscar("ZZZ|||0")


def jogar_fase5(jogo: Jogo) -> None:
    jogo.fase5.selecionar_lote()
    jogo.fase5.ordenar_lote("quick")
    jogo.fase5.resolver_custodia()
    jogo.fase5.resolver_trilha()
    jogo.fase5.emitir_relatorio()


class TestPartidaNova(unittest.TestCase):
    def test_comeca_sem_selos(self):
        jogo = Jogo()
        self.assertEqual(jogo.selos, set())
        self.assertFalse(jogo.cofre_aberto)

    def test_a_seed_vem_da_configuracao(self):
        jogo = Jogo(Config(seed=7))
        self.assertEqual(jogo.seed, 7)
        self.assertEqual(jogo.fase1.seed, 7)

    def test_o_mapa_vem_da_configuracao(self):
        jogo = Jogo(Config(mapa="extenso"))
        self.assertEqual(jogo.fase3.cenario.id, "extenso")

    def test_o_modo_de_custodia_vem_da_configuracao(self):
        jogo = Jogo(Config(modo_custodia="ordem_parcial"))
        self.assertEqual(jogo.fase2.cenario.id, "ordem_parcial")
        self.assertEqual(jogo.fase5.triagem, None)  # criada so ao ordenar
        jogo.fase5.selecionar_lote()
        jogo.fase5.ordenar_lote()
        self.assertEqual(jogo.fase5.triagem.cenario.id, "ordem_parcial")

    def test_registra_o_inicio_no_historico(self):
        self.assertIn("Nova partida", Jogo().ultimas_acoes()[0])

    def test_so_a_fase_1_comeca_desbloqueada(self):
        jogo = Jogo()
        self.assertTrue(jogo.fase_desbloqueada(1))
        for numero in (2, 3, 4, 5):
            self.assertFalse(jogo.fase_desbloqueada(numero))

    def test_modo_avaliacao_libera_todas(self):
        jogo = Jogo(Config(liberar_fases=True))
        for numero in (1, 2, 3, 4, 5):
            self.assertTrue(jogo.fase_desbloqueada(numero))


class TestSelos(unittest.TestCase):
    def test_fase_1_concede_o_primeiro_selo(self):
        jogo = Jogo()
        jogar_fase1(jogo)
        novos = jogo.verificar_selos()
        self.assertEqual([f["n"] for f in novos], [1])
        self.assertIn(1, jogo.selos)

    def test_um_selo_desbloqueia_a_fase_seguinte(self):
        jogo = Jogo()
        jogar_fase1(jogo)
        jogo.verificar_selos()
        self.assertTrue(jogo.fase_desbloqueada(2))
        self.assertFalse(jogo.fase_desbloqueada(3))

    def test_o_selo_nao_e_concedido_duas_vezes(self):
        jogo = Jogo()
        jogar_fase1(jogo)
        jogo.verificar_selos()
        self.assertEqual(jogo.verificar_selos(), [])

    def test_nao_concede_selo_de_fase_nao_concluida(self):
        jogo = Jogo()
        self.assertEqual(jogo.verificar_selos(), [])

    def test_o_jogo_completo_abre_o_cofre(self):
        jogo = Jogo()
        for jogar in (jogar_fase1, jogar_fase2, jogar_fase3, jogar_fase4, jogar_fase5):
            jogar(jogo)
            jogo.verificar_selos()
        self.assertEqual(jogo.selos, {1, 2, 3, 4, 5})
        self.assertTrue(jogo.cofre_aberto)

    def test_o_historico_registra_cada_selo(self):
        jogo = Jogo()
        for jogar in (jogar_fase1, jogar_fase2, jogar_fase3, jogar_fase4, jogar_fase5):
            jogar(jogo)
            jogo.verificar_selos()
        registros = jogo.historico.para_lista()
        for fase in FASES:
            self.assertTrue(
                any(fase["selo"] in registro for registro in registros),
                f"selo ausente no historico: {fase['selo']}",
            )


class TestReinicio(unittest.TestCase):
    def test_reiniciar_fase_mantem_os_outros_selos(self):
        jogo = Jogo()
        jogar_fase1(jogo)
        jogo.verificar_selos()
        jogar_fase2(jogo)
        jogo.verificar_selos()
        self.assertEqual(jogo.selos, {1, 2})

        jogo.reiniciar_fase(2)
        self.assertEqual(jogo.selos, {1})
        self.assertTrue(jogo.fase_desbloqueada(2))

    def test_reiniciar_fase_zera_o_estado_dela(self):
        jogo = Jogo()
        jogar_fase3(jogo)
        jogo.reiniciar_fase(3)
        self.assertEqual(jogo.fase3.estado.posicao, "A")
        self.assertFalse(jogo.fase3.concluida)

    def test_reiniciar_fase_inexistente(self):
        self.assertFalse(Jogo().reiniciar_fase(9))

    def test_reiniciar_partida_zera_os_selos(self):
        jogo = Jogo()
        jogar_fase1(jogo)
        jogo.verificar_selos()
        jogo.reiniciar()
        self.assertEqual(jogo.selos, set())

    def test_reiniciar_com_nova_configuracao(self):
        jogo = Jogo()
        jogo.reiniciar(Config(seed=99, mapa="prototipo"))
        self.assertEqual(jogo.seed, 99)
        self.assertEqual(jogo.fase3.cenario.id, "prototipo")


class TestHistorico(unittest.TestCase):
    def test_registrar_e_consultar(self):
        jogo = Jogo()
        jogo.registrar("teste")
        self.assertEqual(jogo.ultimas_acoes(1), ["teste"])

    def test_historico_tem_limite(self):
        jogo = Jogo()
        for i in range(250):
            jogo.registrar(f"ação {i}")
        self.assertLessEqual(jogo.historico.tamanho, 200)
        self.assertIn("ação 249", jogo.ultimas_acoes(1)[0])

    def test_ultimas_acoes_traz_as_mais_recentes(self):
        jogo = Jogo()
        for i in range(5):
            jogo.registrar(f"a{i}")
        self.assertEqual(jogo.ultimas_acoes(2), ["a3", "a4"])


class TestProgresso(unittest.TestCase):
    def test_progresso_lista_as_cinco_fases(self):
        progresso = Jogo().progresso()
        self.assertEqual(len(progresso), 5)
        self.assertTrue(progresso[0]["desbloqueada"])
        self.assertFalse(progresso[0]["conquistado"])

    def test_resumo(self):
        resumo = Jogo().resumo()
        for campo in ("seed", "mapa", "modo_custodia", "selos", "cofre_aberto", "progresso"):
            self.assertIn(campo, resumo)

    def test_fase_inexistente(self):
        with self.assertRaises(ValueError):
            Jogo().fase(9)

    def test_acesso_a_fase_por_numero(self):
        jogo = Jogo()
        self.assertIs(jogo.fase(3), jogo.fase3)


if __name__ == "__main__":
    unittest.main()
