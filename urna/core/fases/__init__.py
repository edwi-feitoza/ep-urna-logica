"""As cinco fases do jogo.

Cada fase e uma classe com estado próprio, reiniciável de forma independente,
e devolve `Resposta` para toda jogada. Nenhuma fase conhece a interface: a
camada de texto apenas lê o estado e apresenta as mensagens.

A separação e o que permite testar as regras do jogo sem terminal interativo
(seção 12 do enunciado).
"""

from .fase1 import Fase1
from .fase2 import Triagem
from .fase3 import Fase3
from .fase4 import Fase4
from .fase5 import Fase5

__all__ = ["Fase1", "Triagem", "Fase3", "Fase4", "Fase5"]
