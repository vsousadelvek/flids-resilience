# 01 — Guia de conceitos

## 1. Detecção federada de intrusão de rede

Um sistema federado de detecção de intrusão de rede, ou **FL-NIDS**, treina modelos em múltiplos clientes — por exemplo filiais, sensores, clientes de um MSSP ou domínios administrativos — sem centralizar os fluxos brutos. Em cada rodada:

1. o servidor distribui um modelo global;
2. cada cliente treina localmente com seus dados;
3. clientes enviam atualizações ou parâmetros;
4. o servidor agrega as atualizações;
5. o novo modelo global é avaliado e distribuído.

A motivação é reduzir exposição de dados sensíveis e permitir aprendizado entre organizações. Entretanto, o servidor nem sempre pode verificar os dados ou o processo de treinamento dos clientes. Isso cria uma superfície para envenenamento e backdoor.

## 2. Envenenamento

**Envenenamento de dados** ocorre quando exemplos de treinamento são alterados ou rotulados de forma maliciosa. **Envenenamento de modelo** ocorre quando a atualização enviada ao servidor é manipulada diretamente. Em um benchmark defensivo, esses mecanismos são simulados para responder:

- quanto a utilidade limpa degrada?
- um comportamento-alvo pode ser induzido sem degradar demais a utilidade?
- quais agregadores reduzem o impacto?
- quais sinais servidor-side permitem detectar atualizações anômalas?

## 3. Backdoor em FL-NIDS

Um backdoor é uma relação artificial entre um padrão de entrada controlado e uma saída-alvo. No contexto deste projeto, o cenário principal é avaliar evasão: fluxos de ataque com o padrão controlado são classificados como benignos. O padrão é implementado apenas em arrays sintéticos normalizados dentro do simulador.

A métrica central é o **BSR** (*backdoor success rate*): a fração de exemplos elegíveis com trigger que recebe o rótulo-alvo. Para evitar trivialidade, exemplos cuja classe verdadeira já é o alvo são excluídos do denominador.

## 4. Estratégias controladas implementadas

O starter code implementa três estratégias da literatura em versão simplificada e local:

- **Update scaling:** multiplica a atualização adversarial por um fator controlado.
- **Model replacement:** aproxima a noção de substituir a contribuição agregada pelo modelo adversarial por meio de escala adaptativa ao peso do cliente.
- **Constrain-and-scale:** amplifica a atualização e depois a projeta para um orçamento de norma relacionado a atualizações benignas, permitindo estudar furtividade.

Essas implementações não são uma receita operacional para ambientes reais. Elas servem para criar condições controladas de estresse e comparar defesas.

## 5. Agregação robusta

### FedAvg

Média ponderada pelo número de exemplos. É simples e eficiente, mas uma atualização extrema pode dominá-la.

### Norm clipping + FedAvg

Limita a norma de cada atualização antes da média. Reduz o impacto de magnitude, mas não necessariamente remove direções maliciosas com norma pequena.

### Mediana coordenada a coordenada

Seleciona a mediana por coordenada. É robusta a uma minoria de valores extremos, embora possa combinar dimensões de clientes diferentes de forma inconsistente.

### Trimmed mean

Ordena cada coordenada, descarta uma fração dos valores menores e maiores e calcula a média do restante. É simples, eficiente e sensível à escolha da fração de corte.

### Krum e Multi-Krum

Usam distâncias entre atualizações para escolher vetores em regiões densas do espaço. Krum seleciona uma atualização; Multi-Krum seleciona várias e calcula média. O desempenho depende da estimativa do número de clientes bizantinos e da heterogeneidade benigna.

## 6. IID, não-IID e Dirichlet

Em partições **IID**, cada cliente recebe uma amostra aleatória com distribuição semelhante. Em ambientes reais, clientes podem ter distribuições muito diferentes. O particionamento **Dirichlet** usa um parâmetro `alpha`:

- `alpha` pequeno (por exemplo 0.1): forte concentração de classes e maior heterogeneidade;
- `alpha` intermediário (0.5): heterogeneidade moderada;
- `alpha` maior (1.0): heterogeneidade mais suave, ainda não necessariamente IID.

A heterogeneidade é um confundidor importante: atualizações benignas podem parecer anômalas porque representam distribuições diferentes, e não porque são maliciosas.

## 7. Métricas centrais

### Utilidade limpa

