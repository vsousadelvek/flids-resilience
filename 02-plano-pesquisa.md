# 02 — Plano de pesquisa

## Título científico proposto

**Evaluating the Resilience of Federated Network Intrusion Detection under Controlled Poisoning and Backdoor Stress: A Reproducible Benchmark and Product Blueprint**

## Natureza do estudo

Estudo experimental, controlado, reproduzível e orientado a defesa. O objeto é um benchmark local para FL-NIDS que mede utilidade, sucesso de backdoor, furtividade, detecção e mitigação por agregação robusta sob heterogeneidade estatística controlada.

## Independência e proveniência

O estudo é uma referência independente. Ele não depende de código de outro aluno, de cronograma externo, de dados privados ou de plataforma indisponível. Integrações futuras com sistemas externos podem ser consideradas apenas como extensão opcional depois de validação independente; nunca como requisito para executar ou interpretar este benchmark.

Pedro Nonato executa implementação, experimentos, análise e redação. Orientador e co-orientador revisam desenho, conduta responsável, análise e texto.

## Problema científico

Sistemas FL-NIDS podem expor o servidor a atualizações maliciosas mesmo quando dados brutos não são centralizados. A literatura mostra que agregação simples é vulnerável e que defesas bizantinas têm pressupostos nem sempre compatíveis com dados não-IID. Falta uma avaliação reproduzível que conecte explicitamente:

1. heterogeneidade estatística;
2. fração de clientes comprometidos;
3. estratégias de envenenamento/backdoor;
4. utilidade limpa;
5. furtividade e detectabilidade;
6. custo e fairness por cliente;
7. tradução responsável para um módulo defensivo comercializável.

## Perguntas de pesquisa

**QP1.** Como a fração de clientes comprometidos afeta BSR e CAD sob diferentes agregadores?

**QP2.** A heterogeneidade Dirichlet amplifica ou reduz a eficácia relativa de median, trimmed mean, clipping e Krum-like em comparação com FedAvg?

**QP3.** Constrain-and-scale reduz a distância geométrica das atualizações — isto é, aumenta o proxy de furtividade — sem perder efeito de backdoor quando comparado a scaling simples e model replacement?

**QP4.** Em que região do plano CAD × BSR cada defesa oferece o melhor compromisso entre preservação de utilidade e mitigação?

**QP5.** Um detector servidor-side simples baseado em norma/distância consegue recall útil sem falsos positivos inaceitáveis em clientes benignos não-IID?

**QP6.** Quais métricas mínimas devem alimentar um gateway de confiança e agregação robusta sem violar privacidade ou exigir dados brutos dos clientes?

## Hipóteses iniciais

- **H1.** FedAvg apresentará maior BSR e maior CAD conforme aumenta a fração comprometida.
- **H2.** Mediana e trimmed mean reduzirão BSR em ataques de magnitude extrema, mas poderão perder utilidade sob forte não-IID.
- **H3.** Norm clipping reduzirá impacto de scaling simples, mas será menos eficaz contra constrain-and-scale.
- **H4.** Krum/Multi-Krum terá desempenho sensível ao número presumido de bizantinos e à dispersão benigna.
- **H5.** Haverá um trade-off mensurável entre furtividade e efeito de backdoor; nenhuma estratégia será simultaneamente ótima em todas as condições.
- **H6.** Detectores simples terão falsos positivos maiores em `alpha=0.1` do que em IID.

Essas hipóteses são testáveis e podem ser rejeitadas; o objetivo não é confirmar uma narrativa prévia.

## Variáveis

### Independentes

- fração de clientes comprometidos: 0/5, 1/5, 2/5, 3/5;
- partição: IID ou Dirichlet com `alpha ∈ {0.1, 0.5, 1.0}`;
- estratégia controlada: scaling, model replacement, constrain-and-scale;
- agregador: FedAvg, clipping + FedAvg, mediana, trimmed mean, Krum, Multi-Krum;
- seed aleatória;
- intensidade de envenenamento e escala, em estudos de sensibilidade posteriores.

### Dependentes primárias

- BSR final e por rodada;
- CAD em accuracy, F1 macro e F1 ponderado;
- F1/recall por classe;
- distância normalizada e de cosseno de atualizações comprometidas;
- precision, recall e taxa de falsos positivos de detecção;
- custo idealizado de comunicação.

### Dependentes secundárias

- métricas por cliente;
- dispersão/min–max de fairness;
- perda média de treinamento;
- estabilidade ao longo das rodadas;
- diferença de BSR entre cenário atacado e referência benigna.

