# Guia do jogador — Urna Lógica

Este guia é para quem vai **jogar**. Não pressupõe conhecimento de programação
nem familiaridade com jogos de computador.

Você não precisa de nada instalado além do Python. Não precisa de internet.

---

## 1. Antes de começar

Abra o terminal na pasta do projeto e execute:

```bash
python3 -m urna
```

Para jogar sem precisar vencer as fases anteriores (útil para conhecer o jogo):

```bash
python3 -m urna --liberar-fases
```

Para ver o jogo inteiro se apresentando sozinho, sem digitar nada:

```bash
python3 -m urna --demo
```

A demonstração percorre as cinco fases, mostra as decisões e termina abrindo o
Cofre de Verificação. Leva menos de um segundo.

---

## 2. A história, em três linhas

É o ano de 2042. Uma falha de sincronização embaralhou os registros da apuração
da cidade fictícia de Verídia. Você é Analista de Integridade de Dados da
Comissão Independente de Verificação.

Sua tarefa não é favorecer ninguém: é verificar se a apuração pode ser
**reconstruída** a partir das regras. Você faz isso recuperando cinco selos de
auditoria — um por fase — até abrir o Cofre de Verificação.

Verídia, seus locais, registros e opções são inteiramente inventados.

---

## 3. Como se navega

Todas as telas seguem o mesmo padrão.

- **As opções aparecem entre colchetes**: `[1] Jogar`, `[3] executar`.
  Digite o número e aperte **Enter**.
- **`?`** mostra as regras da fase em que você está. Use sempre que esquecer.
- **`v`** volta para a tela anterior.
- **`m`** volta direto ao menu principal.

Três coisas importantes:

- **Uma jogada errada não estraga nada.** O jogo recusa, explica o motivo e o
  estado continua igual. Você pode tentar de novo quantas vezes quiser.
- **`Ctrl-D` ou `Ctrl-C`** encerram o jogo a qualquer momento.
- Se digitar algo que o jogo não entende, ele avisa o que era esperado e
  pergunta de novo.

### O que significam as cores

As mensagens usam palavras, não só cores, então funcionam em qualquer terminal:

- `[ok]` — a jogada foi aceita.
- `[atenção]` — foi aceita, mas há algo a observar.
- `[recusado]` — não foi aceita; o motivo vem em seguida.

---

## 4. O menu principal

```
[1] Jogar        as cinco fases, com feedback a cada jogada
[2] Resolver     o solver automático resolve um desafio
[3] Instruções   como jogar e as regras de cada fase
[4] Resultados   selos, comparação dos algoritmos, histórico
[5] Sair
```

Comece por **[1] Jogar**.

Ao escolher Jogar, aparece a lista das cinco fases com a situação de cada uma.
Só a Fase 1 começa liberada: cada selo conquistado abre a fase seguinte.

**A seed.** No rodapé do menu aparece um número, por exemplo `seed 2042`. É a
semente dos dados fictícios: a mesma seed gera sempre os mesmos registros e o
mesmo embaralhamento. Serve para repetir exatamente a mesma partida.

---

## 5. Fase 1 — O Arquivo Embaralhado

**Objetivo:** fazer a auditoria aceitar o lote de registros.

**O que você vê:** uma tabela com os registros de votação fora de ordem. Cada
registro tem identificador, zona, seção, opção, horário e situação.

**O problema:** a auditoria só aceita o lote numa ordem específica. A pista diz:

> A auditoria só aceita o lote quando os registros estiverem ordenados por zona,
> depois por seção e, em caso de empate, por horário.

**O que fazer:**

- `[1]` escolhe o **critério** de ordenação (há seis opções).
- `[2]` escolhe o **algoritmo** (Bubble, Merge ou Quick Sort).
- `[3]` executa e submete o resultado à auditoria.

O critério e o algoritmo atuais aparecem na tela, acima das opções.

**Como saber que acertou:** a mensagem diz "Lote aceito pela auditoria".

**Se errar:** o jogo aponta a primeira posição em que a ordem está errada e
mostra os dois registros envolvidos. Leia com atenção — a resposta está ali.

**Depois do selo:** a comparação dos três algoritmos aparece automaticamente,
mostrando quantas comparações e movimentações cada um fez sobre o mesmo lote.
Se quiser revê-la mais tarde, use `[4]` na Fase 1 ou `[4] Resultados` no menu
principal.

