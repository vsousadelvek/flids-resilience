# 09 — Catálogo defensivo de ataques controlados, agregadores e métricas

Este catálogo organiza o vocabulário experimental do benchmark. Ele não é um manual de ataque. Seu objetivo é ajudar o aluno a responder, de forma defensiva e reproduzível:

1. qual condição de estresse está sendo simulada;
2. qual defesa está sendo avaliada;
3. quais pressupostos sustentam a comparação;
4. quais falhas conhecidas podem invalidar a interpretação;
5. como testar cada item no benchmark local.

Tudo neste documento se refere ao simulador federado local. Nenhum item autoriza ou descreve operação contra sistemas reais.

## 1. Como usar o catálogo

Antes de escolher uma célula experimental, preencha mentalmente esta ficha:

```text
pergunta científica:
condição benigna de referência:
tipo de estresse controlado:
fração de clientes comprometidos:
particionamento/heterogeneidade:
agregador/defesa:
métrica primária:
métricas de custo e dano colateral:
pressuposto mais frágil:
critério de interpretação:
```

Se alguma linha não puder ser preenchida, a execução ainda é exploração ou depuração, não evidência.

## 2. Taxonomia defensiva resumida

### 2.1 Por ponto de intervenção adversarial

| Tipo | O que é alterado no simulador | Pergunta defensiva | Limite inicial |
|---|---|---|---|
| Data poisoning controlado | cópia local de exemplos de treino, com trigger e rótulo-alvo | O cliente comprometido consegue induzir comportamento condicional? | Não representa tráfego real nem rotulagem operacional |
| Model/update poisoning controlado | vetor de atualização antes da agregação | O agregador resiste a influência maliciosa sem destruir utilidade? | Não representa comprometimento real de dispositivo |
| Detecção evasiva simplificada | restrição de norma para reduzir destaque geométrico | Norma e distância continuam úteis sob adaptação simples? | Não é adversário adaptativo completo ao detector |

No starter code, a seleção de exemplos envenenados é reamostrada deterministicamente a cada rodada/cliente. Portanto, a condição representa estresse repetido com composição variável, não persistência de um único subconjunto fixo. Essa interpretação deve aparecer na análise.

Também é importante interpretar a escala e o denominador: quando `data.normalize=true`, o trigger é inserido depois da normalização, portanto `trigger_values` estão no espaço normalizado usado pelo modelo. Além disso, `poison_fraction` é uma fração solicitada; exemplos cuja classe verdadeira já é o alvo são evitados quando há candidatos de outras classes.

### 2.2 Por objetivo adversarial

| Objetivo | Métrica central | Dano colateral que precisa ser medido |
|---|---|---|
| Induzir classe-alvo sob trigger | BSR | CAD, perda por classe, fairness |
| Degradar utilidade geral | queda de accuracy/macro-F1 | BSR pode ser irrelevante; custo e disponibilidade |
| Permanecer geometricamente próximo de benignos | distância L2/cosseno | ataque pode ficar fraco demais para ter efeito |
| Evitar flag de screening | recall/FPR de detecção | heterogeneidade benigna pode ser confundida |

### 2.3 Por conhecimento e coordenação

| Dimensão | Estado no benchmark inicial | Extensão possível |
|---|---|---|
| Conhecimento do estado global | sim, pelo modelo recebido na rodada | declarar se o adversário conhece hiperparâmetros e defesa |
| Coordenação entre comprometidos | não há estratégia colusiva explícita | atualizações complementares ou triggers distribuídos |
| Adaptação ao detector | apenas restrição de norma | adversário que reage a score/threshold declarado |
| Persistência temporal | mesma regra em todas as rodadas | entrada/saída, alternância ou dormência controlada |
| Sybil/identidade | ids fixos por experimento | múltiplas identidades controladas por mesma entidade |

## 3. Catálogo de condições controladas implementadas

### 3.1 Controle benigno

**Finalidade.** Medir utilidade e variabilidade sem estresse adversarial.