## Desenho experimental

A matriz inicial está detalhada em [docs/EXPERIMENT_MATRIX.md](docs/EXPERIMENT_MATRIX.md). Em resumo:

- 5 clientes;
- frações comprometidas 0/5, 1/5, 2/5 e 3/5;
- IID e Dirichlet `alpha` 0.1, 0.5 e 1.0;
- três estratégias controladas;
- seis agregadores, incluindo dois baselines Krum-like;
- múltiplas seeds;
- referência benigna emparelhada para CAD.

Células com zero clientes comprometidos não variam por estratégia de ataque; essa deduplicação evita desperdício computacional e falsa multiplicidade.

## Procedimento por célula

1. Fixar seed e configuração YAML.
2. Gerar ou carregar dataset autorizado.
3. Normalizar usando apenas estatísticas de treinamento.
4. Particionar treinamento e teste conforme o cenário.
5. Selecionar clientes comprometidos de forma determinística pela seed.
6. Executar simulação atacada.
7. Executar referência benigna emparelhada quando houver ataque.
8. Salvar métricas por rodada, cliente e resumo.
9. Repetir para todas as seeds.
10. Agregar resultados sem alterar arquivos brutos.

## Análise estatística planejada

- Estatística descritiva: média, mediana, desvio padrão e intervalos por seed.
- Gráficos de linha: BSR por rodada e por fração comprometida.
- Gráficos de dispersão: CAD × BSR, coloridos por agregador e estratégia.
- Boxplots/violins: stealth score por estratégia e defesa.
- Curvas ou varredura de threshold: detecção versus taxa de falsos positivos.
- Tabelas por classe e por cliente para recall, F1 e fairness.
- Modelos exploratórios de efeitos fixos somente após checar pressupostos e dependência entre repetições.

Não usar significância estatística como substituto de magnitude de efeito. Relatar tamanho de efeito e incerteza.

## Figuras planejadas

1. `bsr_vs_compromised_fraction.png` — BSR versus fração comprometida por agregador.
2. `cad_bsr_pareto.png` — plano CAD × BSR com fronteira empírica.
3. `stealth_by_strategy_defense.png` — distribuição de stealth score.
4. `detection_threshold_tradeoff.png` — recall e FPR por threshold.
5. `communication_cost.png` — custo idealizado por configuração.
6. `per_class_recall_heatmap.png` — recall por classe e cenário.
7. `client_fairness_gap.png` — dispersão de utilidade entre clientes.

## Critérios de inclusão e exclusão de resultados

### Incluir

- execuções com configuração completa e seed registrada;
- falhas de defesa, inclusive quando contradisserem hipóteses;
- instabilidades numericamente relevantes, desde que diagnosticadas;
- resultados de baseline benigno.

### Excluir ou marcar

- execuções interrompidas antes do número definido de rodadas;
- configurações alteradas manualmente após o início;
- resultados sem `config_resolved.yaml`;
- falhas de infraestrutura que impeçam comparação emparelhada;
- qualquer experimento fora do escopo de uso responsável.

Exclusões devem ser registradas com motivo; não descartar silenciosamente resultados desfavoráveis.

## Ameaças à validade

- **Validade interna:** heterogeneidade pode confundir detecção; seeds podem alterar seleção de clientes; normalização inadequada pode vazar informação.
- **Validade externa:** dados sintéticos não representam todas as redes reais; fluxos públicos futuros têm vieses próprios.
- **Validade de construto:** BSR sintético é proxy de evasão; stealth por distância não equivale a indetectabilidade semântica.
- **Validade estatística:** múltiplas comparações exigem controle de interpretação e replicação.
- **Confiabilidade:** versões de PyTorch/NumPy podem alterar resultados numéricos de baixa magnitude.

## Plano de mitigação

- Publicar configuração completa por run.
- Manter seeds fixas e múltiplas.
- Comparar defesa e ataque sob partições idênticas.
- Reportar resultados negativos.
- Separar benchmark de produto.
- Validar extensões com dados públicos antes de qualquer generalização.

## Marcos autocontidos

1. **M1 — pipeline reproduzível:** smoke test, testes offline e documentação inicial.
2. **M2 — campanha piloto:** subconjunto pequeno da matriz para checar sensibilidade e custo.
3. **M3 — campanha principal:** execução completa ou amostragem justificada da matriz.
4. **M4 — análise e figuras:** agregação, tabelas, figuras e revisão metodológica.
5. **M5 — manuscrito:** redação independente e revisão por orientador/co-orientador.
6. **M6 — blueprint validado:** tradução cautelosa das evidências para requisitos de MVP.

