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

**Correção:** registrar hash/tag de commit quando a campanha estiver versionada, configuração resolvida, seed e versões relevantes no relatório experimental. O `summary.json` já guarda versões de pacote/Python/NumPy/PyTorch e plataforma, mas não substitui controle de versão do código nem registra automaticamente alterações locais não commitadas.

## 18. Generalizar de dados sintéticos para redes reais

**Erro:** afirmar eficácia operacional com base apenas em fluxos sintéticos.

**Correção:** tratar dados sintéticos como validação controlada; planejar replicação em dados públicos e piloto autorizado antes de generalização.

## 19. Não considerar privacidade

**Erro:** assumir que aprendizado federado, por si só, garante privacidade.

**Correção:** distinguir não centralização de dados de proteção formal contra inferência. Este benchmark não afirma resolver privacidade.

## 20. Confundir detecção simples com produto pronto

**Erro:** usar o baseline de norma/distância como se fosse um detector comercial completo.

**Correção:** especificar no MVP que trust scoring operacional exige validação, calibragem, política, auditoria e integração real.

## 21. Confundir ausência de efeito com implementação correta

**Erro:** quando um ataque não altera BSR, concluir imediatamente que a defesa é forte.

**Correção:** verificar primeiro se o mecanismo controlado foi ativado, se clientes comprometidos participaram, se poison fraction não é trivial e se o baseline benigno foi corretamente emparelhado. Uma execução sem efeito pode ser erro de configuração, não defesa eficaz.

## 22. Testar apenas ataques extremos

**Erro:** usar apenas scaling grande, que qualquer detector geométrico simples consegue notar.

**Correção:** incluir constrain-and-scale e estudos de sensibilidade de magnitude. A pergunta interessante é como a defesa se comporta quando o adversário tenta permanecer dentro da distribuição benigna.

## 23. Ignorar adversário adaptativo

**Erro:** avaliar clipping, mediana ou Krum somente contra ataques que ignoram a defesa.

**Correção:** reconhecer a limitação e, se possível, implementar variações adaptativas ou discutir literatura que mostra quebra de defesas. Nunca declarar robustez universal.

## 24. Escolher threshold olhando o teste final

**Erro:** testar vários thresholds, escolher o melhor e reportar precision/recall como se fosse independente.

**Correção:** separar dados/células de desenvolvimento e confirmação, ou reportar a curva completa de sensibilidade. Se não houver validação independente, chamar de análise exploratória.

## 25. Usar média sem dispersão

**Erro:** reportar média de três seeds sem desvio, mediana ou intervalo.

**Correção:** usar mediana, desvio padrão, IQR ou intervalo bootstrap documentado. Pequenas diferenças podem ser instáveis.

## 26. Confundir significância com importância

**Erro:** destacar p-valor pequeno para efeito minúsculo ou ignorar efeito grande por falta de poder estatístico.

**Correção:** reportar magnitude de efeito, incerteza e relevância operacional. Em benchmark exploratório, não transformar inferência em ritual automático.

## 27. Avaliar BSR somente na rodada final

**Erro:** ignorar instalação e persistência temporal do backdoor.

**Correção:** analisar BSR por rodada, inclusive depois de mudanças de participação adversarial. O comportamento temporal pode ser mais informativo que um único ponto final.

## 28. Não distinguir correlação de participação

**Erro:** atribuir melhoria à defesa quando clientes adversariais participaram de menos rodadas por amostragem aleatória.

**Correção:** registrar participação por rodada e considerar cenários de participação fixa e aleatória.

## 29. Tratar cinco clientes como cenário enterprise

**Erro:** generalizar diretamente resultados de cinco clientes para centenas de tenants.

**Correção:** apresentar cinco clientes como cenário controlado de laboratório. Discutir escalabilidade como limitação e trabalho futuro.

## 30. Misturar heterogeneidade estatística com heterogeneidade de sistemas

**Erro:** usar não-IID para explicar problemas que são de disponibilidade, latência ou capacidade computacional.

**Correção:** nomear corretamente a variável. Este benchmark inicial controla principalmente heterogeneidade estatística, não heterogeneidade de infraestrutura.

## 31. Usar weighted-F1 para esconder falhas

**Erro:** reportar weighted-F1 alto enquanto recall de uma classe crítica é baixo.

