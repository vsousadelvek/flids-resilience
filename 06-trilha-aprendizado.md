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

1. Executar o mesmo ataque contra quatro agregadores.
2. Registrar quais atualizações Krum selecionou.
3. Analisar se a defesa sacrifica classes minoritárias.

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
