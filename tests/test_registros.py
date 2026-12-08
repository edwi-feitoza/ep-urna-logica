"""Testes de registros, repositorio, geração reproduzível e critérios."""

import unittest

from urna.core.registros import (
    CRITERIO_AUDITORIA,
    CRITERIOS,
    OPCOES,
    STATUS_VALIDOS,
    Registro,
    RepositorioRegistros,
    embaralhar,
    gerar_registros,
    mesmo_conjunto,
    verificar_ordem,
)


def registro(**campos):
    base = {
        "id": "VR-0001",
        "zona": "03",
        "secao": "014",
        "opcao": "24",
        "timestamp": "18:42:10",
        "status": "PENDENTE",
    }
    base.update(campos)
    return Registro(**base)


class TestRegistro(unittest.TestCase):
    def test_registro_valido_guarda_os_campos(self):
        r = registro()
        self.assertEqual(r.id, "VR-0001")
        self.assertEqual(r.zona, "03")
        self.assertEqual(r.secao, "014")
        self.assertEqual(r.opcao, "24")
        self.assertEqual(r.timestamp, "18:42:10")
        self.assertEqual(r.status, "PENDENTE")

    def test_codigos_numericos_sao_normalizados_com_zeros(self):
        r = registro(zona=3, secao=14, opcao=4)
        self.assertEqual((r.zona, r.secao, r.opcao), ("03", "014", "04"))

    def test_id_invalido_e_recusado(self):
        for invalido in ["VR-1", "XX-0001", "VR-abc", "", "vr-0001"]:
            with self.assertRaises(ValueError, msg=invalido):
                registro(id=invalido)

    def test_zona_nao_numerica_ou_fora_de_faixa_e_recusada(self):
        for invalido in ["abc", "", "100", "-1"]:
            with self.assertRaises(ValueError, msg=invalido):
                Registro(id="VR-0001", zona=invalido, secao="001", opcao="11", timestamp="08:00:00")

    def test_secao_nao_numerica_ou_fora_de_faixa_e_recusada(self):
        for invalido in ["abc", "", "1000", "-1"]:
            with self.assertRaises(ValueError, msg=invalido):
                Registro(id="VR-0001", zona="01", secao=invalido, opcao="11", timestamp="08:00:00")

    def test_timestamp_invalido_e_recusado(self):
        for invalido in ["24:00:00", "23:60:00", "8:00:00", "08:00", "", "08:00:60"]:
            with self.assertRaises(ValueError, msg=invalido):
                registro(timestamp=invalido)

    def test_status_invalido_e_recusado(self):
        with self.assertRaises(ValueError):
            registro(status="APROVADO")

    def test_todos_os_status_validos_sao_aceitos(self):
        for status in STATUS_VALIDOS:
            self.assertEqual(registro(status=status).status, status)

    def test_registro_e_imutavel(self):
        r = registro()
        with self.assertRaises(Exception):
            r.zona = "99"

    def test_dois_registros_iguais_sao_intercambiaveis(self):
        """Imutável e por valor: serve como chave de conjunto e de comparação."""
        self.assertEqual(registro(), registro())
        self.assertEqual(len({registro(), registro()}), 1)

    def test_descricao_contem_os_campos_relevantes(self):
        texto = registro().descricao()
        for trecho in ["VR-0001", "03", "014", "18:42:10", "PENDENTE"]:
            self.assertIn(trecho, texto)

    def test_opcao_nome_usa_a_tabela_ficticia(self):
        self.assertEqual(registro(opcao="11").opcao_nome, OPCOES["11"])

    def test_opcao_nome_tolera_codigo_desconhecido(self):
        self.assertEqual(registro(opcao="77").opcao_nome, "código desconhecido")


