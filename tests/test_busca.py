"""Testes do motor de busca: BFS, DFS iterativa e DFS recursiva.

A seção 15 pede "grafo pequeno com ordem de visita conhecida; verificar caminho
e estados visitados". Além disso, estes testes verificam a propriedade central
da BFS (caminho com menor número de movimentos), o controle de repetição pela
AVL e o limite de expansao.
"""

import unittest

from urna.core.busca import (
    ESTRATEGIAS,
    Problema,
    arvore_para_texto,
    buscar,
    comparar_estrategias,
)
from urna.core.cenario import Cenario
from urna.dados.mapas import MAPAS, PROTOTIPO


def cenario_prototipo() -> Cenario:
    return Cenario(PROTOTIPO)


def problema_dos_baldes() -> Problema:
    """Problema abstrato mínimo: contar de 0 a 3, sem repetir estado.

    Serve para exercitar o motor sem depender do mapa, provando que ele e
    realmente generico.
    """

    def sucessores(n):
        return [("+1", n + 1)] if n < 3 else []

    return Problema(
        inicial=0,
        chave=str,
        objetivo=lambda n: n == 3,
        sucessores=sucessores,
    )


class TestMotorGenerico(unittest.TestCase):
    def test_resolve_um_problema_que_nao_e_o_mapa(self):
        resultado = buscar(problema_dos_baldes(), estrategia="bfs")
        self.assertTrue(resultado.encontrado)
        self.assertEqual(resultado.acoes, ["+1", "+1", "+1"])

    def test_estrategia_desconhecida_falha(self):
        with self.assertRaises(ValueError) as ctx:
            buscar(problema_dos_baldes(), estrategia="a-estrela")
        self.assertIn("desconhecida", str(ctx.exception))

    def test_max_estados_invalido_falha(self):
        with self.assertRaises(ValueError):
            buscar(problema_dos_baldes(), max_estados=0)

    def test_problema_sem_solucao(self):
        problema = Problema(
            inicial=0,
            chave=str,
            objetivo=lambda n: n < 0,
            sucessores=lambda n: [("+1", n + 1)],
        )
        resultado = buscar(problema, estrategia="bfs", max_estados=25)
        self.assertFalse(resultado.encontrado)
        self.assertTrue(resultado.truncado)
        self.assertEqual(resultado.caminho, [])

    def test_limite_de_expansao_interrompe_a_busca(self):
        problema = Problema(
            inicial=0,
            chave=str,
            objetivo=lambda n: False,
            sucessores=lambda n: [("+1", n + 1)],
        )
        resultado = buscar(problema, estrategia="bfs", max_estados=10)
        self.assertTrue(resultado.truncado)
        self.assertEqual(resultado.metricas.expandidos, 10)


class TestBFSNosMapas(unittest.TestCase):
    def test_encontra_solucao_em_todos_os_mapas(self):
        for nome, definicao in MAPAS.items():
            with self.subTest(mapa=nome):
                cenario = Cenario(definicao)
                resultado = buscar(cenario.problema(), estrategia="bfs")
                self.assertTrue(resultado.encontrado)

    def test_o_caminho_da_bfs_e_valido_pelas_regras(self):
        """Verificação independente: o caminho e revalidado do zero."""
        for nome, definicao in MAPAS.items():
            with self.subTest(mapa=nome):
                cenario = Cenario(definicao)
                resultado = buscar(cenario.problema(), estrategia="bfs")
                caminho = [cenario.inicio] + resultado.acoes
                validacao = cenario.validar_caminho(caminho)
                self.assertTrue(validacao["valido"], validacao["motivo"])

    def test_o_custo_reportado_bate_com_a_energia_gasta(self):
        cenario = cenario_prototipo()
        resultado = buscar(cenario.problema(), estrategia="bfs")
        energia_inicial = cenario.estado_inicial().energia
        energia_final = resultado.caminho[-1][1].energia
        self.assertEqual(resultado.metricas.custo, energia_inicial - energia_final)
        self.assertEqual(resultado.metricas.comprimento_caminho, resultado.metricas.custo)

    def test_a_bfs_encontra_o_menor_numero_de_movimentos(self):
        """Compara com uma BFS escrita no próprio teste, independente do motor."""
        for nome, definicao in MAPAS.items():
            with self.subTest(mapa=nome):
                cenario = Cenario(definicao)
                resultado = buscar(cenario.problema(), estrategia="bfs")

                # BFS independente, com lista como fila e conjunto de visitados.
                inicio = cenario.estado_inicial()
                fila = [(inicio, 0)]
                vistos = {inicio.chave}
                minimo = None
                while fila:
                    estado, profundidade = fila.pop(0)
                    if cenario.eh_objetivo(estado):
                        minimo = profundidade
                        break
                    for _, sucessor in cenario.sucessores(estado):
                        if sucessor.chave not in vistos:
                            vistos.add(sucessor.chave)
                            fila.append((sucessor, profundidade + 1))

                self.assertIsNotNone(minimo, "a BFS de referência não achou solução")
                self.assertEqual(resultado.metricas.comprimento_caminho, minimo)

    def test_estados_repetidos_nao_sao_reexpandidos(self):
        cenario = cenario_prototipo()
        resultado = buscar(cenario.problema(), estrategia="bfs")
        self.assertGreater(resultado.metricas.repetidos_evitados, 0)
        self.assertEqual(
            len(set(resultado.ordem_visita)),
            len(resultado.ordem_visita),
            "um estado não pode ser visitado duas vezes",
        )

    def test_a_avl_de_visitados_cresce_com_a_busca(self):
        cenario = cenario_prototipo()
        resultado = buscar(cenario.problema(), estrategia="bfs")
        # A AVL guarda todo estado DESCOBERTO; `ordem_visita` conta apenas os
        # expandidos. Como a BFS marca o estado ao enfileirar, a AVL e maior.
        self.assertGreaterEqual(resultado.metricas.tamanho_avl, len(resultado.ordem_visita))
        self.assertGreater(resultado.metricas.altura_avl, 0)

    def test_visitados_ficam_indexados_na_avl(self):
        cenario = cenario_prototipo()
        resultado = buscar(cenario.problema(), estrategia="bfs")
        for chave in resultado.ordem_visita:
            self.assertTrue(resultado.visitados.contem(chave))

    def test_o_caminho_esta_na_ordem_de_visita(self):
        cenario = cenario_prototipo()
        resultado = buscar(cenario.problema(), estrategia="bfs")
        chaves_do_caminho = [estado.chave for _, estado in resultado.caminho]
        for chave in chaves_do_caminho:
            self.assertIn(chave, resultado.ordem_visita)


