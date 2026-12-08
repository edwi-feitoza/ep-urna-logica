# Registro de uso de IAG

Documento exigido pela seção 14.4 do enunciado: *"Incluam no relatório uma tabela
com pelo menos cinco interações relevantes."*

Ferramenta utilizada: **Codewhale** (agente de codificação com LLM), sessões de
08/12/2026.

---

## 1. Como o trabalho foi organizado

O desenvolvimento seguiu um ciclo de três passos, repetido a cada etapa:

1. **Direção (autor).** O autor definia a etapa, as restrições e as decisões de
   projeto que não poderiam ser tomadas pela ferramenta.
2. **Execução (IAG).** A ferramenta propunha estrutura, escrevia código e testes,
   e reportava o que havia verificado.
3. **Revisão (autor).** O autor conferia o resultado, decidia o que aceitar e
   definia a etapa seguinte.

O ponto de controle deliberado: **a IAG nunca decidiu sozinha o que entregar**.
Toda etapa terminou com uma pergunta aberta ao autor — qual linguagem, qual
regra de enigma, qual comportamento de interface — e a resposta foi registrada
antes de prosseguir. Quando a ferramenta propôs algo que o autor não queria, a
proposta foi descartada.

Duas decisões de método que valem registro:

- **Escrever as regras antes do código.** O autor exigiu que as regras das cinco
  fases fossem documentadas e revisadas (`docs/regras-das-fases.md`) antes de
  qualquer implementação. Isso segue a seção 13, etapa 2 do enunciado e evitou
  retrabalho: duas regras foram alteradas nessa revisão, antes de existirem em
  código.
- **Verificar em vez de confiar.** Nenhuma afirmação da ferramenta foi aceita
  como prova. Toda etapa terminou com execução da suíte de testes e, quando o
  texto era o produto, com leitura do texto renderizado.

---

## 2. Interações relevantes

| # | Ferramenta e data | Objetivo do pedido | Trecho/ideia aproveitada | Alterações feitas pelo autor | Como foi validado |
|---|---|---|---|---|---|
| 1 | Codewhale, 08/12/2026 | Ler o enunciado em PDF e a rubrica de avaliação em XLSX, e resumir o que era exigido | Mapa das cinco fases, conceitos obrigatórios, critérios de avaliação e pesos | Nenhuma alteração no conteúdo. A ferramenta apontou que a rubrica introduzia nota mínima de 6,1 não prevista no enunciado, e o autor usou essa informação nas decisões seguintes | Leitura do PDF (20 páginas) e da planilha (4 abas); comparação dos pesos com a seção 17 do enunciado |
| 2 | Codewhale, 08/12/2026 | Investigar um trabalho de referência em JavaScript para decidir arquitetura | Diagnóstico das forças e lacunas daquela implementação; decisão de **não** reutilizá-la | Autor decidiu descartar aquele código por completo e construir do zero, em outra linguagem | Leitura do código, execução da suíte alheia (186 testes) e do benchmark; parecer sobre o que faltava |
| 3 | Codewhale, 08/12/2026 | Escolher a plataforma do jogo | Discussão de quatro alternativas (Python+CLI, Vue estático, Kotlin+Vue, Java+CLI) com custo e risco de cada uma | **Decisão do autor:** Python com interface de texto. Kotlin+Vue foi descartado para este semestre, com intenção de estudá-lo depois | Autor comparou as alternativas e escolheu a de menor risco; a decisão consta da seção 6 do `README.md` |
| 4 | Codewhale, 08/12/2026 | Redesenhar a Fase 2, cujo enigma original se resolvia por tentativa e erro | Regra de **dependência** entre evidências, no lugar de conferência de posição; a ordem resultante coincide com a do enunciado (`E2 → E4 → E1 → E6`) | **Decisão do autor:** manter a dependência como padrão **e** implementar o modo alternativo (`ordem_parcial`) como opção de configuração. O autor também exigiu que os dois modos constassem da documentação | Validação por busca exaustiva: 37 estados alcançáveis, 2 sequências de ação, 6 becos sem saída. Testes nos dois modos; jogo executado nos dois |
| 5 | Codewhale, 08/12/2026 | Definir se a Fase 5 herdaria o estado das fases 2 e 3 | Comparação entre herdar (com revalidação) e refazer do zero | **Decisão do autor:** refazer do zero | Teste que verifica que o arquivo da Fase 5 difere do lote da Fase 1; conclusão da Fase 5 nos três mapas |
| 6 | Codewhale, 08/12/2026 | Corrigir a acentuação da interface, que misturava texto acentuado e não acentuado | Transformação por token, acentuando apenas literais de string; tabela de palavras e regras de sufixo | **Decisão do autor:** autorizar a transformação após ver o plano. O autor recebeu o relatório de cada tentativa que falhou | Quatro tentativas: as duas primeiras quebraram o código (382 e 192 testes com erro) e foram revertidas. A terceira passou com 569 testes, e o texto renderizado foi lido tela por tela |
| 7 | Codewhale, 08/12/2026 | Revisar o texto de todas as telas antes do teste de usabilidade | Transcrito de 979 linhas com todas as telas; correção de 10 acentos e 5 problemas de layout | **Decisão do autor:** solicitar a varredura; e, antes dela, escolher mostrar a comparação de algoritmos automaticamente ao fim da Fase 1 (opção B) | 15 correções aplicadas; transcrição relida; suíte completa executada a cada mudança |

