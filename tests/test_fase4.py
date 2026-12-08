"""Testes da Fase 4: classificação de estados e operação da AVL."""

import unittest

from urna.core.fases.fase4 import PARES, SEQUENCIA_ROTACAO, Fase4


def fase_com_arvore() -> Fase4:
    fase = Fase4()
    fase.inserir_sequencia_de_rotacao()
    return fase


class TestPares(unittest.TestCase):
    def test_ha_tres_pares(self):
        self.assertEqual(len(PARES), 3)

    def test_os_pares_nao_revelam_a_resposta(self):
        for par in Fase4().pares():
            self.assertNotIn("equivalentes", par)

    def test_o_par_do_enunciado_esta_presente(self):
        """Mesma posição, com e sem AUTH: o exemplo da seção 8.2."""
        par = PARES[0]
        self.assertIn("AUTH", par["a"].chave)
        self.assertNotIn("AUTH", par["b"].chave)
        self.assertFalse(par["equivalentes"])

    def test_pistas_em_ordem_diferente_sao_equivalentes(self):
        par = PARES[1]
        self.assertEqual(par["a"].chave, par["b"].chave)
        self.assertTrue(par["equivalentes"])

    def test_energia_diferente_torna_estados_distintos(self):
        par = PARES[2]
        self.assertNotEqual(par["a"].chave, par["b"].chave)
        self.assertFalse(par["equivalentes"])


class TestClassificacao(unittest.TestCase):
    def test_classificacao_correta(self):
        fase = Fase4()
        self.assertTrue(fase.classificar("p1", False).ok)
        self.assertTrue(fase.classificar("p2", True).ok)
        self.assertTrue(fase.classificar("p3", False).ok)
        self.assertTrue(fase.objetivos["classificacao"])

    def test_classificacao_incorreta_explica_o_porque(self):
        fase = Fase4()
        resposta = fase.classificar("p1", True)
        self.assertFalse(resposta.ok)
        self.assertIn("distintos", resposta.mensagem)
        self.assertIn("AUTH", resposta.mensagem)
        self.assertFalse(fase.objetivos["classificacao"])

    def test_par_desconhecido(self):
        self.assertFalse(Fase4().classificar("p9", True).ok)

    def test_nao_permite_reclassificar(self):
        fase = Fase4()
        fase.classificar("p1", False)
        resposta = fase.classificar("p1", False)
        self.assertFalse(resposta.ok)
        self.assertIn("já foi classificado", resposta.mensagem)

    def test_a_tarefa_so_fecha_com_os_tres_corretos(self):
        fase = Fase4()
        fase.classificar("p1", False)
        fase.classificar("p2", False)  # errado
        fase.classificar("p3", False)
        self.assertFalse(fase.objetivos["classificacao"])


class TestInsercao(unittest.TestCase):
    def test_inserir_um_estado(self):
        fase = Fase4()
        resposta = fase.inserir("A", [], 5)
        self.assertTrue(resposta.ok)
        self.assertEqual(fase.avl.tamanho, 1)
        self.assertTrue(fase.objetivos["insercao"])

    def test_a_chave_usada_e_a_canonica(self):
        fase = Fase4()
        fase.inserir("D", ["AUTH"], 5)
        self.assertEqual(fase.avl.em_ordem(), ["D|AUTH||5"])

    def test_estados_distintos_na_mesma_posicao(self):
        fase = Fase4()
        fase.inserir("D", [], 5)
        fase.inserir("D", ["AUTH"], 5)
        self.assertEqual(fase.avl.tamanho, 2)

    def test_insercao_repetida_avisa_sem_alterar(self):
        fase = Fase4()
        fase.inserir("A", [], 5)
        resposta = fase.inserir("A", [], 5)
        self.assertTrue(resposta.ok)
        self.assertEqual(resposta.tipo, "aviso")
        self.assertTrue(resposta.dados.get("duplicata"))
        self.assertEqual(fase.avl.tamanho, 1)


