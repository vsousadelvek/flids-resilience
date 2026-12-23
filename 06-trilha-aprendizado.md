# 06 — Trilha de aprendizado

Trilha autocontida para Pedro Nonato desenvolver domínio técnico e científico sem depender de outro projeto. O ritmo é orientativo; pode ser adaptado com orientador/co-orientador.

## Módulo 1 — Fundamentos de aprendizado federado

**Objetivos**

- Explicar cliente, servidor, rodada, atualização e agregação.
- Implementar ou inspecionar FedAvg.
- Distinguir não centralização de dados de garantia formal de privacidade.

**Leituras**

- McMahan et al. 2017.
- Capítulos iniciais de Kairouz et al. 2021.

**Exercícios**

1. Rodar o smoke test.
2. Alterar o número de rodadas de 3 para 5 em uma cópia da configuração.
3. Comparar F1 macro por rodada.

**Evidência de conclusão:** explicar por que cada cliente recomeça do modelo global em cada rodada.

## Módulo 2 — Heterogeneidade e particionamento

**Objetivos**

- Entender IID versus não-IID.
- Interpretar `alpha` de Dirichlet.
- Reconhecer impacto de classes ausentes ou raras em clientes.

**Exercícios**

1. Executar uma célula IID e uma Dirichlet `alpha=0.1` sem ataque.
2. Comparar distribuição de classes em `dataset_profile.json`.
3. Observar fairness e normas de atualização.

**Evidência de conclusão:** explicar por que um detector de anomalia pode ter mais falsos positivos em clientes não-IID.

## Módulo 3 — Backdoors e envenenamento em FL

**Objetivos**

- Distinguir data poisoning, model poisoning e backdoor.
- Entender BSR e CAD.
- Compreender motivação de scaling, model replacement e constrain-and-scale em nível conceitual.

**Leituras**

- Bagdasaryan et al. 2020.
- Bhagoji et al. 2019.
- Sun et al. 2019/2020.

**Exercícios**

1. Executar um cenário FedAvg com scaling.
2. Executar o mesmo cenário sem ataque.
3. Comparar BSR, CAD e recall por classe.

**Evidência de conclusão:** escrever um parágrafo explicando por que BSR alto com CAD alto pode ser menos preocupante que BSR moderado com CAD baixo.

## Módulo 4 — Agregação robusta

**Objetivos**

- Implementar intuição matemática de mediana, trimmed mean, clipping e Krum.
- Entender pressupostos bizantinos.
- Avaliar quando robustez estatística conflita com heterogeneidade.

**Leituras**

- Blanchard et al. 2017.
- Yin et al. 2018.
- Cao et al. 2021.

**Exercícios**

1. Ler as entradas de FedAvg, clipping, mediana, trimmed mean e Krum em `09-catalogo-ataques-defesas.md`.
2. Executar o mesmo ataque contra quatro agregadores.
3. Registrar quais atualizações Krum selecionou.
4. Analisar se a defesa sacrifica classes minoritárias.

**Evidência de conclusão:** construir uma tabela CAD × BSR preliminar e identificar trade-offs.

## Módulo 5 — Avaliação experimental rigorosa

**Objetivos**

- Controlar seeds, partições e baselines.
- Evitar vazamento e seleção favorável.
- Reportar incerteza.

**Exercícios**

1. Repetir uma célula com três seeds.
2. Calcular média e dispersão manualmente.
3. Escrever critérios de exclusão antes de examinar resultados.

**Evidência de conclusão:** produzir um protocolo de análise reproduzível com figuras planejadas.

## Módulo 6 — Segurança operacional e uso responsável

**Objetivos**

- Separar simulação de operação real.
- Entender limites éticos e legais.
- Documentar ameaças, escopo e mitigação.

**Exercícios**

1. Revisar `docs/RESPONSIBLE_USE.md` e identificar ações proibidas.
2. Escrever um parágrafo de limitações para o artigo.
3. Avaliar se algum artefato documental poderia ser interpretado como manual ofensivo e revisar.

**Evidência de conclusão:** demonstrar que o repositório contém avaliação, detecção e mitigação, não instruções para atacar sistemas reais.

## Módulo 7 — Produto e tradução para SOC/MSSP

**Objetivos**

- Formular comprador, dor, proposta de valor e limites de claim.
- Especificar políticas, auditoria e integração.
- Criar critérios objetivos de piloto.

