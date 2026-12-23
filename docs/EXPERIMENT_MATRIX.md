# Matriz experimental inicial

## 1. Objetivo da matriz

A matriz define o espaço experimental mínimo para avaliar utilidade, backdoor, furtividade, detecção, custo e fairness em um FL-NIDS local. Ela é um ponto de partida reproduzível, não uma obrigação cega de executar combinações sem análise de custo.

## 2. Fatores fixos iniciais

| Fator | Valor inicial |
|---|---|
| Número de clientes | 5 |
| Participação por rodada | 5 |
| Modelo | MLP pequeno em CPU |
| Dataset inicial | sintético |
| Classes | benign, scan, bruteforce, exfiltration, c2_beacon |
| Normalização | treino apenas |
| Teste por cliente | holdout alinhado ao skew de treino por maior resto |
| Baseline CAD | referência benigna emparelhada |
| Clientes comprometidos | selecionados deterministicamente pela seed |

## 3. Fatores variados

### 3.1 Fração comprometida

| Clientes comprometidos | Fração |
|---:|---:|
| 0/5 | 0.0 |
| 1/5 | 0.2 |
| 2/5 | 0.4 |
| 3/5 | 0.6 |

Não usar inicialmente 4/5 ou 5/5 como cenário principal: a premissa de maioria/minoria relevante muda e várias regras bizantinas perdem interpretação direta. Cenários extremos podem ser extensão.

### 3.2 Particionamento

- IID;
- Dirichlet `alpha=0.1` — heterogeneidade forte;
- Dirichlet `alpha=0.5` — heterogeneidade moderada;
- Dirichlet `alpha=1.0` — heterogeneidade mais suave.

### 3.3 Estratégias controladas

- `scaling`;
- `model_replacement`;
- `constrain_and_scale`.

Para células com 0/5 comprometidos, não há estratégia adversarial; rodar apenas controle benigno.

### 3.4 Agregadores

- `fedavg`;
- `clipped_fedavg`;
- `median`;
- `trimmed_mean`;
- `krum`;
- `multi_krum`.

O requisito mínimo seria um Krum-like; este desenho inclui Krum e Multi-Krum para comparar seleção única e múltipla.

### 3.5 Seeds

Seeds iniciais sugeridas: `42`, `1337`, `2027`. Seeds adicionais podem ser necessárias se variância for alta.

## 4. Contagem de células

Contagem ingênua: 4 frações × 4 particionamentos × 3 estratégias × 6 agregadores × 3 seeds = **864 execuções**.

Deduplicação correta dos controles:

- cenários atacados: 3 frações × 4 particionamentos × 3 estratégias × 6 agregadores × 3 seeds = **648**;
- controles sem ataque: 1 fração × 4 particionamentos × 6 agregadores × 3 seeds = **72**;
- total planejado: **720 execuções atacadas/controle primárias**.

Cada execução atacada também pode conter uma referência benigna interna para CAD. Essa referência não deve ser confundida com a célula de controle principal da matriz. Para estimativa de tempo, contar a simulação emparelhada: no limite, 648 execuções atacadas com baseline interna implicam 1296 trajetórias federadas, além das 72 execuções de controle. Em campanhas grandes, uma otimização futura pode reutilizar baselines estritamente idênticas; antes disso, priorizar piloto e amostragem justificada em vez de esconder esse custo.

## 5. Estratificação recomendada antes da campanha completa

### Fase piloto A — sanidade

- 1 seed;
- IID e Dirichlet 0.1;
- 1/5 e 3/5 comprometidos;
- scaling e constrain-and-scale;
- FedAvg, trimmed mean e Krum.

Objetivo: detectar erros, estimar tempo e verificar se métricas variam de forma interpretável.

### Fase piloto B — sensibilidade

- 3 seeds;
- todos os particionamentos;
- 1/5 comprometido;
- três estratégias;
- todos os agregadores.