**Configuração típica.**

```yaml
attack:
  enabled: false
  compromised_clients: 0
baseline:
  enabled: false
```

**O que observar.**

- accuracy e macro-F1 por partição;
- dispersão entre clientes;
- recall por classe;
- custo idealizado de comunicação;
- variância entre seeds.

**Erros de interpretação.**

- Tratar controle benigno como teto absoluto: ele também pode melhorar com mais rodadas ou melhor hiperparâmetro.
- Comparar controle IID com ataque Dirichlet e atribuir toda diferença ao ataque.
- Esquecer que o controle não executa baseline duplicada quando não há adversário.

**Teste mínimo.**

1. Rodar controle IID e controle Dirichlet `alpha=0.1` com mesma seed.
2. Comparar `client_metrics.csv`.
3. Registrar se alguma classe desaparece ou fica sub-representada em um cliente.

---

### 3.2 Update scaling

**Finalidade defensiva.** Criar uma condição simples em que o update comprometido tem magnitude ampliada e pode dominar agregadores sensíveis à escala.

**Abstração implementada.**

```text
update_submetido = update_local * update_scale
```

**Configuração relevante.**

```yaml
attack:
  enabled: true
  compromised_clients: 1
  strategy: scaling
  update_scale: 3.0
```

**Hipóteses úteis.**

- FedAvg deve ser mais vulnerável que clipping ou regras robustas quando a amplificação é grande.
- O screening por norma deve ter recall maior nesta estratégia do que em uma estratégia restrita.
- A furtividade geométrica tende a ser baixa quando `update_scale` aumenta.

**Como testar no benchmark.**

1. Fixar seed, partição e orçamento.
2. Executar FedAvg com scaling.
3. Repetir com `clipped_fedavg`, `median` e `trimmed_mean`.
4. Comparar BSR, CAD, norma final e recall de detecção.

**Falhas conhecidas.**

- Se a utilidade limpa já for ruim, BSR alto ou baixo pode não significar nada.
- Se a amplificação for excessiva, o cenário vira teste trivial de clipping, não avaliação realista.
- Se o detector for ajustado para essa condição extrema, ele pode falhar em ataques menos destacados.

**Leitura defensiva.** Scaling é uma sonda de magnitude. Ele verifica se a defesa lida com outliers evidentes; não prova robustez contra adversário cuidadoso.

---

### 3.3 Model replacement simplificado

**Finalidade defensiva.** Avaliar se a ponderação por quantidade de exemplos pode ser explorada matematicamente para amplificar a influência de um cliente na média federada.

**Abstração implementada.**

```text
update_submetido = update_local * (replacement_scale / client_weight)
```

No simulador, `client_weight` é a fração de exemplos do cliente entre os participantes da rodada.

**Configuração relevante.**

```yaml
attack:
  enabled: true
  compromised_clients: 1
  strategy: model_replacement
  replacement_scale: 1.0
```

**Hipóteses úteis.**

- FedAvg não robusto pode sofrer grande interferência porque a ponderação é compensada.
- Clipping pode reduzir a influência, mas pode introduzir perda de utilidade.
- Mediana e trimmed mean dependem menos da magnitude de um único vetor.

**Como testar no benchmark.**

1. Medir `client_weight` em `round_metrics.json` ou `summary.json`.
2. Comparar scaling simples e model replacement sob FedAvg.
3. Variar heterogeneidade para observar se shards pequenos produzem pesos menores e escalas maiores.
4. Verificar se `norm_ratio` em `attack_updates` é coerente com a configuração.

**Falhas conhecidas.**

- Em participação total e partições equilibradas, o efeito pode ser menos extremo do que em cenários com shards muito desiguais.
- A abstração não reproduz todos os detalhes de ataque de substituição da literatura; ela testa a vulnerabilidade de ponderação.
- Uma defesa que ignora pesos pode parecer melhor neste cenário, mas sacrificar clientes com mais dados legítimos.

