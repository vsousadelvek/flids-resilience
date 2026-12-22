# 02 — Plano de pesquisa

## Título científico proposto

**Backdoor-Robust Federated Network Intrusion Detection: A Reproducible Resilience Evaluation and Product Blueprint**

## Natureza do estudo

Estudo experimental, controlado, reproduzível e orientado a defesa. O objeto é um benchmark local para FL-NIDS que mede utilidade, sucesso de backdoor, furtividade, detecção e mitigação por agregação robusta sob heterogeneidade estatística controlada.

## Independência e proveniência

O estudo é uma referência independente. Ele não depende do SecFedNet, de código de outro aluno, de cronograma externo ou de dados privados. Uma integração futura com SecFedNet pode ser considerada apenas como extensão opcional depois de publicação/validação independente; nunca como requisito para executar ou interpretar este benchmark.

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

**QP3.** Constrain-and-scale reduz distância/furtividade mensurável sem perder efeito de backdoor quando comparado a scaling simples e model replacement?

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
