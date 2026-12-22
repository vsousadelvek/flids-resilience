# 07 — Guia de implementação

## 1. Visão da arquitetura

O pacote Python está em `src/flids_resilience/` e é deliberadamente local, pequeno e testável:

```text
config.py        valores padrão, YAML e validação
data.py          dataset sintético, split, normalização e persistência
partition.py     partições IID e Dirichlet
model.py         MLP PyTorch, treino local e vetorização de parâmetros
attacks.py       trigger, envenenamento controlado e manipulação de updates
aggregators.py   FedAvg, clipping, mediana, trimmed mean, Krum e Multi-Krum
detection.py     screening simples por norma/distância robusta
metrics.py       utilidade, BSR, detecção, stealth, fairness e comunicação
simulator.py     orquestração de rodadas federadas locais
reporting.py     escrita de JSON/CSV/YAML e agregação de runs
scenarios.py     cenários demonstrativos compactos
cli.py           interface de linha de comando
```

Nenhum módulo abre socket, lê tráfego de rede, controla clientes remotos ou interage com serviços externos. O adversário existe somente como transformação de arrays no simulador.

## 2. Ambiente

Requisitos:

- Python 3.10+;
- NumPy;
- PyTorch CPU;
- PyYAML;
- pytest para desenvolvimento.

Instalação opcional em ambiente virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

Também é possível usar os wrappers em `scripts/` sem instalar o pacote.

## 3. Comandos operacionais

### 3.1 Preparar dataset sintético

```powershell
python scripts/prepare_data.py --output data/synthetic --samples 5000 --seed 42 --test-fraction 0.25
```

Saídas:

- `data/synthetic/synthetic_flows.npz`;
- `data/synthetic/metadata.json`.

O diretório `data/` é ignorado pelo Git. O experimento também pode gerar dados em memória sem arquivo, conforme `dataset_path: null`.

### 3.2 Executar experimento

```powershell
python scripts/run_experiment.py --config configs/smoke.yaml
```

Para substituir valores sem editar o YAML:

```powershell
python scripts/run_experiment.py `
  --config configs/smoke.yaml `
  --set aggregation.name=fedavg `
  --set attack.compromised_clients=2 `
  --set federation.rounds=5
```

No PowerShell, o caractere de continuação é crase; também é válido escrever o comando em uma única linha.

### 3.3 Executar cenários de demonstração

```powershell
python scripts/demo_scenarios.py --config configs/smoke.yaml --output runs/demo --quick
```

Cenários atuais:

- `no_attack_fedavg`;
- `constrained_attack_fedavg`;
- `constrained_attack_trimmed_mean`.

### 3.4 Agregar resultados

```powershell
python scripts/aggregate_results.py --runs-dir runs --output runs/aggregate
```

A agregação procura `runs/*/summary.json` e produz CSV/JSON tabulares. Diretórios de demonstração aninhados podem exigir agregação separada ou uma rotina de batch futura.

### 3.5 Testes

```powershell
python -m pytest -q
python -m compileall -q src scripts tests
```

Os testes são offline e não dependem de dados externos.

## 4. Configuração

### Bloco `experiment`

- `name`: nome curto do experimento;
- `seed`: seed base;
- `output_dir`: raiz dos resultados;
- `write_outputs`: gravação de artefatos.

### Bloco `data`

- `dataset_path`: diretório criado por `prepare-data` ou `null` para gerar em memória;
- `n_samples`: total de fluxos sintéticos;
- `test_fraction`: fração estratificada de teste;
- `class_proportions`: proporções das cinco classes;
- `normalize`: padronização usando somente estatísticas de treino.

### Bloco `federation`

- `num_clients`: número de clientes, inicialmente 5;
- `rounds`: rodadas federadas;
- `local_epochs`: épocas locais por rodada;
- `batch_size`: tamanho de batch local;
- `partition`: `iid` ou `dirichlet`;
- `dirichlet_alpha`: heterogeneidade;
- `clients_per_round`: participantes por rodada.

### Bloco `attack`

Controle estritamente interno do simulador:

- `enabled`;
- `compromised_clients` ou `compromised_client_ids`;
- `strategy`: `scaling`, `model_replacement` ou `constrain_and_scale`;
- `poison_fraction`;
- `target_class`;
- `trigger_features` e `trigger_values` em espaço normalizado;
- fatores de escala/restrição.

A presença desses parâmetros não autoriza uso fora do ambiente controlado.

### Bloco `aggregation`

- `name`: `fedavg`, `clipped_fedavg`, `median`, `trimmed_mean`, `krum` ou `multi_krum`;
- `clip_norm`: `null` usa mediana das normas na rodada;
- `trim_fraction`;
- `num_byzantine`;
- `multi_krum_count`.

