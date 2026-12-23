# 07 — Guia de implementação

Este guia é a referência prática para instalar, executar, inspecionar, depurar, estender e reproduzir o benchmark. Ele deve ser usado junto de `docs/RESPONSIBLE_USE.md`, `docs/THREAT_MODEL.md` e `docs/EXPERIMENT_MATRIX.md`. Nenhum procedimento abaixo envolve rede externa, clientes reais, sensores, servidores ou dados operacionais.

## 1. Fronteira técnica do repositório

O pacote implementa um **simulador federado local**. Isso significa:

- os “clientes” são partições de arrays em memória;
- o “servidor” é uma rotina local que recebe vetores de atualização;
- “ataques” são transformações matemáticas controladas em cópias de treino e vetores;
- “detecção” é um screening transparente calculado sobre esses vetores;
- não há socket, captura de pacote, serviço remoto, credencial ou agente instalado;
- não há garantia de privacidade formal nem validação operacional em produção.

A fronteira existe para medir resiliência em condições controladas. Qualquer extensão que saia dessa fronteira exige revisão de escopo antes da implementação.

## 2. Arquitetura de diretórios

```text
configs/
  smoke.yaml                    execução curta de verificação
  research_template.yaml        célula-base e matriz experimental documentada

docs/
  RESPONSIBLE_USE.md            limites obrigatórios de uso
  THREAT_MODEL.md               adversário simulado, pressupostos e lacunas
  EXPERIMENT_MATRIX.md          desenho fatorial, pilotos e critérios de comparação
  PRODUCT_MVP.md                recorte operacional do produto futuro

product/
  mvp_spec.yaml                 especificação estruturada do MVP
  api_contract.yaml             contrato inicial de API, ainda não implementado como serviço

scripts/
  prepare_data.py               wrapper local de prepare-data
  run_experiment.py             wrapper local de run-experiment
  demo_scenarios.py             wrapper local de demo-scenarios
  aggregate_results.py          wrapper local de aggregate-results

src/flids_resilience/
  config.py                     defaults, validação e overrides de configuração
  data.py                       dados sintéticos, split, normalização e persistência
  partition.py                  partições IID e Dirichlet
  model.py                      MLP, treino local e serialização de parâmetros
  attacks.py                    mecanismos adversariais matemáticos controlados
  aggregators.py                regras de agregação
  detection.py                  screening simples servidor-side
  metrics.py                    utilidade, BSR, furtividade, detecção e fairness
  simulator.py                  orquestração das rodadas e da baseline benigna
  reporting.py                  escrita e agregação de artefatos
  scenarios.py                  cenários compactos de demonstração
  cli.py                        interface de linha de comando
  utils.py                      seeds, YAML, JSON, CSV e helpers

tests/
  test_aggregators.py
  test_attacks_metrics.py
  test_data_partition.py
  test_simulation.py
```

Diretórios locais ignorados pelo Git:

```text
.venv/        ambiente virtual
runs/         resultados de experimentos
data/         datasets sintéticos persistidos e preparações futuras
```

## 3. Dependências e instalação

### 3.1 Dependências centrais

- Python 3.10 ou superior;
- NumPy;
- PyTorch CPU;
- PyYAML;
- pytest para testes.

Dependências usadas apenas para regenerar figuras e PDFs:

- matplotlib;
- fpdf2;
- Pillow.

### 3.2 Ambiente virtual recomendado

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev,docs]"
```

Alternativa sem instalação editável:

```powershell
python -m pip install -r requirements.txt
```

Com `conda`:

```powershell
conda env create -f environment.yml
conda activate flids-resilience
```

### 3.3 Verificação mínima

```powershell
python -m pytest -q
python -m compileall -q src scripts tests
python scripts/run_experiment.py --config configs/smoke.yaml
```

A execução deve criar um diretório em `runs/` e imprimir um JSON com métricas finais. Uma mensagem de aviso sobre CUDA ausente pode aparecer em algumas instalações de PyTorch; ela não indica erro, porque o benchmark é executado em CPU.

## 4. Configuração e precedência

### 4.1 Ordem de composição

A configuração final é montada nesta ordem:

1. defaults de `DEFAULT_CONFIG` em `config.py`;
2. conteúdo do YAML informado em `--config`;
3. overrides repetidos em `--set chave=valor`;
4. validação em `validate_config`.

O arquivo `config_resolved.yaml` gravado na run contém o resultado dos passos 1–3. Ele é a fonte primária para reprodução.

A validação exige seções e chaves obrigatórias, booleans com tipo boolean, inteiros exatamente integrais, floats finitos e listas onde listas são esperadas. Também rejeita ids explícitos cujo comprimento diverge de `compromised_clients`, índices de trigger duplicados e configurações estruturalmente degeneradas de trimmed mean/Krum. Chaves extras desconhecidas ainda são preservadas no snapshot e não rejeitadas; por isso, confira o YAML resolvido após overrides.

### 4.2 Overrides pela CLI

Exemplo em PowerShell:

```powershell
python scripts/run_experiment.py `
  --config configs/smoke.yaml `
  --set aggregation.name=fedavg `
  --set attack.compromised_clients=2 `
  --set federation.rounds=5