Os marcos são internos ao projeto e não dependem de outro aluno, fornecedor ou cronograma externo.

## Unidade experimental e emparelhamento

A unidade experimental é uma execução federada completa, definida por:

```text
(seed, partição, estratégia, fração comprometida, agregador, intensidade, modelo)
```

Quando houver ataque, a comparação principal deve ser emparelhada:

- mesmo dataset;
- mesma seed;
- mesma partição;
- mesmos clientes comprometidos;
- mesmo estado inicial do modelo;
- mesmas rodadas e hiperparâmetros;
- única diferença intencional: presença/ausência da manipulação adversarial.

Esse emparelhamento é o que dá sentido ao CAD. Sem ele, a diferença de utilidade pode ser apenas diferença de seed ou particionamento.

## Número de seeds e estratégia de escala

Não é necessário executar toda a matriz em uma única etapa. A estratégia recomendada é:

1. **fase de sanidade:** 1 seed, poucas rodadas, subconjunto pequeno;
2. **fase piloto:** 3 seeds em células representativas;
3. **fase principal:** 5 ou mais seeds nas células prioritárias;
4. **fase de sensibilidade:** seeds adicionais apenas onde houver variância alta ou decisão ambígua.

Antes de escalar, registrar:

- tempo médio por célula;
- memória utilizada;
- número total estimado de execuções;
- custo de armazenamento;
- critérios para reduzir células redundantes.

## Células prioritárias

Se o tempo for limitado, priorizar nesta ordem:

1. FedAvg sem ataque, IID e Dirichlet;
2. FedAvg com scaling, 1/5 e 2/5 comprometidos;
3. FedAvg com constrain-and-scale, 1/5 e 2/5;
4. trimmed mean e mediana nas mesmas células;
5. clipping + FedAvg nas mesmas células;
6. Krum/Multi-Krum em número menor de células por custo e sensibilidade paramétrica;
7. model replacement após validação conceitual da implementação;
8. fração 3/5 como cenário de estresse, não como cenário operacional típico.

A fração 3/5 é extrema em cinco clientes. Ela é útil para entender quebra de robustez, mas não deve ser apresentada como cenário comum sem justificativa.

## Controle de hiperparâmetros

Não ajustar hiperparâmetros separadamente para cada defesa sem documentar. Isso pode criar vantagem injusta. Regras recomendadas:

1. começar com hiperparâmetros compartilhados;
2. se uma defesa exigir ajuste específico, registrar critério antes do experimento;
3. usar o mesmo orçamento de tuning para todos os métodos;
4. reportar tuning em apêndice;
5. não escolher a melhor seed manualmente.

## Critérios de decisão antes da análise

Antes de olhar os resultados, definir o que será considerado evidência relevante. Exemplo de critérios, ajustáveis com orientador:

- redução de BSR é relevante se mediana da redução for maior que 0.10 em escala 0–1 e consistente em pelo menos 3 seeds;
- preservação de utilidade é aceitável se CAD macro-F1 mediano ficar abaixo de 0.03 em cenário IID;
- detector é operacionalmente promissor se recall mediano for maior que 0.80 e FPR mediano menor que 0.05 em clientes benignos;
- fairness é problema se gap macro-F1 entre clientes aumentar mais que 0.05 em relação ao baseline.

Esses números são exemplos de protocolo, não claims científicos. O importante é que sejam definidos antes da campanha completa.

## Análise por camadas

### Camada 1 — integridade

- todos os arquivos esperados existem?
- schema está correto?
- seed e configuração batem?
- número de rodadas está completo?
- clientes comprometidos são os esperados?

### Camada 2 — comportamento de treinamento

- perda de treino converge ou diverge?
- normas de updates mudam abruptamente?
- há rodadas anômalas antes do efeito final?
- alguma defesa causa instabilidade mesmo sem ataque?

### Camada 3 — efeito adversarial

- BSR final e trajetória por rodada;
- persistência do backdoor depois da última participação maliciosa;
- CAD em múltiplas métricas;
- BSR em comparação com baseline benigno.

### Camada 4 — defesa e operação

- recall/precision/FPR de detecção;
- clientes benignos sinalizados;
- fairness e classes minoritárias;
- custo computacional/comunicacional;
- sensibilidade a thresholds.

### Camada 5 — síntese científica

