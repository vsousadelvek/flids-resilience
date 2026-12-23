# 03 — Referências e bibliografia anotada

Esta bibliografia contém **47 referências organizadas por tema**, das quais **35 são nucleares** para o projeto. Ela foi montada especificamente para resiliência, envenenamento, backdoor, agregação robusta, privacidade e detecção federada de intrusão. O centro do projeto é segurança adversarial em FL-NIDS e tradução defensiva para produto, com fundamentos de FL e metodologia usados como base de apoio.

## Como ler sem se perder

1. Comece pela **trilha nuclear sugerida** abaixo; use os demais itens marcados **[nuclear]** como consulta prioritária por tema, não como obrigação de leitura única.
2. Comece por fundamentos de FL antes de estudar ataques; sem isso, heterogeneidade benigna pode ser confundida com comportamento malicioso.
3. Leia Bagdasaryan, Bhagoji, Sun, Xie/DBA e Attack of the Tails antes de alterar qualquer estratégia controlada.
4. Leia Krum, Yin, Bulyan, FLTrust, FoolsGold, FLAME e FLDetector antes de mexer em agregação robusta ou detecção.
5. Antes de usar qualquer dataset real, leia as críticas de IDS e o guia Dos and Don'ts de ML em segurança.
6. Antes de transformar resultado em produto, leia NIST AML, NIST RMF e MITRE ATLAS.

## Trilha nuclear sugerida

- FedAvg — baseline federada vulnerável.
- Advances and Open Problems — mapa geral de FL.
- How To Backdoor Federated Learning — model replacement e constrain-and-scale.
- Analyzing Federated Learning through an Adversarial Lens — poisoning direcionado/não direcionado.
- Can You Really Backdoor Federated Learning? — avaliação realista e mitigação por clipping/ruído.
- DBA e Attack of the Tails — persistência, distribuição de triggers e edge cases.
- Krum, Yin e Bulyan — fundamentos de agregação robusta.
- Local Model Poisoning e A Little Is Enough — limites de defesas.
- FLTrust, FoolsGold, FLAME e FLDetector — direções de mitigação e scoring.
- Outside the Closed World e Dos and Don'ts — validade científica em segurança.
- NIST AML/NIST RMF e MITRE ATLAS — tradução operacional e responsável.

## Regra de uso neste repositório

As referências sobre ataques são usadas para construir condições controladas de avaliação defensiva. Elas não autorizam teste contra sistemas reais, não substituem consentimento e não devem ser transformadas em procedimento operacional ofensivo. A fronteira obrigatória está em `docs/RESPONSIBLE_USE.md`.


## Fundamentos de aprendizado federado e heterogeneidade

Base mínima para entender rodadas federadas, clientes, agregação e não-IID. Mesmo quando o foco é segurança, esses trabalhos são necessários para não confundir ataque com heterogeneidade benigna.

1. **Communication-Efficient Learning of Deep Networks from Decentralized Data (FedAvg)** **[nuclear]**
   - *AISTATS 2017* — `FUNDAMENTO`
   - https://arxiv.org/abs/1602.05629
   - Paper fundacional de FedAvg. É a baseline de agregação vulnerável e também a referência operacional mínima para qualquer comparação de robustez.

2. **Advances and Open Problems in Federated Learning** **[nuclear]**
   - *Foundations and Trends in ML 2021* — `FUNDAMENTO`
   - https://arxiv.org/abs/1912.04977
   - Survey canônico sobre otimização, privacidade, segurança, heterogeneidade e sistemas. Serve como mapa de conceitos e limitações do paradigma federado.

3. **Federated Learning: Challenges, Methods, and Future Directions** **[nuclear]**
   - *IEEE Signal Processing Magazine 2020* — `FUNDAMENTO`
   - https://arxiv.org/abs/1908.07873
   - Síntese acessível dos desafios estatísticos e sistêmicos de FL. Útil para introdução do artigo e para justificar por que dados não centralizados não eliminam risco.

4. **Federated Optimization in Heterogeneous Networks (FedProx)**
   - *MLSys 2020* — `FUNDAMENTO`
   - https://arxiv.org/abs/1812.06127
   - Introduz correção proximal para heterogeneidade estatística e de sistemas. Ajuda a separar problema de convergência de problema adversarial.

