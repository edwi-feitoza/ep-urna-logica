"""Testes do estado e das regras do cenario.

Cobrem as regras R1 a R5 e o enigma da chave canônica: mesma posição com pistas
diferentes NÃO e o mesmo estado (seção 8.2 do enunciado).
"""

import unittest

from urna.core.cenario import (
    MOVIMENTO_INVALIDO,
    PORTA_BLOQUEADA,
    SEM_CONEXAO,
    SEM_ENERGIA,
    VERTICE_INEXISTENTE,
    Cenario,
    Estado,
)
from urna.dados.mapas import MAPAS, PROTOTIPO


class TestEstado(unittest.TestCase):
    def test_chave_canonica(self):
        estado = Estado("A", ("AUTH",), ("P2",), 5)
        self.assertEqual(estado.chave, "A|AUTH|P2|5")

    def test_estado_sem_pistas_nem_portas(self):
        self.assertEqual(Estado("A", (), (), 8).chave, "A|||8")

    def test_pistas_e_portas_sao_ordenadas(self):
        a = Estado("E", ("SEQ", "AUTH"), ("P2", "P1"), 4)
        b = Estado("E", ("AUTH", "SEQ"), ("P1", "P2"), 4)
        self.assertEqual(a.pistas, ("AUTH", "SEQ"))
        self.assertEqual(a.chave, b.chave)
        self.assertEqual(a, b)

    def test_a_ordem_de_coleta_nao_distingue_estados(self):
        """O enigma 8.2: coletar AUTH e depois SEQ equivale ao contrario."""
        primeiro_auth = Estado("E", ("AUTH",), ("P2",), 4).com_pista("SEQ", ("P1",))
        primeiro_seq = Estado("E", ("SEQ",), ("P1",), 4).com_pista("AUTH", ("P2",))
        self.assertEqual(primeiro_auth.chave, primeiro_seq.chave)
        self.assertEqual(primeiro_auth.portas, ("P1", "P2"))

    def test_pistas_repetidas_sao_removidas(self):
        self.assertEqual(Estado("A", ("AUTH", "AUTH"), (), 3).pistas, ("AUTH",))

    def test_mesma_posicao_com_pistas_diferentes_sao_estados_distintos(self):
        """O enigma da Fase 4: a pista muda as ações possíveis."""
        com = Estado("D", ("AUTH",), ("P2",), 5)
        sem = Estado("D", (), (), 5)
        self.assertNotEqual(com.chave, sem.chave)
        self.assertNotEqual(com, sem)

    def test_mesma_posicao_com_energia_diferente_sao_estados_distintos(self):
        self.assertNotEqual(Estado("C", (), (), 7), Estado("C", (), (), 3))

    def test_energia_negativa_e_recusada(self):
        with self.assertRaises(ValueError):
            Estado("A", (), (), -1)

    def test_estado_e_imutavel(self):
        estado = Estado("A", (), (), 5)
        with self.assertRaises(Exception):
            estado.energia = 1

    def test_estado_serve_como_chave_de_dicionario(self):
        mapa = {Estado("A", (), (), 5): "x"}
        self.assertEqual(mapa[Estado("A", (), (), 5)], "x")

    def test_tem_pista_e_tem_porta(self):
        estado = Estado("A", ("AUTH",), ("P2",), 5)
        self.assertTrue(estado.tem_pista("AUTH"))
        self.assertFalse(estado.tem_pista("SEQ"))
        self.assertTrue(estado.tem_porta("P2"))

    def test_mover_gasta_energia_e_mantem_as_pistas(self):
        estado = Estado("A", ("AUTH",), ("P2",), 5)
        novo = estado.mover("B", 2)
        self.assertEqual(novo.posicao, "B")
        self.assertEqual(novo.energia, 3)
        self.assertEqual(novo.pistas, ("AUTH",))
        self.assertEqual(estado.energia, 5, "o estado original não muda")


