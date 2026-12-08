"""Testes da Fase 3: percurso do mapa no modo manual."""

import unittest

from urna.core.cenario import Cenario
from urna.core.fases.fase3 import Fase3
from urna.dados.mapas import MAPAS

CAMINHO_OFICIAL = ["C", "E", "C", "D", "F"]


def fase_oficial() -> Fase3:
    return Fase3(Cenario(MAPAS["oficial"]))


class TestEstadoInicial(unittest.TestCase):
    def test_comeca_no_inicio(self):
        fase = fase_oficial()
        self.assertEqual(fase.estado.posicao, "A")
        self.assertEqual(fase.energia, 8)
        self.assertEqual(fase.caminho, ["A"])
        self.assertFalse(fase.concluida)

    def test_comeca_sem_pistas(self):
        self.assertEqual(fase_oficial().estado.pistas, ())

    def test_o_inicio_ja_esta_na_avl(self):
        self.assertEqual(fase_oficial().visitados.tamanho, 1)

    def test_reiniciar_volta_ao_inicio(self):
        fase = fase_oficial()
        fase.mover("C")
        fase.reiniciar()
        self.assertEqual(fase.estado.posicao, "A")
        self.assertEqual(fase.caminho, ["A"])
        self.assertEqual(fase.custo, 0)


class TestMovimento(unittest.TestCase):
    def test_mover_para_vizinho(self):
        fase = fase_oficial()
        resposta = fase.mover("C")
        self.assertTrue(resposta.ok)
        self.assertEqual(fase.estado.posicao, "C")
        self.assertEqual(fase.energia, 7)
        self.assertEqual(fase.caminho, ["A", "C"])

    def test_mover_para_local_sem_conexao(self):
        fase = fase_oficial()
        antes = fase.resumo()
        resposta = fase.mover("F")
        self.assertFalse(resposta.ok)
        self.assertIn("conexão direta", resposta.mensagem)
        self.assertEqual(fase.resumo()["posicao"], antes["posicao"])

    def test_mover_para_local_inexistente(self):
        self.assertFalse(fase_oficial().mover("Z").ok)

    def test_porta_bloqueada_impede_passagem(self):
        fase = fase_oficial()
        resposta = fase.mover("G")  # G exige SEQ
        self.assertFalse(resposta.ok)
        self.assertIn("bloqueia", resposta.mensagem)

    def test_pista_e_coletada_e_anunciada(self):
        fase = fase_oficial()
        fase.mover("C")
        resposta = fase.mover("E")
        self.assertIn("SEQ", resposta.mensagem)
        self.assertIn("SEQ", fase.estado.pistas)

    def test_porta_abre_apos_coletar_a_pista(self):
        fase = fase_oficial()
        for destino in ["C", "E", "G"]:
            self.assertTrue(fase.mover(destino).ok, destino)

    def test_chegar_ao_destino_sem_todas_as_pistas_avisa(self):
        """A-C-D-F chega com AUTH, mas sem SEQ: o destino abre, a auditoria não fecha."""
        fase = fase_oficial()
        for destino in ["C", "D", "F"]:
            resposta = fase.mover(destino)
        self.assertTrue(resposta.ok)
        self.assertEqual(resposta.tipo, "aviso")
        self.assertIn("faltam pistas", resposta.mensagem)
        self.assertIn("SEQ", resposta.mensagem)
        self.assertFalse(fase.concluida)

    def test_a_porta_do_destino_impede_chegar_sem_auth(self):
        """Sem AUTH nem se entra no Centro de Validação: A-B-H-I-F e recusado em F."""
        fase = fase_oficial()
        for destino in ["B", "H", "I"]:
            self.assertTrue(fase.mover(destino).ok, destino)
        resposta = fase.mover("F")
        self.assertFalse(resposta.ok)
        self.assertIn("bloqueia", resposta.mensagem)

    def test_caminho_completo_conclui_a_fase(self):
        fase = fase_oficial()
        for destino in CAMINHO_OFICIAL:
            resposta = fase.mover(destino)
        self.assertTrue(resposta.ok)
        self.assertTrue(fase.concluida)
        self.assertEqual(fase.custo, 5)

    def test_mover_depois_de_concluida_e_recusado(self):
        fase = fase_oficial()
        for destino in CAMINHO_OFICIAL:
            fase.mover(destino)
        resposta = fase.mover("D")
        self.assertFalse(resposta.ok)
        self.assertIn("concluido", resposta.mensagem)

    def test_revisita_do_mesmo_local_e_anunciada(self):
        """A energia só diminui, então o estado completo nunca repete.

        O aviso útil e o de revisita: mesmo local e mesmas pistas, com energia
        menor. Foi o caso que a implementação passou a cobrir.
        """
        fase = fase_oficial()
        fase.mover("C")
        fase.mover("A")
        resposta = fase.mover("C")
        self.assertEqual(resposta.tipo, "aviso")
        self.assertIn("já passou por este local", resposta.mensagem)

    def test_o_estado_completo_nunca_se_repete_na_partida_manual(self):
        """Propriedade do modelo: a energia decresce, logo a chave e sempre nova."""
        fase = fase_oficial()
        chaves = [fase.estado.chave]
        for destino in ["C", "A", "C", "D", "C"]:
            fase.mover(destino)
            chaves.append(fase.estado.chave)
        self.assertEqual(len(chaves), len(set(chaves)))


