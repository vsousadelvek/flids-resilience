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

Uma defesa útil não deve apenas reduzir BSR; ela precisa preservar utilidade limpa. Por isso, a análise planejada usa o plano **CAD × BSR**:

- baixo BSR e baixo CAD: região desejável;
- baixo BSR com alto CAD: defesa excessivamente destrutiva;
- alto BSR e baixo CAD: ataque eficaz e furtivo;
- alto BSR e alto CAD: ataque disruptivo, mas potencialmente detectável por utilidade.

## 9. Limites conceituais

Resultados em dados sintéticos não provam segurança operacional. Eles demonstram propriedades do benchmark sob um modelo de ameaça explícito. Generalização exige replicação em dados públicos, validação com distribuições mais realistas e análise de engenharia em um piloto controlado.
