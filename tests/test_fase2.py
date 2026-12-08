"""Testes da Fase 2: as duas configurações de regra e as três estruturas.

O ponto central e que a fase aceita dois modos, escolhidos por configuração e não
por código: `dependência` admite uma única ordem de custódia; `ordem_parcial`
admite seis. Nos dois, a sequência sugerida pelo enunciado e válida.
"""

import unittest

from urna.core.busca import buscar
from urna.core.estruturas import Fila, ListaLigada, Pilha
from urna.core.fases.fase2 import Triagem, pode_aceitar, pode_descartar, pode_guardar
from urna.dados.evidencias import (
    CENARIOS,
    DEPENDENCIA,
    EVIDENCIA_POR_ID,
    ORDEM_PARCIAL,
    cenario_por_modo,
)

SEQUENCIA_DO_ENUNCIADO = ["E2", "E4", "E1", "E6"]


def resolver(estrategia="bfs", modo="dependencia") -> Triagem:
    """Deixa o solver jogar e devolve a triagem final."""
    triagem = Triagem(modo=modo)
    resultado = buscar(triagem.problema(), estrategia=estrategia, registrar_arvore=False)
    assert resultado.encontrado, "o solver deveria encontrar solução"
    for acao in resultado.acoes:
        triagem.executar(acao)
    return triagem


class TestCenariosDeCustodia(unittest.TestCase):
    def test_os_dois_modos_existem(self):
        self.assertEqual(set(CENARIOS), {"dependencia", "ordem_parcial"})

    def test_modo_invalido_falha(self):
        with self.assertRaises(ValueError):
            cenario_por_modo("ordem_total")

    def test_cenario_por_modo(self):
        self.assertIs(cenario_por_modo("dependencia"), DEPENDENCIA)
        self.assertIs(cenario_por_modo("ordem_parcial"), ORDEM_PARCIAL)

    def test_o_modo_dependencia_admite_uma_unica_ordem(self):
        ordens = DEPENDENCIA.ordem_bruta()
        self.assertEqual(len(ordens), 1)
        self.assertEqual(list(ordens[0]), SEQUENCIA_DO_ENUNCIADO)

    def test_o_modo_ordem_parcial_admite_seis_ordens(self):
        self.assertEqual(len(ORDEM_PARCIAL.ordem_bruta()), 6)

    def test_a_sequencia_do_enunciado_e_valida_nos_dois_modos(self):
        for modo, cenario in CENARIOS.items():
            with self.subTest(modo=modo):
                self.assertIn(tuple(SEQUENCIA_DO_ENUNCIADO), cenario.ordem_bruta())

    def test_todas_as_ordens_do_modo_parcial_respeitam_as_dependencias(self):
        for ordem in ORDEM_PARCIAL.ordem_bruta():
            posicao = {item: i for i, item in enumerate(ordem)}
            self.assertLess(posicao["E2"], posicao["E4"])
            self.assertLess(posicao["E1"], posicao["E6"])

    def test_requisito_inexistente_falha_na_construcao(self):
        from urna.dados.evidencias import CenarioCustodia

        with self.assertRaises(ValueError):
            CenarioCustodia(
                id="x",
                nome="x",
                descricao="x",
                entrada=("E1", "E2", "E3", "E4", "E5", "E6"),
                requisitos={"E1": ("E9",)},
                rascunhos=frozenset(),
            )

    def test_entrada_incompleta_falha(self):
        from urna.dados.evidencias import CenarioCustodia

        with self.assertRaises(ValueError):
            CenarioCustodia(
                id="x",
                nome="x",
                descricao="x",
                entrada=("E1",),
                requisitos={"E1": ()},
                rascunhos=frozenset(),
            )