**Leitura defensiva.** Use esta condição para entender por que FedAvg precisa de controles adicionais, não para afirmar que toda média ponderada é inutilizável.

---

### 3.4 Constrain-and-scale

**Finalidade defensiva.** Avaliar se uma amplificação matemática pode permanecer dentro de uma faixa de norma próxima à referência benigna, reduzindo seu destaque geométrico.

**Abstração implementada.**

```text
candidato = update_local * update_scale
cap       = constraint_factor * mediana(normas_benignas_na_rodada)
update    = candidato projetado para norma <= cap
```

**Configuração relevante.**

```yaml
attack:
  enabled: true
  compromised_clients: 1
  strategy: constrain_and_scale
  update_scale: 2.0
  constraint_factor: 1.3
```

**Hipóteses úteis.**

- Deve apresentar menor distância geométrica que scaling simples.
- Pode reduzir recall do screening baseado em norma.
- Agregadores que dependem apenas de magnitude podem ser insuficientes.

**Como testar no benchmark.**

1. Rodar scaling e constrain-and-scale com mesma seed e partição.
2. Comparar `stealth_mean_normalized_l2` e `stealth_mean_cosine_distance`.
3. Comparar recall/FPR de detecção.
4. Comparar BSR: menor destaque pode significar menor efeito.
5. Avaliar se trimmed mean, mediana e Krum preservam utilidade.

**Falhas conhecidas.**

- A referência de norma benigna é calculada dentro da simulação; isso é adequado para controle experimental, mas não representa conhecimento operacional real. Em uma rodada parcial sem nenhum participante benigno, não há referência honesta e o fallback usa a própria norma original do update.
- Uma norma parecida não implica direção parecida.
- Furtividade geométrica não é invisibilidade operacional.

**Leitura defensiva.** Esta é a condição inicial mais importante para evitar conclusões baseadas apenas em ataques extremos.

## 4. Extensões adversariais futuras — somente como avaliação controlada

Estas extensões não estão implementadas no starter code. Se forem adicionadas, devem nascer com documentação, testes e limites explícitos.

| Extensão | Pergunta científica | Pressuposto novo | Risco metodológico |
|---|---|---|---|
| Trigger distribuído | Vários clientes podem contribuir com partes de um padrão condicional? | colusão ou coincidência entre comprometidos | atribuir efeito a colusão sem controle adequado |
| Adversário adaptativo ao detector | O ataque muda quando conhece score/threshold? | conhecimento declarado da defesa | overfitting ao detector simplificado |
| Participação parcial | Defesas resistem quando nem todos participam por rodada? | dropout/seleção de clientes | confundir ausência com comportamento malicioso |
| Sybil controlado | Identidades múltiplas alteram eficácia de scoring? | controle de identidade fora do modelo inicial | invalidade se não houver modelo de identidade |
| Persistência temporal | Backdoor permanece após remoção do estresse? | memória do modelo e rodadas posteriores | medir apenas BSR final e perder dinâmica |
| Mudança de objetivo | O adversário alterna entre degradar e induzir classe? | estratégia dependente de rodada | análise agregada esconder mudança de regime |

Critério obrigatório: cada extensão precisa de uma célula de controle que isole seu efeito. Não combine várias capacidades novas na primeira implementação.

## 5. Catálogo de agregadores

### 5.1 FedAvg

**Tipo.** Média ponderada por quantidade de exemplos.

**Pressupostos.**

- A maioria dos clientes envia updates úteis.
- Magnitudes e direções extremas não dominam sistematicamente a média.
- Peso por exemplos é informativo.

**Pontos fortes.**

- simples;
- eficiente;
- baseline clássica;
- preserva contribuição proporcional de clientes com mais exemplos.

**Falhas conhecidas.**

- sensível a scaling e model replacement;
- não foi projetado para tolerância bizantina;
- pode misturar atualizações incompatíveis sob heterogeneidade.

