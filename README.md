# SEC365 FLIDS Resilience

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/flids_resilience_logo_dark.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/flids_resilience_logo_light.png">
  <img alt="SEC365 FLIDS Resilience" src="assets/flids_resilience_logo_light.png" width="760">
</picture>

> **Nome provisório.** `SEC365 FLIDS Resilience` e `flids-resilience` são nomes de trabalho sujeitos a verificação de homônimos, marcas, domínios e conflitos comerciais antes de qualquer uso público ou comercial.

## Propósito

Este repositório contém uma referência independente, reproduzível e defensiva para avaliar resiliência de sistemas federados de detecção de intrusão de rede (**FL-NIDS**) contra envenenamento de dados/modelo e backdoors simulados. O estudo científico proposto é:

**Evaluating the Resilience of Federated Network Intrusion Detection under Controlled Poisoning and Backdoor Stress: A Reproducible Benchmark and Product Blueprint**

O projeto tem duas saídas separadas:

1. **Pesquisa:** benchmark controlado para medir utilidade limpa, sucesso de backdoor, furtividade, detecção, custo e mitigação por agregação robusta.
2. **Produto:** blueprint de um módulo servidor-side **Trust & Robust Aggregation Gateway** para SOC, MSSP e operadoras, sem promessa comercial anterior à validação experimental.

## Limite de uso responsável

Todos os mecanismos adversariais são implementados apenas dentro do simulador local, sobre dados sintéticos e, futuramente, conjuntos públicos documentados. O repositório **não** documenta procedimento operacional para atacar sistemas reais, não interage com redes externas e não deve ser usado para interferir em ambientes de terceiros. Leitura obrigatória:

- [docs/RESPONSIBLE_USE.md](docs/RESPONSIBLE_USE.md)
- [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md)

## Independência científica

Este é um repositório autônomo. Ele não depende de código de outro aluno, de cronograma externo, de dados privados, de plataforma indisponível ou de infraestrutura de outro projeto. Integrações futuras com plataformas externas poderão ser estudadas somente como extensão opcional após validação independente; não são dependência, premissa ou caminho crítico deste benchmark.

Pedro Nonato executa a pesquisa, implementa o benchmark, conduz experimentos e redige os resultados. Orientador e co-orientador atuam na revisão científica, metodológica e ética.

## Material de estudo

O ponto de entrada é [00-README.md](00-README.md). O material foi organizado para permitir que um aluno iniciante entenda, execute e critique a pesquisa sem depender de outro repositório:

| Documento | Conteúdo |
|---|---|
| [01-guia-conceitos.md](01-guia-conceitos.md) | FL-NIDS, envenenamento, backdoor, agregação robusta e métricas |
| [02-plano-pesquisa.md](02-plano-pesquisa.md) | Perguntas, hipóteses, variáveis, desenho e análise |
| [03-referencias.md](03-referencias.md) | 47 referências anotadas e organizadas por tema |
| [04-glossario.md](04-glossario.md) | Vocabulário controlado |
| [05-armadilhas.md](05-armadilhas.md) | Armadilhas metodológicas e de engenharia |
| [06-trilha-aprendizado.md](06-trilha-aprendizado.md) | Plano de capacitação em 24 semanas |
| [07-guia-implementacao.md](07-guia-implementacao.md) | Instalação, execução, schemas, depuração e reprodução |
| [08-blueprint-produto.md](08-blueprint-produto.md) | Rota de produto separada da evidência científica |
| [09-catalogo-ataques-defesas.md](09-catalogo-ataques-defesas.md) | Catálogo defensivo de estratégias, agregadores, métricas e testes |

Materiais consolidados:

- `FLIDSResilience_Guia_Estudo.pdf` — guia offline com diagramas e documentos principais;
- `FLIDSResilience_Bibliografia_Anotada.pdf` — bibliografia anotada em formato de leitura;
- `assets/fig_*.png` — figuras regeneráveis específicas do projeto.

## Início rápido

