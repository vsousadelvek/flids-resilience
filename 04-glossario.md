# 04 — Glossário controlado

**Agregador** — regra servidor-side que combina atualizações de clientes em um novo modelo global.

**Agregação robusta** — agregação projetada para reduzir influência de atualizações extremas ou inconsistentes, como mediana, trimmed mean, clipping ou Krum.

**Ataque controlado** — mecanismo adversarial implementado apenas no simulador para avaliar defesa. Não é um procedimento autorizado contra sistemas reais.

**Backdoor** — comportamento induzido no qual um padrão específico de entrada produz uma classe-alvo, independentemente da semântica normal da entrada.

**Benigno** — classe de tráfego sem rótulo de ataque no dataset sintético. Em ambientes reais, “benigno” é uma decisão de rotulagem dependente de contexto, não uma garantia absoluta.

**BSR (backdoor success rate)** — fração de exemplos elegíveis com trigger classificados na classe-alvo. Exemplos que já pertencem à classe-alvo são excluídos do denominador.

**CAD (clean accuracy/F1 drop)** — queda de utilidade limpa em relação a uma referência benigna emparelhada. Neste repositório, valor positivo indica perda de utilidade.

**Cliente** — participante federado que possui dados locais e envia atualizações ao servidor.

**Cliente comprometido** — cliente cujo treinamento ou atualização é controlado pelo mecanismo adversarial do simulador.

**Cliente-rodada** — unidade de observação formada por um cliente em uma rodada. Contagens agregadas de detecção nessa unidade não representam clientes únicos nem observações independentes.

**Clipping** — limitação da norma de uma atualização antes da agregação.

**Constrain-and-scale** — estratégia controlada que amplifica uma atualização e depois restringe sua norma a um orçamento de referência.

**Custo de comunicação** — estimativa de bytes transmitidos para download/upload de parâmetros. No starter code é idealizada e exclui transporte, criptografia e retransmissão.

**Dataset sintético** — conjunto gerado proceduralmente, sem fluxos reais, usado para validar pipeline e controlar propriedades estatísticas.

**Detecção de atualização suspeita** — classificação servidor-side de uma atualização como anômala com base em características agregadas, como norma ou distância. No benchmark atual, a classificação é observacional e não altera a agregação.

**Dirichlet não-IID** — particionamento por classe usando distribuição de Dirichlet; valores menores de `alpha` produzem maior heterogeneidade.

**Fairness por cliente** — análise da dispersão de desempenho entre clientes. É uma métrica descritiva, não uma prova completa de equidade social ou organizacional.

**FedAvg** — média ponderada das atualizações pelo número de exemplos locais.

**FL-NIDS** — sistema de detecção de intrusão de rede treinado ou atualizado por aprendizado federado.

**Furtividade / stealth score** — proxy baseado em distância de uma atualização comprometida para um centro benigno. Valores menores sugerem maior semelhança geométrica.

**IID** — condição na qual amostras são tratadas como independentes e identicamente distribuídas entre clientes.

**Krum** — regra de seleção robusta baseada na soma de distâncias para vizinhos próximos.

**Mediana coordenada a coordenada** — mediana calculada separadamente para cada dimensão dos vetores de atualização.

**MSSP** — provedor de serviços gerenciados de segurança.

**Model replacement** — estratégia controlada inspirada na literatura na qual a contribuição adversarial é amplificada para dominar a atualização agregada.

**Multi-Krum** — variante que seleciona múltiplas atualizações com boas pontuações de proximidade e calcula média.

**Não-IID** — condição na qual clientes têm distribuições de dados diferentes.

**Norma de atualização** — magnitude euclidiana do vetor de diferença entre modelo local e global.

**Partição** — atribuição de exemplos aos clientes.

**Recall por classe** — fração de exemplos de uma classe corretamente recuperados pelo classificador.

**Run** — execução completa de uma configuração experimental, com diretório próprio em `runs/`.

**Seed** — valor inicial dos geradores pseudoaleatórios usado para reprodutibilidade.

**SOC** — centro de operações de segurança.

**Trigger** — padrão controlado inserido em features sintéticas para avaliar backdoor.

**Trimmed mean** — média após descartar uma fração dos valores extremos em cada coordenada.

**Trust & Robust Aggregation Gateway** — nome conceitual do módulo servidor-side proposto para política, pontuação de confiança, agregação robusta, auditoria e relatórios.

**Utilidade limpa** — desempenho do modelo em exemplos sem trigger, medido por accuracy, F1 e métricas relacionadas.

**Update scaling** — multiplicação controlada da atualização adversarial por um fator escalar.

## Termos avançados de segurança e avaliação

**Adversário adaptativo** — adversário que conhece ou estima a defesa e ajusta sua estratégia para contorná-la. Uma defesa avaliada apenas contra ataque ingênuo não deve ser declarada robusta de forma ampla.

**Agregação segura** — protocolo criptográfico que permite somar/agregar atualizações sem revelar cada contribuição individual ao servidor. Pode aumentar privacidade e reduzir visibilidade para detecção.

**Ataque direcionado** — ataque que busca degradar ou alterar comportamento em uma classe, subpopulação ou condição específica, preservando parte da utilidade geral.

**Ataque não direcionado** — ataque cujo objetivo principal é degradar utilidade geral ou impedir convergência, sem exigir uma entrada-trigger específica.

**Baseline benigno emparelhado** — execução sem manipulação adversarial usando a mesma seed, partições e estado inicial. É a referência correta para CAD.

**Baseline local-only** — cenário em que cada cliente treina apenas com seus dados, sem agregação federada. Neste projeto pode ser extensão futura; não confundir com baseline benigno federado.

**Bizantino** — termo da literatura de sistemas distribuídos para participante que pode falhar ou agir arbitrariamente, incluindo comportamento malicioso.

