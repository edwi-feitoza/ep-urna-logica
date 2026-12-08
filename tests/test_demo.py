"""Testes da demonstração automática e da linha de comando."""

import contextlib
import io
import unittest

from urna.__main__ import construir_parser, main, montar_config
from urna.core.config import Config
from urna.ui.console import ConsoleMudo
from urna.ui.demo import rodar_demonstracao


class TestDemonstracao(unittest.TestCase):
    def test_abre_o_cofre(self):
        console = ConsoleMudo()
        codigo = rodar_demonstracao(Config(seed=2042), console)
        self.assertEqual(codigo, 0)
        self.assertIn("O Cofre de Verificação foi aberto", console.saida)

    def test_cobre_as_cinco_fases(self):
        console = ConsoleMudo()
        rodar_demonstracao(Config(seed=2042), console)
        for fase in range(1, 6):
            self.assertIn(f"FASE {fase}", console.saida)
        for selo in (
            "Selo da Ordem",
            "Selo da Custódia",
            "Selo da Rota",
            "Selo da Memória",
            "Selo da Verificação",
        ):
            self.assertIn(selo, console.saida)

    def test_mostra_o_relatorio_de_seis_regras(self):
        console = ConsoleMudo()
        rodar_demonstracao(Config(seed=2042), console)
        for regra in ("R1", "R2", "R3", "R4", "R5", "R6"):
            self.assertIn(regra, console.saida)

    def test_mostra_a_comparacao_dos_algoritmos(self):
        console = ConsoleMudo()
        rodar_demonstracao(Config(seed=2042), console)
        for algoritmo in ("Bubble Sort", "Merge Sort", "Quick Sort"):
            self.assertIn(algoritmo, console.saida)

    def test_mostra_rotacao_da_avl(self):
        console = ConsoleMudo()
        rodar_demonstracao(Config(seed=2042), console)
        self.assertIn("Rotação", console.saida)
        self.assertIn("Antes", console.saida)
        self.assertIn("Depois", console.saida)

    def test_funciona_nos_tres_mapas(self):
        for mapa in ("prototipo", "oficial", "extenso"):
            with self.subTest(mapa=mapa):
                console = ConsoleMudo()
                codigo = rodar_demonstracao(Config(seed=2042, mapa=mapa), console)
                self.assertEqual(codigo, 0, mapa)
                self.assertIn("O Cofre de Verificação foi aberto", console.saida)

    def test_funciona_nos_dois_modos_de_custodia(self):
        for modo in ("dependencia", "ordem_parcial"):
            with self.subTest(modo=modo):
                console = ConsoleMudo()
                codigo = rodar_demonstracao(Config(seed=2042, modo_custodia=modo), console)
                self.assertEqual(codigo, 0, modo)

    def test_e_reproduzivel_nas_decisoes(self):
        """Os tempos variam entre execuções; as decisões, não."""
        import re

        def normalizar(saida: str) -> str:
            # Remove os valores de tempo (ex.: "0.07 ms" e "12.3" na coluna ms).
            saida = re.sub(r"\d+\.\d+\s*ms", "<tempo>", saida)
            return re.sub(r"\b\d+\.\d+\b(?=\s*$)", "<tempo>", saida, flags=re.M)

        a = ConsoleMudo()
        b = ConsoleMudo()
        rodar_demonstracao(Config(seed=7), a)
        rodar_demonstracao(Config(seed=7), b)
        self.assertEqual(normalizar(a.saida), normalizar(b.saida))


class TestLinhaDeComando(unittest.TestCase):
    def test_parser_reconhece_as_opcoes(self):
        parser = construir_parser()
        argumentos = parser.parse_args(
            ["--seed", "7", "--mapa", "extenso", "--modo-custodia", "ordem_parcial"]
        )
        self.assertEqual(argumentos.seed, 7)
        self.assertEqual(argumentos.mapa, "extenso")
        self.assertEqual(argumentos.modo_custodia, "ordem_parcial")

    def test_sem_argumentos_usa_padroes(self):
        parser = construir_parser()
        argumentos = parser.parse_args([])
        config = montar_config(argumentos)
        self.assertEqual(config.seed, 2042)
        self.assertEqual(config.mapa, "oficial")

    def test_mapa_invalido_e_recusado_pelo_parser(self):
        parser = construir_parser()
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                parser.parse_args(["--mapa", "inexistente"])

    def test_config_com_arquivo_inexistente_devolve_erro(self):
        with contextlib.redirect_stderr(io.StringIO()):
            codigo = main(["--config", "/caminho/inexistente.json"])
        self.assertEqual(codigo, 2)

    def test_demo_pela_linha_de_comando(self):
        """Exercita o caminho real: parser, configuração e demonstração."""
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            codigo = main(["--demo", "--sem-cor", "--seed", "2042"])
        self.assertEqual(codigo, 0)
        self.assertIn("O Cofre de Verificação foi aberto", saida.getvalue())


if __name__ == "__main__":
    unittest.main()