Pré-requisitos do benchmark: Python 3.10 ou superior, PyTorch, NumPy e PyYAML. A suíte de testes usa pytest; a geração local dos materiais visuais e PDFs usa também matplotlib, fpdf2 e Pillow.

### Opção 1: executar sem instalar o pacote

```powershell
python scripts/run_experiment.py --config configs/smoke.yaml
```

### Opção 2: instalar em ambiente virtual

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev,docs]"
flids-run-experiment --config configs/smoke.yaml
```

### Comandos principais

```powershell
# Gerar um dataset sintético local
python scripts/prepare_data.py --output data/synthetic --samples 5000 --seed 42

# Executar o smoke test experimental completo
python scripts/run_experiment.py --config configs/smoke.yaml

# Executar cenários demonstrativos compactos
python scripts/demo_scenarios.py --config configs/smoke.yaml --output runs/demo --quick

# Agregar resumos de várias execuções
python scripts/aggregate_results.py --runs-dir runs --output runs/aggregate

# Testes offline
python -m pytest -q
```

Os resultados são gravados em `runs/`, que é ignorado pelo Git. Cada execução salva `summary.json`, `round_metrics.csv`, `client_metrics.csv`, `config_resolved.yaml` e arquivos de apoio.

### Regenerar materiais de estudo

```powershell
# Figuras PNG em assets/
python make_diagrams.py

# Markdown, CSV e BibTeX da bibliografia
python build_reference_docs.py

# PDF consolidado do guia de estudo
python build_guia.py

# PDF consolidado da bibliografia anotada
python build_refs.py
```

## O que o starter code já implementa

- Dataset sintético de fluxos com cinco classes: benigno, varredura, força bruta, exfiltração e beacon de comando e controle.
- Particionamento IID e Dirichlet não-IID entre cinco clientes.
- MLP pequeno em PyTorch, executável em CPU.
- Simulador federado local com rodadas, épocas locais, batch size, seeds e participação configuráveis.
- Mecanismos controlados de avaliação defensiva: update scaling, model replacement e constrain-and-scale.
- Agregadores: FedAvg, norm clipping + FedAvg, mediana coordenada a coordenada, trimmed mean, Krum e Multi-Krum.
- Métricas: accuracy, F1 macro/ponderado, F1/recall por classe, BSR, CAD, distância/furtividade de atualizações, detecção binária, custo idealizado de comunicação, métricas por cliente e fairness.
- Configuração YAML, logs JSON/CSV, seeds fixas e smoke test end-to-end.

## Estrutura

```text
00-README.md                 guia de navegação do repositório
01-guia-conceitos.md         fundamentos de FL-NIDS, backdoor e robustez
02-plano-pesquisa.md         desenho científico, hipóteses e análise
03-referencias.md            referências específicas verificáveis
04-glossario.md              vocabulário controlado
05-armadilhas.md             erros metodológicos e como evitá-los
06-trilha-aprendizado.md     trilha de capacitação autocontida
07-guia-implementacao.md     operação e engenharia do benchmark
08-blueprint-produto.md      blueprint comercial independente
09-catalogo-ataques-defesas.md  taxonomia defensiva e testes controlados
assets/                      identidade visual e diagramas fig_*.png
bibliografia/                CSV e BibTeX das referências
configs/                     configurações YAML reproduzíveis
docs/                        threat model, uso responsável, matriz e MVP
product/                     especificação de MVP e contrato de API futuro
scripts/                     CLIs executáveis sem instalação
src/flids_resilience/        pacote Python testável
tests/                       testes offline
```

## Estado atual

Este repositório é uma base inicial de pesquisa e produto. O pipeline sintético está pronto para experimentos controlados, mas os resultados ainda não sustentam claims comerciais nem conclusões científicas até que a matriz experimental completa, repetições estatísticas e revisão por pares sejam concluídas.

## Licença

Licenciamento dual: código sob MIT; documentação e assets sob CC BY 4.0. Consulte [LICENSE](LICENSE).