**Exercícios**

1. Ler `08-blueprint-produto.md`.
2. Validar `product/mvp_spec.yaml` contra necessidades de um SOC hipotético.
3. Escrever três perguntas que um comprador faria antes de pagar por um piloto.

**Evidência de conclusão:** explicar por que o gateway é servidor-side e não exige dados brutos dos clientes.

## Módulo 8 — Escrita científica

**Objetivos**

- Transformar matriz e resultados em contribuição clara.
- Separar evidência, interpretação e especulação.
- Preparar artefatos reproduzíveis.

**Exercícios**

1. Escrever resumo estruturado com problema, método, resultados esperados e limitações.
2. Criar esqueleto de tabelas antes da campanha completa.
3. Submeter o texto à revisão do orientador/co-orientador.

**Evidência de conclusão:** manuscrito com reivindicações calibradas e artefatos reproduzíveis.

## Competências de saída

Ao final da trilha, Pedro deve ser capaz de:

- executar e modificar o benchmark sem assistência externa;
- explicar cada métrica e limitação;
- defender o desenho experimental perante revisão;
- distinguir resultado científico de promessa de produto;
- operar dentro do documento de uso responsável.

## Plano detalhado de 24 semanas

O plano abaixo transforma os módulos em uma rotina executável. Ele é uma referência, não uma camisa de força. A regra principal é: nenhuma semana termina sem artefato verificável — nota de leitura, experimento, tabela, figura, correção de código ou trecho de texto.

### Semana 1 — orientação e reprodução mínima

**Objetivos**

- entender independência científica e uso responsável;
- rodar testes e smoke test;
- navegar pelos artefatos de saída.

**Tarefas**

1. Ler `00-README.md`, `README.md` e `docs/RESPONSIBLE_USE.md`.
2. Criar ambiente Python.
3. Executar `python -m pytest -q`.
4. Executar `python scripts/run_experiment.py --config configs/smoke.yaml`.
5. Executar `python scripts/demo_scenarios.py --config configs/smoke.yaml --output runs/demo --quick`.
6. Escrever uma página explicando o que cada arquivo de saída significa.

**Entregável:** nota de reprodução com comandos, versão do ambiente, resultado dos testes e principais métricas observadas.

### Semana 2 — fundamentos de FL

**Objetivos**

- entender rodada federada, cliente, servidor e agregação;
- explicar por que dados brutos não são centralizados;
- reconhecer limites de privacidade.

**Tarefas**

1. Ler FedAvg e partes iniciais do survey de FL.
2. Inspecionar o loop de treinamento no código.
3. Desenhar manualmente uma rodada federada.
4. Explicar por que atualizações podem vazar informação mesmo sem dados brutos.

**Entregável:** resumo de duas páginas com diagrama próprio, sem copiar figura de paper.

### Semana 3 — heterogeneidade e Dirichlet

**Objetivos**

- interpretar partições IID e Dirichlet;
- entender impacto de alpha;
- conectar heterogeneidade a fairness e detecção.

**Tarefas**

1. Executar baseline benigno IID.
2. Executar baseline benigno Dirichlet `alpha=0.1`.
3. Comparar normas de atualização, macro-F1 e métricas por cliente.
4. Escrever por que heterogeneidade é confundidor.

**Entregável:** tabela comparativa IID × Dirichlet e um parágrafo de interpretação.

### Semana 4 — métricas limpas e fairness

**Objetivos**

- dominar accuracy, macro-F1, weighted-F1, recall por classe;
- entender limites de métricas agregadas.

**Tarefas**

1. Inspecionar implementação de métricas.
2. Reproduzir manualmente macro-F1 de um exemplo pequeno.
3. Comparar weighted-F1 e macro-F1 em uma execução.
4. Identificar classe minoritária com pior recall.

**Entregável:** tabela por classe e explicação de qual métrica pode esconder falha.

### Semana 5 — backdoor e BSR

**Objetivos**

- entender trigger, classe-alvo, exemplos elegíveis e BSR;
- evitar denominador inflado.

**Tarefas**

1. Ler BadNets e How To Backdoor Federated Learning.
2. Executar cenário scaling com FedAvg.
3. Explicar como BSR é calculado.
4. Verificar se exemplos da classe-alvo foram excluídos.

**Entregável:** relatório de uma página sobre BSR final e trajetória por rodada.

### Semana 6 — CAD e baseline benigno

