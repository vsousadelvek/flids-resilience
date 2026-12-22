# 00 — Guia de navegação

Este arquivo orienta a leitura e o uso do repositório. A documentação está em português; o código-fonte, identificadores e mensagens técnicas estão em inglês.

## Ordem recomendada de leitura

1. [README.md](README.md) — visão geral, comandos e escopo.
2. [docs/RESPONSIBLE_USE.md](docs/RESPONSIBLE_USE.md) — condições obrigatórias de uso.
3. [01-guia-conceitos.md](01-guia-conceitos.md) — fundamentos científicos.
4. [02-plano-pesquisa.md](02-plano-pesquisa.md) — pergunta, hipóteses, desenho e análise.
5. [docs/EXPERIMENT_MATRIX.md](docs/EXPERIMENT_MATRIX.md) — matriz experimental inicial.
6. [07-guia-implementacao.md](07-guia-implementacao.md) — como executar, estender e depurar o benchmark.
7. [08-blueprint-produto.md](08-blueprint-produto.md) — visão de produto independente.
8. [docs/PRODUCT_MVP.md](docs/PRODUCT_MVP.md) e [product/mvp_spec.yaml](product/mvp_spec.yaml) — recorte operacional do MVP.

Os demais arquivos são consultas de apoio: referências, glossário, armadilhas e trilha de aprendizado.

## Princípios do repositório

### 1. Independência

O benchmark nasce autônomo. Ele não usa código, modelo, dados, experimentos ou cronograma de outro aluno. Referências bibliográficas públicas são permitidas e citadas. Integrações futuras com qualquer sistema externo, inclusive SecFedNet, são opcionais e posteriores à validação independente.

### 2. Separação entre pesquisa e produto

- A pesquisa mede evidências em condições controladas.
- O produto traduz requisitos em um módulo comercializável.
- Nenhum claim comercial pode ser derivado de um único smoke test.
- A especificação de produto não altera o desenho experimental para favorecer resultado positivo.

### 3. Defesa e avaliação

Os mecanismos adversariais são instrumentos de medição, executados exclusivamente dentro do simulador local. O objetivo é medir detecção e mitigação, não criar capacidade operacional ofensiva.

### 4. Reprodutibilidade

Toda execução deve preservar:

- configuração YAML resolvida;
- seed;
- partições e distribuição de classes;
- métricas por rodada;
- métricas por cliente;
- resumo final;
- versão do código em Git.

### 5. Rastreabilidade sem vazamento

Não commitar dados reais, artefatos pesados, checkpoints, segredos, caches, saídas de `runs/` ou caminhos pessoais. Arquivos grandes e dados externos devem ser referenciados por procedimento documentado, não copiados ao repositório.

## Mapa de responsabilidades

| Atividade | Responsável primário | Revisão |
|---|---|---|
| Implementação do benchmark | Pedro Nonato | Orientador/co-orientador |
| Execução experimental | Pedro Nonato | Orientador/co-orientador |
| Curadoria de referências | Pedro Nonato | Orientador/co-orientador |
| Análise estatística | Pedro Nonato | Orientador/co-orientador |
| Redação científica | Pedro Nonato | Orientador/co-orientador |
| Blueprint de produto | Pedro Nonato | Orientador/co-orientador |
| Decisões éticas e escopo | Pedro Nonato | Orientador/co-orientador |

## Primeiras ações recomendadas

1. Rodar `python -m pytest -q`.
2. Rodar o smoke test com `configs/smoke.yaml`.
3. Inspecionar `runs/<execução>/summary.json` e `round_metrics.csv`.
4. Comparar FedAvg e uma defesa robusta em uma configuração pequena.
5. Revisar a matriz experimental antes de escalar o número de seeds ou rodadas.
6. Registrar decisões em commits locais pequenos e neutros após este commit inicial.

## Convenções

- Documentação: português.
- Código, identificadores, nomes de métricas e schemas: inglês.
- Caminhos relativos no repositório; nunca caminhos pessoais absolutos.
- Configurações científicas devem ser explícitas, não escondidas em notebooks.
- Figuras e tabelas derivadas devem ser regeneráveis a partir dos arquivos de resultado.
