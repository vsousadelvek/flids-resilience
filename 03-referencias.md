# 03 — Referências iniciais

Esta lista prioriza fontes oficiais, páginas de anais e arXiv. Ela não é uma revisão sistemática final. Antes da submissão de qualquer manuscrito, metadados devem ser verificados novamente em BibTeX obtido das fontes oficiais. Não incluir DOI ou identificador sem confirmação direta.

## Aprendizado federado fundamentos

1. **McMahan, B.; Moore, E.; Ramage, D.; Hampson, S.; Arcas, B. A. y.** *Communication-Efficient Learning of Deep Networks from Decentralized Data.* AISTATS, 2017.  
   arXiv: https://arxiv.org/abs/1602.05629  
   Relevância: apresenta FedAvg e formula o cenário clássico de aprendizado federado.

2. **Kairouz, P. et al.** *Advances and Open Problems in Federated Learning.* Foundations and Trends in Machine Learning, 2021.  
   arXiv: https://arxiv.org/abs/1912.04977  
   Relevância: visão ampla de heterogeneidade, privacidade, comunicação, robustez e problemas abertos.

## Ataques de envenenamento e backdoor

3. **Bagdasaryan, E.; Veit, A.; Hua, Y.; Estrin, D.; Shmatikov, V.** *How To Backdoor Federated Learning.* AISTATS, 2020.  
   PMLR: https://proceedings.mlr.press/v108/bagdasaryan20a.html  
   arXiv: https://arxiv.org/abs/1807.00459  
   Relevância: model replacement e discussão central sobre backdoors em agregação federada.

4. **Bhagoji, A. N.; Chakraborty, S.; Mittal, P.; Calo, S.** *Analyzing Federated Learning through an Adversarial Lens.* ICML, 2019.  
   PMLR: https://proceedings.mlr.press/v97/bhagoji19a.html  
   arXiv: https://arxiv.org/abs/1811.12470  
   Relevância: envenenamento direcionado de modelo e avaliação de defesas.

5. **Sun, Z.; Kairouz, P.; Suresh, A. T.; McMahan, H. B.** *Can You Really Backdoor Federated Learning?* 2019/2020.  
   arXiv: https://arxiv.org/abs/1912.07977  
   Relevância: análise crítica de condições, magnitude e detectabilidade de backdoors.

## Agregação robusta e aprendizado bizantino

6. **Blanchard, P.; El Mhamdi, E. M.; Guerraoui, R.; Stainer, J.** *Machine Learning with Adversaries: Byzantine Tolerant Gradient Descent.* NeurIPS, 2017.  
   arXiv: https://arxiv.org/abs/1703.02757  
   Relevância: Krum e fundamentos de seleção robusta por distância.

7. **Yin, D.; Chen, Y.; Ramchandran, K.; Bartlett, P.** *Byzantine-Robust Distributed Learning: Towards Optimal Statistical Rates.* ICML, 2018.  
   arXiv: https://arxiv.org/abs/1803.01498  
   Relevância: mediana coordenada a coordenada e trimmed mean em aprendizado distribuído robusto.

8. **Cao, X.; Fang, M.; Liu, J.; Gong, N. Z.** *FLTrust: Byzantine-robust Federated Learning via Trust Bootstrapping.* NDSS, 2021.  
   arXiv: https://arxiv.org/abs/2012.13995  
   Relevância: uso de dados raiz confiáveis servidor-side como referência de robustez; importante para comparar pressupostos de produto.

## Revisões e taxonomias de segurança

9. **Lyu, L.; Yu, H.; Yang, Q.** *Threats to Federated Learning: A Survey.* 2020.  
   arXiv: https://arxiv.org/abs/2003.02133  
   Relevância: taxonomia de ameaças de envenenamento e privacidade.

10. **Mothukuri, V.; Parizi, R. M.; Pouriyeh, S.; Huang, Y.; Dehghantanha, A.; Srivastava, G.** *A survey on security and privacy of federated learning.* Future Generation Computer Systems, 115, 619–640, 2021.  
    ScienceDirect: https://www.sciencedirect.com/science/article/abs/pii/S0167739X20329848  
    Relevância: revisão ampla de segurança, privacidade e trade-offs.

## Dados públicos candidatos para extensão futura

11. **CIC-IDS2017 — Canadian Institute for Cybersecurity.**  
    Página oficial: https://www.unb.ca/cic/datasets/ids-2017.html  
    Relevância: conjunto público frequentemente usado em NIDS. Uso futuro exige documentação de licença, pré-processamento, limitações e divisão clientes/temporal.

12. **UNSW-NB15 — University of New South Wales Canberra.**  
    Página oficial: https://research.unsw.edu.au/projects/unsw-nb15-dataset  
    Relevância: conjunto público para avaliação de NIDS. Uso futuro exige análise crítica de vazamento, duplicatas e representatividade.

## Leitura complementar prioritária

- Trabalhos posteriores sobre model poisoning otimizado e avaliação de defesas bizantinas devem ser adicionados após verificação bibliográfica formal.
- Literatura de fairness em aprendizado federado deve ser incorporada antes de interpretar métricas por cliente como equidade substantiva.
- Literatura de segurança em NIDS deve ser usada para calibrar classes, custos de erro e validade ecológica; classes sintéticas deste starter code não substituem taxonomias operacionais reais.

## Regras de citação do projeto

1. Nunca copiar texto de artigos sem aspas e citação.
2. Não inventar DOI, volume, páginas ou ano.
3. Preferir arXiv, PMLR, NeurIPS, NDSS, páginas de editoras e repositórios oficiais de datasets.
4. Registrar data de acesso quando a fonte for uma página mutável.
5. Distinguir referência usada para método, referência usada para contexto e referência apenas citada em revisão.