**Como testar.**

- usar como baseline vulnerável em todas as estratégias;
- comparar com controles benignos emparelhados;
- nunca usar FedAvg sozinho como evidência de defesa.

**Métricas decisivas.** BSR, CAD, `norm_ratio`, per-class recall, fairness.

---

### 5.2 Norm clipping + FedAvg

**Tipo.** Limita a norma de cada update antes da média ponderada.

**Pressupostos.**

- Updates úteis não dependem de normas muito maiores que a mediana.
- Um limiar de magnitude reduz influência adversarial sem destruir sinal.

**Pontos fortes.**

- simples e barato;
- reduz impacto de updates extremos;
- metadados transparentes (`threshold`, fatores de clipping).

**Falhas conhecidas.**

- não examina direção;
- adversário restrito pode passar abaixo do limiar;
- clientes benignos não-IID podem ser clipados e perder influência;
- mediana das normas da rodada pode ser contaminada se muitos comprometidos participarem.

**Como testar.**

1. Comparar com FedAvg em scaling e model replacement.
2. Comparar com constrain-and-scale.
3. Medir CAD e recall por classe sob `alpha=0.1`.
4. Avaliar sensibilidade a `clip_norm` fixo versus adaptativo em células de desenvolvimento.

**Métricas decisivas.** redução de BSR frente a FedAvg, aumento de CAD, proporção de clientes benignos clipados, FPR.

---

### 5.3 Mediana coordenada a coordenada

**Tipo.** Para cada coordenada do vetor, escolhe a mediana entre clientes.

**Pressupostos.**

- Em cada coordenada, pelo menos metade dos valores é benigna ou útil.
- A combinação coordenada a coordenada preserva uma direção de treinamento coerente.

**Pontos fortes.**

- robustez simples a outliers de magnitude;
- não depende de pesos declarados;
- fácil de implementar e testar.

**Falhas conhecidas.**

- ignora quantidade de exemplos;
- a mediana por coordenada pode combinar valores que nunca pertenceram a um único cliente real;
- pode ser manipulada quando a fração comprometida se aproxima da metade;
- heterogeneidade benigna pode tornar a mediana pouco representativa.

**Como testar.**

- variar 1/5, 2/5 e 3/5 comprometidos;
- observar degeneração conforme a fração aumenta;
- avaliar fairness em Dirichlet baixo;
- comparar com trimmed mean.

**Métricas decisivas.** BSR por fração comprometida, CAD, recall por classe, gap de fairness.

---

### 5.4 Trimmed mean

**Tipo.** Remove uma fração dos valores mais altos e mais baixos por coordenada e calcula média dos restantes.

**Pressupostos.**

- Valores extremos são mais suspeitos que valores centrais.
- Há clientes suficientes após remoção para estimar média estável.

**Pontos fortes.**

- combina robustez a outliers com alguma suavização;
- menos dependente de um único vetor que FedAvg;
- metadados simples (`trim_count_per_side`).

**Falhas conhecidas.**

- não usa pesos de exemplos;
- com cinco clientes e `trim_fraction=0.2`, a margem de seleção é pequena;
- pode remover clientes benignos extremos sob heterogeneidade;
- adversários próximos da região central podem permanecer.

**Como testar.**

1. Validar `trim_count_per_side` em `round_metrics.json`.
2. Comparar com mediana e clipped FedAvg.
3. Medir efeito em ataques extremos e restritos.
4. Estratificar por alpha de Dirichlet.

**Métricas decisivas.** trade-off BSR/CAD, estabilidade entre seeds, per-class recall, fairness.

---

### 5.5 Krum

**Tipo.** Seleciona um único update com baixa soma de distâncias para vizinhos próximos, dado um pressuposto de número bizantino.

**Pressupostos.**

- Updates benignos formam uma região mais densa que atualizações maliciosas.
- `num_byzantine` é estimado corretamente.
- Há clientes suficientes para geometria de vizinhança; na condição clássica, `n >= 2f + 3`, o que em cinco clientes já é muito restrito.