<details>
<summary>Solução da Fase 1 (abra só se travar)</summary>

O critério precisa ser **Zona → Seção → Horário (chave composta)**. Ordenar por
um campo só não basta: há horários repetidos em zonas diferentes, então ordenar
"apenas por horário" deixa seções fora de ordem.

Qualquer um dos três algoritmos serve: os três produzem a mesma ordem final.
Eles diferem no custo, não no resultado.

</details>

---

## 6. Fase 2 — A Central de Triagem

**Objetivo:** montar a cadeia de custódia das evidências, na ordem correta.

**O que você vê:** quatro estruturas e uma lista de dependências.

| Estrutura | O que é |
|---|---|
| **Fila** | as evidências esperando, na ordem de chegada (E1 primeiro) |
| **Pilha** | um lugar temporário; o último que entra é o primeiro que sai |
| **Custódia** | a lista final, que você está montando |
| **Descarte** | onde vão as evidências que não fazem parte da cadeia |

Abaixo aparecem as **dependências**, uma por linha:

```
E2  Registro de autenticação da urna       pode entrar
E4  Termo de lacre da urna                 depende de E2
E1  Ata de abertura da urna                depende de E4
E6  Boletim final assinado                 depende de E1
```

A lógica narrativa: só se **lacra** uma urna já **autenticada**; só se **abre**
uma urna **lacrada**, e a abertura é registrada na ata; o **boletim final** só sai
depois da ata.

**As regras:**

- Só se move a **frente da fila** ou o **topo da pilha**.
- A pilha comporta no máximo **3** evidências.
- Uma evidência só entra na custódia quando **todas as que ela depende já estão lá**.
- **E3 e E5 são rascunhos**: não entram na custódia, vão para o descarte.
- Evidência da cadeia **não pode** ser descartada.
- `[d]` desfaz a última jogada.

**Atenção:** os números das movimentações **mudam** conforme a situação. Quando
a pilha está vazia há 3 opções; depois de guardar algo, passam a existir 5.
Sempre leia a lista antes de escolher — ela mostra o que cada número faz
naquele momento, e o motivo de cada recusa.

**Como saber que acertou:** a mensagem diz "A cadeia de custódia está completa".

<details>
<summary>Solução da Fase 2 (abra só se travar)</summary>

O problema é que a fila entrega **E1 antes de E2**, mas E1 depende de E4 — que
ainda nem apareceu. A saída é guardar E1 na pilha para liberar a fila.

```
guardar E1        (vai para a pilha)
aceitar E2
descartar E3
aceitar E4
descartar E5
aceitar E1        (agora do topo da pilha)
aceitar E6
```

Cuidado para **não guardar E6**: ele depende de E1, que ficaria preso embaixo
dele na pilha. Se isso acontecer, use `[d]` para desfazer.

</details>

---

## 7. Fase 3 — O Mapa das Seções

**Objetivo:** ir da Central de Auditoria ao Centro de Validação com todas as
pistas necessárias.

**O que você vê:** o local atual, suas pistas, as portas liberadas, a energia
restante e a lista de locais vizinhos. Cada vizinho mostra o custo e se dá para
ir — os bloqueados vêm com o motivo.

**As regras:**

- Cada movimento gasta **1 de energia**.
- Alguns locais têm **pistas**: entrar neles coleta a pista automaticamente.
- **Portas** 🔒 bloqueiam a entrada e exigem uma pista específica.
- O objetivo é chegar ao Centro de Validação **com todas as pistas exigidas**.
  Chegar sem elas é possível — o jogo avisa o que falta — mas não conclui a fase.

**Comandos:** o número do local para ir, `[d]` desfaz o movimento, `[a]` pede uma
dica ao solver (ele indica o próximo passo de uma solução).

**Um aviso que não é erro:** se você passar de novo por um local com as mesmas
pistas, o jogo avisa que você já esteve ali e quanto gastou. É informação, não
impedimento.

<details>
<summary>Solução da Fase 3, mapa oficial (abra só se travar)</summary>