class TestRotacao(unittest.TestCase):
    def test_a_sequencia_provoca_rotacao(self):
        fase = fase_com_arvore()
        self.assertTrue(fase.objetivos["rotacao"])
        self.assertGreater(fase.avl.total_rotacoes, 0)

    def test_a_rotacao_e_registrada_com_antes_e_depois(self):
        fase = fase_com_arvore()
        evento = fase.eventos_de_rotacao[-1]
        self.assertIn("antes", evento)
        self.assertIn("depois", evento)
        self.assertIn("tipos", evento)
        self.assertGreaterEqual(evento["altura_depois"], evento["altura_antes"] - 1)

    def test_o_desenho_mostra_altura_e_fator(self):
        fase = fase_com_arvore()
        desenho = fase.desenho()
        self.assertIn("h=", desenho)
        self.assertIn("fb=", desenho)

    def test_desenho_antes_e_depois_em_texto(self):
        fase = fase_com_arvore()
        texto = fase.desenho_da_ultima_rotacao()
        self.assertIn("Antes", texto)
        self.assertIn("Depois", texto)
        self.assertIn("Rotação", texto)

    def test_sem_rotacao_o_desenho_avisa(self):
        self.assertIn("Nenhuma rotação", Fase4().desenho_da_ultima_rotacao())

    def test_a_arvore_continua_balanceada(self):
        fase = fase_com_arvore()
        self.assertTrue(fase.avl.verificar_invariantes())


class TestDuplicata(unittest.TestCase):
    def test_duplicata_recusada(self):
        fase = fase_com_arvore()
        tamanho = fase.avl.tamanho
        resposta = fase.tentar_duplicata()
        self.assertTrue(resposta.ok)
        self.assertTrue(fase.objetivos["duplicata"])
        self.assertEqual(fase.avl.tamanho, tamanho)

    def test_duplicata_em_arvore_vazia_e_recusada(self):
        self.assertFalse(Fase4().tentar_duplicata().ok)


class TestBusca(unittest.TestCase):
    def test_busca_existente(self):
        fase = fase_com_arvore()
        chave = fase.avl.em_ordem()[0]
        resposta = fase.buscar(chave)
        self.assertTrue(resposta.ok)
        self.assertTrue(fase.objetivos["busca_existente"])
        self.assertIn("Caminho", resposta.mensagem)

    def test_busca_inexistente(self):
        fase = fase_com_arvore()
        resposta = fase.buscar("ZZZ|||0")
        self.assertTrue(resposta.ok)
        self.assertEqual(resposta.tipo, "aviso")
        self.assertTrue(fase.objetivos["busca_inexistente"])

    def test_busca_em_arvore_vazia(self):
        resposta = Fase4().buscar("A|||1")
        self.assertEqual(resposta.tipo, "aviso")


class TestConclusao(unittest.TestCase):
    def test_a_fase_exige_as_cinco_tarefas(self):
        fase = Fase4()
        self.assertFalse(fase.resolvida)

        fase.classificar("p1", False)
        fase.classificar("p2", True)
        fase.classificar("p3", False)
        fase.inserir_sequencia_de_rotacao()
        fase.tentar_duplicata()
        fase.buscar(fase.avl.em_ordem()[0])
        fase.buscar("ZZZ|||0")
        self.assertTrue(fase.resolvida)

    def test_progresso_lista_as_tarefas(self):
        progresso = Fase4().progresso()
        self.assertEqual(len(progresso), 6)
        self.assertTrue(all(not t["feita"] for t in progresso))

    def test_resumo(self):
        fase = fase_com_arvore()
        resumo = fase.resumo()
        self.assertGreater(resumo["tamanho"], 0)
        self.assertIn("rotacoes", resumo)
        self.assertFalse(resumo["resolvida"])

    def test_reiniciar_zera_tudo(self):
        fase = fase_com_arvore()
        fase.reiniciar()
        self.assertEqual(fase.avl.tamanho, 0)
        self.assertFalse(any(fase.objetivos.values()))


class TestSequencia(unittest.TestCase):
    def test_a_sequencia_de_rotacao_tem_tres_estados(self):
        self.assertEqual(len(SEQUENCIA_ROTACAO), 3)

    def test_inserir_a_sequencia_duas_vezes_nao_quebra(self):
        fase = Fase4()
        fase.inserir_sequencia_de_rotacao()
        resposta = fase.inserir_sequencia_de_rotacao()
        self.assertTrue(resposta.ok)
        self.assertTrue(fase.avl.verificar_invariantes())


if __name__ == "__main__":
    unittest.main()