- accuracy;
- F1 macro;
- F1 ponderado;
- F1 e recall por classe;
- métricas por cliente e dispersão de fairness.

### Efeito adversarial

- **BSR:** sucesso do trigger na classe-alvo;
- **CAD:** queda de utilidade limpa em relação a uma referência benigna no mesmo arranjo experimental. Neste repositório, CAD positivo indica perda de utilidade.

### Furtividade

Distância L2 normalizada e distância de cosseno entre atualizações comprometidas e um centro robusto de atualizações benignas. Quanto menor, mais a atualização se mistura às demais. Isso é um proxy empírico, não uma prova de indetectabilidade.

### Detecção

O baseline transparente usa desvios robustos de norma e distância ao centro. As métricas são precision, recall, taxa de falsos positivos e contagens por rodada. O detector é intencionalmente simples para não confundir benchmark com produto final.

### Custo

O custo idealizado considera download e upload de parâmetros float32 por participante. Ele não inclui criptografia, transporte, computação servidor-side, retransmissões ou metadados; essas extensões devem ser explicitadas se adicionadas.

## 8. Pareto utilidade–ataque

Uma defesa útil não deve apenas reduzir BSR; ela precisa preservar utilidade limpa. Por isso, a análise planejada usa o plano **CAD × BSR** — com a convenção visual deste repositório de colocar BSR no eixo x e CAD no eixo y:

- baixo BSR e baixo CAD: região desejável;
- baixo BSR com alto CAD: defesa excessivamente destrutiva;
- alto BSR e baixo CAD: ataque eficaz com pouco dano colateral agregado; isso não prova furtividade geométrica ou operacional por si só;
- alto BSR e alto CAD: ataque disruptivo, mas potencialmente detectável por utilidade.

## 9. Limites conceituais

Resultados em dados sintéticos não provam segurança operacional. Eles demonstram propriedades do benchmark sob um modelo de ameaça explícito. Generalização exige replicação em dados públicos, validação com distribuições mais realistas e análise de engenharia em um piloto controlado.

## 10. Por que FL não é “seguro por construção”

A frase “os dados não saem do cliente” é verdadeira apenas em sentido arquitetural limitado. Ela não significa que o sistema seja seguro. Em FL-NIDS, ainda existem pelo menos quatro canais de risco:

1. **Atualizações maliciosas:** um cliente comprometido pode enviar parâmetros manipulados sem precisar enviar dados brutos.
2. **Vazamento por atualizações:** gradientes e pesos podem revelar propriedades estatísticas dos dados locais se não houver mecanismos adicionais de privacidade.
3. **Heterogeneidade legítima:** clientes com distribuições distintas podem parecer anômalos, gerando falsos positivos em detectores ingênuos.
4. **Cadeia operacional:** credenciais, orquestrador, servidor de agregação, políticas e pipeline de dados continuam sendo superfícies de ataque.

O benchmark trata principalmente do primeiro problema, com atenção ao terceiro como confundidor. Ele não resolve privacidade nem segurança de infraestrutura.

## 11. Modelo de ameaça em camadas

Para raciocinar com clareza, separe capacidade, objetivo e conhecimento do adversário.

### Capacidade

- controla um ou mais clientes federados;
- em modelos de ameaça mais amplos, pode escolher quando participar das rodadas;
- altera dados locais de treinamento;
- altera o processo local de otimização;
- altera o vetor final de atualização enviado ao servidor.

### Objetivo

- **não direcionado:** reduzir utilidade geral do modelo;
- **direcionado:** reduzir desempenho em uma classe ou subpopulação;
- **backdoor:** preservar utilidade aparente, mas induzir uma saída-alvo quando um padrão controlado estiver presente;
- **evasão em NIDS:** fazer tráfego de ataque com determinado padrão ser classificado como benigno.

### Conhecimento

- conhece apenas seus próprios dados e o modelo global recebido;
- pode estimar magnitude típica de atualizações ao observar o modelo global ao longo das rodadas;
- pode ou não conhecer o agregador usado pelo servidor;
- em uma variante adaptativa, conhece a defesa e tenta permanecer dentro da distribuição benigna.

O starter code usa uma simplificação controlada. Ele não simula comprometimento de servidor, interceptação de rede, sybil identity, hardware seguro ou agregação criptografada. Além disso, a participação por rodada é escolhida pelo simulador/servidor; o adversário controlado não decide livremente quando participar nesta versão.

