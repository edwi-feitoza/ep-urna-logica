"""Testes da Fase 5: auditoria final refeita do zero."""

import unittest

from urna.core.fases.fase5 import MINIMO_DE_REGISTROS, Fase5
from urna.core.registros import CRITERIO_AUDITORIA, verificar_ordem


def fase_ordenada(seed: int = 2042) -> Fase5:
    fase = Fase5(seed=seed)
    fase.selecionar_lote()
    fase.ordenar_lote("merge")
    return fase


def fase_com_custodia(seed: int = 2042) -> Fase5:
    fase = fase_ordenada(seed)
    fase.resolver_custodia()
    return fase


def fase_com_trilha(seed: int = 2042) -> Fase5:
    fase = fase_com_custodia(seed)
    fase.resolver_trilha()
    return fase


class TestEstadoInicial(unittest.TestCase):
    def test_comeca_na_primeira_etapa(self):
        fase = Fase5()
        self.assertEqual(fase.etapa, 1)
        self.assertIsNone(fase.lote)
        self.assertFalse(fase.resolvida)

    def test_o_arquivo_e_proprio_e_reproduzivel(self):
        a = Fase5(seed=2042)
        b = Fase5(seed=2042)
        self.assertEqual(a.arquivo, b.arquivo)

    def test_o_arquivo_nao_e_o_mesmo_da_fase_1(self):
        """Refazer do zero: a auditoria não reaproveita o lote da Fase 1."""
        from urna.core.fases.fase1 import Fase1

        self.assertNotEqual(Fase5(seed=2042).arquivo, Fase1(seed=2042).lote)

    def test_arquivo_agrupado_por_zona(self):
        grupos = Fase5().arquivo_por_zona()
        self.assertTrue(all(isinstance(z, str) and len(z) == 2 for z in grupos))
        self.assertEqual(sum(len(v) for v in grupos.values()), len(Fase5().arquivo))

    def test_etapas_listadas(self):
        etapas = Fase5().etapas()
        self.assertEqual(len(etapas), 5)
        self.assertFalse(any(e["concluida"] for e in etapas))


class TestSelecaoDoLote(unittest.TestCase):
    def test_selecionar_o_arquivo_inteiro(self):
        fase = Fase5()
        resposta = fase.selecionar_lote()
        self.assertTrue(resposta.ok)
        self.assertEqual(len(fase.lote), len(fase.arquivo))
        self.assertEqual(fase.etapa, 2)

    def test_selecionar_por_zona(self):
        fase = Fase5()
        zona = next(iter(fase.arquivo_por_zona()))
        resposta = fase.selecionar_lote([zona])
        self.assertTrue(resposta.ok)
        self.assertTrue(all(r.zona == zona for r in fase.lote))

    def test_zona_inexistente_e_recusada(self):
        fase = Fase5()
        resposta = fase.selecionar_lote(["99"])
        self.assertFalse(resposta.ok)
        self.assertIn("inexistente", resposta.mensagem)

    def test_lote_pequeno_e_recusado(self):
        fase = Fase5()
        fase.arquivo = fase.arquivo[: MINIMO_DE_REGISTROS - 1]
        resposta = fase.selecionar_lote()
        self.assertFalse(resposta.ok)
        self.assertIn("pelo menos", resposta.mensagem)

    def test_avisa_quando_nao_ha_divergente(self):
        fase = Fase5()
        fase.arquivo = [r for r in fase.arquivo if r.status != "DIVERGENTE"]
        resposta = fase.selecionar_lote()
        self.assertTrue(resposta.ok)
        self.assertIn("não será exercitada", resposta.mensagem)


class TestOrdemDosPassos(unittest.TestCase):
    def test_nao_ordena_sem_lote(self):
        resposta = Fase5().ordenar_lote()
        self.assertFalse(resposta.ok)
        self.assertIn("Selecione o lote", resposta.mensagem)

    def test_nao_monta_custodia_sem_ordem(self):
        fase = Fase5()
        fase.selecionar_lote()
        self.assertFalse(fase.jogar_custodia("F>P").ok)

    def test_nao_percorre_trilha_sem_custodia(self):
        self.assertFalse(fase_ordenada().mover_na_trilha("C").ok)

    def test_nao_emite_relatorio_incompleto(self):
        resposta = fase_com_trilha().emitir_relatorio()
        self.assertTrue(resposta.ok)

    def test_relatorio_sem_etapas_anteriores(self):
        self.assertFalse(Fase5().emitir_relatorio().ok)

    def test_nao_ordena_duas_vezes(self):
        fase = fase_ordenada()
        resposta = fase.ordenar_lote("quick")
        self.assertFalse(resposta.ok)
        self.assertIn("já foi ordenado", resposta.mensagem)


class TestOrdenacao(unittest.TestCase):
    def test_ordena_pela_chave_composta(self):
        fase = fase_ordenada()
        self.assertIsNone(verificar_ordem(fase.ordenado, CRITERIO_AUDITORIA))

    def test_algoritmo_desconhecido(self):
        fase = Fase5()
        fase.selecionar_lote()
        self.assertFalse(fase.ordenar_lote("heap").ok)

    def test_os_tres_algoritmos_produzem_a_mesma_ordem(self):
        sequencias = []
        for algoritmo in ("bubble", "merge", "quick"):
            fase = Fase5()
            fase.selecionar_lote()
            fase.ordenar_lote(algoritmo)
            sequencias.append([r.id for r in fase.ordenado])
        self.assertEqual(sequencias[0], sequencias[1])
        self.assertEqual(sequencias[0], sequencias[2])