**Correção:** apresentar macro-F1, recall por classe e matriz de confusão. Weighted-F1 pode complementar, não substituir.

## 32. Não auditar o trigger

**Erro:** assumir que qualquer vetor de features alterado representa backdoor realista.

**Correção:** documentar valores, unidades, escala e plausibilidade. Em dados sintéticos, deixar claro que é trigger artificial.

## 33. Ignorar dependências temporais de fluxo

**Erro:** futuramente embaralhar fluxos reais sem considerar tempo, causando vazamento de sessões ou campanhas entre treino/teste.

**Correção:** ao sair do sintético, planejar split temporal/organizacional e documentar granularidade de fluxo.

## 34. Reportar apenas o servidor

**Erro:** ignorar custo e impacto em clientes individuais.

**Correção:** incluir fairness, participação, custo local quando relevante e métricas por cliente. Em MSSP, cada cliente pode ser um tenant com impacto contratual distinto.

## 35. Omitir decisões de engenharia

**Erro:** não informar batch size, learning rate, épocas locais, arquitetura ou thread count.

**Correção:** a configuração resolvida deve conter tudo. No texto, destacar os fatores que mais afetam interpretação.

## 36. Confundir clipping de segurança com privacidade diferencial

**Erro:** afirmar que clipping fornece privacidade.

**Correção:** clipping é necessário em DP-SGD, mas privacidade diferencial exige ruído calibrado e contabilidade de epsilon/delta. No benchmark, clipping é controle de magnitude, não garantia de privacidade.

## 37. Assumir que agregação segura resolve poisoning

**Erro:** tratar criptografia como defesa contra cliente malicioso.

**Correção:** agregação segura protege confidencialidade de atualizações, mas um cliente ainda pode enviar contribuição envenenada. Ela pode inclusive reduzir visibilidade de detecção.

## 38. Ignorar custo de falsos positivos

**Erro:** otimizar recall de detecção sem medir impacto de excluir clientes benignos.

**Correção:** reportar FPR, número absoluto de falsos positivos e fairness após possíveis exclusões. Em produção, falso positivo pode significar tenant sem proteção.

## 39. Não separar evidência sintética de blueprint

**Erro:** colocar resultado de smoke test diretamente no pitch de produto.

**Correção:** usar linguagem condicional: “benchmark pretende avaliar”, “protótipo conceitual”, “a validar em piloto”. Apenas evidências reais sustentam claims.

## 40. Não preparar reprodução limpa

**Erro:** validar apenas no diretório de desenvolvimento com caches, runs antigos e arquivos locais.

**Correção:** antes de concluir marcos, reproduzir em diretório limpo ou ambiente novo, seguindo apenas a documentação pública do repositório.

## 41. Interpretar shard de teste como distribuição local exata

**Erro:** assumir que o shard de teste de um cliente reproduz exatamente a distribuição de treinamento daquele cliente.

**Correção:** no starter code, os exemplos de teste são disjuntos do treino, mas a atribuição deles aos clientes é alocada para aproximar a distribuição de treinamento do mesmo cliente por regra de maior resto. Essa correspondência é limitada por contagens inteiras e pela reparação de shards vazios. Comparar `train_class_counts` e `test_class_counts` antes de interpretar fairness; se a pergunta exigir correspondência estratificada exata, redesenhar a partição e documentar a mudança.

## 42. Tratar cliente-rodada como cliente independente

**Erro:** somar flags de detecção ao longo das rodadas e interpretar o total como se fosse uma amostra de clientes únicos independentes.

**Correção:** declarar que a unidade é cliente-rodada. Um mesmo cliente participando de várias rodadas contribui várias observações temporalmente correlacionadas. Para inferência sobre clientes únicos, agregar por cliente antes ou usar modelo estatístico explicitamente justificado.

## 43. Interpretar zero por denominador ausente como desempenho ruim

**Erro:** ler `recall=0.0` em uma rodada benigna como se o detector tivesse perdido um ataque, quando na verdade não havia participante comprometido no denominador.

**Correção:** sempre inspecionar `tp`, `fp`, `tn`, `fn`, participantes e comprometidos. No simulador, razões com denominador inexistente são registradas como `0.0` por convenção; esse zero é codificação tabular, não evidência de falha ou sucesso.
