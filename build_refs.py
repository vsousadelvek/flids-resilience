"""Build the annotated bibliography PDF for FLIDS Resilience."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import refs_data
from pdfkit import BLUE, CYAN2, TEAL, Doc, sanitize

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "FLIDSResilience_Bibliografia_Anotada.pdf")

TAG_ORDER = [
    "FUNDAMENTO", "BACKDOOR", "POISONING", "AGREGACAO", "DETECCAO",
    "PRIVACIDADE", "IDS", "METODOLOGIA", "PRODUTO",
]
TAG_LABEL = {
    "FUNDAMENTO": "Fundamentos de FL",
    "BACKDOOR": "Backdoor",
    "POISONING": "Envenenamento",
    "AGREGACAO": "Agregação robusta",
    "DETECCAO": "Detecção e scoring",
    "PRIVACIDADE": "Privacidade",
    "IDS": "Detecção de intrusão",
    "METODOLOGIA": "Metodologia",
    "PRODUTO": "Governança e produto",
}


def all_refs():
    for section_title, intro, refs in refs_data.SECOES:
        for ref in refs:
            yield section_title, ref


def make_cover(pdf: Doc):
    total = sum(len(refs) for _, _, refs in refs_data.SECOES)
    pdf.cover(
        kicker="BIBLIOGRAFIA ANOTADA — FL-NIDS, BACKDOOR E AGREGAÇÃO ROBUSTA",
        title="FLIDS Resilience",
        subtitle=(
            f"Seleção comentada de {total} referências para fundamentar avaliação defensiva "
            "de envenenamento, backdoor, agregação robusta, privacidade, validade em "
            "detecção de intrusão e tradução responsável para produto."
        ),
        meta_lines=[
            "Versão de trabalho — 2026",
            "Pesquisador responsável: Pedro Nonato",
            "Organização pedagógica por tema e prioridade",
            "Conferir metadados formais antes da submissão científica",
        ],
        accent=CYAN2,
    )


def count_table(pdf: Doc):
    counts = {}
    required = {}
    for _, ref in all_refs():
        counts[ref[4]] = counts.get(ref[4], 0) + 1
        if ref[5]:
            required[ref[4]] = required.get(ref[4], 0) + 1
    rows = []
    for tag in TAG_ORDER:
        if tag in counts:
            rows.append([TAG_LABEL.get(tag, tag), str(counts[tag]), str(required.get(tag, 0))])
    pdf.table(
        ["Bloco temático", "entradas", "nucleares"],
        rows,
        widths=[104, 31, 35],
        size=8.5,
    )


def synthesis(pdf: Doc):
    total = sum(len(refs) for _, _, refs in refs_data.SECOES)
    nuclear = sum(1 for _, ref in all_refs() if ref[5])
    pdf.h1_plain("Síntese da curadoria bibliográfica", accent=CYAN2)
    pdf.lead(
        f"Esta bibliografia reúne {total} referências, das quais {nuclear} são nucleares. "
        "A seleção foi organizada para sustentar uma pergunta específica: como medir, "
        "de forma reproduzível e defensiva, a resiliência de um FL-NIDS quando uma minoria "
        "de clientes pode envenenar dados ou atualizações?"
    )
    count_table(pdf)
    pdf.p(
        "Os itens marcados como [nuclear] são prioritários porque alteram diretamente o desenho, "
        "a interpretação ou os limites do benchmark.",
        size=9.2,
    )

    pdf.h2("O que a bibliografia precisa responder")
    pdf.bullets([
        "Por que FedAvg é uma baseline útil, mas não uma defesa bizantina?",
        "Como data poisoning, model poisoning e backdoor diferem em objetivo e avaliação?",
        "Quais pressupostos sustentam mediana, trimmed mean, Krum, clipping e trust scoring?",
        "Por que heterogeneidade benigna pode parecer comportamento malicioso?",
        "Como medir BSR, CAD, furtividade, falsos positivos, fairness e custo sem se enganar?",
        "Quais críticas de datasets e validade em segurança limitam a generalização dos resultados?",
        "Como traduzir evidência para um gateway defensivo sem inflar claims?",
    ])

    pdf.h2("Critérios de inclusão")
    pdf.numbered([
        "Relevância direta para aprendizado federado, backdoor/poisoning, agregação robusta, privacidade, IDS ou governança.",
        "Prioridade para trabalhos primários quando uma afirmação técnica específica for feita.",
        "Uso de surveys para orientação e related work, sem transformar survey em evidência experimental própria.",
        "Inclusão de críticas metodológicas e de dados, não apenas de resultados favoráveis ao tema.",
        "Preferência por fontes verificáveis, com URL estável, DOI, arXiv, página oficial ou venue reconhecida.",
    ])

    pdf.warn(
        "Esta seleção é um ponto de partida rigoroso, não uma revisão sistemática completa. "
        "Antes da submissão do artigo, autores, ano, DOI, páginas, venue e versão de cada item "
        "devem ser conferidos em fonte primária. O arquivo BibTeX do repositório é um esqueleto "
        "intencionalmente conservador e deve ser enriquecido sem inventar metadados."
    )


def reading_paths(pdf: Doc):
    pdf.h1_plain("Trilhas de leitura orientadas por decisão", accent=CYAN2)
    pdf.lead(
        "A leitura deve produzir decisões experimentais. Não é necessário ler todas as referências "
        "antes da primeira execução, mas cada alteração científica importante deve ser precedida "
        "pelo grupo correto de fontes."
    )

    pdf.h2("Trilha A — antes do primeiro experimento")
    pdf.numbered([
        "FedAvg — entender o protocolo e por que ele é baseline vulnerável.",
        "Advances and Open Problems — construir o mapa de FL antes de focar em segurança.",
        "How To Backdoor Federated Learning — compreender model replacement e constrain-and-scale conceitualmente.",
        "Analyzing Federated Learning through an Adversarial Lens — separar objetivos direcionados e não direcionados.",
        "Krum e Yin et al. — entender pressupostos de seleção geométrica, mediana e trimmed mean.",
        "Outside the Closed World — reconhecer o risco de benchmark fechado em segurança.",
        "Dos and Don'ts — evitar vazamento, métricas enganosas e validade externa fraca.",
    ])

    pdf.h2("Trilha B — antes de alterar ataques controlados ou defesas")
    pdf.numbered([
        "Can You Really Backdoor Federated Learning? — avaliar clipping e ruído sem superestimar risco.",
        "DBA e Attack of the Tails — compreender persistência, distribuição e edge cases.",
        "Local Model Poisoning e A Little Is Enough — entender por que defesas estatísticas falham.",
        "Manipulating the Byzantine — estudar adversário adaptado ao agregador e a motivação para DnC.",
        "Bulyan — observar como composições de defesa também podem ter vulnerabilidades.",
        "FLTrust, FoolsGold, FLAME e FLDetector — comparar scoring, clustering, ruído, validação e inconsistência temporal.",
    ])

    pdf.h2("Trilha C — antes de incorporar dados públicos de intrusão")
    pdf.numbered([
        "Survey de datasets NIDS — mapear limitações de representatividade.",
        "Paper original do CICIDS2017 junto da auditoria crítica — não tratar rótulos como verdade automática.",
        "UNSW-NB15 — avaliar se o particionamento temporal/organizacional é documentável.",
        "Crítica às avaliações DARPA — entender a longa história de benchmarks problemáticos.",
        "Surveys de FL-IDS — posicionar lacuna sem afirmar que o campo está vazio.",
        "Precision-Recall em dados desbalanceados — escolher métricas compatíveis com classes raras.",
    ])

    pdf.h2("Trilha D — antes de escrever produto ou piloto")
    pdf.numbered([
        "NIST Adversarial Machine Learning — padronizar taxonomia de ataques e mitigações.",
        "Framework de gestão de risco da NIST — estruturar governança, medição e tratamento de risco.",
        "MITRE ATLAS — comunicar táticas e técnicas em vocabulário operacional conhecido.",
        "OWASP ML Security Top Ten — revisar riscos práticos sem transformar o material em manual ofensivo.",
        "Model Cards e Datasheets — documentar uso, limitações, dados e contexto de validade.",
    ])


def section_refs(pdf: Doc, section_title: str, intro_text: str, refs):
    pdf.h1_plain(section_title, accent=TEAL)
    pdf.p(sanitize(intro_text), size=9.5)
    counts = {}
    for ref in refs:
        counts[ref[4]] = counts.get(ref[4], 0) + 1
    summary = " · ".join(f"{TAG_LABEL.get(tag, tag)}: {counts[tag]}" for tag in TAG_ORDER if tag in counts)
    pdf.p(summary, size=8.2, color=BLUE, after=3)

    for index, (title, venue, url, rel, tag, core) in enumerate(refs, 1):
        priority = "[nuclear] " if core else ""
        pdf.h3(f"{index}. {priority}{title}")
        pdf.p(f"{venue}  ·  {TAG_LABEL.get(tag, tag)}  ·  {sanitize(url)}", size=7.9, color=BLUE, after=1.4)
        pdf.p(sanitize(rel), size=9.15, after=2.8)


def closing(pdf: Doc):
    pdf.h1_plain("Da bibliografia à decisão experimental", accent=CYAN2)
    pdf.p(
        "A bibliografia não deve ser tratada como inventário decorativo. Cada decisão do benchmark "
        "precisa ser ligada a uma fonte ou a uma limitação reconhecida. O uso esperado é: escolher "
        "uma hipótese, identificar a literatura que sustenta o mecanismo, declarar pressupostos, "
        "executar comparação emparelhada e reportar onde a evidência ainda é fraca."
    )
    pdf.h2("Compromissos finais de escrita")
    pdf.numbered([
        "Não chamar FL-NIDS federado de seguro apenas porque dados brutos não são centralizados.",
        "Não apresentar agregador robusto como imune; citar ataques adaptativos e pressupostos.",
        "Não generalizar resultados de dados sintéticos para tráfego real.",
        "Não omitir custo de utilidade, classes minoritárias, falsos positivos ou fairness.",
        "Não transformar blueprint de produto em evidência científica.",
        "Não usar survey como substituto de trabalho primário quando uma afirmação técnica específica estiver em jogo.",
    ])
    pdf.callout(
        "Uso recomendado",
        "Ao final de cada leitura nuclear, produzir um resumo de meia página com problema, método, evidência, limitação e consequência concreta para o benchmark.",
        accent=TEAL,
    )


def content(pdf: Doc):
    synthesis(pdf)
    reading_paths(pdf)
    for section_title, intro_text, refs in refs_data.SECOES:
        section_refs(pdf, section_title, intro_text, refs)
    closing(pdf)


def build():
    first = Doc("FLIDS Resilience — Referências", "FLIDS Resilience — bibliografia anotada")
    make_cover(first)
    content(first)
    entries_all = first.sections
    entries = [entry for entry in entries_all if entry[0] <= 2]

    probe = Doc("probe", "probe")
    probe.toc_page([(level, title, 1) for level, title, _ in entries], title="Sumário")
    toc_pages = probe.pages_count

    final = Doc("FLIDS Resilience — Referências", "FLIDS Resilience — bibliografia anotada")
    make_cover(final)
    shifted = [(level, title, page + toc_pages) for level, title, page in entries]
    final.toc_page(shifted, title="Sumário")
    content(final)
    final.output(OUT)
    total = sum(len(refs) for _, _, refs in refs_data.SECOES)
    print("OK ->", OUT, "| pages:", final.pages_count, "| refs:", total, "| toc:", toc_pages)


if __name__ == "__main__":
    build()