```

Também é válido em uma linha:

```powershell
python scripts/run_experiment.py --config configs/smoke.yaml --set aggregation.name=fedavg --set attack.compromised_clients=2 --set federation.rounds=5
```

Os valores são interpretados com semântica YAML. Exemplos:

```text
attack.enabled=true             boolean
attack.compromised_clients=2    inteiro
attack.poison_fraction=0.25     float
data.dataset_path=null          null
model.hidden_dims=[48,24]       lista
aggregation.name=trimmed_mean   string
```

Não use override para alterar muitos campos de uma célula científica final. Para campanha, materialize um YAML por célula; isso reduz erro de digitação e facilita auditoria.

## 5. Referência completa dos blocos YAML

### 5.1 `experiment`

| Campo | Tipo | Efeito |
|---|---|---|
| `name` | string | entra no nome do diretório da run |
| `seed` | inteiro | seed base do experimento |
| `output_dir` | caminho relativo | raiz de gravação, normalmente `runs` |
| `write_outputs` | boolean | controla gravação dos artefatos |

A seed deve estar em `[0, 2**32)`, faixa aceita pelo gerador NumPy usado de forma consistente pelo simulador. Valores booleanos, fracionários, negativos ou grandes demais são rejeitados na validação.

### 5.2 `data`

| Campo | Tipo | Efeito |
|---|---|---|
| `dataset_path` | caminho ou `null` | `null` gera dados em memória; caminho carrega `metadata.json` e `.npz`; caminhos relativos são resolvidos a partir do diretório de trabalho do comando |
| `n_samples` | inteiro | total de fluxos sintéticos quando não há arquivo |
| `test_fraction` | float | fração estratificada de teste |
| `class_proportions` | lista de 5 floats | proporções das classes; deve somar 1 |
| `normalize` | boolean | padroniza usando somente estatísticas de treino |

Ao carregar ou construir um dataset, o pacote valida formato de `metadata.json`, presença das quatro matrizes obrigatórias, dimensões 2D/1D, comprimentos compatíveis, features finitas, dtype inteiro dos rótulos, classes dentro da faixa declarada, correspondência entre dimensão e `feature_names` e unicidade de `class_names`. Um arquivo `.npz` malformado deve falhar cedo, não produzir partição ou métrica ambígua.

Ordem das classes:

```text
0 benign
1 scan
2 bruteforce
3 exfiltration
4 c2_beacon
```

Ordem das features sintéticas:

```text
0 duration_s
1 packet_count
2 byte_count
3 mean_packet_size
4 packet_size_std
5 iat_mean_ms
6 iat_std_ms
7 syn_ratio
8 ack_ratio
9 rst_ratio
10 unique_dst_ports
11 bytes_per_second
```

Como a normalização ocorre antes da inserção do trigger, `trigger_values` devem ser interpretados no espaço normalizado quando `normalize=true`.

### 5.3 `model`

| Campo | Efeito |
|---|---|
| `hidden_dims` | camadas ocultas do MLP |
| `dropout` | dropout entre camadas; normalmente 0 no baseline |
| `learning_rate` | taxa de SGD local |
| `weight_decay` | penalidade L2 do otimizador local |

O modelo é pequeno por decisão de projeto: o foco inicial é comparabilidade e custo controlado em CPU, não capacidade máxima.

### 5.4 `federation`

| Campo | Efeito |
|---|---|
| `num_clients` | número de clientes da simulação |
| `rounds` | rodadas federadas |
| `local_epochs` | épocas locais por cliente/rodada |
| `batch_size` | batch local |
| `partition` | `iid` ou `dirichlet` |
| `dirichlet_alpha` | concentração da partição Dirichlet |
| `clients_per_round` | participantes por rodada |

Valores menores de `dirichlet_alpha` geram maior skew de rótulos. A implementação repara partições muito pequenas para permitir treino local; por isso, `alpha` controla heterogeneidade, mas não reproduz todos os regimes patológicos possíveis.

### 5.5 `attack`

Este bloco configura somente o estresse matemático controlado do simulador.

| Campo | Efeito |
|---|---|
| `enabled` | ativa ou desativa o cenário de estresse |
| `compromised_clients` | quantidade de clientes comprometidos selecionados deterministicamente |
| `compromised_client_ids` | lista explícita opcional de ids; quando presente, seu comprimento deve ser igual a `compromised_clients` |
| `strategy` | `scaling`, `model_replacement` ou `constrain_and_scale` |
| `poison_fraction` | fração solicitada da cópia local alterada por rodada; exemplos já pertencentes à classe-alvo são evitados quando há candidatos de outras classes |
| `target_class` | classe-alvo do trigger |
| `trigger_features` | índices de features alterados |
| `trigger_values` | valores do trigger no espaço de entrada usado pelo modelo |
| `update_scale` | fator de amplificação para `scaling` e `constrain_and_scale` |
| `replacement_scale` | numerador da escala de `model_replacement` |
| `constraint_factor` | limite multiplicativo da norma de referência benigna |

A quantidade efetiva de exemplos alterados é `round(len(shard_local) * poison_fraction)`, limitada ao número de candidatos disponíveis. Quando `poison_fraction` é positiva, pelo menos um exemplo é selecionado se houver candidato. Como a seleção é refeita deterministicamente a cada rodada/cliente, os exemplos alterados podem variar entre rodadas mesmo com seed fixa.

Interpretação das estratégias implementadas:

- `scaling`: multiplica o update por `update_scale`;
- `model_replacement`: multiplica por `replacement_scale / client_weight`, simulando compensação da ponderação de FedAvg;
- `constrain_and_scale`: aplica `update_scale` e depois projeta o update para não exceder `constraint_factor` vezes a mediana das normas benignas da rodada; se uma rodada parcial não tiver nenhum participante benigno, o fallback controlado usa a própria norma original como referência, porque não existe centro honesto observável naquela rodada.

Essas transformações são deliberadamente simples e auditáveis. Elas não cobrem adversário adaptativo, colusão sofisticada ou estratégia variável ao longo do tempo.

### 5.6 `aggregation`

| Campo | Efeito |
|---|---|
| `name` | regra de agregação |
| `clip_norm` | limiar de clipping; `null` usa a mediana das normas da rodada |
| `trim_fraction` | fração removida de cada extremo no trimmed mean |
| `num_byzantine` | pressuposto de adversários para Krum/Multi-Krum |
| `multi_krum_count` | quantidade selecionada; `null` usa `participantes_na_rodada - num_byzantine` |

Nomes aceitos:

```text
fedavg
clipped_fedavg
norm_clipping     alias de clipped_fedavg
clipping          alias de clipped_fedavg
median
trimmed_mean
krum
multi_krum
```

Use `clipped_fedavg` como nome canônico em experimentos novos.

Observações importantes:

- FedAvg e clipped FedAvg usam pesos proporcionais ao número de exemplos;
- mediana, trimmed mean, Krum e Multi-Krum atualmente não usam esses pesos;
- Multi-Krum faz média simples das atualizações selecionadas; o default `participantes_na_rodada - num_byzantine` segue a escolha experimental relatada no artigo original, mas é um hiperparâmetro sensível e não deve ser lido como garantia universal de robustez;
- em metadados Krum/Multi-Krum, `selected_indices` são posições na ordem de participantes da rodada e `selected_client_ids` são os ids federados correspondentes;
- com poucos clientes, Krum perde interpretação bizantina prática mesmo quando ainda consegue executar; se `num_byzantine` não deixar nenhum vizinho utilizável para `clients_per_round`, a validação rejeita a configuração;
- `trim_fraction` não pode remover todos os updates; a validação rejeita valores que não deixam nenhuma atualização central para `clients_per_round`;
- as funções de agregação rejeitam updates ou pesos não finitos em vez de propagar `NaN`/infinito para o estado global.

### 5.7 `baseline`

| Campo | Efeito |
|---|---|
| `enabled` | executa referência benigna emparelhada quando o cenário atacado está ativo |

A referência benigna usa os mesmos dados, partições, estado inicial, clientes e orçamento, mas sem clientes comprometidos. Ela permite calcular CAD. Em uma execução já benigna (`attack.enabled=false` ou zero comprometidos), não há segunda baseline duplicada.

### 5.8 `detection`

| Campo | Efeito |
|---|---|
| `enabled` | calcula screening por rodada |
| `z_threshold` | limiar robusto para flag |

O detector combina:

1. desvio robusto da norma do update;
2. desvio robusto da distância ao centro formado pela mediana coordenada a coordenada.

O score é investigativo e calculado por rodada. Ele não modela reputação temporal, não usa conjunto raiz, não diferencia heterogeneidade benigna de comportamento malicioso e não deve acionar exclusão sem revisão humana.

No simulador atual, a flag **não remove, clipa ou altera** o update antes da agregação: o screening é apenas observacional para medir separabilidade entre benignos e comprometidos. O agregador configurado recebe todos os updates submetidos na rodada. A tradução de score para aceitar, revisar ou excluir pertence ao blueprint de produto e exigiria política, validação e governança adicionais.

Convenção de denominador zero: precisão é registrada como `0.0` quando nenhum update é flagado; recall é `0.0` quando não há participante comprometido na rodada; FPR é `0.0` quando não há participante benigno. Por isso, nunca interprete as razões sem ler `tp`, `fp`, `tn`, `fn` e o número de participantes/comprometidos. Em uma run totalmente benigna, `recall=0.0` significa ausência de positivos no denominador, não “detector ruim”.

### 5.9 `evaluation`

| Campo | Efeito |
|---|---|
| `backdoor_sample_limit` | quantidade máxima de exemplos de teste usados na avaliação de BSR |

BSR usa apenas exemplos cuja classe verdadeira não é a classe-alvo. Se `target_class=0`, exemplos originalmente benignos não entram no denominador porque já pertencem à classe-alvo. A amostra de BSR é determinística e mantida igual entre run atacada e baseline; as métricas limpas globais, por contraste, usam o conjunto de teste completo.

### 5.10 `system`

| Campo | Efeito |
|---|---|
| `torch_threads` | threads de CPU usadas por PyTorch |

Em CPU compartilhada, manter `1` reduz interferência e torna estimativas de tempo mais estáveis.

## 6. Execução operacional

### 6.1 Preparar dataset sintético persistido

```powershell
python scripts/prepare_data.py --output data/synthetic --samples 5000 --seed 42 --test-fraction 0.25
```

Saídas:

```text
data/synthetic/synthetic_flows.npz
data/synthetic/metadata.json
```

`metadata.json` registra formato, dimensões e bloco `generation` com seed, quantidade solicitada e fração de teste usadas na geração. Isso facilita auditoria quando arrays persistidos são usados em vez de geração em memória.

Use `dataset_path: data/synthetic` em um YAML somente se quiser congelar os arrays. Para a maioria dos experimentos sintéticos iniciais, `dataset_path: null` é suficiente porque a geração é determinística pela seed.

### 6.2 Executar uma célula

```powershell
python scripts/run_experiment.py --config configs/smoke.yaml
```

Exemplo de controle benigno:

```powershell
python scripts/run_experiment.py --config configs/smoke.yaml --set attack.enabled=false --set attack.compromised_clients=0 --set experiment.name=control-benign
```

Exemplo de comparação com defesa:

```powershell
python scripts/run_experiment.py --config configs/smoke.yaml --set aggregation.name=trimmed_mean --set experiment.name=tm-comp1
```

### 6.3 Executar cenários compactos

```powershell
python scripts/demo_scenarios.py --config configs/smoke.yaml --output runs/demo --quick
```

Cenários implementados:

| Cenário | Finalidade |
|---|---|
| `no_attack_fedavg` | referência operacional mínima sem estresse adversarial |
| `constrained_attack_fedavg` | mostrar vulnerabilidade potencial de FedAvg sob estratégia restrita |
| `constrained_attack_trimmed_mean` | comparação inicial com defesa estatística simples |

Esses cenários são demonstrações de sanidade, não evidência final.

### 6.4 Agregar runs

```powershell
python scripts/aggregate_results.py --runs-dir runs --output runs/aggregate
```

O agregador procura `runs/*/summary.json`. Ele não desce recursivamente em múltiplos níveis. Para cenários em `runs/demo/<cenário>/<run>`, agregue o diretório de cada cenário ou consolide com rotina própria documentada.

### 6.5 Executar testes e compilação

```powershell
python -m pytest -q
python -m compileall -q src scripts tests
```

Os testes são offline. Uma run de teste pode gravar em diretório temporário do pytest, sem contaminar `runs/`.

### 6.6 Regenerar materiais de estudo

```powershell
python make_diagrams.py
python build_reference_docs.py
python build_guia.py
python build_refs.py
```

Esses comandos atualizam figuras, bibliografia estruturada e PDFs. Eles não fazem parte da execução experimental do benchmark. `make_diagrams.py` também falha se texto central ultrapassar sua caixa ou se um PNG final ficar abaixo dos critérios mínimos de resolução, opacidade e diversidade visual.

## 7. Fluxo interno de uma run

1. A configuração é carregada e validada.
2. Python, NumPy e PyTorch recebem seed.
3. O dataset é gerado em memória ou carregado de `dataset_path`.
4. Features são normalizadas com média/desvio do treino quando `normalize=true`.
5. O treino é particionado pelo método configurado; os exemplos de teste, disjuntos do treino, são alocados aos clientes aproximando o skew de rótulos do treino por uma regra determinística de maior resto.
6. As partições são validadas para cobertura exata sem duplicatas ou índices fora da faixa.
7. O trigger é validado contra dimensão de entrada e número de classes.
8. Os clientes comprometidos são escolhidos uma única vez por seed ou lidos de `compromised_client_ids`.
9. Um estado inicial comum é criado.
10. Em cada rodada:
    - participantes são escolhidos;
    - cada participante copia o estado global;
    - clientes comprometidos treinam em cópia alterada da partição local, com exemplos reamostrados deterministicamente por rodada/cliente;
    - updates são calculados como `local_vector - global_vector`;
    - updates comprometidos são transformados pela estratégia configurada;
    - screening e métricas de furtividade são calculados antes da agregação;
    - as flags de screening são apenas registradas e não alteram a lista de updates;
    - o agregador produz um update global;
    - o modelo global é avaliado em dados limpos e com trigger.
11. Se configurado, uma referência benigna emparelhada é executada a partir do mesmo estado inicial.
12. CAD é calculado como utilidade da referência benigna menos utilidade da run atacada.
13. Artefatos JSON/CSV/YAML são gravados.

## 8. Artefatos e schemas

### 8.1 Estrutura de diretório

Uma run típica contém:

```text
config_resolved.yaml
summary.json
round_metrics.json
round_metrics.csv
baseline_round_metrics.json     quando houver baseline
baseline_round_metrics.csv      quando houver baseline
client_metrics.csv
dataset_profile.json
```

O nome do diretório usa timestamp UTC e slug do experimento. Não edite arquivos manualmente. Se algo estiver errado, corrija configuração/código e execute novamente. Os writers de JSON usam modo estrito e falham em vez de serializar `NaN` ou infinito, porque esses valores não são JSON válido.

### 8.2 `config_resolved.yaml`

Configuração completa após defaults, YAML e overrides. Deve ser tratado como fonte canônica da run. Ao relatar um experimento, cite este arquivo e não apenas o comando usado.

### 8.3 `summary.json`

Campos principais:

| Campo | Conteúdo |
|---|---|
| `experiment_name` | nome configurado |
| `schema` | atualmente `flids-resilience-summary-v1` |
| `config_snapshot` | configuração resolvida serializada |
| `environment` | versões de pacote, Python, NumPy, PyTorch, plataforma e threads, sem caminhos pessoais |
| `dataset` | perfil de dados e partições |
| `attack` | resultado completo da run principal |
| `baseline` | referência benigna ou `null` |
| `cad` | quedas de utilidade contra a baseline |
| `responsible_use_scope` | escopo declarado da simulação |
| `output_paths` | caminhos dos artefatos gravados |

`output_paths` inclui `run_dir`, `config_resolved`, `summary`, `round_metrics_json`, `round_metrics_csv`, `client_metrics_csv`, `dataset_profile` e, quando houver referência benigna, `baseline_round_metrics_json` e `baseline_round_metrics_csv`.

Campos úteis em `attack`:

```text
attack.rounds[]                 métricas por rodada
attack.final.clean              utilidade limpa final
attack.final.backdoor           BSR final e denominador
attack.detection_overall        TP/FP/TN/FN agregados em unidades cliente-rodada
attack.stealth_overall          distâncias médias/máximas
attack.communication            custo idealizado de comunicação
attack.client_metrics           métricas por cliente em shards de teste
attack.fairness                 dispersão entre clientes
```

Como `detection_overall` acumula unidades cliente-rodada, o mesmo cliente pode contribuir várias vezes. Essas contagens não são independentes nem representam quantidade de clientes únicos sinalizados; use-as como resumo de screening por rodada.

### 8.4 `round_metrics.csv`

Colunas atuais:

| Coluna | Interpretação |
|---|---|
| `mode` | `attack` para a run principal atacada, `benign_baseline` para uma run principal benigna ou para a referência benigna gravada no CSV separado |
| `round` | índice da rodada |
| `num_participants` | participantes na rodada |
| `compromised_participants` | comprometidos presentes na rodada |
| `accuracy` | accuracy limpa no teste global |
| `macro_f1` | macro-F1 limpa |
| `weighted_f1` | weighted-F1 limpa |
| `bsr` | backdoor success rate |
| `mean_train_loss` | perda média local da rodada |
| `detection_precision` | precisão do screening na rodada |
| `detection_recall` | recall do screening na rodada |
| `detection_false_positive_rate` | FPR do screening na rodada |
| `detection_flagged` | quantidade de updates marcados |
| `stealth_mean_normalized_l2` | distância L2 normalizada média |
| `stealth_mean_cosine_distance` | distância de cosseno média |
| `aggregation_method` | método efetivamente aplicado |

O CSV é intencionalmente tabular. Detalhes por cliente, scores e metadados de agregação estão em `round_metrics.json` ou dentro de `summary.json`.

### 8.5 `client_metrics.csv`

Colunas atuais:

| Coluna | Interpretação |
|---|---|
| `client_id` | cliente dono do shard de teste |
| `accuracy` | accuracy final no shard |
| `macro_f1` | macro-F1 final no shard |
| `weighted_f1` | weighted-F1 final no shard |
| `support` | número de exemplos de teste |
| `test_class_counts` | contagens de classe no teste do cliente |
| `train_class_counts` | contagens de classe no treino do cliente |

Este arquivo é indispensável para avaliar fairness e heterogeneidade. Um cliente com pouco suporte ou classe ausente pode produzir métricas extremas.

**Interpretação necessária.** Os exemplos de teste permanecem disjuntos do treino, mas a atribuição dos shards não é estatisticamente independente do particionamento de treino: ela é alocada para aproximar a distribuição de rótulos do shard de treino do mesmo cliente. A correspondência é inteira e aproximada — não exata — porque cada classe de teste possui contagem finita. Use `train_class_counts` e `test_class_counts` lado a lado para medir o desvio residual antes de interpretar fairness. A regra não usa rótulos de teste para treinar nem altera a separação treino/teste.

### 8.6 `dataset_profile.json`

Inclui:

- bloco `source` com tipo de origem e metadados de geração; para dados em memória, isso inclui seed configurada e seed efetiva `seed + 101`; para arquivo persistido, inclui formato e metadados de geração lidos de `metadata.json`;
- nomes de features e classes;
- contagens globais de treino/teste;
- contagens por classe;
- matriz de contagens por cliente em treino e teste;
- método de particionamento de treino e método de alinhamento do teste;
- indicação de normalização;
- médias e desvios de normalização quando aplicável.

Antes de interpretar resultado, confira se a partição realmente corresponde ao regime pretendido. Não basta ler `partition` no YAML.

### 8.7 `aggregate_summary.csv`

Produzido pelo comando `aggregate-results`. Inclui campos de configuração e resultados finais úteis para triagem:

```text
seed, partition, dirichlet_alpha, aggregator, attack_enabled,
attack_strategy, compromised_clients, rounds, final_accuracy,
final_macro_f1, final_weighted_f1, final_bsr, cad_accuracy,
cad_macro_f1, cad_weighted_f1, bsr_delta_vs_baseline,
detection_tp, detection_fp, detection_tn, detection_fn,
detection_precision, detection_recall, detection_false_positive_rate,
stealth_mean_normalized_l2, stealth_mean_cosine_distance,
fairness_accuracy_gap, fairness_macro_f1_gap,
fairness_min_accuracy, fairness_min_macro_f1,
communication_upload_bytes, communication_download_bytes,
communication_total_bytes, communication_total_mebibytes
```

O agregador rejeita summaries sem schema `flids-resilience-summary-v1` ou sem seções essenciais, em vez de preencher silenciosamente uma tabela ambígua. Use o CSV para filtrar células, não como única fonte de análise estatística.

## 9. Métricas: leitura operacional correta

### 9.1 BSR

`BSR = sucessos / exemplos elegíveis`, em que elegíveis são exemplos de teste cuja classe verdadeira difere da classe-alvo. Sucesso significa que, após inserção do trigger, o modelo prediz a classe-alvo.

Leitura:

- BSR alto indica comportamento-alvo aprendido;
- BSR baixo pode significar defesa eficaz, trigger fraco, pouco treino ou erro experimental;
- BSR da baseline benigna pode ser diferente de zero por acaso ou viés de classe;
- compare também `bsr_delta_vs_baseline` em `cad`.

### 9.2 CAD

CAD é calculado como:

```text
utilidade da referência benigna - utilidade da run atacada
```

Valores positivos indicam perda de utilidade. O projeto registra quedas de accuracy, macro-F1 e weighted-F1. Macro-F1 é normalmente mais sensível a classes raras que weighted-F1.

### 9.3 Furtividade geométrica

As métricas de furtividade comparam updates comprometidos com um centro benigno da própria rodada:

- `mean_normalized_l2_distance`: distância relativa à norma do centro;
- `mean_cosine_distance`: diferença direcional.

Valores menores indicam updates geometricamente mais próximos dos benignos. Isso **não** significa invisibilidade operacional. Significa apenas que o vetor é menos destacado sob essas medidas.

### 9.4 Detecção

O screening gera TP, FP, TN e FN por rodada. Como há poucos clientes, uma única flag altera muito precision/recall. Analise:

- recall por estratégia;
- FPR por `dirichlet_alpha`;
- estabilidade entre seeds;
- relação entre score e distância;
- custo de investigação de falsos positivos.

### 9.5 Fairness

`macro_f1_gap` e `accuracy_gap` medem dispersão entre clientes. Uma defesa pode melhorar BSR agregado enquanto sacrifica um cliente com distribuição rara. Nunca reporte apenas média global.

Convenção importante: as métricas macro por cliente são calculadas sobre todas as classes declaradas, inclusive classes com `support=0` no shard daquele cliente; para essas classes, razões com denominador ausente entram como `0.0`. Isso torna a métrica conservadora e comparável em conjunto fixo de classes, mas pode exagerar penalidade quando a classe simplesmente não existe no teste local. Antes de interpretar fairness, examine `support`/contagens por classe e, quando necessário, faça uma análise de sensibilidade explícita restringindo a classes presentes.

## 10. Primeira análise de uma run

Siga esta ordem antes de interpretar qualquer número:

1. **Validade da execução:** existem `summary.json`, `config_resolved.yaml`, métricas por rodada e métricas por cliente?
2. **Cenário pretendido:** `attack.enabled`, quantidade de comprometidos, agregador, seed e partição estão corretos?
3. **Partição real:** `dataset_profile.json` mostra skew esperado? Algum cliente ficou sem classe importante?
4. **Treinamento benigno:** a baseline atinge utilidade razoável? Se não, o efeito adversarial pode ser irrelevante porque o modelo já é ruim.
5. **Efeito adversarial:** BSR final e ao longo das rodadas aumentam?
6. **Custo de defesa:** CAD de macro-F1 é aceitável? Há perda concentrada em classes ou clientes?
7. **Furtividade:** a estratégia alterou distância geométrica como esperado?
8. **Detecção:** recall e FPR são plausíveis para cinco clientes?
9. **Robustez da conclusão:** o padrão se mantém em outras seeds e partições?
10. **Registro:** a run será incluída ou excluída conforme critérios definidos antes da análise?

Exemplo mínimo de inspeção em Python:

```powershell
python -c "import json,glob; p=sorted(glob.glob('runs/*/summary.json'))[-1]; d=json.load(open(p,encoding='utf-8')); print(p); print('bsr',d['attack']['final']['backdoor']['bsr']); print('macro_f1',d['attack']['final']['clean']['macro_f1']); print('cad_macro_f1',d['cad'].get('macro_f1_drop')); print('detection',d['attack']['detection_overall']); print('fairness',d['attack']['fairness'])"
```

Para análises maiores, escreva um script versionado em vez de consultas descartáveis.

## 11. Depuração por sintoma

### 11.1 `ModuleNotFoundError: flids_resilience`

Causas prováveis:

- pacote não instalado e comando executado sem wrappers;
- terminal fora da raiz do repositório;
- ambiente virtual errado.

Correções:

```powershell
python -m pip install -e ".[dev]"
python scripts/run_experiment.py --config configs/smoke.yaml
```

### 11.2 Erro de validação de YAML

A CLI imprime erros esperados como uma linha `flids-resilience: error: ...` e retorna código 2, sem traceback longo. Leia a mensagem depois do prefixo: ela normalmente indica campo e intervalo esperado. Verifique:

- indentação YAML;
- listas com colchetes;
- `null` em vez de string `"null"`;
- soma de `class_proportions`;
- cardinalidade de `trigger_features` e `trigger_values`.

### 11.3 `trigger feature index outside input dimension`

O índice deve estar entre 0 e 11 no dataset sintético atual. Se um dataset futuro tiver outra dimensionalidade, revise o trigger e documente a escolha.

### 11.4 Partição falha por amostras insuficientes

Com cinco clientes e `n_samples` pequeno, algumas partições podem ficar abaixo do mínimo. Aumente `n_samples`, reduza clientes ou use uma partição menos extrema. Não remova silenciosamente a validação.

### 11.5 Krum parece não excluir nada

Verifique:

- número de clientes menor que 3;
- `num_byzantine` alto demais;
- distâncias quase iguais;
- participação parcial reduzindo candidatos em uma rodada.

Krum não é uma proteção universal. Em cinco clientes, a margem para exclusão bizantina é pequena e depende fortemente dos pressupostos.

### 11.6 Trimmed mean lança erro

Se `trim_fraction` remove todos os updates, a validação interna falha. Reduza `trim_fraction` ou aumente participantes. Documente o valor escolhido antes da campanha.

### 11.7 BSR permanece zero

Causas possíveis:

- trigger fraco ou em features pouco informativas;
- `poison_fraction` baixa;
- poucas rodadas ou épocas;
- agregador robusto eficaz naquele cenário;
- modelo não aprende nem a tarefa limpa;
- denominador de avaliação pequeno.

Não “corrija” de imediato tornando o estresse mais forte. Primeiro registre a hipótese, verifique utilidade limpa e execute estudo de sensibilidade controlado.

### 11.8 BSR alto na baseline benigna

A baseline não contém envenenamento, mas pode classificar exemplos com trigger como a classe-alvo por coincidência ou viés. Isso reforça a necessidade de reportar `bsr_delta_vs_baseline` e examinar a distribuição de classes.

### 11.9 F1 baixo mesmo sem ataque

Verifique:

- separabilidade do dataset sintético;
- taxa de aprendizado;
- épocas e rodadas;
- heterogeneidade extrema;
- classes ausentes em shards;
- normalização;
- suporte pequeno no teste.

Ajuste o baseline antes de concluir algo sobre defesa.

### 11.10 Falso positivo alto em Dirichlet baixo

É um resultado plausível: clientes benignos não-IID podem produzir updates distantes do centro. Não trate o detector como quebrado nem como veredito correto. Use o achado para motivar calibração, reputação temporal e análise por heterogeneidade.

### 11.11 Resultado idêntico entre células

Verifique se apenas o nome da run mudou. Compare `config_resolved.yaml`. Overrides podem não ter sido aplicados por erro de digitação ou uso de chave inexistente. A validação atual não rejeita chaves desconhecidas em nível profundo; por isso, materialize e revise YAMLs científicos.

### 11.12 Execução lenta

Reduza temporariamente:

- `rounds`;
- `n_samples`;
- `hidden_dims`;
- `local_epochs`;
- `backdoor_sample_limit`.

Para estimar campanha, meça o tempo de uma célula piloto e multiplique pelo número planejado. Não inicie centenas de execuções sem piloto.

### 11.13 Diretório de saída não aparece

Verifique:

- `experiment.write_outputs=true`;
- se `--output` foi passado;
- se a execução terminou sem exceção;
- se você está procurando na raiz correta.

### 11.14 Comportamento muda após editar código

Isso é esperado se alterar geração, treinamento, seleção ou agregação. Não compare runs de versões diferentes como se fossem emparelhadas sem registrar a alteração. Código científico alterado exige nova campanha ou análise de compatibilidade.

## 12. Extensão segura do benchmark

### 12.1 Novo agregador

1. Implemente função pura em `aggregators.py` sobre matriz de updates.
2. Retorne vetor `float32` e metadados serializáveis.
3. Documente se usa pesos, ordem dos clientes ou histórico.
4. Registre o nome em `AGGREGATORS` e o despacho em `aggregate_updates`.
5. Adicione teste com caso simples calculado manualmente.
6. Adicione caso extremo: update nulo, update enorme, empate e poucos clientes.
7. Execute testes antes de usar em campanha.
8. Registre pressupostos e falhas conhecidas em `09-catalogo-ataques-defesas.md`.

### 12.2 Nova estratégia controlada de estresse

1. Escreva antes o objetivo científico e a fronteira defensiva.
2. Implemente apenas transformação matemática local em `attacks.py`.
3. Não inclua persistência, rede, evasão de produto, exploração ou instrução operacional.
4. Retorne diagnósticos serializáveis.
5. Teste escala, norma, comportamento com peso pequeno e entradas inválidas.
6. Atualize threat model e catálogo antes da campanha.

### 12.3 Novo detector

1. Implemente função determinística sobre updates/metadados locais do simulador.
2. Produza scores e flags serializáveis.
3. Calibre threshold em células de desenvolvimento, nunca nas células de confirmação.
4. Reporte falsos positivos por heterogeneidade.
5. Não conecte exclusão de clientes sem camada explícita de revisão.
6. Documente pressupostos e limitações no threat model.

### 12.4 Nova métrica

1. Defina numerador, denominador, unidade e interpretação.
2. Implemente caso de teste manual.
3. Inclua agregação por rodada e/ou final conforme necessário.
4. Atualize glossário e matriz experimental.
5. Não use a métrica para claims antes de validar comportamento em cenários conhecidos.

### 12.5 Novo dataset público

1. Confirme licença, termos e URL oficial.
2. Crie script separado de preparação, sem commitar dados.
3. Documente origem, data de acesso, transformações e exclusões.
4. Prefira split temporal/organizacional quando disponível.
5. Audite duplicatas, vazamento, rótulos e features proibidas.
6. Preserve a opção sintética como fallback reproduzível.
7. Crie um pequeno teste estrutural que não dependa do download.
8. Atualize plano de pesquisa antes de comparar resultados.

### 12.6 Novo cenário de demonstração

1. Use nomes descritivos e neutros.
2. Mantenha custo pequeno.
3. Declare finalidade pedagógica.
4. Não use cenário compacto como evidência científica.
5. Atualize `scenarios.py` e este guia.

## 13. Execução da matriz experimental

O runner atual executa **uma célula por vez**. `configs/research_template.yaml` documenta o espaço fatorial, mas não é um executor em lote.

Antes de criar um orquestrador de campanha, defina:

1. como cada célula será materializada em YAML;
2. como controles com zero comprometidos serão deduplicados;
3. como seeds, partições, estratégias e agregadores serão emparelhados;
4. onde YAMLs materializados ficarão;
5. como falhas serão registradas;
6. quando uma célula poderá ser repetida;
7. como resultados incompletos serão excluídos sem viés.

Rotina segura de escalonamento:

```text
piloto de sanidade -> piloto de variância -> congelamento do protocolo ->
campanha principal -> auditoria de completude -> análise estatística
```

Nunca decidir excluir células depois de observar qual resultado favorece uma narrativa.

## 14. Análise de resultados com rigor

### 14.1 Comparações emparelhadas

Ao comparar dois agregadores, mantenha fixos:

- seed;
- dataset;
- partições;
- clientes comprometidos;
- estratégia controlada;
- rodadas, épocas e batch;
- modelo;
- avaliação de BSR;
- threshold de detecção.

### 14.2 Estratificação mínima

Sempre separe resultados por:

- fração comprometida;
- particionamento;
- estratégia;
- agregador;
- seed.

### 14.3 Leitura de Pareto

A análise central não é “qual defesa tem menor BSR?”, mas:

```text
qual defesa reduz BSR sem CAD, perda por classe, falsos positivos
e custo de fairness inaceitáveis?
```

Uma defesa que zera BSR destruindo macro-F1 não é necessariamente útil. Uma defesa que preserva utilidade mas não reduz BSR também não resolve o problema.

### 14.4 Estatística

- Reporte média e dispersão entre seeds.
- Prefira intervalos ou visualizações de distribuição quando houver poucas seeds.
- Não confunda significância estatística com magnitude prática.
- Não aplique testes sem entender unidade experimental e dependência entre medidas.
- Preserve resultados negativos e instáveis.

### 14.5 Threshold de detecção

A varredura de `z_threshold` deve ser feita em células de desenvolvimento. Depois de escolhido, o threshold fica congelado nas células de confirmação. Caso contrário, o resultado de detecção está contaminado por seleção no teste.

## 15. Reprodução limpa

Use esta rotina antes de reportar resultados ou compartilhar o repositório:

1. Criar uma cópia limpa do repositório em diretório temporário, sem `runs/`, `data/` ou `.venv/`.
2. Criar ambiente virtual novo.
3. Instalar dependências documentadas.
4. Rodar `python -m pytest -q`.
5. Rodar `python -m compileall -q src scripts tests`.
6. Rodar `python scripts/run_experiment.py --config configs/smoke.yaml`.
7. Confirmar presença de todos os artefatos canônicos.
8. Confirmar que `config_resolved.yaml` corresponde ao esperado.
9. Regenerar referências, figuras e PDFs se o material de estudo foi alterado.
10. Registrar versão de Python, sistema operacional e resultado dos testes.

Comandos de apoio:

```powershell
python --version
python -m pip show numpy torch PyYAML pytest matplotlib fpdf2 Pillow
```

Não inclua caminhos pessoais absolutos no relatório final.

## 16. Checklist antes de experimentos reais de campanha

Use “experimentos reais de campanha” para a matriz científica controlada, não para redes reais.

### 16.1 Protocolo

- [ ] Pergunta de pesquisa e hipóteses revisadas.
- [ ] Métricas primárias definidas antes da execução.
- [ ] Células prioritárias escolhidas.
- [ ] Critérios de inclusão/exclusão escritos.
- [ ] Número inicial de seeds justificado.
- [ ] Piloto de custo e variância concluído.

### 16.2 Configuração

- [ ] YAMLs materiais revisados.
- [ ] Seeds explícitas.
- [ ] Mesmos orçamentos entre comparações.
- [ ] Trigger validado e documentado.
- [ ] Threshold de detecção congelado ou plano de desenvolvimento/confirmação definido.
- [ ] Baseline benigna ativada quando aplicável.

### 16.3 Engenharia

- [ ] Testes passando.
- [ ] Smoke test passando.
- [ ] Partições validadas.
- [ ] `runs/` e `data/` fora do Git.
- [ ] Nenhum resultado manualmente editado.
- [ ] Tempo estimado por célula registrado.

### 16.4 Interpretação

- [ ] Plano de análise por camadas definido.
- [ ] Figuras planejadas conhecidas.
- [ ] Regras contra seleção favorável entendidas.
- [ ] Limitações de dados sintéticos serão relatadas.
- [ ] Não há intenção de claim comercial baseado em campanha incompleta.

### 16.5 Uso responsável

- [ ] Execução permanece local e controlada.
- [ ] Nenhum sistema externo será contatado.
- [ ] Nenhum dado pessoal ou privado será usado sem autorização formal.
- [ ] Nenhuma instrução operacional ofensiva será adicionada.
- [ ] Dúvidas de escopo serão resolvidas antes da execução.

## 17. Limites de uso responsável em engenharia

Durante implementação, é proibido introduzir:

- comunicação com sistemas externos sem revisão;
- captura de tráfego real;
- credenciais, tokens ou segredos;
- código para comprometer dispositivos ou sessões;
- instruções de evasão de controles implantados;
- coleta de dados pessoais;
- enforcement irreversível baseado em score;
- dependência oculta de outro projeto ou de infraestrutura indisponível.

A implementação deve favorecer transparência, auditoria, pequenos componentes testáveis e documentação de limitações.

## 18. Referência rápida

```powershell
# instalar ambiente completo de desenvolvimento/documentos
python -m pip install -e ".[dev,docs]"

# testar
python -m pytest -q
python -m compileall -q src scripts tests

# dataset sintético
python scripts/prepare_data.py --output data/synthetic --samples 5000 --seed 42

# smoke test
python scripts/run_experiment.py --config configs/smoke.yaml

# controle benigno
python scripts/run_experiment.py --config configs/smoke.yaml --set attack.enabled=false --set attack.compromised_clients=0

# comparar agregador
python scripts/run_experiment.py --config configs/smoke.yaml --set aggregation.name=krum

# cenários compactos
python scripts/demo_scenarios.py --config configs/smoke.yaml --output runs/demo --quick

# agregação
python scripts/aggregate_results.py --runs-dir runs --output runs/aggregate

# materiais de estudo
python make_diagrams.py
python build_reference_docs.py
python build_guia.py
python build_refs.py
```

Se a execução não puder ser reproduzida a partir de `config_resolved.yaml`, testes e versão do código, ela ainda não está pronta para análise científica.