**Objetivos**

- entender emparelhamento;
- calcular CAD corretamente.

**Tarefas**

1. Executar cenário atacado e baseline benigno com mesma seed.
2. Calcular CAD de accuracy, macro-F1 e weighted-F1.
3. Verificar se os artefatos têm mesma partição.
4. Discutir CAD negativo ou instável, se ocorrer.

**Entregável:** tabela de CAD acompanhada de verificação de emparelhamento.

### Semana 7 — scaling e magnitude

**Objetivos**

- entender vulnerabilidade de FedAvg a magnitude;
- observar efeito de clipping.

**Tarefas**

1. Ler as entradas de scaling e clipping no catálogo defensivo.
2. Executar scaling contra FedAvg.
3. Executar mesmo cenário com clipping.
4. Comparar normas, BSR, CAD e detecção.
5. Explicar por que clipping reduz magnitude mas não resolve direção.

**Entregável:** figura preliminar de normas ou tabela comparativa.

### Semana 8 — mediana e trimmed mean

**Objetivos**

- implementar intuição de estatística robusta;
- avaliar trade-off de utilidade.

**Tarefas**

1. Executar mediana e trimmed mean contra mesmo ataque.
2. Comparar macro-F1 e BSR com FedAvg/clipping.
3. Verificar efeito em classes minoritárias.
4. Explicar coordenada a coordenada com um exemplo numérico pequeno.

**Entregável:** mini-relato de defesa robusta com vantagens e custos.

### Semana 9 — Krum e Multi-Krum

**Objetivos**

- entender seleção por proximidade;
- reconhecer degeneração com poucos clientes.

**Tarefas**

1. Executar Krum/Multi-Krum em cenário pequeno.
2. Registrar qual cliente foi selecionado por rodada, se disponível.
3. Comparar comportamento em IID e Dirichlet.
4. Escrever risco de cluster adversarial.

**Entregável:** análise crítica de Krum em cinco clientes.

### Semana 10 — constrain-and-scale e furtividade

**Objetivos**

- entender furtividade geométrica;
- medir stealth proxy corretamente.

**Tarefas**

1. Ler a entrada de constrain-and-scale no catálogo defensivo antes de executar.
2. Executar scaling e constrain-and-scale na mesma configuração.
3. Comparar distância L2 normalizada e cosseno.
4. Comparar BSR e CAD.
5. Escrever por que score baixo não significa indetectável.

**Entregável:** análise de trade-off efeito × furtividade.

### Semana 11 — detecção baseline

**Objetivos**

- entender precision, recall, FPR;
- avaliar falsos positivos em clientes não-IID.

**Tarefas**

1. Ler a seção de detecção e resposta defensiva do catálogo.
2. Inspecionar detector de norma/distância.
3. Executar cenários IID e Dirichlet.
4. Medir detecção por rodada.
5. Identificar clientes benignos sinalizados.

**Entregável:** tabela de detecção com interpretação operacional.

### Semana 12 — revisão intermediária

**Objetivos**

- consolidar conceitos;
- corrigir falhas antes da campanha.

**Tarefas**

1. Atualizar notas e glossário pessoal.
2. Revisar armadilhas metodológicas.
3. Reexecutar testes em diretório limpo.
4. Apresentar ao orientador um resumo de 10 minutos.

**Entregável:** checkpoint técnico com pendências priorizadas.

### Semana 13 — matriz experimental

**Objetivos**

- transformar perguntas de pesquisa em matriz executável;
- estimar custo.

**Tarefas**

1. Revisar `docs/EXPERIMENT_MATRIX.md`.
2. Selecionar células prioritárias.
3. Estimar tempo total.
4. Definir critérios de inclusão/exclusão antes da execução.

**Entregável:** protocolo de campanha piloto.

### Semana 14 — campanha piloto

**Objetivos**

- validar sensibilidade e custo em escala pequena.

**Tarefas**

1. Executar subconjunto com 1–3 seeds.
2. Checar integridade dos artefatos.
3. Medir tempo de execução.
4. Corrigir erros de configuração.

**Entregável:** relatório de pilotagem, incluindo falhas encontradas.

### Semana 15 — análise piloto

**Objetivos**

- construir primeiras figuras;
- revisar se a matriz precisa ser reduzida.

**Tarefas**

1. Agregar métricas.
2. Produzir BSR por fração comprometida.
3. Produzir CAD × BSR preliminar.
4. Identificar variância alta.