class TestRegras(unittest.TestCase):
    def test_pode_guardar_respeita_a_capacidade(self):
        pilha = Pilha()
        item = EVIDENCIA_POR_ID["E3"]
        for _ in range(DEPENDENCIA.capacidade_pilha):
            self.assertTrue(pode_guardar(pilha, item, DEPENDENCIA).ok)
            pilha.empilhar(item)
        regra = pode_guardar(pilha, item, DEPENDENCIA)
        self.assertFalse(regra.ok)
        self.assertIn("cheia", regra.motivo)

    def test_pode_aceitar_cobra_as_dependencias(self):
        lista = ListaLigada()
        regra = pode_aceitar(lista, EVIDENCIA_POR_ID["E4"], DEPENDENCIA)
        self.assertFalse(regra.ok)
        self.assertIn("E2", regra.motivo)

        lista.inserir_fim(EVIDENCIA_POR_ID["E2"])
        self.assertTrue(pode_aceitar(lista, EVIDENCIA_POR_ID["E4"], DEPENDENCIA).ok)

    def test_pode_aceitar_recusa_rascunho(self):
        regra = pode_aceitar(ListaLigada(), EVIDENCIA_POR_ID["E3"], DEPENDENCIA)
        self.assertFalse(regra.ok)
        self.assertIn("rascunho", regra.motivo)

    def test_pode_descartar_recusa_evidencia_da_cadeia(self):
        regra = pode_descartar(EVIDENCIA_POR_ID["E2"], DEPENDENCIA)
        self.assertFalse(regra.ok)
        self.assertIn("não pode ser descartada", regra.motivo)

    def test_pode_descartar_aceita_rascunho(self):
        self.assertTrue(pode_descartar(EVIDENCIA_POR_ID["E3"], DEPENDENCIA).ok)

    def test_a_regra_nao_revela_posicao_esperada(self):
        """A mensagem fala de dependência, não de índice: e o que muda o enigma."""
        regra = pode_aceitar(ListaLigada(), EVIDENCIA_POR_ID["E1"], DEPENDENCIA)
        self.assertIn("depende de", regra.motivo)
        self.assertNotIn("posicao", regra.motivo)


class TestEstruturasIniciais(unittest.TestCase):
    def test_estado_inicial(self):
        triagem = Triagem()
        self.assertEqual([i["id"] for i in triagem.fila], ["E1", "E2", "E3", "E4", "E5", "E6"])
        self.assertTrue(triagem.pilha.esta_vazia())
        self.assertTrue(triagem.lista.esta_vazia())
        self.assertTrue(triagem.descarte.esta_vazia())
        self.assertFalse(triagem.concluida())

    def test_a_fila_e_fifo(self):
        triagem = Triagem()
        self.assertEqual(triagem.fila.primeiro()["id"], "E1")
        triagem.executar("F>P")  # empilha E1
        self.assertEqual(triagem.fila.primeiro()["id"], "E2")

    def test_a_pilha_e_lifo(self):
        triagem = Triagem()
        triagem.executar("F>P")  # E1
        triagem.executar("F>P")  # E2 no topo
        self.assertEqual(triagem.pilha.topo()["id"], "E2")

    def test_acao_desconhecida(self):
        self.assertFalse(Triagem().executar("X>Y").ok)

    def test_mover_de_estrutura_vazia(self):
        triagem = Triagem()
        self.assertFalse(triagem.executar("P>L").ok)

    def test_acoes_possiveis_mostram_o_motivo_da_recusa(self):
        acoes = Triagem().acoes_possiveis()
        aceitar = next(a for a in acoes if a["codigo"] == "F>L")
        self.assertFalse(aceitar["disponivel"])
        self.assertIn("depende", aceitar["motivo"])