class TestCenarioPrototipo(unittest.TestCase):
    def setUp(self):
        self.cenario = Cenario(PROTOTIPO)

    def test_estado_inicial(self):
        estado = self.cenario.estado_inicial()
        self.assertEqual(estado.posicao, "A")
        self.assertEqual(estado.energia, 8)
        self.assertEqual(estado.pistas, ())

    def test_nome_legivel_do_local(self):
        self.assertEqual(self.cenario.nome_de("A"), "Central de Auditoria (A)")

    def test_nome_de_vertice_sem_meta(self):
        self.assertEqual(self.cenario.nome_de("Z"), "Z")

    def test_pista_do_vertice(self):
        self.assertEqual(self.cenario.pista_do_vertice("D"), "AUTH")
        self.assertIsNone(self.cenario.pista_do_vertice("A"))

    def test_porta_que_guarda(self):
        porta = self.cenario.porta_que_guarda("F")
        self.assertIsNotNone(porta)
        self.assertEqual(porta.requer, "AUTH")
        self.assertIsNone(self.cenario.porta_que_guarda("A"))


class TestRegrasDoMovimento(unittest.TestCase):
    def setUp(self):
        self.cenario = Cenario(PROTOTIPO)
        self.inicial = self.cenario.estado_inicial()

    def test_r1_movimento_entre_locais_conectados(self):
        movimento = self.cenario.tentar_mover(self.inicial, "B")
        self.assertTrue(movimento.ok)
        self.assertEqual(movimento.estado.posicao, "B")
        self.assertEqual(movimento.estado.energia, 7)

    def test_r1_sem_conexao_direta(self):
        movimento = self.cenario.tentar_mover(self.inicial, "D")
        self.assertFalse(movimento.ok)
        self.assertEqual(movimento.codigo, SEM_CONEXAO)
        self.assertIn("conexão direta", movimento.motivo)

    def test_vertice_inexistente(self):
        movimento = self.cenario.tentar_mover(self.inicial, "Z")
        self.assertFalse(movimento.ok)
        self.assertEqual(movimento.codigo, VERTICE_INEXISTENTE)

    def test_r2_porta_bloqueada(self):
        estado = self.cenario.estado_inicial().mover("B", 1).mover("D", 1)
        movimento = self.cenario.tentar_mover(estado, "F")
        self.assertFalse(movimento.ok)
        self.assertEqual(movimento.codigo, PORTA_BLOQUEADA)
        self.assertIn("AUTH", movimento.motivo)

    def test_r2_porta_liberada_permite_a_passagem(self):
        estado = self.cenario.estado_inicial().mover("B", 1).mover("D", 1)
        estado = self.cenario._coletar(estado)  # coleta AUTH em D
        self.assertTrue(estado.tem_porta("P2"))
        movimento = self.cenario.tentar_mover(estado, "F")
        self.assertTrue(movimento.ok)

    def test_r4_pista_e_coletada_ao_entrar(self):
        movimento = self.cenario.tentar_mover(self.inicial, "B")
        # B nao tem pista
        self.assertIsNone(movimento.pista_coletada)
        movimento = self.cenario.tentar_mover(movimento.estado, "D")
        self.assertEqual(movimento.pista_coletada, "AUTH")
        self.assertTrue(movimento.estado.tem_pista("AUTH"))
        self.assertTrue(movimento.estado.tem_porta("P2"))

    def test_r3_sem_energia(self):
        estado = Estado("A", (), (), 0)
        movimento = self.cenario.tentar_mover(estado, "B")
        self.assertFalse(movimento.ok)
        self.assertEqual(movimento.codigo, SEM_ENERGIA)
        self.assertIn("Energia insuficiente", movimento.motivo)

    def test_r3_a_energia_justa_e_suficiente(self):
        estado = Estado("A", (), (), 1)
        self.assertTrue(self.cenario.tentar_mover(estado, "B").ok)

    def test_a_pista_anunciada_e_a_do_local_de_destino(self):
        """Regressão: `pistas[-1]` devolvia a última em ordem alfabetica.

        Entrar em D coleta AUTH. Como o `Estado` ordena as pistas, AUTH vem
        antes de SEQ e `pistas[-1]` seria SEQ: o jogo anunciava a pista errada.
        """
        cenario = Cenario(MAPAS["oficial"])
        estado = cenario.estado_inicial()
        anunciadas = []
        for destino in ["C", "E", "C", "D", "F"]:
            movimento = cenario.tentar_mover(estado, destino)
            anunciadas.append(movimento.pista_coletada)
            estado = movimento.estado
        self.assertEqual(anunciadas, [None, "SEQ", None, "AUTH", None])

    def test_pista_ja_coletada_nao_e_anunciada_de_novo(self):
        cenario = Cenario(MAPAS["oficial"])
        estado = cenario.estado_inicial().mover("C", 1).mover("E", 1)
        entrada = cenario._coletar(estado)  # ja tem SEQ
        movimento = cenario.tentar_mover(entrada, "C")
        self.assertIsNone(movimento.pista_coletada)

    def test_movimento_recusado_nao_altera_o_estado(self):
        """Regra da seção 6.4: tentativa inválida não pode corromper dados."""
        antes = self.cenario.estado_inicial()
        copia = Estado(antes.posicao, antes.pistas, antes.portas, antes.energia)
        self.cenario.tentar_mover(antes, "F")
        self.assertEqual(antes, copia)

    def test_r5_objetivo_exige_destino_e_as_pistas(self):
        sem_pistas = Estado("F", (), (), 5)
        self.assertFalse(self.cenario.eh_objetivo(sem_pistas))
        completo = Estado("F", ("AUTH", "SEQ"), ("P1", "P2"), 5)
        self.assertTrue(self.cenario.eh_objetivo(completo))
        fora_do_destino = Estado("D", ("AUTH", "SEQ"), ("P1", "P2"), 5)
        self.assertFalse(self.cenario.eh_objetivo(fora_do_destino))

    def test_pistas_faltantes(self):
        self.assertEqual(self.cenario.pistas_faltantes(self.inicial), ["AUTH", "SEQ"])
        completo = Estado("F", ("AUTH", "SEQ"), (), 5)
        self.assertEqual(self.cenario.pistas_faltantes(completo), [])