class TestDesfazer(unittest.TestCase):
    def test_desfazer_sem_movimentos(self):
        resposta = fase_oficial().desfazer()
        self.assertFalse(resposta.ok)

    def test_desfazer_volta_ao_estado_anterior(self):
        fase = fase_oficial()
        fase.mover("C")
        fase.mover("E")
        self.assertTrue(fase.desfazer().ok)
        self.assertEqual(fase.estado.posicao, "C")
        self.assertEqual(fase.energia, 7)

    def test_desfazer_reajusta_o_custo(self):
        fase = fase_oficial()
        fase.mover("C")
        fase.mover("E")
        self.assertEqual(fase.custo, 2)
        fase.desfazer()
        self.assertEqual(fase.custo, 1)

    def test_desfazer_varias_vezes(self):
        fase = fase_oficial()
        for destino in ["C", "E"]:
            fase.mover(destino)
        fase.desfazer()
        fase.desfazer()
        self.assertEqual(fase.estado.posicao, "A")
        self.assertEqual(fase.custo, 0)

    def test_desfazer_reabre_a_fase_concluida(self):
        fase = fase_oficial()
        for destino in CAMINHO_OFICIAL:
            fase.mover(destino)
        self.assertTrue(fase.concluida)
        fase.desfazer()
        self.assertFalse(fase.concluida)


class TestDica(unittest.TestCase):
    def test_dica_indica_um_vizinho_valido(self):
        fase = fase_oficial()
        resposta = fase.dica()
        self.assertTrue(resposta.ok)
        self.assertIn(resposta.dados["proximo"], [a["destino"] for a in fase.acoes_possiveis() if a["disponivel"]])

    def test_dica_leva_a_concluir(self):
        """Seguir a dica repetidamente resolve a fase."""
        fase = fase_oficial()
        for _ in range(10):
            if fase.concluida:
                break
            resposta = fase.dica()
            self.assertTrue(resposta.ok, resposta.mensagem)
            fase.mover(resposta.dados["proximo"])
        self.assertTrue(fase.concluida)

    def test_dica_sem_solucao(self):
        fase = fase_oficial()
        fase.estado = fase.cenario.construir_estado("I", [], 0)
        resposta = fase.dica()
        self.assertFalse(resposta.ok)

    def test_dica_no_objetivo(self):
        fase = fase_oficial()
        for destino in CAMINHO_OFICIAL:
            fase.mover(destino)
        self.assertIn("objetivo", fase.dica().mensagem)


class TestExibicao(unittest.TestCase):
    def test_acoes_possiveis_mostram_motivo_do_bloqueio(self):
        acoes = fase_oficial().acoes_possiveis()
        self.assertEqual({a["destino"] for a in acoes}, {"B", "C", "G"})
        bloqueada = next(a for a in acoes if a["destino"] == "G")
        self.assertFalse(bloqueada["disponivel"])
        self.assertIn("bloqueia", bloqueada["motivo"])

    def test_resumo_traz_o_estado_completo(self):
        fase = fase_oficial()
        fase.mover("C")
        resumo = fase.resumo()
        for campo in ("posicao", "pistas", "portas", "energia", "caminho", "estados_explorados"):
            self.assertIn(campo, resumo)
        self.assertEqual(resumo["posicao"], "C")

    def test_pistas_faltantes(self):
        self.assertEqual(sorted(fase_oficial().pistas_faltantes()), ["AUTH", "SEQ"])

    def test_trocar_de_mapa(self):
        fase = fase_oficial()
        fase.mover("C")
        fase.trocar_cenario(Cenario(MAPAS["prototipo"]))
        self.assertEqual(fase.estado.posicao, "A")
        self.assertEqual(fase.cenario.id, "prototipo")


class TestTodosOsMapas(unittest.TestCase):
    def test_dica_resolve_qualquer_mapa(self):
        for nome, definicao in MAPAS.items():
            with self.subTest(mapa=nome):
                fase = Fase3(Cenario(definicao))
                for _ in range(20):
                    if fase.concluida:
                        break
                    resposta = fase.dica()
                    self.assertTrue(resposta.ok, resposta.mensagem)
                    self.assertTrue(fase.mover(resposta.dados["proximo"]).ok)
                self.assertTrue(fase.concluida, f"não concluiu {nome}")


if __name__ == "__main__":
    unittest.main()