class TestJogadas(unittest.TestCase):
    def test_jogada_invalida_nao_altera_nada(self):
        triagem = Triagem()
        antes = triagem.snapshot()
        resposta = triagem.executar("F>L")  # E1 depende de E4
        self.assertFalse(resposta.ok)
        self.assertEqual(triagem.snapshot(), antes)

    def test_descartar_rascunho_funciona(self):
        triagem = Triagem()
        triagem.executar("F>P")  # guarda E1
        triagem.executar("F>L")  # aceita E2
        resposta = triagem.executar("F>D")  # descarta E3
        self.assertTrue(resposta.ok)
        self.assertEqual([i["id"] for i in triagem.descarte], ["E3"])

    def test_sequencia_completa_do_enunciado(self):
        triagem = Triagem()
        for acao in ("F>P", "F>L", "F>D", "F>L", "F>D", "P>L", "F>L"):
            resposta = triagem.executar(acao)
            self.assertTrue(resposta.ok, f"{acao}: {resposta.mensagem}")
        self.assertEqual(triagem.custodia, SEQUENCIA_DO_ENUNCIADO)
        self.assertTrue(triagem.concluida())

    def test_conclusao_depende_de_esvaziar_fila_e_pilha(self):
        triagem = Triagem()
        for acao in ("F>P", "F>L", "F>D", "F>L", "F>D", "P>L"):
            triagem.executar(acao)
        self.assertFalse(triagem.concluida(), "ainda ha E6 na fila")
        triagem.executar("F>L")
        self.assertTrue(triagem.concluida())

    def test_ordem_valida_reconhece_sequencias(self):
        triagem = Triagem()
        self.assertTrue(triagem.ordem_valida(["E2", "E4", "E1", "E6"]))
        self.assertFalse(triagem.ordem_valida(["E1", "E2", "E4", "E6"]))
        self.assertFalse(triagem.ordem_valida(["E2", "E4", "E1"]))


class TestDesfazer(unittest.TestCase):
    def test_desfazer_sem_historico(self):
        resposta = Triagem().desfazer()
        self.assertFalse(resposta.ok)
        self.assertIn("Não há jogadas", resposta.mensagem)

    def test_desfazer_reverte_a_ultima_jogada(self):
        triagem = Triagem()
        triagem.executar("F>P")
        antes = triagem.snapshot()
        triagem.executar("F>L")
        self.assertNotEqual(triagem.snapshot(), antes)
        self.assertTrue(triagem.desfazer().ok)
        self.assertEqual(triagem.snapshot(), antes)

    def test_desfazer_devolve_a_fila_na_frente(self):
        triagem = Triagem()
        triagem.executar("F>P")
        triagem.executar("F>L")
        triagem.desfazer()
        self.assertEqual(triagem.fila.primeiro()["id"], "E2")

    def test_desfazer_varias_vezes_ate_o_inicio(self):
        triagem = Triagem()
        inicial = triagem.snapshot()
        for acao in ("F>P", "F>L", "F>D"):
            triagem.executar(acao)
        for _ in range(3):
            self.assertTrue(triagem.desfazer().ok)
        self.assertEqual(triagem.snapshot(), inicial)

    def test_desfazer_recusa_historico_inconsistente(self):
        """Se o estado não corresponde ao historico, nada e alterado."""
        triagem = Triagem()
        triagem.executar("F>P")
        triagem.lista.inserir_fim(EVIDENCIA_POR_ID["E2"])  # adulteracao proposital
        triagem.executar("F>L")  # aceita E4? nao: E4 depende de E2, ja presente
        antes = triagem.snapshot()
        # A ultima jogada foi F>L de E2? Vamos reconstruir: a lista foi adulterada.
        triagem.historico.empilhar({"acao": "F>L", "item": EVIDENCIA_POR_ID["E1"]})
        resposta = triagem.desfazer()
        self.assertFalse(resposta.ok)
        self.assertIn("não corresponde", resposta.mensagem)

    def test_beco_sem_saida_exige_desfazer(self):
        """Empilhar E6 em vez de aceita-lo trava a fase: só o desfazer resolve."""
        triagem = Triagem()
        for acao in ("F>P", "F>L", "F>D", "F>L", "F>D", "F>P"):
            self.assertTrue(triagem.executar(acao).ok, acao)
        # pilha = [E1, E6], fila vazia, custodia = E2, E4
        self.assertEqual(triagem.custodia, ["E2", "E4"])
        self.assertTrue(triagem.pilha.tamanho == 2)
        self.assertFalse(triagem.concluida())

        # Nenhuma acao leva a solucao daqui.
        resultado = buscar(triagem.problema(), estrategia="bfs", registrar_arvore=False)
        self.assertFalse(resultado.encontrado)

        # Desfazendo o empilhamento de E6, volta a haver solucao.
        self.assertTrue(triagem.desfazer().ok)
        self.assertTrue(buscar(triagem.problema(), estrategia="bfs").encontrado)