class TestCustodiaETrilha(unittest.TestCase):
    def test_o_solver_monta_a_custodia(self):
        fase = fase_com_custodia()
        self.assertTrue(fase.triagem.concluida())
        self.assertEqual(fase.etapa, 4)

    def test_o_solver_percorre_a_trilha(self):
        fase = fase_com_trilha()
        self.assertTrue(fase.trilha.concluida)
        self.assertEqual(fase.etapa, 5)

    def test_a_custodia_da_fase_5_comeca_do_zero(self):
        """Refazer do zero: não herda a custódia da Fase 2."""
        fase = fase_ordenada()
        self.assertEqual([i["id"] for i in fase.triagem.fila], ["E1", "E2", "E3", "E4", "E5", "E6"])
        self.assertTrue(fase.triagem.lista.esta_vazia())

    def test_a_trilha_da_fase_5_comeca_do_inicio(self):
        fase = fase_com_custodia()
        self.assertEqual(fase.trilha.caminho, [fase.trilha.cenario.inicio])

    def test_jogada_manual_na_custodia(self):
        fase = fase_ordenada()
        self.assertTrue(fase.jogar_custodia("F>P").ok)
        self.assertEqual(fase.triagem.pilha.tamanho, 1)

    def test_jogada_manual_na_trilha(self):
        fase = fase_com_custodia()
        self.assertTrue(fase.mover_na_trilha("C").ok)

    def test_modo_de_custodia_e_respeitado(self):
        fase = Fase5(modo_custodia="ordem_parcial")
        fase.selecionar_lote()
        fase.ordenar_lote()
        self.assertEqual(fase.triagem.cenario.id, "ordem_parcial")


class TestRelatorio(unittest.TestCase):
    def test_relatorio_consistente(self):
        fase = fase_com_trilha()
        resposta = fase.emitir_relatorio()
        self.assertTrue(resposta.ok)
        self.assertEqual(resposta.tipo, "sucesso")
        self.assertTrue(fase.resolvida)

    def test_as_seis_regras_sao_avaliadas(self):
        fase = fase_com_trilha()
        fase.emitir_relatorio()
        ids = [r["id"] for r in fase.relatorio["regras"]]
        self.assertEqual(ids, ["R1", "R2", "R3", "R4", "R5", "R6"])

    def test_todas_as_regras_passam_na_solucao_correta(self):
        fase = fase_com_trilha()
        fase.emitir_relatorio()
        self.assertTrue(all(r["ok"] for r in fase.relatorio["regras"]))

    def test_o_relatorio_traz_metricas(self):
        fase = fase_com_trilha()
        fase.emitir_relatorio()
        for campo in ("lote", "custodia", "caminho", "custo", "estados_explorados"):
            self.assertIn(campo, fase.relatorio)

    def test_r3_reprova_lote_sem_registro_nao_divergente(self):
        """Escolher um lote só de divergentes não exercita a conciliação."""
        fase = fase_com_trilha()
        divergentes = [r for r in fase.ordenado if r.status == "DIVERGENTE"]
        fase.lote = divergentes
        fase.ordenado = divergentes
        resposta = fase.emitir_relatorio()
        self.assertFalse(resposta.ok)
        r3 = next(r for r in fase.relatorio["regras"] if r["id"] == "R3")
        self.assertFalse(r3["ok"])

    def test_relatorio_baseado_nas_regras_e_nao_em_resposta_fixa(self):
        """Alterar a trilha torna o relatório inconsistente."""
        fase = fase_com_trilha()
        fase.trilha.caminho = ["A", "F"]  # salto invalido
        resposta = fase.emitir_relatorio()
        self.assertFalse(resposta.ok)
        r5 = next(r for r in fase.relatorio["regras"] if r["id"] == "R5")
        self.assertFalse(r5["ok"])


class TestReinicio(unittest.TestCase):
    def test_reiniciar_volta_ao_comeco(self):
        fase = fase_com_trilha()
        fase.emitir_relatorio()
        fase.reiniciar()
        self.assertEqual(fase.etapa, 1)
        self.assertIsNone(fase.lote)
        self.assertFalse(fase.resolvida)

    def test_resumo(self):
        fase = Fase5()
        resumo = fase.resumo()
        self.assertEqual(resumo["etapa"], 1)
        self.assertEqual(resumo["total_etapas"], 5)


class TestTresMapas(unittest.TestCase):
    def test_a_fase_5_conclui_com_qualquer_mapa(self):
        for mapa in ("prototipo", "oficial", "extenso"):
            with self.subTest(mapa=mapa):
                fase = Fase5(seed=2042, mapa=mapa)
                fase.selecionar_lote()
                fase.ordenar_lote()
                fase.resolver_custodia()
                fase.resolver_trilha()
                self.assertTrue(fase.emitir_relatorio().ok, mapa)


if __name__ == "__main__":
    unittest.main()
