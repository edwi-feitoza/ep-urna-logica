"""Testes da Fase 1: ordenação do lote com chave composta."""

import unittest

from urna.core.fases.fase1 import Fase1
from urna.core.registros import CRITERIO_AUDITORIA, verificar_ordem


class TestEstadoInicial(unittest.TestCase):
    def test_lote_tem_o_tamanho_pedido(self):
        self.assertEqual(len(Fase1(seed=2042, n=24).lote), 24)

    def test_mesma_seed_mesmo_lote(self):
        self.assertEqual(Fase1(seed=7).lote, Fase1(seed=7).lote)

    def test_o_lote_comeca_fora_de_ordem(self):
        """Se já viesse ordenado, o enigma não existiria."""
        self.assertIsNotNone(verificar_ordem(Fase1(seed=2042).lote, CRITERIO_AUDITORIA))

    def test_nao_comeca_resolvida(self):
        self.assertFalse(Fase1().resolvida)

    def test_reiniciar_limpa_as_tentativas(self):
        fase = Fase1()
        fase.executar("bubble", "composta")
        fase.reiniciar()
        self.assertEqual(fase.tentativas, [])
        self.assertFalse(fase.resolvida)


class TestJogadas(unittest.TestCase):
    def test_criterio_composto_resolve(self):
        for algoritmo in ("bubble", "merge", "quick"):
            with self.subTest(algoritmo=algoritmo):
                fase = Fase1(seed=2042, n=24)
                resposta = fase.executar(algoritmo, "composta")
                self.assertTrue(resposta.ok, resposta.mensagem)
                self.assertEqual(resposta.tipo, "sucesso")
                self.assertTrue(fase.resolvida)

    def test_criterio_de_um_campo_e_recusado(self):
        fase = Fase1()
        resposta = fase.executar("merge", "timestamp")
        self.assertFalse(resposta.ok)
        self.assertEqual(resposta.tipo, "erro")
        self.assertIn("não é o exigido", resposta.mensagem)
        self.assertFalse(fase.resolvida)

    def test_a_recusa_indica_a_primeira_posicao_incorreta(self):
        fase = Fase1()
        resposta = fase.executar("merge", "zona")
        self.assertFalse(resposta.ok)
        self.assertIn("posição", resposta.mensagem)
        self.assertIn("posicao", resposta.dados)

    def test_algoritmo_desconhecido_e_recusado(self):
        resposta = Fase1().executar("heap", "composta")
        self.assertFalse(resposta.ok)
        self.assertIn("desconhecido", resposta.mensagem)

    def test_criterio_desconhecido_e_recusado(self):
        resposta = Fase1().executar("merge", "magico")
        self.assertFalse(resposta.ok)

    def test_jogada_invalida_nao_altera_o_lote(self):
        fase = Fase1()
        antes = fase.lote
        fase.executar("merge", "timestamp")
        self.assertEqual(fase.lote, antes, "o lote embaralhado não pode ser alterado")

    def test_metricas_sao_registradas(self):
        fase = Fase1()
        fase.executar("bubble", "composta")
        self.assertIsNotNone(fase.ultimo)
        self.assertGreater(fase.ultimo["comparacoes"], 0)
        self.assertGreaterEqual(fase.ultimo["movimentacoes"], 0)
        self.assertTrue(fase.ultimo["sucesso"])

    def test_tentativas_ficam_registradas(self):
        fase = Fase1()
        fase.executar("merge", "timestamp")
        fase.executar("merge", "composta")
        self.assertEqual(len(fase.tentativas), 2)
        self.assertFalse(fase.tentativas[0]["sucesso"])
        self.assertTrue(fase.tentativas[1]["sucesso"])


class TestComparacao(unittest.TestCase):
    def test_compara_os_tres_algoritmos(self):
        linha = Fase1().comparar_algoritmos()
        self.assertEqual(len(linha), 3)
        for item in linha:
            self.assertGreater(item["comparacoes"], 0)
            self.assertIn("complexidade", item)

    def test_bubble_faz_mais_comparacoes(self):
        por_nome = {item["algoritmo"]: item for item in Fase1().comparar_algoritmos()}
        self.assertGreater(por_nome["bubble"]["comparacoes"], por_nome["merge"]["comparacoes"])


class TestCatalogos(unittest.TestCase):
    def test_criterios_disponiveis_marcam_o_correto(self):
        criterios = Fase1().criterios_disponiveis()
        corretos = [c["id"] for c in criterios if c["correto"]]
        self.assertEqual(corretos, ["composta"])

    def test_algoritmos_disponiveis(self):
        ids = [a["id"] for a in Fase1().algoritmos_disponiveis()]
        self.assertEqual(sorted(ids), ["bubble", "merge", "quick"])


if __name__ == "__main__":
    unittest.main()