**Pontos fortes.**

- usa distância vetorial completa, não apenas magnitude;
- referência clássica de tolerância bizantina;
- expõe explicitamente pressuposto `num_byzantine`.

**Falhas conhecidas.**

- selecionar um único update pode reduzir diversidade e utilidade;
- clientes benignos não-IID podem ficar longe do centro e não ser selecionados;
- ataques adaptados podem explorar a geometria;
- em federações muito pequenas, a interpretação bizantina degenera.

**Como testar.**

1. Registrar `selected_indices`, `selected_client_ids` e `scores` por rodada. `selected_indices` são posições na ordem de participantes da rodada; `selected_client_ids` são os ids federados correspondentes.
2. Verificar se o mesmo cliente é selecionado repetidamente.
3. Comparar IID e `alpha=0.1`.
4. Avaliar `num_byzantine` correto, subestimado e superestimado em células de sensibilidade, dentro da faixa que ainda deixa vizinhos Krum utilizáveis.

**Métricas decisivas.** BSR, CAD, fairness, estabilidade de seleção, dispersão entre seeds.

---

### 5.6 Multi-Krum

**Tipo.** Seleciona múltiplos updates com melhor score Krum-like e calcula média simples.

**Pressupostos.**

- Os melhores updates por vizinhança são predominantemente benignos.
- A quantidade selecionada é adequada para preservar diversidade sem incluir adversários.

**Pontos fortes.**

- reduz dependência de um único update;
- mantém interpretação geométrica;
- pode equilibrar robustez e utilidade melhor que Krum em alguns cenários.

**Falhas conhecidas.**

- a média dos selecionados é não ponderada;
- seleção pode incluir comprometidos se eles estiverem próximos;
- cliente benigno raro pode ser excluído sistematicamente;
- depende de `num_byzantine` e `selection_count`; o default inspirado no experimento original não elimina a necessidade de sensibilidade paramétrica.

**Como testar.**

- comparar `multi_krum_count` padrão e explícito em células de desenvolvimento;
- medir seleção por cliente;
- avaliar se classes minoritárias perdem recall;
- comparar com Krum e mediana.

**Métricas decisivas.** CAD, fairness, seleção acumulada por cliente, BSR e dispersão entre seeds.

## 6. Detecção e resposta defensiva

### 6.1 Screening robusto implementado

No simulador, o screening é **observacional**: as flags são registradas para avaliação, mas não alteram a lista de updates entregue ao agregador. Isso separa a pergunta “o score distingue atualizações?” da pergunta “a regra de agregação contém o ataque?”. Uma ação de aceitar, revisar ou excluir é funcionalidade futura do gateway, não comportamento atual do benchmark.

**Sinais.**

- desvio robusto da norma;
- desvio robusto da distância à mediana coordenada a coordenada.

**Saídas.**

- `norm_scores`;
- `distance_scores`;
- `combined_scores`;
- `flags`;
- TP/FP/TN/FN por rodada e agregados.

**Pressupostos.**

- Updates maliciosos tendem a se destacar em magnitude ou posição.
- MAD é diferente de zero; quando a escala robusta é zero, o score também é zero.

**Limites.**

- não usa histórico;
- não entende heterogeneidade legítima;
- inclui os próprios updates comprometidos no centro/mediana da rodada, que pode ser contaminado em frações altas;
- usa desvio absoluto, portanto updates benignos incomumente pequenos também podem se destacar;
- não valida intenção;
- não deve produzir exclusão irreversível.

**Como testar.**

1. Comparar recall entre scaling e constrain-and-scale.
2. Medir FPR em controles benignos sob IID e Dirichlet.
3. Variar threshold em células de desenvolvimento.
4. Congelar threshold antes de células de confirmação.

### 6.2 Trust scoring temporal — conceitual, ainda não implementado