5. **SCAFFOLD: Stochastic Controlled Averaging for Federated Learning**
   - *ICML 2020* — `FUNDAMENTO`
   - https://arxiv.org/abs/1910.06378
   - Corrige client drift com variáveis de controle. Importante porque degradação sob não-IID pode ocorrer mesmo sem adversário.

6. **On the Convergence of FedAvg on Non-IID Data**
   - *ICLR 2020* — `FUNDAMENTO`
   - https://arxiv.org/abs/1907.02189
   - Análise teórica de FedAvg sob heterogeneidade. Ajuda a interpretar por que partição Dirichlet altera utilidade e dispersão de atualizações.

7. **Adaptive Federated Optimization**
   - *ICLR 2021* — `FUNDAMENTO`
   - https://arxiv.org/abs/2003.00295
   - Introduz FedAdam/FedYogi/FedOpt. Não é defesa contra backdoor, mas é útil para distinguir robustez de otimização de robustez adversarial.

8. **A Field Guide to Federated Optimization** **[nuclear]**
   - *arXiv 2021* — `METODOLOGIA`
   - https://arxiv.org/abs/2107.06917
   - Guia empírico para desenho de experimentos federados. Fundamental para evitar comparações injustas de hiperparâmetros e interpretação incorreta de rodadas.


## Backdoors e envenenamento em machine learning e FL

Núcleo científico do projeto. A leitura deve ser feita com foco defensivo: entender ameaça, métricas e condições de avaliação, não operacionalizar ataques fora do simulador.

1. **BadNets: Identifying Vulnerabilities in the Machine Learning Model Supply Chain** **[nuclear]**
   - *IEEE Access 2019* — `BACKDOOR`
   - https://arxiv.org/abs/1708.06733
   - Referência clássica de backdoor em redes neurais e cadeia de suprimento de modelos. Estabelece a intuição de comportamento correto em dados limpos e comportamento-alvo sob trigger.

2. **Trojaning Attack on Neural Networks**
   - *NDSS 2018* — `BACKDOOR`
   - https://doi.org/10.14722/ndss.2018.23291
   - Mostra ataques trojan/backdoor em redes neurais sem depender apenas de dados rotulados incorretamente. Útil para expandir o modelo de ameaça conceitual.

3. **Backdoor Learning: A Survey** **[nuclear]**
   - *IEEE TNNLS 2024 / arXiv 2020* — `BACKDOOR`
   - https://arxiv.org/abs/2007.08745
   - Survey abrangente de ataques e defesas de backdoor. Fornece taxonomia para posicionar trigger, target, persistência, furtividade e avaliação.

4. **How To Backdoor Federated Learning** **[nuclear]**
   - *AISTATS 2020* — `BACKDOOR`
   - https://arxiv.org/abs/1807.00459
   - Referência central de model replacement e constrain-and-scale em FL. É a principal base conceitual das estratégias controladas simplificadas deste benchmark.

5. **Analyzing Federated Learning through an Adversarial Lens** **[nuclear]**
   - *ICML 2019* — `POISONING`
   - https://arxiv.org/abs/1811.12470
   - Analisa envenenamento direcionado e não direcionado em FL. Ajuda a separar objetivo de degradar utilidade de objetivo de induzir comportamento específico.

6. **Can You Really Backdoor Federated Learning?** **[nuclear]**
   - *NeurIPS FL Workshop 2019* — `BACKDOOR`
   - https://arxiv.org/abs/1911.07963
   - Estuda backdoors em configuração federada realista e avalia clipping e ruído fraco como mitigação. Importante para não superestimar nem subestimar o risco.

7. **DBA: Distributed Backdoor Attacks against Federated Learning** **[nuclear]**
   - *ICLR 2020* — `BACKDOOR`
   - https://openreview.net/forum?id=rkgyS0VFvr
   - Mostra que triggers podem ser distribuídos entre adversários, aumentando persistência e furtividade. Indica uma extensão futura importante do modelo de ameaça.

