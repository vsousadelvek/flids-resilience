# 05 — Armadilhas metodológicas e de engenharia

Este arquivo antecipa erros que podem invalidar resultados, inflar claims ou criar dependência indevida.

## 1. Confundir smoke test com evidência científica

**Erro:** usar uma execução curta para afirmar que uma defesa funciona.  
**Correção:** smoke test valida pipeline, não hipótese. Evidência exige matriz, seeds, baselines, análise de incerteza e revisão.

## 2. Vazamento de normalização

**Erro:** calcular média/desvio usando treino e teste juntos.  
**Correção:** estimar normalização apenas no treino e aplicar ao teste. O starter code segue essa regra.

## 3. Medir BSR com denominador errado

**Erro:** incluir exemplos cuja classe verdadeira já é o alvo, inflando sucesso.  
**Correção:** excluir a classe-alvo do denominador e reportar número de exemplos avaliados.

## 4. Comparar células com partições diferentes

**Erro:** atribuir diferença ao agregador quando cada cenário usou outra divisão de dados.  
**Correção:** fixar seed e partição dentro de comparações emparelhadas; alterar apenas o fator analisado.

## 5. Tratar heterogeneidade como ruído irrelevante

**Erro:** interpretar falsos positivos sem considerar clientes benignos não-IID.  
**Correção:** analisar alpha de Dirichlet como variável independente e reportar fairness/distribuição por cliente.

## 6. Assumir que Krum é universalmente robusto

**Erro:** usar Krum sem verificar número presumido de bizantinos, dimensão, dispersão benigna e degeneração para poucos clientes.  
**Correção:** reportar pressupostos e comparar com mediana, trimmed mean e clipping.

## 7. Otimizar hiperparâmetros no mesmo conjunto usado para conclusão

**Erro:** escolher threshold de detecção depois de observar o resultado final e reportá-lo como desempenho independente.  
**Correção:** separar células de desenvolvimento e confirmação ou usar validação cruzada temporal/organizacional documentada.

## 8. Confundir furtividade geométrica com invisibilidade real

**Erro:** afirmar que uma atualização é indetectável porque a distância L2 é pequena.  
**Correção:** apresentar stealth score como proxy. Detectores semânticos, históricos e robustos podem usar outros sinais.

## 9. Ignorar utilidade limpa

**Erro:** comemorar BSR baixo mesmo quando o classificador perde capacidade de detectar ataques reais.  
**Correção:** analisar CAD, F1 macro, recall por classe e fairness junto com BSR.

## 10. Ignorar classes minoritárias

**Erro:** usar apenas accuracy ou F1 ponderado, mascarando colapso em exfiltração/C2.  
**Correção:** reportar F1 e recall por classe e matriz de confusão agregada quando apropriado.

## 11. Tratar custo de comunicação como custo total de produto

**Erro:** usar bytes de parâmetros como se representassem CPU, memória, armazenamento, auditoria, engenharia e operação.  
**Correção:** rotular como custo idealizado e criar métricas separadas de produto.

## 12. Commitar artefatos locais

**Erro:** versionar `runs/`, datasets, checkpoints, caches, segredos ou caminhos pessoais.  
**Correção:** respeitar `.gitignore`, revisar `git status` e manter resultados fora do controle de versão.

## 13. Criar dependência aparente de outro projeto

**Erro:** copiar código, texto ou estrutura específica de repositório alheio, fazendo o estudo parecer derivado.  
**Correção:** implementar de forma autônoma, citar literatura pública e tratar qualquer integração futura como extensão opcional.

## 14. Transformar avaliação defensiva em manual operacional

**Erro:** documentar passos para comprometer clientes, evitar defesas reais ou manipular sistemas de terceiros.  
**Correção:** limitar descrição ao simulador, enfatizar mitigação e consultar [docs/RESPONSIBLE_USE.md](docs/RESPONSIBLE_USE.md).

## 15. Escolher resultados favoráveis

**Erro:** descartar seeds ou agregadores que contradizem a narrativa.  
**Correção:** preregistrar critérios de inclusão/exclusão e registrar qualquer exclusão com justificativa.

## 16. Misturar objetivo de produto com resultado científico

**Erro:** ajustar benchmark para demonstrar valor comercial ou reivindicar eficácia de um MVP antes de validação.  
**Correção:** manter pesquisa e blueprint separados; claims de produto devem ser condicionais e rastreáveis às evidências.

## 17. Não registrar ambiente

**Erro:** não saber qual versão de código ou configuração produziu uma figura.  
**Correção:** registrar hash de commit local, configuração resolvida, seed e versões relevantes no relatório experimental.

## 18. Generalizar de dados sintéticos para redes reais

**Erro:** afirmar eficácia operacional com base apenas em fluxos sintéticos.  
**Correção:** tratar dados sintéticos como validação controlada; planejar replicação em dados públicos e piloto autorizado antes de generalização.

## 19. Não considerar privacidade

**Erro:** assumir que aprendizado federado automaticamente garante privacidade.  
**Correção:** distinguir não centralização de dados de proteção formal contra inferência. Este benchmark não afirma resolver privacidade.

## 20. Confundir detecção simples com produto pronto

**Erro:** usar o baseline de norma/distância como se fosse um detector comercial completo.  
**Correção:** especificar no MVP que trust scoring operacional exige validação, calibragem, política, auditoria e integração real.