---

## 3. Decisões que permaneceram com o autor

Registradas separadamente porque são o que a seção 14.3 chama de curadoria: a
IAG não as tomou.

| Decisão | Alternativas consideradas | Escolha |
|---|---|---|
| Linguagem e interface | Python+CLI, Vue estático, Kotlin+Vue, Java+CLI | Python + interface de texto |
| Regra da Fase 2 | Dependência (ordem única) ou ordem parcial (seis ordens) | Dependência como padrão, com a outra disponível por configuração |
| Escopo da Fase 5 | Herdar estado das fases anteriores ou refazer | Refazer do zero |
| Mapa padrão | Protótipo, oficial ou extenso | Oficial, com os outros dois selecionáveis |
| Fase 1 após o selo | Manter a comparação atrás da opção `[4]` ou exibi-la automaticamente | Exibir automaticamente |
| Acentuação da interface | Manter como estava ou transformar | Transformar, com verificação visual posterior |
| Método de trabalho | Codificar direto ou documentar as regras antes | Documentar e revisar as regras antes de codificar |

---

## 4. Erros da IAG detectados na revisão

Esta seção existe porque a seção 14.3 do enunciado proíbe confiar que o jogo está
correto só porque a IAG afirmou que está. Os erros abaixo foram produzidos pela
ferramenta e detectados por verificação — por teste automatizado ou por leitura
do texto renderizado.

| Erro | Como se manifestou | Como foi detectado | Correção |
|---|---|---|---|
| Acentuar nomes de `__slots__` | `AttributeError`: `'Cenario' object has no attribute 'descricao'` | 382 testes falharam | Reverção e mudança de regra: acentuar só literais com espaço |
| Acentuar chaves usadas como argumentos nomeados | `TypeError`: `Registro.__init__() got an unexpected keyword argument 'seção'` | 192 testes falharam | Mesma correção de regra |
| Regra de substituição ampla demais | `"no pior caso e no caso médio"` virou `"no pior casó é no caso médio"` | Leitura do diff | Regra removida e texto corrigido |
| Função de plural devolvendo só o substantivo | `"Chave encontrada em comparações"` — o número desapareceu | Leitura da tela renderizada; os testes não pegavam | Uso de função que inclui a contagem |
| Afirmação incorreta sobre o enunciado | A ferramenta afirmou que o jogo precisava desenhar a árvore; o enunciado exige os desenhos no **relatório** (§8.3) | Releitura da seção 8 | Correção registrada ao autor antes de decidir a interface |
| Aviso de "estado já explorado" que nunca disparava | Como a energia só decresce, o estado completo nunca se repete numa partida manual | Análise do fluxo durante a implementação | Aviso passou a considerar a assinatura sem energia |
| Afirmação errada sobre beco sem saída | A ferramenta afirmou que empilhar E1 e E2 travava a fase; não travava | Busca exaustiva sobre o espaço de estados | Documento corrigido com o beco real (empilhar E6) |
| Números desatualizados no relatório de referência | O PDF alheio declarava 143 testes quando o código tinha 186 | Execução da suíte daquele projeto | Não se aplica ao nosso; serviu de alerta para não repetir |

