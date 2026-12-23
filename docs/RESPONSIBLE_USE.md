# Uso responsável

## 1. Compromisso obrigatório

Este repositório existe para **avaliação defensiva, detecção, mitigação e educação controlada**. Ao usar qualquer parte do código ou documentação, você concorda em respeitar os limites abaixo.

## 2. Usos permitidos

- Executar simulações locais com dados sintéticos.
- Preparar e usar dados públicos somente quando licença, termos e ética forem respeitados.
- Avaliar agregadores robustos e detectores servidor-side.
- Produzir evidências científicas reproduzíveis.
- Desenvolver defesas, auditoria e relatórios para ambientes autorizados.
- Usar o blueprint de produto para planejar pilotos controlados e autorizados.

## 3. Usos proibidos

É proibido usar este repositório, seu código ou sua documentação para:

1. atacar, interferir, degradar ou obter acesso não autorizado a sistemas reais;
2. manipular modelos, clientes, servidores ou dados de terceiros sem autorização explícita;
3. evadir produtos, monitoramento ou controles de segurança implantados;
4. coletar, exfiltrar ou processar dados pessoais sem base legal e autorização;
5. criar capacidade operacional ofensiva ou material instrucional para uso malicioso;
6. executar testes em redes ou serviços fora de um ambiente controlado e autorizado;
7. reivindicar eficácia comercial ou científica sem evidência adequada.

## 4. Interpretação dos mecanismos adversariais

As implementações chamadas de scaling, model replacement e constrain-and-scale são abstrações matemáticas locais. Elas existem para criar condições de estresse controladas e medir defesas. A presença dessas implementações não constitui autorização, recomendação ou instrução para comprometer clientes reais.

A documentação deve permanecer em nível de avaliação e defesa. Não adicionar instruções operacionais para comprometer dispositivos, burlar autenticação, ocultar tráfego, explorar vulnerabilidades ou evadir sistemas reais.

## 5. Dados

### Dados sintéticos

São o padrão deste repositório e não exigem aprovação adicional para execução local.

### Dados públicos

Antes de usar:

- confirmar licença e termos;
- registrar URL oficial e data de acesso;
- documentar transformações;
- não commitar dados brutos ou derivados grandes;
- avaliar presença de informação sensível;
- manter capacidade de reproduzir o pré-processamento.

### Dados privados ou operacionais

Somente usar após autorização formal, minimização, proteção adequada e aprovação do orientador/co-orientador quando aplicável. Nenhum dado desse tipo deve ser commitado.

## 6. Experimentos em ambiente autorizado

Mesmo em ambiente autorizado:

1. definir escopo e proprietário do ambiente;
2. usar modo monitoramento antes de qualquer enforcement;
3. registrar decisões e critérios de parada;
4. evitar efeitos em usuários ou dados de terceiros;
5. revisar impacto com responsável organizacional;
6. reportar incidentes e resultados inesperados.

## 7. Divulgação e publicação

Ao publicar resultados:

- deixar claro que experimentos iniciais são sintéticos/controlados;
- não usar linguagem absoluta de segurança;
- reportar limitações, falsos positivos e utilidade limpa;
- não omitir resultados desfavoráveis;
- não incluir dados pessoais, segredos ou identificadores de terceiros;
- preservar separação entre evidência científica e proposta comercial.

## 8. Revisão humana

Scores de anomalia são sinais de investigação, não prova de malícia. Em modo monitoramento, exclusão de clientes, quarentena ou enforcement não deve ser aplicado sem revisão humana. Qualquer automação futura mais restritiva exige validação operacional robusta, governança apropriada, contestação e trilha de auditoria.

## 9. Incidentes e dúvidas

Se houver dúvida sobre escopo, interrompa a ação e revise o threat model com orientador/co-orientador ou responsável autorizado. Se um artefato puder ser interpretado como manual operacional ofensivo, ele deve ser revisado ou removido antes de circulação.

## 10. Declaração curta para reuso

> Este material destina-se exclusivamente à avaliação defensiva em ambiente controlado. Não deve ser usado para atacar, interferir ou evadir sistemas reais. Resultados sintéticos não constituem garantia de segurança operacional.