class TestRepositorio(unittest.TestCase):
    def test_vetor_vazio(self):
        repo = RepositorioRegistros()
        self.assertEqual(len(repo), 0)
        self.assertEqual(repo.para_lista(), [])
        self.assertIsNone(repo.buscar_por_id("VR-0001"))

    def test_insercao_preserva_a_ordem_e_permite_acesso_indexado(self):
        repo = RepositorioRegistros()
        a, b = registro(id="VR-0002"), registro(id="VR-0001")
        self.assertTrue(repo.adicionar(a))
        self.assertTrue(repo.adicionar(b))
        self.assertIs(repo.obter(0), a)
        self.assertIs(repo.obter(1), b)

    def test_identificador_repetido_e_recusado_sem_alterar_o_vetor(self):
        repo = RepositorioRegistros()
        self.assertTrue(repo.adicionar(registro()))
        self.assertFalse(repo.adicionar(registro()))
        self.assertEqual(len(repo), 1)

    def test_objeto_que_nao_e_registro_e_recusado(self):
        repo = RepositorioRegistros()
        with self.assertRaises(TypeError):
            repo.adicionar({"id": "VR-0001"})

    def test_para_lista_devolve_copia(self):
        repo = RepositorioRegistros()
        repo.adicionar(registro())
        copia = repo.para_lista()
        copia.append(registro(id="VR-9999"))
        self.assertEqual(len(repo), 1)

    def test_carga_reporta_invalidos_e_duplicados(self):
        brutos = [
            {"id": "VR-0001", "zona": "01", "secao": "001", "opcao": "11", "timestamp": "08:00:00"},
            {"id": "VR-0001", "zona": "02", "secao": "002", "opcao": "22", "timestamp": "09:00:00"},
            {"id": "RUIM", "zona": "01", "secao": "001", "opcao": "11", "timestamp": "08:00:00"},
        ]
        repo, rejeitados = RepositorioRegistros.carregar(brutos)
        self.assertEqual(len(repo), 1)
        self.assertEqual(len(rejeitados), 2)
        self.assertIn("repetido", rejeitados[0]["erro"])
        self.assertIn("id_registro inválido", rejeitados[1]["erro"])


class TestGeracao(unittest.TestCase):
    def test_mesma_semente_gera_os_mesmos_registros(self):
        self.assertEqual(gerar_registros(30, 2042), gerar_registros(30, 2042))

    def test_sementes_diferentes_geram_registros_diferentes(self):
        self.assertNotEqual(gerar_registros(30, 2042), gerar_registros(30, 2043))

    def test_quantidade_e_identificadores_unicos(self):
        for n in (0, 1, 10, 250):
            registros = gerar_registros(n, 7)
            self.assertEqual(len(registros), n)
            self.assertEqual(len({r.id for r in registros}), n)

    def test_todos_os_status_aparecem_em_lote_grande(self):
        registros = gerar_registros(500, 2042)
        self.assertEqual({r.status for r in registros}, set(STATUS_VALIDOS))

    def test_ha_timestamps_repetidos_para_o_enigma_da_chave_composta(self):
        """O enigma 5.3 só faz sentido se o horário se repetir entre zonas."""
        registros = gerar_registros(200, 2042)
        horarios = [r.timestamp for r in registros]
        self.assertLess(len(set(horarios)), len(horarios))

    def test_gerar_com_n_negativo_falha(self):
        with self.assertRaises(ValueError):
            gerar_registros(-1, 1)


class TestEmbaralhamento(unittest.TestCase):
    def test_mesma_semente_embaralha_igual(self):
        registros = gerar_registros(40, 2042)
        self.assertEqual(embaralhar(registros, 99), embaralhar(registros, 99))

    def test_sementes_diferentes_embaralham_diferente(self):
        registros = gerar_registros(40, 2042)
        self.assertNotEqual(embaralhar(registros, 1), embaralhar(registros, 2))

    def test_embaralhar_preserva_o_conjunto(self):
        registros = gerar_registros(50, 2042)
        self.assertTrue(mesmo_conjunto(registros, embaralhar(registros, 3)))

    def test_embaralhar_nao_altera_a_entrada(self):
        registros = gerar_registros(20, 2042)
        copia = list(registros)
        embaralhar(registros, 5)
        self.assertEqual(registros, copia)

    def test_embaralhar_muda_a_ordem_de_fato(self):
        registros = gerar_registros(50, 2042)
        self.assertNotEqual(embaralhar(registros, 5), registros)

    def test_embaralhar_lista_vazia_ou_de_um(self):
        self.assertEqual(embaralhar([], 1), [])
        so = gerar_registros(1, 1)
        self.assertEqual(embaralhar(so, 1), so)