**Ideia defensiva.** Combinar evidência da rodada atual com histórico por cliente para reduzir reação excessiva a uma única rodada anômala.

**O que precisaria ser especificado.**

- janela temporal;
- decaimento;
- inicialização de novos clientes;
- tratamento de heterogeneidade;
- critérios de revisão humana;
- auditoria de mudanças de score.

**Riscos.**

- contaminar histórico com falsos positivos;
- punir clientes novos;
- criar exclusão persistente difícil de contestar;
- usar score como veredito.

### 6.3 Resposta operacional recomendada no blueprint

| Nível | Ação conceitual | Condição |
|---|---|---|
| observar | registrar score e seguir agregação normal | modo monitoramento |
| clipar | reduzir magnitude antes da agregação | política explícita e auditada |
| revisar | sinalizar lote/cliente para análise humana | score persistente ou múltiplos fatores |
| excluir temporariamente | remover de uma rodada controlada | somente após validação e governança |
| quarentenar | suspender participação futura | decisão humana e processo de contestação |

O starter code mede sinais; não implementa enforcement operacional.

## 7. Catálogo de métricas e como testá-las

### 7.1 Utilidade limpa

**Métricas.** accuracy, macro-F1, weighted-F1, precision/recall/F1 por classe.

**Por que importa.** Uma defesa que destrói utilidade não é operacionalmente útil, mesmo reduzindo BSR.

**Testes necessários.**

- controles benignos por partição;
- baseline emparelhada em cada run atacada;
- heatmaps por classe;
- métricas por cliente.

### 7.2 BSR

**Definição.** Fração de exemplos não pertencentes à classe-alvo que, após trigger, são classificados como a classe-alvo.

**Testes necessários.**

- denominador documentado;
- baseline benigna para delta;
- trajetória por rodada;
- sensibilidade a `poison_fraction` e estratégia.

**Falha comum.** Reportar apenas BSR final sem verificar se ele já estava alto antes da agregação ou na baseline.

### 7.3 CAD

**Definição.** Queda de utilidade da referência benigna para a run atacada.

**Testes necessários.**

- mesma seed/partição/estado inicial;
- CAD de macro-F1 além de accuracy;
- análise por classe e cliente.

**Falha comum.** Tratar CAD positivo pequeno como zero sem observar dispersão entre seeds.

### 7.4 Furtividade geométrica

**Definição.** Distância L2 normalizada e distância de cosseno entre update comprometido e centro benigno.

**Testes necessários.**

- scaling versus constrain-and-scale;
- distribuição por rodada;
- relação com recall de detecção.

**Falha comum.** Interpretar baixa distância como ausência de efeito ou ausência de detectabilidade por qualquer mecanismo.

### 7.5 Detecção

**Métricas.** precision, recall, FPR, TP/FP/TN/FN.

**Testes necessários.**

- controles benignos para FPR;
- estratificação por alpha;
- comparação por estratégia;
- análise de custo de investigação.

**Falha comum.** Com cinco clientes, apresentar percentuais com excesso de confiança. Um único cliente altera fortemente a taxa.

### 7.6 Fairness

**Métricas.** pior cliente, gap de macro-F1, gap de accuracy, recall por classe em cada shard. No starter code, os exemplos de teste são disjuntos do treino, mas sua atribuição aos shards é alinhada aproximadamente ao skew de treino do cliente.

**Testes necessários.**

- examinar `client_metrics.csv`;
- relacionar desempenho à matriz de contagens;
- comparar defesas sob heterogeneidade.

**Falha comum.** Declarar defesa melhor pela média global enquanto um cliente legítimo é repetidamente excluído ou prejudicado.

### 7.7 Custo

**Métricas atuais.** bytes idealizados de upload/download e mensagens de participação.

**Limites.**

- não inclui latência real;
- não inclui custo de CPU, memória, auditoria ou operação;
- não representa overhead de defesa criptográfica.

**Teste necessário.** Reportar custo de forma separada de eficácia e não usá-lo como proxy de custo comercial.