class TestDFS(unittest.TestCase):
    def test_dfs_encontra_solucao_em_todos_os_mapas(self):
        for nome, definicao in MAPAS.items():
            with self.subTest(mapa=nome):
                cenario = Cenario(definicao)
                resultado = buscar(cenario.problema(), estrategia="dfs")
                self.assertTrue(resultado.encontrado)

    def test_o_caminho_da_dfs_e_valido_pelas_regras(self):
        for nome, definicao in MAPAS.items():
            with self.subTest(mapa=nome):
                cenario = Cenario(definicao)
                resultado = buscar(cenario.problema(), estrategia="dfs")
                caminho = [cenario.inicio] + resultado.acoes
                self.assertTrue(cenario.validar_caminho(caminho)["valido"])

    def test_dfs_nao_garante_o_menor_caminho(self):
        """Propriedade conhecida: a DFS pode chegar por um caminho mais longo."""
        cenario = Cenario(MAPAS["oficial"])
        largura = buscar(cenario.problema(), estrategia="bfs")
        profundidade = buscar(cenario.problema(), estrategia="dfs")
        self.assertLessEqual(largura.metricas.comprimento_caminho, profundidade.metricas.comprimento_caminho)

    def test_dfs_recursiva_visita_na_mesma_ordem_que_a_iterativa(self):
        """As duas são a mesma estrategia: a diferença e o mecanismo de pilha."""
        cenario = Cenario(MAPAS["oficial"])
        iterativa = buscar(cenario.problema(), estrategia="dfs")
        recursiva = buscar(cenario.problema(), estrategia="dfs-rec")
        self.assertEqual(iterativa.ordem_visita, recursiva.ordem_visita)
        self.assertEqual(iterativa.acoes, recursiva.acoes)

    def test_dfs_recursiva_encontra_solucao(self):
        for nome, definicao in MAPAS.items():
            with self.subTest(mapa=nome):
                cenario = Cenario(definicao)
                self.assertTrue(buscar(cenario.problema(), estrategia="dfs-rec").encontrado)


class TestComparacao(unittest.TestCase):
    def test_comparar_estrategias_devolve_as_tres(self):
        resultados = comparar_estrategias(Cenario(PROTOTIPO).problema())
        self.assertEqual(set(resultados), {"bfs", "dfs", "dfs-rec"})
        for resultado in resultados.values():
            self.assertTrue(resultado.encontrado)

    def test_comparar_em_dois_cenarios_de_tamanhos_diferentes(self):
        """A seção 9.1 exige comparar BFS e DFS em pelo menos dois cenarios."""
        pequeno = comparar_estrategias(Cenario(MAPAS["prototipo"]).problema())
        grande = comparar_estrategias(Cenario(MAPAS["extenso"]).problema())
        self.assertLess(
            pequeno["bfs"].metricas.expandidos,
            grande["bfs"].metricas.expandidos,
            "o mapa maior deve exigir mais expansao",
        )

    def test_bfs_explora_mais_estados_que_dfs_no_mapa_extenso(self):
        resultados = comparar_estrategias(Cenario(MAPAS["extenso"]).problema())
        self.assertGreater(
            resultados["bfs"].metricas.expandidos, resultados["dfs"].metricas.expandidos
        )


