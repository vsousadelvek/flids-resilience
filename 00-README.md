# 00 — Guia de navegação

Este arquivo é o mapa operacional do repositório. Ele responde três perguntas antes de qualquer experimento: **por onde começar**, **qual artefato usar em cada decisão** e **quais regras não podem ser contornadas**. A documentação está em português; código, schemas, identificadores e mensagens técnicas estão em inglês.

## 1. Leitura mínima antes de executar

Não comece pelo código. A sequência mínima é:

1. [README.md](README.md) — escopo, estado atual e comandos de entrada.
2. [docs/RESPONSIBLE_USE.md](docs/RESPONSIBLE_USE.md) — fronteira obrigatória de uso defensivo.
3. [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md) — adversário simulado, pressupostos e lacunas.
4. [01-guia-conceitos.md](01-guia-conceitos.md) — vocabulário e intuição científica.
5. [07-guia-implementacao.md](07-guia-implementacao.md) — instalação, execução, schemas e depuração.

Somente depois dessa sequência faz sentido abrir `src/`, alterar configurações ou interpretar métricas.

## 2. Trilha completa de navegação

| Ordem | Artefato | Quando usar | Saída esperada da leitura |
|---:|---|---|---|
| 1 | `README.md` | Primeira entrada no repositório | Saber o que existe, o que está implementado e o que ainda não é evidência |
| 2 | `docs/RESPONSIBLE_USE.md` | Sempre antes de executar ou compartilhar material | Reconhecer usos permitidos e proibidos |
| 3 | `docs/THREAT_MODEL.md` | Antes de configurar ataques controlados | Separar adversário simulado de ambiente real |
| 4 | `01-guia-conceitos.md` | Antes de estudar resultados | Entender BSR, CAD, furtividade, heterogeneidade e agregação robusta |
| 5 | `02-plano-pesquisa.md` | Antes de desenhar ou alterar experimentos | Conhecer perguntas, hipóteses, variáveis e análise planejada |
| 6 | `docs/EXPERIMENT_MATRIX.md` | Antes de escalar execuções | Evitar campanha fatorial cara, incompleta ou mal emparelhada |
| 7 | `07-guia-implementacao.md` | Ao instalar, rodar, depurar ou estender o código | Executar sem depender de memorização ou improviso |
| 8 | `09-catalogo-ataques-defesas.md` | Ao escolher estratégia controlada, agregador ou métrica | Relacionar cada mecanismo a pressupostos, falhas e testes |
| 9 | `03-referencias.md` | Ao aprofundar fundamentos e escrever related work | Selecionar leitura nuclear específica do tema |
| 10 | `04-glossario.md` | Durante todo o trabalho | Usar vocabulário consistente em código, artigo e blueprint |
| 11 | `05-armadilhas.md` | Antes da análise e antes de concluir qualquer resultado | Detectar vazamento, comparação injusta e overclaiming |
| 12 | `06-trilha-aprendizado.md` | Para organizar capacitação em 24 semanas | Transformar leitura em marcos verificáveis |
| 13 | `08-blueprint-produto.md` | Depois de entender a pesquisa | Traduzir evidências futuras em produto sem inflar claims |
| 14 | `docs/PRODUCT_MVP.md` e `product/` | Ao especificar protótipo ou API | Separar evidência científica de requisitos comerciais |

## 3. Fluxo recomendado de início

### 3.1 Sessão de orientação — 60 a 90 minutos

1. Ler `README.md` e este guia.
2. Ler os documentos de uso responsável e threat model.
3. Rodar `python -m pytest -q` para verificar a instalação.
4. Rodar o smoke test com `configs/smoke.yaml`.
5. Abrir o diretório criado em `runs/` e localizar `summary.json`, `round_metrics.csv` e `client_metrics.csv`.
6. Responder por escrito, em no máximo uma página: o que foi medido, qual ataque controlado estava ativo, qual agregador foi usado e quais limitações impedem generalização.

### 3.2 Primeira comparação científica

1. Executar uma célula benigna com `attack.enabled=false` e `compromised_clients=0`.
2. Executar a mesma célula com um cliente comprometido e `aggregation.name=fedavg`.
3. Repetir com `aggregation.name=trimmed_mean` sem alterar seed, partição, modelo ou orçamento de treinamento.
4. Comparar BSR, CAD, accuracy, macro-F1, falsos positivos de detecção e fairness.
5. Registrar que uma comparação única é apenas exercício de sanidade, não resultado científico.