## 12. Ciclo de um ataque federado controlado

Uma execução adversarial controlada pode ser descrita assim:

1. o servidor envia o modelo global da rodada;
2. o cliente comprometido treina uma versão local com exemplos modificados ou objetivo adversarial;
3. a atualização é transformada por uma estratégia controlada;
4. o servidor recebe atualizações benignas e adversariais;
5. o agregador combina os vetores;
6. o modelo global pode incorporar o comportamento-alvo;
7. o avaliador mede utilidade limpa, BSR, furtividade e detecção.

O ponto científico não é “provar que ataque existe”. Isso a literatura já mostrou. O ponto é medir **sob quais condições** cada defesa reduz impacto, quanto custa em utilidade, quanto erra em falsos positivos e quais evidências servidor-side são úteis.

## 13. Data poisoning versus model poisoning

### Data poisoning

O adversário altera dados ou rótulos usados no treinamento local. Em um NIDS, isso poderia significar rotular fluxos de ataque como benignos ou inserir padrões artificiais em features. O vetor de atualização é consequência indireta desse treinamento manipulado.

Vantagem experimental: é mais próximo de uma cadeia realista. Desvantagem: o efeito depende do otimizador e é mais difícil de controlar com precisão.

### Model poisoning

O adversário manipula diretamente os parâmetros ou o delta enviado ao servidor. Mesmo que o treinamento local seja usado para gerar uma direção inicial, a atualização final é transformada antes do upload.

Vantagem experimental: controle maior sobre magnitude e direção. Desvantagem: pode ser menos realista se o adversário não tiver controle total da pilha de treinamento.

Neste repositório, os cenários controlados podem combinar as duas ideias: os dados locais comprometidos são modificados e a atualização também pode ser escalada/projetada. Isso deve ser descrito com precisão no artigo.

## 14. Trigger em fluxos de rede: cuidado conceitual

Em visão computacional, um trigger pode ser um pequeno padrão visual. Em fluxos de rede, a interpretação é mais delicada. Features como duração, contagem de pacotes, bytes, portas ou estatísticas temporais têm restrições físicas e semânticas. Um “trigger” artificial pode ser:

- impossível em tráfego real;
- detectável por regras simples;
- instável sob normalização;
- dependente da ferramenta de extração de features;
- sem correspondência operacional.

Por isso, o benchmark inicial usa triggers sintéticos apenas para testar a dinâmica federada. Antes de qualquer extensão para dados reais, o artigo deve responder:

1. o trigger é semanticamente realizável?
2. ele pode ser produzido sem alterar outras features correlacionadas?
3. ele sobrevive ao pré-processamento?
4. ele representa evasão plausível ou apenas artefato matemático?
5. a defesa proposta dependeria de conhecer o trigger?

Se essas perguntas não forem respondidas, o resultado deve ser apresentado como propriedade do simulador, não como evidência operacional.

## 15. Intuição matemática da vulnerabilidade do FedAvg

Seja `u_i` a atualização do cliente `i` e `w_i` seu peso. FedAvg calcula:

```text
u = Σ_i w_i u_i / Σ_i w_i
```

Se um cliente adversarial consegue multiplicar sua atualização por um fator grande, sua contribuição pode dominar a média mesmo com peso populacional pequeno. Em termos simples:

```text
u = contribuição_benigna + w_adv * s * u_adv
```

Quando `s` cresce, o termo adversarial domina. Norm clipping existe justamente para limitar essa vulnerabilidade de magnitude. Entretanto, um adversário pode reduzir a norma e preservar direção maliciosa. Por isso clipping não é defesa completa.

## 16. Scaling, model replacement e constrain-and-scale

### Scaling

A forma mais simples: amplificar a atualização. Serve como teste de estresse de magnitude. É útil porque expõe vulnerabilidade óbvia e permite verificar se clipping e medianas funcionam contra outliers extremos.

### Model replacement

A ideia conceitual é fazer a contribuição agregada se aproximar do modelo adversarial desejado. Em FedAvg, isso historicamente envolve escalar a atualização de acordo com o peso relativo do cliente. No benchmark, a implementação é uma simplificação controlada, não uma reprodução operacional completa do paper.

### Constrain-and-scale