8. **Attack of the Tails: Yes, You Really Can Backdoor Federated Learning** **[nuclear]**
   - *NeurIPS 2020* — `BACKDOOR`
   - https://arxiv.org/abs/2007.05084
   - Explora exemplos de cauda/edge cases e demonstra que heterogeneidade pode favorecer backdoors difíceis de detectar. Essencial para conectar não-IID e segurança.

9. **Data Poisoning Attacks Against Federated Learning Systems** **[nuclear]**
   - *ESORICS 2020* — `POISONING`
   - https://arxiv.org/abs/2007.08432
   - Avalia envenenamento de dados direcionado em FL e discute detecção de participantes maliciosos. Relevante para separar data poisoning de model poisoning.

10. **Local Model Poisoning Attacks to Byzantine-Robust Federated Learning** **[nuclear]**
    - *USENIX Security 2020* — `POISONING`
    - https://arxiv.org/abs/1911.11815
    - Mostra que agregadores considerados robustos podem ser quebrados por ataques otimizados. Evita tratar median, trimmed mean ou Krum como solução universal.

11. **A Little Is Enough: Circumventing Defenses for Distributed Learning** **[nuclear]**
    - *NeurIPS 2019* — `POISONING`
    - https://arxiv.org/abs/1902.06156
    - Demonstra que ataques pequenos e dentro da variância podem contornar defesas estatísticas. Fundamental para entender furtividade e limites de distância como proxy.

12. **Manipulating the Byzantine: Optimizing Model Poisoning Attacks and Defenses for Federated Learning** **[nuclear]**
    - *NDSS 2021* — `POISONING`
    - https://www.ndss-symposium.org/ndss-paper/manipulating-the-byzantine-optimizing-model-poisoning-attacks-and-defenses-for-federated-learning/
    - Mostra ataques adaptados a agregadores e propõe DnC. Reforça a necessidade de avaliar defesa contra adversário adaptativo, não apenas ataque ingênuo.


## Agregação robusta, tolerância bizantina e mitigação

Baselines de defesa e suas hipóteses. O objetivo não é escolher um vencedor universal, mas medir trade-offs sob heterogeneidade e diferentes graus de comprometimento.

1. **Machine Learning with Adversaries: Byzantine Tolerant Gradient Descent (Krum)** **[nuclear]**
   - *NeurIPS 2017* — `AGREGACAO`
   - https://proceedings.neurips.cc/paper_files/paper/2017/hash/f4b9ec30ad9f68f89b29639786cb62ef-Abstract.html
   - Introduz Krum como seleção baseada em distâncias. Referência obrigatória para entender pressupostos bizantinos e custo de escolher apenas uma atualização.

2. **Byzantine-Robust Distributed Learning: Towards Optimal Statistical Rates** **[nuclear]**
   - *ICML 2018* — `AGREGACAO`
   - https://arxiv.org/abs/1803.01498
   - Base de mediana coordenada a coordenada e trimmed mean em aprendizado distribuído robusto. Fundamental para implementar e interpretar essas defesas.

3. **The Hidden Vulnerability of Distributed Learning in Byzantium (Bulyan)** **[nuclear]**
   - *ICML 2018* — `AGREGACAO`
   - https://arxiv.org/abs/1802.07927
   - Mostra vulnerabilidades de agregadores aparentemente robustos e propõe Bulyan. Ensina que defesa bizantina precisa ser avaliada contra ataques fortes.

4. **FLTrust: Byzantine-robust Federated Learning via Trust Bootstrapping** **[nuclear]**
   - *NDSS 2021* — `AGREGACAO`
   - https://arxiv.org/abs/2012.13995
   - Usa pequeno conjunto raiz no servidor para pontuar confiança. Importante para discutir quando o operador pode ou não manter dados de referência confiáveis.

5. **Mitigating Sybils in Federated Learning Poisoning (FoolsGold)** **[nuclear]**
   - *arXiv 2018* — `AGREGACAO`
   - https://arxiv.org/abs/1808.04866
   - Penaliza atualizações excessivamente semelhantes de sybils usando diversidade direcional. Relaciona scoring, collusion e heterogeneidade.

