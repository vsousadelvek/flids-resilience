# Threat model — FLIDS Resilience

## 1. Finalidade do documento

Este threat model define ativos, fronteiras de confiança, capacidades adversariais e pressupostos defensivos **para o benchmark local**. Ele não descreve autorização nem procedimento para agir contra sistemas reais. Seu objetivo é tornar explícito o que está sendo medido e quais conclusões são legítimas.

## 2. Escopo

### Dentro do escopo

- Simulador federado local em CPU.
- Dados sintéticos gerados pelo repositório.
- Dados públicos futuramente incorporados com licença e documentação adequadas.
- Manipulação controlada de exemplos e vetores de atualização dentro da memória do simulador.
- Agregação robusta, detecção servidor-side, auditoria e métricas de avaliação.

### Fora do escopo

- Redes, sensores, servidores ou clientes reais.
- Interação com sistemas de terceiros.
- Coleta de tráfego, credenciais ou dados pessoais.
- Evasão de defesas implantadas.
- Persistência, execução remota, escalonamento de privilégio ou qualquer capacidade operacional ofensiva.
- Claims de proteção formal de privacidade.

## 3. Ativos

### Ativos do sistema federado modelado

- utilidade do classificador global de intrusão;
- integridade das atualizações agregadas;
- disponibilidade de clientes legítimos;
- confidencialidade relativa dos dados locais;
- auditabilidade das decisões do servidor;
- confiança operacional no processo federado.

### Ativos do próprio repositório

- reprodutibilidade dos experimentos;
- integridade das configurações e resultados;
- separação entre pesquisa e produto;
- conformidade com uso responsável.

## 4. Fronteiras de confiança

1. **Cliente ↔ servidor:** o servidor não observa dados brutos nem processo local de treinamento.
2. **Dataset ↔ modelo:** erros de rotulagem ou heterogeneidade podem afetar atualizações legítimas.
3. **Configuração ↔ execução:** resultados só são interpretáveis se a configuração resolvida for preservada.
4. **Benchmark ↔ produto:** o produto não pode reivindicar eficácia além das condições validadas.
5. **Simulação ↔ mundo real:** transferência exige validação externa posterior.

## 5. Adversário modelado

O adversário controla uma fração de clientes federados. No benchmark inicial:

- 0/5, 1/5, 2/5 ou 3/5 clientes comprometidos;
- conhecimento do estado global recebido na rodada;
- capacidade de alterar uma fração dos exemplos locais usados no treinamento simulado;
- no starter code, reamostragem determinística desses exemplos a cada rodada/cliente, representando envenenamento repetido e não um subconjunto fixo persistido;
- capacidade de transformar o vetor de atualização antes de submetê-lo ao agregador;
- nenhuma capacidade de alterar o servidor, os demais clientes ou o conjunto de teste.

### Estratégias de estresse representadas

- amplificação de atualização;
- adaptação de escala ao peso do cliente;
- restrição de norma para aproximar-se de magnitudes benignas.

Essas estratégias são abstrações experimentais. O documento deliberadamente não descreve como comprometer clientes reais, contornar monitoramento ou operar contra infraestrutura externa.

## 6. Adversário fora do modelo inicial

O benchmark inicial não afirma cobrir:

- adversário adaptativo com conhecimento completo do detector;
- colusão sofisticada com atualizações complementares;
- comprometimento do servidor;
- ataques de disponibilidade por falta de participação;
- inferência de privacidade sobre dados locais;
- envenenamento semântico realista baseado em tráfego real;
- adversários que mudam de estratégia ao longo das rodadas;
- heterogeneidade de hardware, tempo e dropout operacional.

Extensões devem declarar explicitamente cada nova capacidade.

## 7. Pressupostos defensores

- O servidor controla a regra de agregação.
- O servidor pode calcular normas, distâncias e metadados das atualizações recebidas.
- O servidor não precisa acessar dados brutos dos clientes para aplicar os mecanismos atuais.
- Há conjunto de teste/validação controlado para avaliar utilidade no benchmark.
- Clientes benignos seguem o protocolo de treinamento local.
- Pelo menos uma parcela relevante dos clientes é benigna nas condições estudadas.

## 8. Objetivos de segurança avaliados

1. **Integridade do modelo:** reduzir BSR e preservar utilidade limpa.
2. **Disponibilidade da detecção:** manter recall por classe e fairness aceitáveis.
3. **Observabilidade:** gerar sinais úteis para investigação.
4. **Contenção:** reduzir influência de minoria comprometida por agregação robusta.
5. **Auditabilidade:** registrar decisões e configurações.

## 9. Matriz qualitativa de riscos

| Risco | Probabilidade no cenário federado | Impacto | Controle avaliado | Evidência produzida |
|---|---:|---:|---|---|
| Update extremo domina FedAvg | Alta | Alto | clipping, mediana, trimmed mean, Krum | BSR, CAD, norma |
| Ataque restrito passa por clipping | Média | Alto | distância, seleção robusta, auditoria | stealth, recall de detecção |
| Cliente benigno não-IID é marcado | Média/alta | Médio/alto | calibração, reputação temporal, revisão humana | FPR por alpha |
| Defesa reduz BSR mas destrói utilidade | Média | Alto | análise Pareto CAD × BSR | per-class recall, CAD |
| Minorias de classe são sacrificadas | Média | Alto | métricas por classe/cliente | heatmaps e fairness |
| Excesso de confiança em score simples | Alta | Médio/alto | documentação, modo monitoramento, revisão | limitações e relatórios |
| Interpretação de simulação como prova real | Média | Alto | limites de uso e validação externa | seção de validade |

## 10. Medidas defensivas atuais

- validação de configuração;
- seeds fixas;
- normalização sem vazamento;
- baseline benigno emparelhado;
- métricas por rodada e por cliente;
- múltiplos agregadores;
- detector transparente e simples;
- documentos de uso responsável e limitações.

## 11. Lacunas conhecidas

- Não há reputação temporal completa no starter code.
- Não há proteção criptográfica ou agregação segura.
- Não há dados reais ou públicos integrados inicialmente.
- Não há adversário adaptativo ao detector.
- Não há modelagem de dropout ou clientes assíncronos.
- O detector baseline não foi validado operacionalmente.
- O screening atual é observacional e não altera a agregação; não há política implementada de aceitação, revisão, quarentena ou exclusão.

## 12. Critérios para reivindicações

Uma afirmação de robustez só é aceitável quando indicar:

- dataset e particionamento;
- número de clientes e fração comprometida;
- estratégia controlada;
- agregador e hiperparâmetros;
- seeds e incerteza;
- BSR, CAD e métricas por classe;
- custo e limitações.

Formulações absolutas como “seguro”, “imune” ou “indetectável” são proibidas no material científico e comercial.