---

## 5. Como o resultado foi validado

**Verificação automatizada.** 569 testes, executados em `unittest` e em `pytest`,
cobrindo os casos mínimos da seção 15 do enunciado: registros e vetor,
ordenação (três algoritmos, seis critérios, casos-limite), pilha, fila, lista
ligada, grafo, BFS/DFS, estados e AVL, regras das cinco fases e integração entre
modo manual e solver.

**Verificação independente de resultados.** A BFS do projeto é comparada, em
teste, com uma segunda implementação de busca em largura escrita separadamente
no próprio teste. O caminho encontrado é revalidado do zero pelas regras do
cenário, sem confiar na busca que o produziu.

**Verificação do texto.** Toda a interface foi transcrita e lida linha por linha.
Cinco dos quinze problemas encontrados nessa etapa não eram detectáveis por
teste, porque os testes verificavam trechos de texto e não a aparência final.

**Execução real.** O jogo foi executado nos três mapas, nos dois modos de
custódia, e a demonstração automática (`python3 -m urna --demo`) percorre as
cinco fases e abre o cofre.

### Verificações ainda pendentes

Registradas aqui para que não sejam confundidas com o que já foi feito:

- [ ] **Teste de usabilidade com pessoa que não participou do desenvolvimento**,
      conforme a seção 13, etapa 12. O protocolo está pronto em
      `docs/teste-de-usabilidade.md`, com ficha de observação e escala de
      severidade. O resultado deve ser acrescentado ao relatório técnico (§7) e
      às limitações (§10).
- [ ] **Leitura integral do código pelo autor.** A suíte de testes verifica o
      comportamento; não substitui a capacidade de explicar cada decisão, que a
      demonstração em sala exige.
- [ ] **Partida manual completa pelo autor**, do início ao fim, sem o modo de
      liberação de fases.

---

## 6. O que a IAG não fez

Para evitar a leitura de que o trabalho foi terceirizado:

- Não escolheu a linguagem, a interface, nem o escopo de nenhuma fase.
- Não decidiu o que era o enigma de cada fase; propôs alternativas, e o autor
  escolheu.
- Não escreveu a narrativa de Verídia sozinha: a estrutura veio do enunciado e
  as decisões de tom e de conteúdo foram revisadas.
- Não executou o teste de usabilidade, que é o item que a seção 13 considera
  indispensável.
- Não pode atestar que o jogo está correto. Essa atestação é do autor, e se
  sustenta nos testes e na execução, não na afirmação da ferramenta.

---

## 7. Observação sobre a rubrica de avaliação por pares

O critério "Relatório e curadoria de IAG" (peso 10) pede, no nível máximo:
*"O relatório documenta o desenvolvimento, demonstra transparência no emprego da
IAG, evidencia curadoria e validação humana e permite compreender as decisões
técnicas."*

A curadoria que este documento evidencia é a das seções 3 e 4: sete decisões
retidas pelo autor e oito erros da ferramenta detectados e corrigidos. A
validação humana que ainda falta é a da seção 5 (pendências) — e ela precisa ser
concluída antes da entrega, não documentada como se tivesse sido feita.