### Blocos `baseline`, `detection`, `evaluation` e `system`

- referência benigna emparelhada para CAD;
- screening servidor-side simples;
- limite de exemplos na avaliação de BSR;
- threads de PyTorch.

## 5. Artefatos de uma run

Cada execução cria um diretório único abaixo de `runs/`:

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

### `summary.json`

Contém:

- configuração resolvida;
- perfil de dataset e partições;
- resultado atacado;
- referência benigna;
- CAD;
- comunicação;
- fairness;
- caminho de saída.

### `round_metrics.csv`

Tabela tabular por rodada com utilidade, BSR, detecção, stealth e agregador. Para detalhes aninhados, use `round_metrics.json`.

### `client_metrics.csv`

Desempenho final em shards de teste por cliente, com contagens de classes de treino/teste. Esse arquivo é essencial para análise de fairness e heterogeneidade.

## 6. Fluxo interno do simulador

1. Configuração é validada.
2. Seed global é fixada.
3. Dataset é gerado ou carregado.
4. Features são normalizadas com estatísticas de treino.
5. Treino e teste são particionados entre clientes.
6. Clientes comprometidos são selecionados deterministicamente.
7. Em cada rodada:
   - participantes recebem o estado global;
   - clientes treinam localmente;
   - clientes comprometidos usam cópia envenenada controlada;
   - updates são calculados como diferença de parâmetros;
   - estratégia adversarial transforma updates comprometidos;
   - screening e stealth são calculados;
   - agregador produz novo update global;
   - utilidade e BSR são avaliados.
8. Uma referência benigna emparelhada é executada quando configurada.
9. Artefatos são gravados.

## 7. Como estender com segurança

### Novo agregador

1. Implementar função em `aggregators.py`.
2. Retornar vetor e metadados serializáveis.
3. Adicionar nome a `AGGREGATORS` em `config.py`.
4. Adicionar teste unitário com caso extremo.
5. Incluir na matriz somente depois de validação básica.

### Novo dataset público

1. Não commitar dados.
2. Criar script separado de preparação com licença e URL documentadas.
3. Definir split temporal/organizacional quando possível.
4. Auditar duplicatas e vazamento.
5. Registrar transformações em metadados.
6. Manter a opção sintética como fallback reproduzível.

### Novo detector

1. Implementar função pura sobre metadados/atualizações locais do simulador.
2. Reportar scores e flags de forma serializável.
3. Calibrar threshold em células de desenvolvimento.
4. Confirmar em células independentes.
5. Documentar falsos positivos sob não-IID.

### Nova métrica

1. Definir denominador e unidade antes de implementar.
2. Adicionar teste com exemplo manual.
3. Registrar interpretação no glossário.
4. Evitar métricas cuja coleta exija dados brutos desnecessários.

## 8. Execução da matriz

O arquivo `configs/research_template.yaml` documenta a matriz. O runner atual executa uma célula por vez. Para campanha completa, recomenda-se criar um orquestrador futuro que:

1. materialize cada célula em YAML imutável;
2. deduplique controles com zero comprometidos;
3. distribua execuções por seed/partição/agregador;
4. preserve logs brutos;
5. registre falhas sem repetir automaticamente de forma invisível;
6. consolide resultados somente após completude ou critério explícito de parada.

Não executar centenas de células antes de uma campanha piloto que estime custo e variância.

## 9. Depuração

### Resultado sempre igual ou estranhamente estável

Verifique se seeds estão sendo alteradas entre células e se o dataset não é excessivamente separável.

### BSR permanece zero

Pode indicar trigger pouco aprendido, agregação robusta eficaz, poucas rodadas ou envenenamento insuficiente. Não “corrigir” automaticamente aumentando capacidade adversarial; primeiro documentar a hipótese e executar estudo de sensibilidade controlado.

### F1 baixo mesmo sem ataque

Verifique heterogeneidade, épocas, taxa de aprendizado, separabilidade sintética e desequilíbrio de classes.

### Krum degenerado

Com poucos clientes ou estimativa bizantina alta, o número de vizinhos pode se tornar trivial. O código usa fallback explícito para federações pequenas; interpretar com cautela.

### Tempo elevado

Reduza `torch_threads` ou aumente conforme CPU, diminua rodadas na exploração e use campanha piloto para estimar custo antes da matriz completa.

## 10. Convenções de código

- Inglês em código, comentários e schemas.
- Funções puras sempre que possível.
- NumPy para vetores de atualização; PyTorch apenas para treino/predição.
- Sem caminhos pessoais absolutos.
- Sem credenciais, tokens ou dados reais no repositório.
- Toda alteração de comportamento científico deve ter teste ou nota documental.