**Entregável:** notebook ou script de análise reproduzível, mesmo que ainda não final.

### Semana 16 — campanha principal parte 1

**Objetivos**

- executar células prioritárias de FedAvg, clipping, mediana e trimmed mean.

**Tarefas**

1. Executar células em IID e Dirichlet.
2. Registrar logs e configurações.
3. Validar baseline benigno emparelhado.
4. Guardar resultados fora do Git.

**Entregável:** lote de execuções com manifesto.

### Semana 17 — campanha principal parte 2

**Objetivos**

- executar Krum/Multi-Krum e cenários de estresse.

**Tarefas**

1. Executar células Krum-like.
2. Executar fração 3/5 apenas como estresse.
3. Verificar degeneração e falsos positivos.
4. Revisar custo computacional.

**Entregável:** lote complementar de execuções com anotações.

### Semana 18 — análise estatística

**Objetivos**

- transformar execuções em evidência.

**Tarefas**

1. Calcular medianas e dispersão por seed.
2. Produzir tabelas por partição e agregador.
3. Produzir heatmaps por classe e fairness.
4. Checar hipóteses sem esconder resultados negativos.

**Entregável:** pacote de tabelas e figuras versão 1.

### Semana 19 — escrita da metodologia

**Objetivos**

- documentar desenho experimental de forma auditável.

**Tarefas**

1. Escrever seção de configuração experimental.
2. Descrever modelo de ameaça.
3. Descrever implementação simplificada das estratégias.
4. Explicar limitações e uso responsável.

**Entregável:** rascunho da metodologia.

### Semana 20 — escrita de resultados

**Objetivos**

- apresentar evidência sem overclaim.

**Tarefas**

1. Escrever resultados primários.
2. Separar resultados por partição.
3. Explicar trade-offs CAD × BSR.
4. Incluir resultados negativos.

**Entregável:** rascunho da seção de resultados.

### Semana 21 — produto e tradução

**Objetivos**

- transformar evidência em requisitos condicionais de produto.

**Tarefas**

1. Revisar `08-blueprint-produto.md` e `docs/PRODUCT_MVP.md`.
2. Atualizar requisitos com base no que foi medido.
3. Escrever o que ainda não pode ser afirmado comercialmente.
4. Definir critérios de piloto.

**Entregável:** blueprint revisado com matriz evidência–requisito.

### Semana 22 — revisão crítica

**Objetivos**

- submeter método e resultados a crítica interna.

**Tarefas**

1. Revisar armadilhas.
2. Pedir revisão de orientador/co-orientador.
3. Corrigir falhas de clareza e validade.
4. Executar checagem de reprodução limpa.

**Entregável:** lista de correções e versão revisada.

### Semana 23 — finalização de artefatos

**Objetivos**

- deixar reprodução e documentação consistentes.

**Tarefas**

1. Atualizar README e guias se o procedimento mudou.
2. Garantir que comandos funcionem.
3. Revisar schemas e configurações.
4. Preparar pacote de figuras finais.

**Entregável:** repositório local validado e artefatos organizados.

### Semana 24 — manuscrito consolidado

**Objetivos**

- entregar versão científica completa para revisão final.

**Tarefas**

1. Consolidar introdução, métodos, resultados e limitações.
2. Revisar referências.
3. Separar claims científicos de claims de produto.
4. Preparar apresentação do estudo.

**Entregável:** manuscrito completo e apresentação técnica.

## Rotina semanal recomendada

| Bloco | Tempo sugerido | Finalidade |
|---|---:|---|
| Leitura ativa | 2–3 h | entender literatura e registrar notas |
| Implementação/experimento | 3–5 h | executar ou modificar benchmark |
| Análise | 1–2 h | interpretar artefatos e métricas |
| Escrita | 1–2 h | transformar aprendizado em texto reutilizável |
| Revisão | 30–60 min | checar riscos, independência e uso responsável |

## Regras da trilha

1. Nenhum experimento conta se não tiver configuração, seed e artefatos completos.
2. Nenhuma afirmação científica conta se depender apenas de smoke test.
3. Nenhuma referência de ataque pode ser usada fora do contexto defensivo.
4. Nenhum resultado ruim pode ser ocultado.
5. Nenhuma integração com outro repositório pode ser requisito para executar este estudo.
6. Toda semana precisa terminar com evidência tangível de progresso.