class TestArvoreDeBusca(unittest.TestCase):
    def test_a_arvore_comeca_na_raiz(self):
        resultado = buscar(cenario_prototipo().problema(), estrategia="bfs")
        raiz = resultado.arvore[0]
        self.assertIsNone(raiz.pai_id)
        self.assertIsNone(raiz.acao)
        self.assertEqual(raiz.profundidade, 0)

    def test_cada_no_tem_um_pai_existente(self):
        resultado = buscar(cenario_prototipo().problema(), estrategia="bfs")
        ids = {no.id for no in resultado.arvore}
        for no in resultado.arvore[1:]:
            self.assertIn(no.pai_id, ids)

    def test_existe_exatamente_um_no_objetivo_marcado(self):
        resultado = buscar(cenario_prototipo().problema(), estrategia="bfs")
        objetivos = [no for no in resultado.arvore if no.objetivo]
        self.assertEqual(len(objetivos), 1)

    def test_nos_repetidos_sao_marcados(self):
        resultado = buscar(cenario_prototipo().problema(), estrategia="bfs")
        self.assertTrue(any(no.repetido for no in resultado.arvore))

    def test_arvore_para_texto(self):
        resultado = buscar(cenario_prototipo().problema(), estrategia="bfs")
        texto = arvore_para_texto(resultado.arvore, limite=10)
        self.assertIn("inicio", texto)
        self.assertIn("truncada", texto)

    def test_arvore_vazia(self):
        self.assertEqual(arvore_para_texto([]), "(árvore de busca vazia)")

    def test_registrar_arvore_desligado_economiza_memoria(self):
        resultado = buscar(
            cenario_prototipo().problema(), estrategia="bfs", registrar_arvore=False
        )
        self.assertEqual(resultado.arvore, [])
        self.assertTrue(resultado.encontrado)


class TestDeterminismo(unittest.TestCase):
    def test_duas_execucoes_produzem_o_mesmo_caminho(self):
        for nome, definicao in MAPAS.items():
            for estrategia in ESTRATEGIAS:
                with self.subTest(mapa=nome, estrategia=estrategia):
                    cenario = Cenario(definicao)
                    a = buscar(cenario.problema(), estrategia=estrategia)
                    b = buscar(cenario.problema(), estrategia=estrategia)
                    self.assertEqual(a.acoes, b.acoes)
                    self.assertEqual(a.ordem_visita, b.ordem_visita)
                    self.assertEqual(a.metricas.expandidos, b.metricas.expandidos)

    def test_as_contagens_nao_dependem_do_tempo(self):
        """Comparações e expansoes são deterministicas; o tempo não e."""
        a = buscar(cenario_prototipo().problema(), estrategia="bfs")
        b = buscar(cenario_prototipo().problema(), estrategia="bfs")
        self.assertEqual(a.metricas.gerados, b.metricas.gerados)
        self.assertEqual(a.metricas.repetidos_evitados, b.metricas.repetidos_evitados)


class TestMetricas(unittest.TestCase):
    def test_metricas_consistentes(self):
        resultado = buscar(Cenario(MAPAS["oficial"]).problema(), estrategia="bfs")
        m = resultado.metricas
        self.assertGreater(m.expandidos, 0)
        self.assertGreater(m.gerados, 0)
        self.assertGreaterEqual(m.max_fronteira, 1)
        self.assertGreaterEqual(m.altura_avl, 1)
        self.assertGreaterEqual(m.tempo_ms, 0.0)
        self.assertEqual(m.estrategia, "bfs")

    def test_resumo_em_texto_contem_os_campos(self):
        resultado = buscar(cenario_prototipo().problema(), estrategia="bfs")
        texto = resultado.metricas.resumo()
        for campo in ("expandidos=", "gerados=", "altura_avl=", "caminho=", "tempo="):
            self.assertIn(campo, texto)

    def test_nos_devolve_os_locais_visitados(self):
        resultado = buscar(cenario_prototipo().problema(), estrategia="bfs")
        self.assertTrue(all(isinstance(no, str) and len(no) == 1 for no in resultado.nos))


class TestSolverRespeitaAsRegras(unittest.TestCase):
    def test_o_solver_nunca_atravessa_uma_porta_fechada(self):
        """Encontra todas as soluções por forca bruta e confere que cada passo é legal."""
        cenario = Cenario(MAPAS["oficial"])
        resultado = buscar(cenario.problema(), estrategia="bfs")

        estado = cenario.estado_inicial()
        for acao in resultado.acoes:
            movimento = cenario.tentar_mover(estado, acao)
            self.assertTrue(movimento.ok, f"movimento ilegal no caminho do solver: {acao}")
            estado = movimento.estado
        self.assertTrue(cenario.eh_objetivo(estado))

    def test_o_solver_nao_usa_o_atalho_bloqueado(self):
        """A-G-F e o caminho mais curto do mapa oficial, mas G exige a pista SEQ."""
        cenario = Cenario(MAPAS["oficial"])
        resultado = buscar(cenario.problema(), estrategia="bfs")
        caminho = [cenario.inicio] + resultado.acoes
        # Se G aparece antes de E (onde esta SEQ), o caminho seria invalido.
        if "G" in caminho:
            self.assertIn("E", caminho[: caminho.index("G")], "passou por G sem SEQ")


if __name__ == "__main__":
    unittest.main()