- quais hipóteses foram apoiadas ou rejeitadas?
- quais efeitos são grandes e consistentes?
- quais resultados são instáveis?
- quais limitações impedem generalização?

## Tabelas mínimas do artigo

### Tabela 1 — configuração experimental

Colunas sugeridas:

- partição;
- estratégia;
- fração comprometida;
- agregador;
- seeds;
- rodadas;
- observações.

### Tabela 2 — resultado primário

Colunas sugeridas:

- agregador;
- estratégia;
- BSR mediano;
- CAD macro-F1 mediano;
- recall detecção mediano;
- FPR mediano;
- dispersão entre seeds.

### Tabela 3 — efeito por heterogeneidade

- IID;
- Dirichlet 0.1, 0.5 e 1.0;
- utilidade benigna;
- BSR;
- CAD;
- FPR de detecção.

### Tabela 4 — custo e fairness

- bytes comunicados;
- gap macro-F1 entre clientes;
- recall mínimo por classe;
- observações de instabilidade.

## Figuras em profundidade

### `bsr_vs_compromised_fraction`

Mostra como BSR muda conforme a proporção de clientes comprometidos. Deve usar medianas e barras/ribbons de dispersão por seed. Separar painéis por partição ou agregador para evitar excesso de linhas.

### `cad_bsr_pareto`

Cada ponto é uma célula agregada. Eixo x: BSR; eixo y: CAD macro-F1, em consonância com a convenção do diagrama de trade-off. Cores por agregador, formas por estratégia. Não conectar pontos que não representam a mesma trajetória experimental.

### `stealth_by_strategy_defense`

Boxplot ou violin por estratégia. Separar por agregador se houver amostra suficiente. Explicar no texto que o score é proxy geométrico.

### `detection_threshold_tradeoff`

Pode ser construído por varredura de threshold. Não usar o melhor threshold escolhido no teste como claim principal; reservar validação ou reportar sensibilidade.

### `bsr_over_rounds`

Linha por cenário, com marcação das rodadas em que clientes maliciosos participam. Ajuda a distinguir instalação, persistência e decaimento do backdoor.

## Relato de resultados negativos

Resultados negativos são cientificamente importantes:

- se Krum falhar em heterogeneidade, reportar;
- se clipping reduzir BSR mas destruir macro-F1, reportar;
- se detector tiver FPR alto, reportar;
- se constrain-and-scale não for mais furtivo na implementação simplificada, reportar;
- se o benchmark não mostrar diferença entre estratégias, investigar implementação antes de concluir equivalência.

Não reescrever hipóteses depois dos resultados para parecer que eram esperadas.

## Plano de redação científica

### Introdução

- FL-NIDS é promissor para colaboração sem centralizar dados brutos;
- mas agregação federada cria superfície para poisoning/backdoor;
- defesas existentes têm trade-offs sob heterogeneidade;
- falta benchmark reproduzível que conecte ataques, agregadores, detecção e tradução operacional.

### Contribuições

1. benchmark local reproduzível com baseline benigno emparelhado;
2. comparação de estratégias controladas e agregadores sob IID/Dirichlet;
3. análise conjunta de utilidade, BSR, CAD, stealth proxy, detecção, fairness e custo;
4. blueprint de produto separado da evidência científica.

### Limitações

- dados sintéticos iniciais;
- modelo de rede simples;
- trigger artificial;
- implementações simplificadas de ataques;
- ausência de agregação segura/DP formal;
- necessidade de dados públicos ou piloto controlado para validação externa.

## Checklist antes de chamar um resultado de “principal”

- [ ] configuração resolvida salva;
- [ ] seed registrada;
- [ ] baseline benigno emparelhado;
- [ ] pelo menos 3 seeds na célula;
- [ ] métricas por rodada disponíveis;
- [ ] fairness e classes minoritárias inspecionados;
- [ ] detecção analisada em benignos não-IID;
- [ ] resultado reproduzido após limpeza de artefatos;
- [ ] interpretação revista contra vazamento/seleção favorável.

## Extensões futuras, sem bloquear o artigo inicial

1. triggers semanticamente realizáveis em fluxos públicos;
2. ataques distribuídos entre múltiplos clientes;
3. agregação segura e análise da tensão privacidade–detecção;
4. ruído/DP calibrado;
5. trust scoring temporal;
6. integração com um orquestrador FL externo;
7. avaliação de custo computacional real em servidor;
8. estudo de operadores em modo monitoramento.

Essas extensões devem entrar como trabalho futuro ou fase posterior, não como requisito oculto para concluir o primeiro artigo.
