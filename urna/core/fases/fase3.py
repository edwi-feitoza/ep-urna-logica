"""Fase 3 - O Mapa das Seções.

O jogador percorre o grafo do mapa. As regras vem do `Cenario` (R1 a R5) e são
as mesmas que o solver usa: não existe caminho alternativo de validação.

Três apoios:

  - **Pilha** de estados anteriores, para desfazer o último movimento.
  - **AVL** de estados visitados, para avisar quando o jogador chega a uma
    configuração já explorada. Não e erro: e informação. Duas configurações na
    mesma posição podem ser estados diferentes, e o aviso só aparece quando a
    chave canônica coincide.
  - **Dica do solver**: mostra apenas o próximo passo de uma solução a partir do
    estado atual, sem entregar o caminho inteiro.
"""

from __future__ import annotations

from ..busca import buscar
from ..cenario import (
    PORTA_BLOQUEADA,
    SEM_CONEXAO,
    SEM_ENERGIA,
    Cenario,
    Estado,
    Movimento,
)
from ..estruturas import AVL, Pilha
from ..feedback import Resposta
from ..plural import com_numero, plural


class Fase3:
    """Percursso do mapa com as regras do cenario."""

    __slots__ = (
        "cenario",
        "estado",
        "caminho",
        "passados",
        "visitados",
        "sem_energia",
        "custo",
        "concluida",
        "movimentos",
    )

    def __init__(self, cenario: Cenario) -> None:
        self.cenario = cenario
        self.reiniciar()

    def __repr__(self) -> str:
        return f"Fase3({self.cenario.id!r}, pos={self.estado.posicao!r}, custo={self.custo})"

    def reiniciar(self) -> None:
        self.estado: Estado = self.cenario.estado_inicial()
        self.caminho: list[str] = [self.cenario.inicio]
        self.passados: Pilha = Pilha()
        self.visitados: AVL = AVL()
        self.visitados.inserir(self.estado.chave)
        # Assinatura sem a energia: serve para avisar quando o jogador revisita
        # o mesmo local com as mesmas pistas, gastando energia. A chave completa
        # nunca se repete, porque a energia so diminui.
        self.sem_energia: set[str] = {self._assinatura(self.estado)}
        self.custo = 0
        self.concluida = False
        self.movimentos: list[dict] = []

    def trocar_cenario(self, cenario: Cenario) -> None:
        self.cenario = cenario
        self.reiniciar()

    # ------------------------------------------------------------ consulta

    @staticmethod
    def _assinatura(estado: Estado) -> str:
        """Posição, pistas e portas: tudo menos a energia."""
        return f"{estado.posicao}|{'+'.join(estado.pistas)}|{'+'.join(estado.portas)}"

    def acoes_possiveis(self) -> list[dict]:
        """Locais vizinhos, com o motivo de cada bloqueio.

        A interface mostra as portas fechadas com o motivo, em vez de esconder o
        local: o jogador precisa entender por que não pode passar.
        """
        saida: list[dict] = []
        for conexao in self.cenario.grafo.vizinhos(self.estado.posicao):
            destino = conexao.destino
            movimento = self.cenario.tentar_mover(self.estado, destino)
            saida.append(
                {
                    "destino": destino,
                    "nome": self.cenario.nome_de(destino),
                    "peso": conexao.peso,
                    "disponivel": movimento.ok,
                    "motivo": movimento.motivo,
                    "situacao": self._rotulo_curto(destino, conexao.peso, movimento),
                }
            )
        return saida

    def _rotulo_curto(self, destino: str, peso: int, movimento) -> str:
        """Situacao em poucas palavras, para caber numa coluna de tabela.

        O motivo completo continua em `motivo`, usado no feedback da jogada.
        """
        if movimento.ok:
            return "pode ir"
        if movimento.codigo == PORTA_BLOQUEADA:
            porta = self.cenario.porta_que_guarda(destino)
            return f"porta fechada: exige {porta.requer}" if porta else "porta fechada"
        if movimento.codigo == SEM_ENERGIA:
            return f"sem energia (custa {peso})"
        if movimento.codigo == SEM_CONEXAO:
            return "sem conexão"
        return "indisponível"

    @property
    def energia(self) -> int:
        return self.estado.energia

    def pistas_faltantes(self) -> list[str]:
        return self.cenario.pistas_faltantes(self.estado)

    def resumo(self) -> dict:
        """Estado pronto para exibição, no formato pedido pela seção 7.3."""
        return {
            "posicao": self.estado.posicao,
            "nome": self.cenario.nome_de(self.estado.posicao),
            "pistas": list(self.estado.pistas),
            "portas": list(self.estado.portas),
            "energia": self.estado.energia,
            "energia_inicial": self.cenario.energia_inicial,
            "custo": self.custo,
            "caminho": list(self.caminho),
            "estados_explorados": self.visitados.tamanho,
            "concluida": self.concluida,
        }

    # ------------------------------------------------------------ jogada

    def mover(self, destino: str) -> Resposta:
        """Tenta mover para um local vizinho. Jogada inválida não altera o estado."""
        if self.concluida:
            return Resposta.recusa(
                "Este mapa já foi concluido. Reinicie a fase para percorrer de novo."
            )

        movimento: Movimento = self.cenario.tentar_mover(self.estado, destino)
        if not movimento.ok:
            return Resposta.recusa(movimento.motivo, codigo=movimento.codigo)

        self.passados.empilhar(self.estado)
        self.estado = movimento.estado
        self.caminho.append(destino)
        self.custo += movimento.custo
        self.movimentos.append({"destino": destino, "custo": movimento.custo})

        chave = self.estado.chave
        assinatura = self._assinatura(self.estado)
        repetido = self.visitados.contem(chave)
        revisitado = (not repetido) and (assinatura in self.sem_energia)
        self.visitados.inserir(chave)
        self.sem_energia.add(assinatura)

        partes = [
            f"Você avançou para {self.cenario.nome_de(destino)}. "
            f"Energia restante: {self.estado.energia}."
        ]
        if movimento.pista_coletada:
            partes.append(f"Pista coletada: {movimento.pista_coletada}.")
        if repetido:
            partes.append(
                "Atenção: você já explorou exatamente esta configuração "
                "(posição, pistas, portas e energia)."
            )
        elif revisitado:
            partes.append(
                "Você já passou por este local com as mesmas pistas, "
                f"gastando energia: agora chegou com {self.estado.energia}."
            )

        if self.cenario.eh_objetivo(self.estado):
            self.concluida = True
            partes.append(
                "Centro de Validação alcançado com todas as pistas necessárias. "
                f"Custo total: {self.custo}."
            )
            return Resposta.sucesso(" ".join(partes), custo=self.custo)

        if destino == self.cenario.destino:
            faltantes = ", ".join(self.pistas_faltantes())
            partes.append(
                f"Você chegou ao destino, mas faltam pistas: {faltantes}."
            )
        elif not self.cenario.sucessores(self.estado):
            partes.append(
                "Sem movimentos possíveis daqui (energia esgotada ou passagens bloqueadas). "
                "Desfaca ou reinicie a fase."
            )

        precisa_aviso = (
            repetido
            or revisitado
            or destino == self.cenario.destino
            or not self.cenario.sucessores(self.estado)
        )
        tipo = Resposta.aviso if precisa_aviso else Resposta.aceita
        return tipo(" ".join(partes), energia=self.estado.energia)

    def desfazer(self) -> Resposta:
        """Volta ao estado anterior (pilha de estados)."""
        anterior = self.passados.desempilhar()
        if anterior is None:
            return Resposta.recusa("Não há movimentos para desfazer.")
        de_onde = self.caminho.pop()
        self.custo -= anterior.energia - self.estado.energia
        self.estado = anterior
        self.concluida = False
        return Resposta.aceita(
            f"Movimento desfeito: você voltou de {self.cenario.nome_de(de_onde)} "
            f"para {self.cenario.nome_de(self.estado.posicao)}."
        )

    def dica(self, estrategia: str = "bfs") -> Resposta:
        """Primeiro passo de uma solução a partir do estado atual."""
        resultado = buscar(
            self.cenario.problema(self.estado),
            estrategia=estrategia,
            registrar_arvore=False,
        )
        if not resultado.encontrado:
            return Resposta.recusa(
                "Não há solução a partir daqui: desfaca movimentos ou reinicie a fase."
            )
        if not resultado.caminho:
            return Resposta.aviso("Você já está no objetivo.")
        proximo = resultado.caminho[0][0]
        return Resposta.aceita(
            f"Dica ({estrategia}): vá para {self.cenario.nome_de(proximo)}. "
            f"{plural(len(resultado.caminho), 'Resta', 'Restam')} "
            f"{com_numero(len(resultado.caminho), 'movimento')}.",
            proximo=proximo,
        )
