# 08 — Blueprint de produto

> **Nome provisório:** SEC365 FLIDS Resilience. O nome do módulo conceitual é **Trust & Robust Aggregation Gateway**. Ambos exigem checagem de homônimos, marcas, domínios e disponibilidade antes de uso comercial.

## 1. Visão

Um módulo servidor-side que aumenta a capacidade de um operador de FL-NIDS de **avaliar, conter e auditar atualizações de clientes** antes da agregação. O produto não promete impedir todos os ataques; ele oferece controles de robustez, observabilidade e evidências operacionais para reduzir risco.

## 2. Comprador e usuários

### Comprador econômico

- MSSP que treina modelos para múltiplos clientes;
- operadora ou provedor que agrega dados/telemetria de filiais;
- organização com SOC central e unidades distribuídas;
- fornecedor de NIDS que pretende adicionar treinamento federado.

### Usuários diretos

- engenheiro de detecção;
- líder de SOC;
- cientista/engenheiro de ML de segurança;
- time de resposta a incidentes;
- compliance/auditoria em implantações reguladas.

## 3. Dor comprável

Operadores que adotam FL para NIDS enfrentam perguntas difíceis:

- Como confiar em clientes que não enviam dados brutos?
- Como impedir que uma minoria de atualizações domine o modelo global?
- Como distinguir heterogeneidade legítima de comportamento anômalo?
- Como auditar decisões de agregação após um incidente?
- Como escolher entre FedAvg e defesas robustas sem evidência contextual?
- Como demonstrar diligência a clientes, auditoria ou reguladores?

A dor comprável não é “medo genérico de backdoor”; é a falta de controle, observabilidade e evidência na fronteira de agregação.

## 4. Proposta de valor

**Reduzir o risco operacional de agregação federada por meio de políticas declarativas, pontuação de confiança, agregadores robustos, auditoria imutável e relatórios acionáveis — sem exigir acesso a dados brutos dos clientes.**

A proposta é intencionalmente cautelosa: o produto apoia mitigação e investigação, não garante prevenção universal.

## 5. Módulos conceituais

### 5.1 Policy Engine

- Política YAML versionada.
- Seleção de agregador e hiperparâmetros.
- Limites de norma e thresholds de revisão.
- Política por tenant, ambiente ou tipo de modelo.
- Modo simulação, monitoramento ou enforcement.

### 5.2 Client Trust Scoring

- Scores por cliente baseados em norma, distância, histórico e consistência.
- Reputação temporal com decaimento.
- Separação entre sinal de heterogeneidade e sinal de anomalia.
- Explicações mínimas: quais fatores contribuíram para o score.

### 5.3 Robust Aggregation Core

- FedAvg controlado;
- clipping;
- mediana;
- trimmed mean;
- Krum/Multi-Krum;
- caminho para regras híbridas e comparação offline.

### 5.4 Decision & Quarantine Layer

- Aceitar atualização;
- aceitar com clipping;
- marcar para revisão;
- excluir da rodada;
- pausar cliente conforme política;
- registrar decisão e justificativa.

Em modo monitoramento, quarentena ou exclusão não deve ser aplicada sem revisão humana, porque falsos positivos podem excluir clientes legítimos. Qualquer enforcement mais restritivo em fase posterior exige validação operacional, governança, contestação e trilha de auditoria.

### 5.5 Audit & Evidence Store

- Configuração e versão da política;
- hashes e metadados de updates;
- scores, decisões e agregador aplicado;
- linha do tempo por rodada;
- trilha exportável para investigação.

### 5.6 Reports & Operations

- Relatório por rodada, cliente e tenant;
- alertas para SOC;
- métricas de utilidade do modelo quando rótulos de validação estiverem disponíveis;
- dashboards de distribuição, custo e fairness.

### 5.7 API e integrações futuras

- API REST para validação de política, avaliação de rodadas, decisões, trust scores e relatórios;
- exportação para SIEM/SOAR;
- integração futura com orquestradores FL;
- integração opcional com sistemas de pesquisa apenas após contratos estáveis.

## 6. Diferenciais potenciais

1. **Foco específico em FL-NIDS**, não apenas FL genérico.
2. **Benchmark reproducível** embasando escolhas de defesa.
3. **Política declarativa e auditável**, útil para operação enterprise.
4. **Separação entre heterogeneidade e ataque**, com métricas por cliente.
5. **Relatórios orientados a SOC** e não apenas métricas acadêmicas.
6. **Minimização de dados por arquitetura:** operação sobre metadados/atualizações no servidor, sem exigir fluxos brutos; isso reduz exposição, mas não constitui garantia formal de privacidade.
7. **Independência tecnológica:** blueprint não preso a um framework ou repositório específico.

Esses são diferenciais pretendidos, não evidência comercial até validação.

## 7. Limites de claim

O produto não pode afirmar inicialmente que:

- detecta todo backdoor;
- impede todo envenenamento;
- garante privacidade;
- elimina necessidade de investigação humana;
- funciona em qualquer rede sem calibração;
- é superior a todas as defesas existentes;
- oferece conformidade regulatória por si só.