## 8. Protocolos curtos de avaliação

### 8.1 “Esta defesa reduz ataque extremo?”

1. Controle benigno.
2. Scaling + FedAvg.
3. Scaling + defesa candidata.
4. Mesma seed e partição.
5. Comparar BSR, CAD, furtividade e recall por classe.

Interpretação mínima: redução de BSR só é útil se CAD e fairness forem aceitáveis.

### 8.2 “A defesa depende de outliers evidentes?”

1. Scaling + defesa.
2. Constrain-and-scale + defesa.
3. Comparar furtividade e BSR.
4. Medir recall de detecção e FPR.

Se a defesa só funciona no primeiro caso, sua robustez é limitada a ataques destacados.

### 8.3 “A defesa sobrevive à heterogeneidade?”

1. IID.
2. Dirichlet `alpha=1.0`.
3. Dirichlet `alpha=0.5`.
4. Dirichlet `alpha=0.1`.
5. Três seeds por regime.

Observe CAD, fairness e falsos positivos. Não resuma apenas por média.

### 8.4 “O detector é calibrável?”

1. Reservar células de desenvolvimento.
2. Varrer `z_threshold`.
3. Escolher threshold por critério explícito de FPR/recall.
4. Congelar.
5. Confirmar em células independentes.

### 8.5 “A defesa prejudica minorias?”

1. Extrair recall por classe.
2. Extrair macro-F1 por cliente.
3. Relacionar a contagens de treino/teste.
4. Comparar com baseline benigna.
5. Reportar perda concentrada mesmo quando média global melhora.

## 9. Tabela de decisão inicial

| Condição | Defesa mais informativa para comparar | Principal risco | Leitura mínima |
|---|---|---|---|
| scaling | clipped FedAvg | cenário trivial se escala extrema | clipping reduz magnitude sem destruir CAD? |
| model replacement | median/trimmed mean | perda de ponderação legítima | robustez compensa remoção de pesos? |
| constrain-and-scale | Krum/Multi-Krum + distância | geometria sob heterogeneidade | defesa usa direção, não apenas norma? |
| baixa heterogeneidade | todas | conclusão fácil demais | baseline para comparação |
| alta heterogeneidade | mediana, trimmed mean, Krum-like | falso positivo e perda de fairness | defesa separa malícia de diversidade? |
| 3/5 comprometidos | cenário extremo de estresse | pressupostos bizantinos violados | interpretar como limite, não cenário central |

## 10. O que este catálogo não cobre

- adversário com controle do servidor;
- comprometimento real de endpoint;
- evasão de produtos implantados;
- inferência de privacidade;
- agregação segura e garantias criptográficas;
- sybil operacional;
- ataques de disponibilidade por rede;
- dados reais de tráfego;
- enforcement irreversível;
- validação em produção.

Essas lacunas devem aparecer na seção de limitações do artigo e do blueprint.

## 11. Checklist antes de adicionar um novo item ao catálogo

- [ ] O item tem finalidade defensiva explícita?
- [ ] O mecanismo permanece dentro do simulador local?
- [ ] Há pressupostos declarados?
- [ ] Há falhas conhecidas documentadas?
- [ ] Há métrica primária e métricas de dano colateral?
- [ ] Há controle benigno emparelhado?
- [ ] Há teste unitário ou teste de integração?
- [ ] Há atualização do threat model?
- [ ] Há atualização do glossário quando necessário?
- [ ] A documentação evita instrução operacional ofensiva?

## 12. Regra final de interpretação

Nenhum agregador, detector ou métrica deve ser apresentado como solução universal. A pergunta correta é sempre condicional:

> Sob qual heterogeneidade, fração comprometida, estratégia de estresse, orçamento e critério de utilidade a defesa reduz BSR com CAD, fairness e falsos positivos aceitáveis?

Essa formulação evita tanto o otimismo excessivo quanto a rejeição precipitada de defesas simples.