6. **FLAME: Taming Backdoors in Federated Learning** **[nuclear]**
   - *USENIX Security 2022* — `AGREGACAO`
   - https://www.usenix.org/conference/usenixsecurity22/presentation/nguyen
   - Combina clipping, clustering e ruído calibrado para reduzir backdoors. Importante porque inclui avaliação em intrusão IoT e mostra trade-off com utilidade.

7. **FLDetector: Defending Federated Learning Against Model Poisoning Attacks via Detecting Malicious Clients** **[nuclear]**
   - *KDD 2022* — `DETECCAO`
   - https://arxiv.org/abs/2207.09209
   - Detecta clientes por inconsistência temporal de atualizações. Inspira trust scoring longitudinal, embora exija validação em ambientes não-IID.

8. **The Limitations of Federated Learning in Sybil Settings**
   - *RAID 2020* — `DETECCAO`
   - https://www.usenix.org/conference/raid2020/presentation/fung
   - Discute limitações de defesas quando adversários criam múltiplas identidades. Importante para modelo de ameaça realista em ambientes cross-device.

9. **Practical Secure Aggregation for Privacy-Preserving Machine Learning** **[nuclear]**
   - *ACM CCS 2017* — `PRIVACIDADE`
   - https://eprint.iacr.org/2017/281
   - Agregação segura protege atualizações individuais, mas também pode reduzir visibilidade para detecção servidor-side. Essencial para discutir tensão privacidade–segurança.

10. **Differentially Private Federated Learning: A Client Level Perspective**
    - *NeurIPS Workshop 2017* — `PRIVACIDADE`
    - https://arxiv.org/abs/1712.07557
    - Conecta clipping e ruído à privacidade em nível de cliente. Importante porque clipping pode ser controle de segurança e mecanismo de privacidade, com finalidades diferentes.

11. **Deep Learning with Differential Privacy**
    - *ACM CCS 2016* — `PRIVACIDADE`
    - https://arxiv.org/abs/1607.00133
    - Base de DP-SGD. Ajuda a distinguir clipping como controle de magnitude de uma garantia formal de privacidade, que exige contabilidade de ruído e orçamento.


## Detecção de intrusão, dados e validade experimental em segurança

A segurança de rede impõe problemas específicos: raridade de ataques, distribuição temporal, vazamento, rotulagem imperfeita e baixa representatividade de datasets públicos.

1. **Outside the Closed World: On Using Machine Learning for Network Intrusion Detection** **[nuclear]**
   - *IEEE S&P 2010* — `IDS`
   - https://doi.org/10.1109/SP.2010.25
   - Crítica clássica ao uso acrítico de ML em NIDS. Fundamental para evitar claims de detecção que não se sustentam fora de benchmark fechado.

2. **Dos and Don'ts of Machine Learning in Computer Security** **[nuclear]**
   - *USENIX Security 2022* — `METODOLOGIA`
   - https://www.usenix.org/conference/usenixsecurity22/presentation/arp
   - Guia metodológico moderno para evitar vazamento, amostragem incorreta, métricas enganosas e validade externa fraca em segurança.

3. **A Survey of Network-based Intrusion Detection Data Sets** **[nuclear]**
   - *Computers & Security 2019* — `IDS`
   - https://doi.org/10.1016/j.cose.2018.12.010
   - Taxonomia e crítica de datasets de intrusão. Ajuda a escolher dados futuros e documentar limitações de representatividade.

4. **Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization (CICIDS2017)**
   - *ICISSP 2018* — `IDS`
   - https://doi.org/10.5220/0006639801080116
   - Paper original do CICIDS2017. Deve ser lido junto das auditorias críticas, não como garantia de qualidade.

5. **Troubleshooting an Intrusion Detection Dataset: the CICIDS2017 Case Study** **[nuclear]**
   - *IEEE S&P Workshops 2021* — `IDS`
   - https://doi.org/10.1109/SPW53761.2021.00009
   - Auditoria detalhada que mostra falhas de construção, extração e rotulagem do CICIDS2017. Imprescindível antes de usar esse dataset.

6. **UNSW-NB15: A Comprehensive Data Set for Network Intrusion Detection Systems**
   - *MilCIS 2015* — `IDS`
   - https://doi.org/10.1109/MilCIS.2015.7348942
   - Paper do dataset UNSW-NB15. Útil como candidato público futuro, desde que particionamento temporal/federado seja documentado.