### 3.3 Antes de qualquer campanha maior

- Ler `docs/EXPERIMENT_MATRIX.md` inteiro.
- Estimar tempo de uma célula e variância em pelo menos três seeds.
- Congelar partições, orçamento e métricas primárias.
- Escrever critérios de inclusão/exclusão antes de ver resultados.
- Nunca transformar smoke test em afirmação científica ou comercial.

## 4. Mapa de artefatos

### 4.1 Documentação de estudo

| Caminho | Função |
|---|---|
| `00-README.md` | Navegação, responsabilidades e regras de uso |
| `01-guia-conceitos.md` | Fundamentos de FL-NIDS, backdoor, robustez e métricas |
| `02-plano-pesquisa.md` | Desenho científico, hipóteses, variáveis e plano de análise |
| `03-referencias.md` | 47 referências organizadas e anotadas |
| `04-glossario.md` | Vocabulário controlado |
| `05-armadilhas.md` | Erros metodológicos e de engenharia |
| `06-trilha-aprendizado.md` | Capacitação autocontida em 24 semanas |
| `07-guia-implementacao.md` | Operação, schemas, depuração, extensão e reprodução limpa |
| `08-blueprint-produto.md` | Rota de produto separada da pesquisa |
| `09-catalogo-ataques-defesas.md` | Taxonomia defensiva e forma de testar cada mecanismo no benchmark |
| `FLIDSResilience_Guia_Estudo.pdf` | Consolidação offline dos guias e figuras |
| `FLIDSResilience_Bibliografia_Anotada.pdf` | Bibliografia em formato de leitura offline |

### 4.2 Código e configuração

| Caminho | Função |
|---|---|
| `src/flids_resilience/` | Pacote Python do benchmark local |
| `configs/smoke.yaml` | Execução curta de verificação end-to-end |
| `configs/research_template.yaml` | Modelo de célula e documentação da matriz experimental |
| `scripts/` | Wrappers executáveis sem instalação do pacote |
| `tests/` | Testes offline de dados, métricas, ataques controlados, agregadores e simulação |
| `docs/` | Uso responsável, threat model, matriz experimental e MVP |
| `product/` | Especificação de produto e contrato de API futuro |
| `bibliografia/` | CSV e BibTeX estruturados das referências |

### 4.3 Figuras e materiais visuais

| Caminho | Função |
|---|---|
| `assets/flids_resilience_mark.png` | Marca compacta usada em capas e identidade visual |
| `assets/flids_resilience_logo_dark.png` | Versão do logotipo para modo escuro ou fundos escuros |
| `assets/flids_resilience_logo_light.png` | Versão do logotipo para modo claro ou fundos claros |
| `assets/fig_*.png` | Diagramas específicos do projeto; regenerar com `python make_diagrams.py` |

Diagramas específicos:

| Figura | Uso recomendado |
|---|---|
| `fig_posicionamento.png` | Explicar escopo científico e separação pesquisa/produto |
| `fig_arquitetura_gateway.png` | Relacionar benchmark local e gateway futuro sem confundir os dois |
| `fig_modelo_ameaca.png` | Apresentar capacidades adversariais, pressupostos e fora de escopo |
| `fig_rodada_adversarial.png` | Explicar a sequência de uma rodada controlada |
| `fig_pipeline_experimental.png` | Orientar reprodução, artefatos e portas de qualidade |
| `fig_tradeoff_metricas.png` | Discutir BSR × CAD e métricas de dano colateral |
| `fig_matriz_experimental.png` | Justificar piloto antes da campanha fatorial |
| `fig_trilha_roadmap.png` | Acompanhar marcos das 24 semanas |

Os diagramas são artefatos regeneráveis. Não editar PNG manualmente; alterar `make_diagrams.py` e regenerar.

## 5. Responsabilidades