A ideia é equilibrar efeito e furtividade: amplificar o suficiente para influenciar o modelo, mas projetar o vetor para não ficar excessivamente distante das atualizações benignas. Essa estratégia é importante porque testa defesas baseadas em distância/norma, que falham quando o ataque permanece dentro da variância benigna.

## 17. Mediana, trimmed mean e Krum: intuição geométrica

### Mediana coordenada a coordenada

Para cada coordenada `j`, ordena os valores entre clientes e escolhe o valor central. Se menos de metade dos clientes produz valores extremos nessa coordenada, a mediana resiste. Limitação: a coordenada mediana pode vir de clientes diferentes em cada dimensão, produzindo um vetor que não corresponde a nenhum cliente real.

### Trimmed mean

Também opera coordenada a coordenada, mas descarta uma fração dos extremos e calcula média do restante. É mais estável que a mediana quando há vários valores benignos próximos, mas a fração de corte precisa ser compatível com o número esperado de adversários.

### Krum

Krum escolhe a atualização que está em uma região densa do espaço, medindo distâncias para vizinhos próximos. Ele não simplesmente corta extremos coordenada a coordenada; escolhe um vetor inteiro. Isso pode preservar coerência, mas também pode escolher um cliente malicioso se adversários coludidos formarem um cluster denso.

### Multi-Krum

Seleciona vários vetores com boa pontuação e calcula média. Reduz variância de escolher apenas um vetor, mas aumenta chance de incluir adversários se o número presumido de bizantinos estiver mal calibrado.

## 18. O conflito central: robustez versus heterogeneidade

Em dados IID, vetores benignos tendem a ficar próximos. Nesse caso, distância é um bom sinal de anomalia. Em dados não-IID, vetores benignos podem ser naturalmente distantes porque os clientes veem classes e distribuições diferentes.

Isso gera três problemas:

1. um cliente legítimo de uma organização pequena pode ser excluído como “anômalo”;
2. defesas podem reduzir BSR mas destruir classes minoritárias;
3. um adversário pode se esconder dentro da dispersão benigna.

Portanto, resultados devem ser analisados por partição. Uma defesa que parece excelente em IID pode ser operacionalmente ruim em Dirichlet `alpha=0.1`.

## 19. Stealth score: o que ele mede e o que não mede

O benchmark usa distância L2 normalizada e distância de cosseno em relação a um centro robusto de atualizações benignas. A ideia é simples: quanto mais uma atualização maliciosa se parece com as demais, mais difícil seria detectá-la por geometria simples.

Entretanto, esse score **não** mede:

- indetectabilidade semântica;
- capacidade de enganar defesas adaptativas;
- persistência temporal do backdoor;
- visibilidade em agregação segura;
- dificuldade de auditoria por humanos.

Ele deve ser tratado como proxy geométrico. Sempre escreva “proxy de furtividade geométrica” ou “distância observada”, não “furtividade comprovada”.

## 20. Detector simples e trust scoring

O detector inicial usa norma e distância ao centro robusto. Ele é deliberadamente transparente. Um trust scoring operacional poderia incluir:

- histórico de normas por cliente;
- estabilidade temporal;
- distância direcional;
- frequência de participação;
- consistência entre rodadas;
- mudanças abruptas de distribuição;
- reputação administrativa ou identidade forte;
- incerteza da estimativa.

O benchmark não implementa um produto final de scoring. Ele avalia sinais mínimos para orientar o blueprint. No produto, um score deve ser interpretado como sinal de investigação, nunca como prova automática de malícia.

## 21. Tensão entre privacidade e detecção

Agregação segura e privacidade diferencial podem reduzir a capacidade do servidor de inspecionar atualizações individuais. Isso cria uma tensão real:

- mais privacidade/confidencialidade das atualizações pode significar menos visibilidade para detectar poisoning;
- mais inspeção servidor-side pode significar maior superfície de vazamento e responsabilidade sobre dados sensíveis.

O blueprint deve tratar isso como decisão arquitetural. Não assuma que é possível maximizar privacidade, detectabilidade, robustez e utilidade ao mesmo tempo sem trade-offs.

## 22. Métricas em profundidade

### BSR

```text
BSR = acertos_na_classe_alvo_com_trigger / exemplos_elegíveis_com_trigger
```

Excluir exemplos cuja classe verdadeira já é o alvo evita inflar o resultado. Ainda assim, BSR depende do conjunto de avaliação. Documentar origem, tamanho e composição desse conjunto é obrigatório.