7. **Testing Intrusion Detection Systems: A Critique of the 1998 and 1999 DARPA Evaluations** **[nuclear]**
   - *ACM TISSEC 2000* — `IDS`
   - https://www.icir.org/vern/cs261n/papers/TISSEC-mchugh-critique.pdf
   - Crítica histórica à avaliação de IDS, DOI ACM 10.1145/382912.382923. Mostra que problemas de benchmark em segurança são antigos e continuam relevantes.

8. **Federated Learning for Intrusion Detection System: Concepts, Challenges and Future Directions** **[nuclear]**
   - *Computer Communications 2022* — `IDS`
   - https://arxiv.org/abs/2106.09527
   - Survey específico de FL para IDS. Posiciona lacunas de avaliação, heterogeneidade, privacidade e robustez.

9. **Intrusion Detection based on Federated Learning: a systematic review** **[nuclear]**
   - *arXiv 2023* — `IDS`
   - https://arxiv.org/abs/2308.09522
   - Revisão sistemática de IDS federados, com taxonomia de modelos, datasets, agregadores e bibliotecas. Útil para mapear trabalhos relacionados.

10. **The Precision-Recall Plot Is More Informative than the ROC Plot when Evaluating Binary Classifiers on Imbalanced Datasets** **[nuclear]**
    - *PLOS ONE 2015* — `METODOLOGIA`
    - https://doi.org/10.1371/journal.pone.0118432
    - Justifica uso de precision, recall e curvas PR em classes raras. Relevante para ataques minoritários e falsos positivos operacionais.


## Governança, uso responsável e tradução para produto

O projeto precisa conectar evidência científica a operação real sem exagerar claims. Estas fontes ajudam a estruturar risco, governança, monitoramento e linguagem de produto.

1. **NIST Adversarial Machine Learning: A Taxonomy and Terminology of Attacks and Mitigations** **[nuclear]**
   - *NIST AI 100-2e2023* — `PRODUTO`
   - https://csrc.nist.gov/pubs/ai/100/2/e2023/final
   - Taxonomia oficial de ataques e mitigações em ML. Útil para padronizar nomes como poisoning, evasion e backdoor no artigo e no produto.

2. **NIST AI Risk Management Framework 1.0** **[nuclear]**
   - *NIST 2023* — `PRODUTO`
   - https://www.nist.gov/itl/ai-risk-management-framework
   - Estrutura govern, map, measure e manage. Apoia tradução de riscos técnicos para processos organizacionais e pilotos controlados.

3. **MITRE ATLAS** **[nuclear]**
   - *MITRE* — `PRODUTO`
   - https://atlas.mitre.org/
   - Base de táticas e técnicas contra sistemas de aprendizado de máquina. Ajuda SOC e threat intelligence a comunicar cenários adversariais sem inventar terminologia.

4. **OWASP Machine Learning Security Top Ten**
   - *OWASP* — `PRODUTO`
   - https://owasp.org/www-project-machine-learning-security-top-ten/
   - Lista prática de riscos de ML. Útil para revisar se o blueprint cobre casos operacionais sem transformar o repositório em manual ofensivo.

5. **Model Cards for Model Reporting**
   - *FAccT 2019* — `PRODUTO`
   - https://arxiv.org/abs/1810.03993
   - Propõe documentação de uso, métricas, limitações e contextos de modelos. Inspira relatórios de evidência e comunicação responsável.

6. **Datasheets for Datasets** **[nuclear]**
   - *Communications of the ACM 2021 / arXiv 2018* — `METODOLOGIA`
   - https://arxiv.org/abs/1803.09010
   - Modelo de documentação de origem, composição, uso e riscos de datasets. Essencial para ingestão futura de dados públicos.


## Arquivos auxiliares

- `bibliografia/flids_resilience_refs.csv`: tabela estruturada com tags e anotações.
- `bibliografia/flids_resilience_refs.bib`: esqueleto BibTeX; enriqueça com autores/DOI antes da submissão.
- `FLIDSResilience_Bibliografia_Anotada.pdf`: versão PDF consolidada para leitura offline.