| Atividade | Responsável primário | Revisão esperada | Evidência mínima |
|---|---|---|---|
| Implementação do benchmark | Pedro Nonato | Orientador/co-orientador | Código, testes e notas de decisão |
| Execução experimental | Pedro Nonato | Orientador/co-orientador | `config_resolved.yaml`, logs e resumo de campanha |
| Curadoria bibliográfica | Pedro Nonato | Orientador/co-orientador | Referência marcada como nuclear + resumo crítico |
| Análise estatística | Pedro Nonato | Orientador/co-orientador | Tabelas agregadas, intervalos e script reproduzível |
| Redação científica | Pedro Nonato | Orientador/co-orientador | Manuscrito com limitações explícitas |
| Blueprint de produto | Pedro Nonato | Orientador/co-orientador | Documento separado, sem claim não validado |
| Decisões éticas e escopo | Pedro Nonato | Orientador/co-orientador | Registro de decisão antes da execução |
| Revisão de reprodutibilidade | Pedro Nonato | Orientador/co-orientador | Reprodução limpa em ambiente novo |

A divisão não elimina responsabilidade compartilhada: qualquer alteração que afete interpretação científica precisa ser compreendida pelo responsável primário e revisada antes de entrar na campanha principal.

## 6. Regras de uso do repositório

### 6.1 Independência

- O benchmark é autônomo e executável sem outro projeto, outro aluno, serviço externo ou dado privado.
- Referências bibliográficas públicas podem ser usadas e citadas.
- Integrações futuras com plataformas externas são opcionais e posteriores à validação independente.
- Não copiar código, dados, modelos, partições, resultados ou cronograma de outro repositório.

### 6.2 Separação entre pesquisa e produto

- Pesquisa mede evidências em condições controladas.
- Produto traduz requisitos em módulo comercializável.
- Blueprint não altera hipóteses, métricas ou exclusões para favorecer resultado positivo.
- Nenhum claim comercial pode derivar de smoke test, cenário sintético único ou resultado não revisado.

### 6.3 Defesa e avaliação controlada

- Estratégias adversariais são instrumentos de estresse dentro do simulador local.
- Não interagir com redes, sistemas, clientes ou servidores reais.
- Não adicionar instruções operacionais de comprometimento, evasão ou persistência.
- Métricas de detecção são sinais de investigação, não veredito sobre intenção de um cliente.

### 6.4 Reprodutibilidade

Toda execução relevante deve preservar:

- configuração YAML resolvida;
- seed e seleção de clientes comprometidos;
- partições e distribuição de classes;
- métricas por rodada;
- métricas por cliente;
- resumo final;
- ambiente e versão do código;
- critério de inclusão/exclusão da run.

### 6.5 Higiene de versionamento

Não commitar:

- dados reais ou públicos brutos;
- saídas de `runs/` ou `data/`;
- checkpoints e modelos pesados;
- segredos, tokens, certificados ou variáveis privadas;
- caches, ambientes virtuais e arquivos temporários;
- caminhos pessoais absolutos;
- resultados editados manualmente.

## 7. Convenções de escrita e engenharia

- Documentação em português claro, técnico e pedagógico.
- Código, schemas e identificadores em inglês.
- Caminhos relativos no conteúdo versionado.
- Configurações científicas explícitas em YAML, não escondidas em notebooks.
- Figuras e tabelas derivadas devem ser regeneráveis.
- Toda métrica nova precisa de definição, teste e interpretação documentada.
- Toda afirmação de robustez precisa declarar cenário, fração comprometida, agregador, seeds, BSR, CAD e limitações.

## 8. Quando procurar cada tipo de ajuda

| Situação | Primeiro artefato | Depois |
|---|---|---|
| “Não sei o que este projeto mede” | `01-guia-conceitos.md` | `02-plano-pesquisa.md` |
| “Não consigo executar” | `07-guia-implementacao.md` | testes e mensagens de validação |
| “Não sei se o resultado é bom” | `05-armadilhas.md` | matriz experimental e plano de análise |
| “Não sei qual defesa comparar” | `09-catalogo-ataques-defesas.md` | referências nucleares de agregação |
| “Não sei o que ler primeiro” | `03-referencias.md` | trilha nuclear do PDF bibliográfico |
| “Preciso pensar em produto” | `08-blueprint-produto.md` | `docs/PRODUCT_MVP.md` |
| “Quero usar fora do simulador” | `docs/RESPONSIBLE_USE.md` | interromper e revisar escopo antes de agir |

## 9. Regra de ouro

Se uma execução não puder ser explicada em termos de **pergunta científica, configuração, partição, adversário controlado, defesa, métrica primária e limitação**, ela ainda não é evidência. Trate-a como depuração ou exploração preliminar.
