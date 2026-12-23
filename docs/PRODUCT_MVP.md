# MVP — Trust & Robust Aggregation Gateway

## 1. Posicionamento do MVP

O MVP é um protótipo servidor-side, offline/on-premise, para avaliar lotes de atualizações federadas antes da agregação. Ele traduz o benchmark em uma arquitetura defensiva comercializável, mas **não é ainda um produto validado**.

Nome de trabalho sujeito a verificação: **SEC365 FLIDS Resilience — Trust & Robust Aggregation Gateway**.

## 2. Problema que o MVP resolve

Um operador de FL-NIDS precisa decidir, em cada rodada, quais atualizações aceitar, clipar, revisar ou excluir. Sem um gateway, essa decisão fica implícita no agregador e não produz evidência auditável.

## 3. Escopo funcional do MVP

### 3.1 Entrada

- Lote de atualizações em formato local controlado.
- Metadados de cliente e rodada.
- Peso/número de exemplos declarado pelo cliente.
- Política YAML.
- Estado de reputação opcional por cliente.

### 3.2 Processamento

- Validação estrutural e de dimensão.
- Cálculo de norma e distâncias.
- Screening com threshold configurável.
- Atualização de score de confiança.
- Agregação robusta configurável.
- Decisão por cliente e decisão agregada da rodada.

### 3.3 Saída

- Update agregado ou decisão de rejeição.
- Flags e scores por cliente.
- Explicação mínima por fatores.
- Registro de auditoria.
- Relatório JSON/CSV.
- Métricas de política e execução.

## 4. Módulos do MVP

| Módulo | Responsabilidade | Estado no blueprint |
|---|---|---|
| Policy Engine | validar YAML, defaults e versão | especificado |
| Batch Intake | ler lote local de updates | especificado |
| Screening | norma/distância e flags | especificado, inspirado no benchmark |
| Trust Ledger | score temporal por cliente | especificado |
| Aggregation Core | aplicar regra robusta | especificado e parcialmente representado no starter code |
| Decision Engine | aceitar/clipar/revisar/excluir | especificado |
| Audit Store | persistir evidência | especificado |
| Report Exporter | JSON/CSV e resumo operacional | especificado |
| API | endpoints REST futuros | contrato inicial |

## 5. Fluxo operacional conceitual

1. Operador carrega política.
2. Gateway valida política e dimensões esperadas.
3. Lote de uma rodada é recebido.
4. Atualizações inválidas são rejeitadas estruturalmente.
5. Scores de anomalia são calculados.
6. Trust Ledger combina evidência atual e histórico.
7. Política decide ação por cliente.
8. Agregador robusto processa atualizações admitidas.
9. Resultado e evidências são persistidos.
10. Relatório é exportado para operação.

O modo inicial deve ser **monitoramento**. Nesse modo, nenhuma exclusão é aplicada sem revisão humana, inclusive depois de calibração de threshold.

## 6. Critérios de aceite do MVP

### Funcionais

- Validar política inválida com erro claro.
- Processar lote sintético sem dependência de rede externa.
- Produzir decisão determinística para mesma entrada e seed.
- Registrar agregador, threshold, scores e ações.
- Executar pelo menos FedAvg, clipping, mediana, trimmed mean e Krum-like.
- Exportar relatório completo.

### Não funcionais

- Execução local em CPU.
- Sem dados brutos de fluxo.
- Logs sem segredos.
- Retenção configurável.
- Testes offline.
- Documentação de limitações.

### Segurança e governança

- Nenhum enforcement destrutivo por padrão.
- Revisão humana para quarentena.
- Separação entre modo laboratório e modo piloto.
- Não coletar dados pessoais.

## 7. Não-escopo do MVP

- Coleta de pacotes ou fluxos.
- Treinamento federado completo de produção.
- Interface web rica.
- Proteção formal de privacidade.
- Resposta automática irreversível.
- Integração com redes reais sem piloto autorizado.
- Claims de detecção universal.

## 8. Métricas de validação do MVP

### Métricas técnicas

- latência de avaliação por lote;
- throughput de updates por segundo;
- taxa de lotes rejeitados por erro estrutural;
- cobertura de auditoria;
- reprodutibilidade de decisões.

### Métricas de segurança em laboratório

- redução de BSR em relação a FedAvg;
- CAD introduzido pela política;
- recall de clientes comprometidos simulados;
- FPR em clientes benignos não-IID.

### Métricas de usabilidade no piloto

- tempo para interpretar um alerta;
- tempo para alterar política;
- número de decisões contestadas pelo operador;
- utilidade percebida pelo SOC.

## 9. Integrações futuras

- Orquestradores de aprendizado federado.
- SIEM/SOAR.
- Armazenamento imutável de auditoria.
- Sistemas NIDS externos.
- Plataformas externas de aprendizado federado somente como integrações opcionais futuras, após validação independente e análise de compatibilidade. Nenhuma é dependência do MVP.

## 10. Modelo de empacotamento inicial

- Container ou serviço local Linux/Windows.
- API REST documentada em `product/api_contract.yaml`.
- CLI para operação em laboratório.
- Políticas YAML versionadas.
- Relatórios portáveis.

## 11. Critérios para sair do MVP para piloto

1. Benchmark sintético completo analisado.
2. Pelo menos um dataset público incorporado com documentação.
3. FPR e utilidade medidos sob heterogeneidade.
4. API estável em testes de integração local.
5. Modo monitoramento executado em ambiente federado de laboratório.
6. Comprador/usuário piloto definido.
7. Critérios de sucesso e parada assinados.
8. Revisão de uso responsável concluída.

## 12. Riscos específicos do MVP

| Risco | Mitigação |
|---|---|
| Score interpretado como veredito | rotular como sinal investigativo e exigir revisão |
| Falso positivo em cliente não-IID | monitoramento, reputação temporal e calibração |
| Defesa reduz utilidade | medir CAD e recall por classe em todas as políticas |
| Complexidade de integração | começar com ingestão de lote offline |
| Expectativa comercial inflada | claims condicionais e limitações explícitas |