Claims aceitáveis antes do piloto devem usar formulações como:

- “implementa controles de agregação robusta configuráveis”;
- “fornece telemetria e auditoria para investigação”;
- “foi avaliado em benchmark sintético controlado”;
- “pode reduzir influência de atualizações extremas sob condições documentadas”.

## 8. MVP

O MVP detalhado está em [docs/PRODUCT_MVP.md](docs/PRODUCT_MVP.md), [product/mvp_spec.yaml](product/mvp_spec.yaml) e [product/api_contract.yaml](product/api_contract.yaml).

Escopo central:

1. validação de política YAML;
2. ingestão local de lote de atualizações em formato controlado;
3. scoring simples por cliente;
4. agregação robusta configurável;
5. decisão auditável;
6. relatório JSON/CSV;
7. API inicial em modo laboratório.

Fora do MVP:

- integração com clientes reais de FL;
- coleta de tráfego;
- resposta automática destrutiva;
- garantias formais de privacidade;
- dashboard web completo;
- enforcement em produção sem piloto.

## 9. Roadmap

### Fase 0 — Evidência científica

- Completar campanha experimental.
- Identificar trade-offs por heterogeneidade e fração comprometida.
- Estabelecer limites de detecção e falsos positivos.

### Fase 1 — Protótipo offline

- CLI/API local para avaliar lotes de atualizações.
- Política YAML e auditoria.
- Relatórios exportáveis.
- Testes sintéticos e dados públicos.

### Fase 2 — Piloto controlado

- Integração com um ambiente federado de laboratório.
- Operação em modo monitoramento, sem exclusão aplicada sem revisão humana.
- Medição de falsos positivos, utilidade e tempo de análise.
- Entrevistas com operadores.

### Fase 3 — Beta operacional

- Integrações SIEM/SOAR.
- Controle por tenant e retenção.
- Alertas explicáveis.
- Hardening, observabilidade e permissões.

### Fase 4 — Produto comercial

- Pacote implantável on-premise ou VPC.
- Suporte a políticas versionadas.
- SLA e documentação operacional.
- Evidências de eficácia validadas em pilotos.

## 10. Métricas de produto

### Métricas de segurança

- recall de atualizações maliciosas em teste controlado;
- taxa de falsos positivos em clientes benignos;
- redução relativa de BSR por política;
- aumento de CAD por política;
- tempo até identificar cliente persistentemente anômalo.

### Métricas operacionais

- latência de decisão por rodada;
- custo computacional por update;
- disponibilidade do gateway;
- número de decisões revertidas/manualmente revisadas;
- proporção de clientes em quarentena indevidamente.

### Métricas de valor

- redução de tempo de investigação;
- cobertura de rodadas com trilha de auditoria completa;
- tempo para configurar nova política;
- retenção/ativação no piloto;
- disposição do comprador em expandir tenants.

## 11. Modelo de entrega

Opções possíveis:

- **Biblioteca/CLI de avaliação** para equipes técnicas;
- **serviço on-premise/VPC** ao lado do agregador FL;
- **módulo integrado** a plataforma NIDS existente;
- **relatório de avaliação como serviço** para validar uma implantação antes de produção.

A recomendação inicial é serviço/container local com API e saída auditável, pois dados e modelos de segurança costumam ter restrições de residência.

## 12. Critérios para piloto

Um piloto só deve começar quando houver:

1. ambiente autorizado e isolado de produção crítica;
2. dados sintéticos ou públicos/devidamente licenciados;
3. baseline FedAvg e pelo menos duas defesas configuradas;
4. métricas de utilidade limpa definidas pelo operador;
5. modo monitoramento sem aplicação de exclusão sem revisão humana;
6. critérios de parada para falsos positivos excessivos;
7. trilha de auditoria e procedimento de revisão humana;
8. aprovação formal do cliente/organização;
9. critérios quantitativos de sucesso e encerramento.

## 13. Riscos de produto

- Falsos positivos excluírem clientes legítimos em ambientes não-IID.
- Agregação robusta degradar classes minoritárias.
- Atualizações de modelo revelarem informação sensível se não houver controles adicionais.
- Complexidade de integração superar valor percebido.
- Claims excessivos criarem risco jurídico e reputacional.
- Operadores interpretarem score como prova de malícia, e não como sinal de investigação.

## 14. Estratégia de mitigação

- Começar em modo observador.
- Explicar scores e políticas.
- Reportar incerteza e qualidade de evidência.
- Validar com dados públicos e pilotos controlados.
- Separar enforcement de recomendação.
- Evitar coleta desnecessária de dados brutos.
- Manter benchmark público/reproduzível quando possível.

## 15. Relação com a pesquisa

A pesquisa responde “o que funciona, sob quais condições e com qual custo?”. O produto responde “como operacionalizar controles de forma auditável e útil?”. A segunda pergunta não deve contaminar a primeira. Integrações futuras com plataformas externas serão opcionais, posteriores à validação independente e motivadas por compatibilidade técnica, nunca por dependência científica.