class TestSucessores(unittest.TestCase):
    def setUp(self):
        self.cenario = Cenario(PROTOTIPO)

    def test_sucessores_do_inicio(self):
        sucessores = self.cenario.sucessores(self.cenario.estado_inicial())
        self.assertEqual([acao for acao, _ in sucessores], ["B", "C"])

    def test_sucessores_respeitam_a_porta(self):
        estado = self.cenario.estado_inicial().mover("B", 1).mover("D", 1)
        acoes = [acao for acao, _ in self.cenario.sucessores(estado)]
        self.assertNotIn("F", acoes, "sem AUTH a porta P2 bloqueia F")

    def test_sucessores_sem_energia(self):
        self.assertEqual(self.cenario.sucessores(Estado("A", (), (), 0)), [])

    def test_acoes_e_atalho_de_sucessores(self):
        estado = self.cenario.estado_inicial()
        self.assertEqual(self.cenario.acoes(estado), [a for a, _ in self.cenario.sucessores(estado)])


class TestValidarCaminho(unittest.TestCase):
    def setUp(self):
        self.cenario = Cenario(PROTOTIPO)

    def test_caminho_valido(self):
        validacao = self.cenario.validar_caminho(["A", "B", "D", "C", "E", "F"])
        self.assertTrue(validacao["valido"], validacao["motivo"])
        self.assertEqual(validacao["custo"], 5)

    def test_caminho_precisa_comecar_no_inicio(self):
        validacao = self.cenario.validar_caminho(["B", "D"])
        self.assertFalse(validacao["valido"])
        self.assertIn("deve começar", validacao["motivo"])

    def test_caminho_vazio(self):
        self.assertFalse(self.cenario.validar_caminho([])["valido"])

    def test_caminho_com_salto_invalido(self):
        validacao = self.cenario.validar_caminho(["A", "F"])
        self.assertFalse(validacao["valido"])
        self.assertEqual(validacao["passo"], 1)

    def test_caminho_que_viola_a_porta_e_recusado(self):
        """O solver não pode aceitar caminhos que violem as condições (seção 7.5).

        No mapa oficial, A-G e uma conexão direta, mas a porta P1 de G exige a
        pista SEQ. O prototipo não tem o local G, por isso o cenario e próprio.
        """
        cenario = Cenario(MAPAS["oficial"])
        validacao = cenario.validar_caminho(["A", "G"])
        self.assertFalse(validacao["valido"])
        self.assertIn("bloqueia", validacao["motivo"])

    def test_rota_que_contorna_a_pista_nao_abre_a_porta_do_destino(self):
        """Chegar ao destino por outro ramo não substitui a pista exigida.

        A-B-H-I-F chega a F sem passar por D, então AUTH não foi coletada e a
        porta P2 continua fechada.
        """
        cenario = Cenario(MAPAS["oficial"])
        validacao = cenario.validar_caminho(["A", "B", "H", "I", "F"])
        self.assertFalse(validacao["valido"])
        self.assertIn("bloqueia", validacao["motivo"])

    def test_caminho_que_termina_sem_as_pistas(self):
        validacao = self.cenario.validar_caminho(["A", "C", "D"])
        self.assertFalse(validacao["valido"])
        self.assertIn("não em", validacao["motivo"])

    def test_caminho_que_chega_ao_destino_sem_pistas(self):
        # A-C-D-F: tem AUTH, mas falta SEQ
        validacao = self.cenario.validar_caminho(["A", "C", "D", "F"])
        self.assertFalse(validacao["valido"])
        self.assertIn("SEQ", validacao["motivo"])