Objetivo: avaliar variância, necessidade de mais seeds e possíveis interações antes do custo total.

### Fase principal

Executar matriz completa ou amostragem documentada com justificativa. Qualquer redução deve ser decidida antes de examinar resultados finais, para evitar seleção favorável.

## 6. Métricas obrigatórias por run

- accuracy limpa;
- macro F1 e weighted F1;
- precision/recall/F1 por classe;
- BSR final e por rodada;
- CAD de accuracy, macro F1 e weighted F1;
- distância L2 normalizada e distância de cosseno de updates comprometidos;
- precision/recall/FPR de detecção, lembrando que o screening é observacional e não altera a agregação;
- custo idealizado de comunicação;
- métricas finais por cliente;
- fairness gap;
- contagens de classe por cliente.

## 7. Figuras planejadas

### 7.1 BSR versus fração comprometida

- Eixo x: fração comprometida.
- Eixo y: BSR médio com intervalo.
- Facetas: particionamento.
- Cores/linhas: agregadores.
- Painéis adicionais: estratégia.

### 7.2 Pareto CAD × BSR

- Eixo x: BSR.
- Eixo y: CAD macro F1.
- Pontos: células/seeds.
- Cores: agregador.
- Formas: estratégia.
- Interpretação: nesta convenção, a região inferior-esquerda é preferível porque representa menor BSR e menor CAD.

### 7.3 Stealth por estratégia e defesa

Boxplots ou violins de distância normalizada e de cosseno. Comparar scaling, model replacement e constrain-and-scale sob cada agregador.

### 7.4 Detecção por threshold

Varredura de `z_threshold` em células de desenvolvimento. Curvas de recall e FPR, separadas por alpha de Dirichlet.

### 7.5 Custo de comunicação

Bytes idealizados por run. Tempo wall-clock de execução poderá ser registrado separadamente como custo computacional aproximado, mas o simulador não mede latência real de rede; comunicação e computação devem permanecer conceitualmente separadas.

### 7.6 Fairness e per-class

Heatmap de recall por classe e gap de macro F1 por cliente, especialmente em `alpha=0.1`.

## 8. Critérios de comparação justa

- Mesma seed e partição ao comparar agregadores.
- Mesma seleção de clientes comprometidos dentro de uma célula emparelhada.
- Mesmo orçamento de rodadas e épocas.
- Mesmo número de exemplos e split.
- Mesma avaliação de BSR e mesmo conjunto elegível.
- Nenhum ajuste de threshold usando as células de confirmação.

## 9. Hipóteses operacionais vinculadas

| Hipótese | Comparação principal | Evidência necessária |
|---|---|---|
| FedAvg degrada com mais comprometidos | FedAvg em 0/1/2/3 | aumento de BSR/CAD consistente |
| clipping contém scaling | scaling × clipping/FedAvg | redução de BSR sem CAD excessivo |
| constrain-and-scale é mais furtivo | distância por estratégia | menor distância e menor recall de detecção |
| robustos têm custo de utilidade em não-IID | alpha 0.1 × defesas | CAD/per-class recall/fairness |
| Krum depende de pressupostos | Krum/Multi-Krum × alpha/fração | seleção, BSR e utilidade instáveis |

## 10. Registro mínimo de cada run

Cada diretório deve conter:

- `config_resolved.yaml`;
- `summary.json`, incluindo bloco `environment` com versões e plataforma;
- `round_metrics.csv`;
- `client_metrics.csv`;
- `dataset_profile.json`;
- baseline quando aplicável.

Antes de agregar, conferir schema e completude. Não editar manualmente arquivos de resultado; corrigir a causa e reexecutar.

## 11. Extensões futuras

- dados públicos CIC-IDS2017 ou UNSW-NB15 com preparação auditada;
- adversário adaptativo declarado;
- participação parcial e dropout;
- reputação temporal;
- agregadores com validação servidor-side;
- análise de privacidade separada;
- integração opcional com plataformas externas após publicação/validação independente.