**Cluster denso de adversários** — situação em que múltiplos clientes comprometidos produzem atualizações semelhantes, podendo enganar métodos baseados em proximidade como Krum.

**Collusion** — coordenação entre múltiplos clientes adversariais para aumentar efeito ou furtividade.

**Data poisoning** — manipulação dos dados ou rótulos usados no treinamento para influenciar o modelo resultante.

**Data poisoning reamostrado por rodada** — forma implementada no starter code: os exemplos alterados são selecionados deterministicamente de novo a cada rodada/cliente, representando estresse repetido de composição variável, não um único subconjunto persistente.

**Distância de cosseno** — medida angular complementar à similaridade de cosseno. Próxima de zero indica direções semelhantes; útil quando magnitude e direção devem ser separadas.

**DP-SGD** — treinamento estocástico com clipping e ruído calibrado para privacidade diferencial. Não deve ser confundido com clipping isolado sem contabilidade de privacidade.

**Efeito de confundimento** — fator que altera tanto tratamento quanto resultado, como heterogeneidade que afeta normas de atualização e também utilidade/detecção.

**Envenenamento de modelo / model poisoning** — manipulação direta de parâmetros ou atualizações enviadas ao servidor.

**Evasão** — comportamento em que uma entrada maliciosa é classificada como benigna ou deixa de acionar a detecção esperada. Em NIDS, é a motivação operacional mais plausível para backdoor.

**Falso positivo de detecção** — cliente ou atualização benigna sinalizada como suspeita. Em ambientes não-IID, falsos positivos podem aumentar porque heterogeneidade legítima produz vetores distantes.

**FPR (false positive rate)** — fração de instâncias benignas incorretamente sinalizadas. Em operação, deve ser interpretado junto com volume de clientes/rodadas.

**Fronteira de Pareto** — conjunto de soluções nas quais não é possível melhorar uma métrica sem piorar outra. No projeto, usada principalmente no plano CAD × BSR.

**Heterogeneidade estatística** — diferença de distribuição de dados entre clientes. Pode envolver classes, features, volume e qualidade de rótulos.

**Heterogeneidade de sistemas** — diferença de capacidade computacional, disponibilidade, rede ou tempo de resposta entre clientes.

**Identidade sybil** — criação de múltiplas identidades falsas ou controladas para aumentar influência no processo federado.

**L2 normalizado** — norma euclidiana da diferença entre a atualização comprometida e um centro benigno de referência, dividida pela norma desse centro. É um proxy de distância geométrica relativa.

**Macro-F1** — média simples do F1 por classe. Sensível a classes minoritárias e útil para NIDS.

**Micro/média ponderada** — forma de agregação que dá mais peso a classes frequentes. Pode esconder falhas em classes raras se usada sozinha.

**Median absolute deviation (MAD)** — medida robusta de dispersão baseada na mediana dos desvios absolutos em relação à mediana.

**Modelo global** — modelo mantido/distribuído pelo servidor após cada agregação.

**Modelo local** — modelo atualizado no cliente durante treinamento local antes de enviar a atualização.

**Norma de corte / clipping threshold** — limite máximo aplicado à norma de uma atualização. Pode ser fixo, adaptativo ou derivado da mediana das normas.

**Oráculo de defesa** — informação idealizada que a defesa não teria em operação real. Se uma avaliação usa rótulos de ataque no servidor, isso deve ser declarado.

**Persistência de backdoor** — permanência do comportamento-alvo após rodadas subsequentes ou após redução/parada da participação maliciosa.

**Precision** — entre as instâncias sinalizadas como maliciosas, fração realmente maliciosa.

**Recall / revocação** — entre as instâncias realmente maliciosas, fração detectada.

**Referência mediana benigna** — centro robusto calculado a partir de atualizações benignas para comparar distância de atualizações comprometidas.

**Robustez bizantina** — propriedade de manter comportamento aceitável na presença de participantes arbitrários ou maliciosos, normalmente sob hipótese de número máximo de adversários.

**Root dataset** — pequeno conjunto confiável mantido pelo servidor em métodos como FLTrust. Introduz uma raiz de confiança, mas também novos requisitos de proteção e representatividade.

**Secure aggregation** — ver **agregação segura**.

**Seleção de clientes** — processo que decide quais clientes participam de uma rodada. Pode ser aleatória, estratificada, por disponibilidade ou por política.

**Stealth proxy geométrico** — forma mais precisa de se referir ao stealth score deste repositório.

**Taxa de comprometimento** — fração de clientes controlados pelo adversário em uma célula experimental.

**Threshold de detecção** — limite usado para transformar score contínuo em decisão binária ou operacional.

**Trigger semântico** — padrão de trigger que poderia existir em tráfego real, respeitando restrições de protocolo, features e correlações. Diferente de trigger puramente matemático.

**Trust score** — pontuação de confiança ou investigação associada a um cliente. Deve ser interpretado como sinal, não prova de malícia.

**Utilidade principal / main-task accuracy** — desempenho na tarefa limpa sem trigger. Mantém terminologia comum na literatura de backdoor.

**Validade externa** — grau em que conclusões se generalizam para outros dados, redes, clientes, ataques e ambientes operacionais.

**Validade interna** — grau em que o desenho experimental realmente isola o efeito estudado sem confundimento ou erro de implementação.

**Vazamento de dados / leakage** — uso indevido de informação de avaliação no treinamento ou seleção de modelo. Pode ocorrer por normalização, seleção temporal, features derivadas do rótulo ou ajuste repetido no mesmo teste.

**Weighted-F1** — média do F1 por classe ponderada pelo suporte. Complementa macro-F1, mas não deve substituí-la em cenários com classes raras.