class TestConstrucaoDeEstado(unittest.TestCase):
    def test_portas_sao_derivadas_das_pistas(self):
        cenario = Cenario(PROTOTIPO)
        estado = cenario.construir_estado("F", ["AUTH"], 5)
        self.assertEqual(estado.portas, ("P2",))
        self.assertEqual(estado.pistas, ("AUTH",))

    def test_pista_sem_porta_associada(self):
        cenario = Cenario(PROTOTIPO)
        self.assertEqual(cenario.construir_estado("C", ["SEQ"], 5).portas, ())


class TestValidacaoDoMapa(unittest.TestCase):
    def test_inicio_inexistente_falha(self):
        definicao = dict(PROTOTIPO)
        definicao["inicio"] = "Z"
        with self.assertRaises(ValueError):
            Cenario(definicao)

    def test_destino_inexistente_falha(self):
        definicao = dict(PROTOTIPO)
        definicao["destino"] = "Z"
        with self.assertRaises(ValueError):
            Cenario(definicao)

    def test_requisito_sem_pista_no_mapa_falha(self):
        definicao = dict(PROTOTIPO)
        definicao["requisitos"] = ["AUTH", "INEXISTENTE"]
        with self.assertRaises(ValueError):
            Cenario(definicao)

    def test_porta_que_guarda_vertice_inexistente_falha(self):
        definicao = dict(PROTOTIPO)
        definicao["portas"] = [{"id": "P9", "guarda": "Z", "requer": "AUTH"}]
        with self.assertRaises(ValueError):
            Cenario(definicao)

    def test_destino_inalcancavel_falha(self):
        definicao = {
            "id": "quebrado",
            "nome": "Quebrado",
            "inicio": "A",
            "destino": "B",
            "energia": 5,
            "requisitos": [],
            "vertices": [{"id": "A"}, {"id": "B"}],
            "arestas": [],
        }
        with self.assertRaises(ValueError):
            Cenario(definicao)


class TestMapasOficiais(unittest.TestCase):
    def test_todos_os_mapas_sao_validos(self):
        for nome, definicao in MAPAS.items():
            with self.subTest(mapa=nome):
                Cenario(definicao)

    def test_cada_mapa_isolado_nao_quebra_o_outro(self):
        """O dict de definição não pode ser alterado ao construir o Cenario."""
        import copy

        original = copy.deepcopy(PROTOTIPO)
        Cenario(PROTOTIPO)
        self.assertEqual(PROTOTIPO, original)

    def test_mapa_final_tem_ao_menos_8_vertices_e_10_conexoes(self):
        for nome, definicao in MAPAS.items():
            if nome == "prototipo":
                continue
            with self.subTest(mapa=nome):
                cenario = Cenario(definicao)
                self.assertGreaterEqual(cenario.grafo.num_vertices, 8)
                self.assertGreaterEqual(cenario.grafo.num_arestas, 10)

    def test_mapa_final_tem_bifurcacao(self):
        for nome, definicao in MAPAS.items():
            with self.subTest(mapa=nome):
                cenario = Cenario(definicao)
                self.assertTrue(cenario.grafo.bifurcacoes(), "nenhuma bifurcação")

    def test_mapa_oficial_tem_caminho_alternativo(self):
        cenario = Cenario(MAPAS["oficial"])
        # Do inicio ao destino, ha mais de um caminho simples valido.
        caminhos = []

        def explorar(posicao, visitados, profundidade):
            if profundidade > 8 or len(caminhos) > 5:
                return
            if posicao == cenario.destino:
                caminhos.append(1)
                return
            for vizinho in cenario.grafo.vizinhos_de(posicao):
                if vizinho not in visitados:
                    explorar(vizinho, visitados | {vizinho}, profundidade + 1)

        explorar(cenario.inicio, {cenario.inicio}, 0)
        self.assertGreaterEqual(len(caminhos), 2)


if __name__ == "__main__":
    unittest.main()