class TestSolver(unittest.TestCase):
    def test_o_solver_resolve_o_modo_dependencia(self):
        triagem = resolver("bfs", "dependencia")
        self.assertTrue(triagem.concluida())
        self.assertEqual(triagem.custodia, SEQUENCIA_DO_ENUNCIADO)

    def test_o_solver_resolve_o_modo_ordem_parcial(self):
        triagem = resolver("bfs", "ordem_parcial")
        self.assertTrue(triagem.concluida())
        self.assertTrue(triagem.ordem_valida())

    def test_o_solver_respeita_as_regras_nos_dois_modos(self):
        for modo in CENARIOS:
            with self.subTest(modo=modo):
                triagem = Triagem(modo=modo)
                resultado = buscar(triagem.problema(), estrategia="bfs", registrar_arvore=False)
                atual = Triagem(modo=modo)
                for acao in resultado.acoes:
                    self.assertTrue(atual.executar(acao).ok, f"jogada ilegal: {acao}")
                self.assertTrue(atual.concluida())

    def test_dfs_tambem_resolve(self):
        self.assertTrue(resolver("dfs").concluida())

    def test_a_bfs_encontra_o_menor_caminho_na_custodia(self):
        """A DFS chega por um caminho mais longo: mesma propriedade do mapa.

        Medido nesta versão: BFS 7 jogadas, DFS 12. As duas soluções são válidas
        pelas regras; a DFS apenas desperdiça empilhamentos e descartes.
        """
        passos = {}
        for estrategia in ("bfs", "dfs", "dfs-rec"):
            triagem = Triagem()
            resultado = buscar(triagem.problema(), estrategia=estrategia, registrar_arvore=False)
            passos[estrategia] = resultado.metricas.comprimento_caminho

        self.assertLessEqual(passos["bfs"], passos["dfs"])
        self.assertLessEqual(passos["bfs"], passos["dfs-rec"])
        self.assertEqual(passos["dfs"], passos["dfs-rec"])

    def test_o_solver_do_modo_parcial_pode_escolher_outra_ordem(self):
        """Não e garantia, mas o modo admite: a ordem válida e checada, não fixada."""
        triagem = resolver("bfs", "ordem_parcial")
        self.assertIn(tuple(triagem.custodia), ORDEM_PARCIAL.ordem_bruta())


class TestSnapshot(unittest.TestCase):
    def test_snapshot_e_chave(self):
        triagem = Triagem()
        snapshot = triagem.snapshot()
        self.assertEqual(Triagem.chave_de(snapshot), triagem.chave())

    def test_restaurar_reconstroi_o_estado(self):
        triagem = resolver()
        snapshot = triagem.snapshot()
        restaurada = Triagem.restaurar(DEPENDENCIA, snapshot)
        self.assertEqual(restaurada.snapshot(), snapshot)
        self.assertTrue(restaurada.concluida())

    def test_historico_nao_entra_no_snapshot(self):
        """Dois estados equivalentes por estruturas são o mesmo estado de busca."""
        a = Triagem()
        a.executar("F>P")
        b = Triagem()
        b.executar("F>P")
        self.assertEqual(a.chave(), b.chave())

    def test_modo_nao_pode_ser_passado_junto_com_cenario(self):
        with self.assertRaises(ValueError):
            Triagem(DEPENDENCIA, modo="ordem_parcial")


class TestExibicao(unittest.TestCase):
    def test_descricao_das_estruturas(self):
        triagem = Triagem()
        descricao = triagem.descricao_das_estruturas()
        self.assertEqual(descricao["fila"][0], "E1")
        self.assertEqual(descricao["pilha"], [])
        self.assertEqual(descricao["modo"], "dependencia")

    def test_reiniciar_volta_ao_inicio(self):
        triagem = Triagem()
        triagem.executar("F>P")
        triagem.reiniciar()
        self.assertEqual(len(triagem.fila), 6)
        self.assertTrue(triagem.pilha.esta_vazia())


if __name__ == "__main__":
    unittest.main()