### CAD

```text
CAD = utilidade_benigna - utilidade_atacada
```

CAD positivo indica perda de utilidade. Pode ser calculado para accuracy, macro-F1 e weighted-F1. CAD negativo não deve ser interpretado, sem análise adicional, como “ataque melhorou o modelo”; pode ser ruído, seed ou interação com heterogeneidade.

### Macro-F1 versus weighted-F1

Macro-F1 dá peso igual a todas as classes e é sensível a classes raras. Weighted-F1 pondera pelo suporte e pode parecer melhor quando classes majoritárias dominam. Em NIDS, classes raras costumam ser operacionalmente importantes; por isso macro-F1 e recall por classe são centrais.

### Fairness

Fairness aqui não é justiça social em sentido amplo; é dispersão de utilidade entre clientes. Um modelo global pode ter boa média e ser ruim para um cliente específico. Em MSSP, isso significa que um tenant pode receber proteção inferior. No benchmark, os exemplos de teste de cada cliente são disjuntos do treino, mas a atribuição dos shards é propositalmente alinhada de forma aproximada ao skew de treino daquele cliente; ainda assim, contagens inteiras e classes ausentes devem ser inspecionadas antes da interpretação.

A convenção atual de macro-F1 por cliente inclui todas as classes declaradas. Se uma classe não aparece no shard de teste local, seu recall entra como zero por falta de denominador. Isso facilita comparação em um conjunto fixo de classes, mas pode penalizar um cliente por algo que o shard não permite medir; por isso, fairness deve ser lida junto com suporte e contagens de classe.

### Detecção

- precision alta significa poucos benignos acusados entre os sinalizados;
- recall alto significa muitos maliciosos encontrados;
- FPR baixo é essencial porque falsos positivos podem excluir clientes legítimos.

Em operação, FPR aparentemente pequeno ainda pode ser inaceitável se houver milhares de clientes e poucos adversários.

No benchmark atual, o screening é observacional: ele produz flags e scores, mas não remove nem modifica updates antes do agregador. Essa separação é deliberada, porque permite medir a capacidade de detecção independentemente do efeito da agregação robusta. Um gateway operacional precisaria de uma camada adicional de decisão e governança.

No simulador, essas contagens são agregadas em unidades cliente-rodada. Um cliente presente em várias rodadas contribui várias vezes, de modo que as observações não são independentes nem representam clientes únicos. Além disso, quando um denominador não existe, a razão correspondente é registrada como `0.0` por convenção: em uma rodada sem participante comprometido, `recall=0.0` significa ausência de positivos no denominador, não falha do detector. Sempre leia `tp`, `fp`, `tn` e `fn` junto com as razões.

## 23. Fronteira de Pareto e leitura de resultados

Não existe uma única defesa “melhor” sem especificar o objetivo. Exemplos:

- se a prioridade é manter utilidade a todo custo, FedAvg pode parecer aceitável em ataques fracos;
- se a prioridade é minimizar BSR, mediana ou clipping podem parecer melhores, mas com custo;
- se a prioridade é operação com muitos clientes, falsos positivos podem ser mais importantes que pequeno ganho de BSR;
- se a prioridade é evidência científica, robustez sob múltiplas seeds e heterogeneidade importa mais que uma melhor média isolada.

A fronteira CAD × BSR ajuda a visualizar essas escolhas. Ela não substitui análise de detecção nem fairness.

## 24. Perguntas de autoavaliação

Antes de avançar para implementação, Pedro deve conseguir responder sem consultar o código:

1. Por que FedAvg é sensível a uma atualização de grande magnitude?
2. Por que clipping não resolve ataques de direção maliciosa com norma pequena?
3. Qual a diferença entre mediana e trimmed mean?
4. Por que Krum pode escolher um vetor malicioso coludido?
5. Por que não-IID aumenta falsos positivos de detecção geométrica?
6. Por que BSR precisa excluir exemplos cuja classe verdadeira já é o alvo?
7. O que significa CAD positivo?
8. Por que weighted-F1 pode esconder falha em classe minoritária?
9. Qual a diferença entre privacidade e robustez contra poisoning?
10. Por que stealth score é apenas um proxy?

Se alguma resposta estiver confusa, volte às seções correspondentes antes de executar a campanha principal.
