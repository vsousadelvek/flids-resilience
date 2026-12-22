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

**Clipping** — limitação da norma de uma atualização antes da agregação.

**Constrain-and-scale** — estratégia controlada que amplifica uma atualização e depois restringe sua norma a um orçamento de referência.

**Custo de comunicação** — estimativa de bytes transmitidos para download/upload de parâmetros. No starter code é idealizada e exclui transporte, criptografia e retransmissão.

**Dataset sintético** — conjunto gerado proceduralmente, sem fluxos reais, usado para validar pipeline e controlar propriedades estatísticas.

**Detecção de atualização suspeita** — classificação servidor-side de uma atualização como anômala com base em características agregadas, como norma ou distância.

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