```
Central de Auditoria (A)
  → Arquivo Sul (C)
  → Unidade Oeste (E)      ... coleta a pista de sequência
  → Arquivo Sul (C)        ... volta, porque o caminho por Oeste está bloqueado
  → Unidade Leste (D)      ... coleta a pista de autenticação
  → Centro de Validação (F)
```

São 5 movimentos e 5 de energia. Repare que é preciso **voltar** ao Arquivo Sul:
o atalho mais curto do mapa (A→Oeste→F) está bloqueado, e chegar ao destino sem
a pista de autenticação não conclui a fase.

</details>

---

## 8. Fase 4 — O Cofre dos Estados

**Objetivo:** distinguir estados equivalentes de estados distintos, e operar a
árvore AVL que guarda os estados visitados.

A ideia central: **estar no mesmo lugar não significa estar no mesmo estado.**
Se você tem a pista de autenticação, você pode entrar num lugar que sem ela
estaria bloqueado. As ações possíveis são diferentes, então os estados são
diferentes.

Já a **ordem em que você coletou** as pistas não importa: coletar AUTH e depois
SEQ deixa você exatamente na mesma situação que o contrário.

**São cinco tarefas.** A tela mostra quais você já cumpriu:

- `[c]` **classificar** um dos três pares de estados (equivalentes ou distintos);
- `[i]` **inserir** um estado na árvore;
- `[r]` inserir a sequência que **provoca uma rotação** — mostra a árvore antes e
  depois, com altura e fator de balanceamento;
- `[t]` tentar inserir uma **chave repetida** (deve ser recusada);
- `[b]` **buscar** uma chave existente e uma inexistente.

A fase termina quando as cinco tarefas estão cumpridas.

**Sobre a árvore:** cada nó mostra a chave, a altura (`h=`) e o fator de
balanceamento (`fb=`). A AVL se mantém balanceada por rotações automáticas; você
não precisa fazer nada, só observar.

---

## 9. Fase 5 — A Auditoria Final

**Objetivo:** refazer a auditoria completa e emitir um relatório de consistência.

**Nada é herdado das fases anteriores.** Esta fase gera um arquivo próprio, e
você refaz os cinco passos:

1. **Selecionar o lote** — o arquivo inteiro ou uma zona só.
2. **Ordenar** — escolha Merge, Quick ou Bubble.
3. **Montar a custódia** — as mesmas regras da Fase 2.
4. **Percorrer a trilha** — as mesmas regras da Fase 3.
5. **Emitir o relatório** — avalia seis regras e diz se a trilha é consistente.

O relatório mostra cada regra com `ok` ou `FALHOU` e o detalhe. Se alguma falhar,
o motivo aparece — por exemplo, escolher um lote sem nenhum registro divergente
impede a conciliação.

`[r]` deixa o solver concluir a etapa atual. É útil para demonstração: se usar,
o jogo mostra o que o solver fez.

---

## 10. O modo Resolver

No menu principal, `[2] Resolver` põe o computador para resolver, em vez de você.

- Escolha o **problema**: o mapa (e qual mapa) ou a custódia.
- Escolha a **estratégia**: BFS (largura, fila), DFS (profundidade, pilha) ou DFS
  recursiva.
- O resultado mostra o caminho, o custo, quantos estados foram explorados,
  quantos repetidos foram evitados, a altura da árvore e o tempo.

`[c]` compara as três estratégias lado a lado.

**O que observar na comparação:** a BFS sempre encontra o caminho com o **menor
número de movimentos**; a DFS pode chegar por um caminho mais longo. Em
compensação, a DFS costuma manter uma **fronteira menor**, ou seja, ocupa menos
memória. É o clássico compromisso entre completude e custo.

---

## 11. Se algo der errado

| Mensagem | O que fazer |
|---|---|
| `ModuleNotFoundError: No module named 'urna'` | rode a partir da pasta do projeto (`cd` até ela) |
| `erro de configuração` | há um `urna.json` com chave errada; apague o arquivo ou corrija |
| A tela fica estranha, com símbolos quebrados | seu terminal não exibe Unicode; use `--sem-cor` ou tente outro terminal |
| Nada aparece e o cursor trava | o jogo está esperando sua resposta: digite um número e Enter |
| Quer recomeçar a fase | em qualquer fase, `v` e depois abra de novo, ou use o reinício |

Ao reiniciar uma fase, os selos já conquistados **não são perdidos**.