class TestCriterios(unittest.TestCase):
    def test_a_chave_composta_ordena_zona_secao_horario(self):
        a = registro(id="VR-0001", zona="02", secao="001", timestamp="10:00:00")
        b = registro(id="VR-0002", zona="01", secao="999", timestamp="23:00:00")
        c = registro(id="VR-0003", zona="01", secao="001", timestamp="23:00:00")
        d = registro(id="VR-0004", zona="01", secao="001", timestamp="08:00:00")
        ordenados = sorted([a, b, c, d], key=CRITERIO_AUDITORIA.chave)
        self.assertEqual([r.id for r in ordenados], ["VR-0004", "VR-0003", "VR-0002", "VR-0001"])

    def test_zona_e_comparada_como_numero_nao_como_texto(self):
        """'02' como texto viria antes de '10', mas como número vem depois."""
        dois = registro(id="VR-0001", zona="02")
        dez = registro(id="VR-0002", zona="10")
        self.assertLess(CRITERIOS["zona"].comparar(dois, dez), 0)

    def test_a_chave_composta_desempata_por_id(self):
        a = registro(id="VR-0001")
        b = registro(id="VR-0002")
        self.assertLess(CRITERIO_AUDITORIA.comparar(a, b), 0)

    def test_todos_os_criterios_produzem_ordem_total(self):
        """Sem empates, qualquer critério define uma ordem estrita."""
        registros = gerar_registros(40, 2042)
        for nome, criterio in CRITERIOS.items():
            with self.subTest(criterio=nome):
                chaves = sorted(criterio.chave(r) for r in registros)
                self.assertEqual(len(set(chaves)), len(chaves))
                for i in range(len(chaves) - 1):
                    self.assertLess(chaves[i], chaves[i + 1])

    def test_comparar_devolve_tres_vias(self):
        a = registro(id="VR-0001")
        b = registro(id="VR-0002")
        self.assertEqual(CRITERIO_AUDITORIA.comparar(a, a), 0)
        self.assertLess(CRITERIO_AUDITORIA.comparar(a, b), 0)
        self.assertGreater(CRITERIO_AUDITORIA.comparar(b, a), 0)


class TestVerificacao(unittest.TestCase):
    def test_vetor_vazio_esta_ordenado(self):
        self.assertIsNone(verificar_ordem([], CRITERIO_AUDITORIA))

    def test_vetor_de_um_elemento_esta_ordenado(self):
        self.assertIsNone(verificar_ordem([registro()], CRITERIO_AUDITORIA))

    def test_vetor_ordenado_nao_reporta_falha(self):
        registros = sorted(gerar_registros(30, 2042), key=CRITERIO_AUDITORIA.chave)
        self.assertIsNone(verificar_ordem(registros, CRITERIO_AUDITORIA))

    def test_reporta_a_primeira_posicao_incorreta(self):
        a = registro(id="VR-0001", zona="01")
        b = registro(id="VR-0002", zona="02")
        falha = verificar_ordem([a, b, a], CRITERIO_AUDITORIA)
        self.assertIsNotNone(falha)
        self.assertEqual(falha.indice, 2)
        self.assertEqual(falha.posicao, 3)
        self.assertEqual(falha.anterior.id, "VR-0002")
        self.assertEqual(falha.atual.id, "VR-0001")

    def test_ordem_apenas_por_horario_e_insuficiente(self):
        """Ordenar por horário deixa a chave composta inválida: e o enigma 5.3."""
        registros = gerar_registros(60, 2042)
        por_horario = sorted(registros, key=CRITERIOS["timestamp"].chave)
        self.assertIsNotNone(verificar_ordem(por_horario, CRITERIO_AUDITORIA))


class TestMesmoConjunto(unittest.TestCase):
    def test_listas_iguais(self):
        registros = gerar_registros(10, 1)
        self.assertTrue(mesmo_conjunto(registros, list(registros)))

    def test_tamanhos_diferentes(self):
        registros = gerar_registros(10, 1)
        self.assertFalse(mesmo_conjunto(registros, registros[:-1]))

    def test_registro_perdido(self):
        registros = gerar_registros(10, 1)
        self.assertFalse(mesmo_conjunto(registros, registros[1:]))

    def test_registro_duplicado(self):
        registros = gerar_registros(10, 1)
        adulterado = list(registros)
        adulterado[0] = adulterado[1]
        self.assertFalse(mesmo_conjunto(registros, adulterado))

    def test_vazias(self):
        self.assertTrue(mesmo_conjunto([], []))


if __name__ == "__main__":
    unittest.main()
