"""Testes da configuração da partida."""

import json
import tempfile
import unittest
from pathlib import Path

from urna.core.config import Config, carregar


class TestConfig(unittest.TestCase):
    def test_padroes(self):
        config = Config()
        self.assertEqual(config.seed, 2042)
        self.assertEqual(config.mapa, "oficial")
        self.assertEqual(config.modo_custodia, "dependencia")
        self.assertFalse(config.liberar_fases)

    def test_modo_de_custodia_invalido_e_recusado(self):
        with self.assertRaises(ValueError) as ctx:
            Config(modo_custodia="ordem_total")
        self.assertIn("ordem_total", str(ctx.exception))

    def test_os_dois_modos_sao_aceitos(self):
        for modo in ("dependencia", "ordem_parcial"):
            self.assertEqual(Config(modo_custodia=modo).modo_custodia, modo)

    def test_n_registros_invalido(self):
        with self.assertRaises(ValueError):
            Config(n_registros=0)

    def test_max_estados_invalido(self):
        with self.assertRaises(ValueError):
            Config(max_estados=0)

    def test_config_e_imutavel(self):
        with self.assertRaises(Exception):
            Config().seed = 1

    def test_com_troca_campos_sem_alterar_o_original(self):
        original = Config()
        alterada = original.com(modo_custodia="ordem_parcial")
        self.assertEqual(original.modo_custodia, "dependencia")
        self.assertEqual(alterada.modo_custodia, "ordem_parcial")

    def test_para_dicionario(self):
        dicionario = Config().para_dicionario()
        self.assertEqual(dicionario["seed"], 2042)
        self.assertIn("modo_custodia", dicionario)


class TestCarregar(unittest.TestCase):
    def test_sem_arquivo_usa_os_padroes(self):
        config = carregar()
        self.assertEqual(config.seed, 2042)

    def test_sobrescrita_explicita(self):
        self.assertEqual(carregar(seed=7).seed, 7)

    def test_sobrescrita_none_e_ignorada(self):
        self.assertEqual(carregar(seed=None).seed, 2042)

    def test_le_arquivo_json(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "urna.json"
            caminho.write_text(
                json.dumps({"seed": 99, "modo_custodia": "ordem_parcial"}),
                encoding="utf-8",
            )
            config = carregar(caminho)
            self.assertEqual(config.seed, 99)
            self.assertEqual(config.modo_custodia, "ordem_parcial")

    def test_sobrescrita_vence_o_arquivo(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "urna.json"
            caminho.write_text(json.dumps({"seed": 99}), encoding="utf-8")
            self.assertEqual(carregar(caminho, seed=5).seed, 5)

    def test_arquivo_inexistente_falha(self):
        with self.assertRaises(FileNotFoundError):
            carregar("/caminho/que/nao/existe.json")

    def test_json_invalido_falha(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "urna.json"
            caminho.write_text("{não é json", encoding="utf-8")
            with self.assertRaises(ValueError):
                carregar(caminho)

    def test_chave_desconhecida_no_arquivo_falha(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "urna.json"
            caminho.write_text(json.dumps({"semente": 1}), encoding="utf-8")
            with self.assertRaises(ValueError) as ctx:
                carregar(caminho)
            self.assertIn("semente", str(ctx.exception))

    def test_argumento_desconhecido_falha(self):
        with self.assertRaises(ValueError):
            carregar(qualquer_coisa=1)

    def test_mapa_invalido_falha(self):
        with self.assertRaises(ValueError):
            carregar(mapa="inexistente")

    def test_mapas_validos_sao_aceitos(self):
        for mapa in ("prototipo", "oficial", "extenso"):
            self.assertEqual(carregar(mapa=mapa).mapa, mapa)


if __name__ == "__main__":
    unittest.main()
