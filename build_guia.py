"""Build the consolidated FLIDS Resilience study guide PDF."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdfkit import CYAN2, GRAY, RED, TEAL, Doc

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "FLIDSResilience_Guia_Estudo.pdf")

FILES = [
    ("Orientação e navegação", "00-README.md"),
    ("Uso responsável", os.path.join("docs", "RESPONSIBLE_USE.md")),
    ("Threat model controlado", os.path.join("docs", "THREAT_MODEL.md")),
    ("Guia de conceitos", "01-guia-conceitos.md"),
    ("Plano de pesquisa", "02-plano-pesquisa.md"),
    ("Matriz experimental", os.path.join("docs", "EXPERIMENT_MATRIX.md")),
    ("Catálogo defensivo", "09-catalogo-ataques-defesas.md"),
    ("Guia de implementação", "07-guia-implementacao.md"),
    ("Armadilhas metodológicas", "05-armadilhas.md"),
    ("Glossário controlado", "04-glossario.md"),
    ("Trilha de aprendizado", "06-trilha-aprendizado.md"),
    ("Blueprint de produto", "08-blueprint-produto.md"),
    ("MVP do gateway", os.path.join("docs", "PRODUCT_MVP.md")),
]

FIGURES = [
    ("fig_posicionamento.png", "Posicionamento científico: pesquisa reproduzível separada da tradução para produto."),
    ("fig_arquitetura_gateway.png", "Arquitetura do benchmark local e do gateway futuro, com fronteira entre pesquisa e produto."),
    ("fig_modelo_ameaca.png", "Modelo de ameaça controlado: capacidades, pressupostos e itens fora do escopo."),
    ("fig_rodada_adversarial.png", "Ciclo de uma rodada adversarial controlada no simulador."),
    ("fig_pipeline_experimental.png", "Pipeline experimental reproduzível, da configuração à análise."),
    ("fig_tradeoff_metricas.png", "Trade-off conceitual entre BSR, CAD e métricas de dano colateral."),
    ("fig_matriz_experimental.png", "Matriz experimental: contagem fatorial, controles e pilotos."),
    ("fig_trilha_roadmap.png", "Roadmap de aprendizado e execução em 24 semanas."),
]


def clean_inline(text: str) -> str:
    text = text.strip()
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1 (\2)", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"__([^_]+)__", r"\1", text)
    text = re.sub(r"(?<!\w)\*([^*]+)\*(?!\w)", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text)
    return text.strip()


def split_table_row(line: str):
    line = line.strip()
    line = line.removeprefix("|")
    line = line.removesuffix("|")
    return [clean_inline(c) for c in line.split("|")]


def is_table_sep(line: str) -> bool:
    s = line.strip().strip("|").replace(" ", "")
    return bool(s) and all(ch in "-:|" for ch in s)


def normalize_table(headers, rows):
    ncols = len(headers)
    normalized = []
    for row in rows:
        row = list(row[:ncols])
        while len(row) < ncols:
            row.append("")
        normalized.append(row)
    return normalized


def table_widths(pdf: Doc, headers, rows):
    ncols = len(headers)
    if ncols == 1:
        return [pdf.epw]
    weights = []
    for col in range(ncols):
        samples = [headers[col]] + [row[col] for row in rows[:8] if col < len(row)]
        longest = max(len(str(x)) for x in samples) if samples else 10
        weights.append(max(10, min(55, longest)))
    total = sum(weights)
    widths = [max(18, pdf.epw * w / total) for w in weights]
    scale = pdf.epw / sum(widths)
    return [w * scale for w in widths]


def flush_paragraph(pdf, buf):
    if buf:
        pdf.p(clean_inline(" ".join(x.strip() for x in buf)), size=9.45, after=2.15)
        buf.clear()


def render_markdown(pdf: Doc, path: str):
    with open(path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    paragraph = []
    in_code = False
    code_lines = []
    i = 0
    skipped_file_h1 = False

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if stripped.startswith("```"):
            flush_paragraph(pdf, paragraph)
            if not in_code:
                in_code = True
                code_lines = []
            else:
                in_code = False
                pdf.code(code_lines[:100])
                if len(code_lines) > 100:
                    pdf.p(f"[código truncado: {len(code_lines) - 100} linhas omitidas]", size=8, color=GRAY)
                code_lines = []
            i += 1
            continue

        if in_code:
            code_lines.append(line)
            i += 1
            continue

        if not stripped:
            flush_paragraph(pdf, paragraph)
            i += 1
            continue

        if stripped == "---":
            flush_paragraph(pdf, paragraph)
            pdf.hr()
            i += 1
            continue

        if stripped.startswith("|") and i + 1 < len(lines) and is_table_sep(lines[i + 1]):
            flush_paragraph(pdf, paragraph)
            headers = split_table_row(stripped)
            rows = []
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(split_table_row(lines[i]))
                i += 1
            rows = normalize_table(headers, rows)
            ncols = len(headers)
            widths = table_widths(pdf, headers, rows)
            font_size = 7.8 if ncols <= 3 else 6.9
            try:
                pdf.table(headers, rows, widths=widths, size=font_size)
            except Exception:
                pdf.p("Tabela simplificada por limitação de layout:", size=8.3, color=RED)
                for row in [headers] + rows:
                    pdf.bullets([" | ".join(row)], size=7.5)
            continue

        if stripped.startswith("#"):
            flush_paragraph(pdf, paragraph)
            level = len(stripped) - len(stripped.lstrip("#"))
            title = clean_inline(stripped[level:].strip())
            if level == 1 and not skipped_file_h1:
                skipped_file_h1 = True
                i += 1
                continue
            if level == 1:
                pdf.h1_plain(title, accent=TEAL)
            elif level == 2:
                pdf.h2(title)
            else:
                pdf.h3(title)
            i += 1
            continue

        if line.lstrip().startswith(("- ", "* ")):
            flush_paragraph(pdf, paragraph)
            items = []
            while i < len(lines) and lines[i].lstrip().startswith(("- ", "* ")):
                current = lines[i]
                indent = len(current) - len(current.lstrip(" "))
                item = current.strip()[2:].strip()
                if indent >= 2:
                    item = "subitem: " + item
                items.append(clean_inline(item))
                i += 1
            pdf.bullets(items, size=9.25)
            continue

        if re.match(r"^\s*\d+\.\s+", line):
            flush_paragraph(pdf, paragraph)
            items = []
            while i < len(lines) and re.match(r"^\s*\d+\.\s+", lines[i]):
                items.append(clean_inline(re.sub(r"^\s*\d+\.\s+", "", lines[i].strip())))
                i += 1
            pdf.numbered(items, size=9.25)
            continue

        if stripped.startswith(">"):
            flush_paragraph(pdf, paragraph)
            quote_lines = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote_lines.append(lines[i].strip().lstrip("> "))
                i += 1
            pdf.callout("Ideia central", clean_inline(" ".join(quote_lines)), accent=TEAL)
            continue

        paragraph.append(stripped)
        i += 1

    flush_paragraph(pdf, paragraph)


def add_visual_overview(pdf: Doc):
    pdf.h1_plain("Mapa visual do projeto", accent=CYAN2)
    pdf.lead(
        "As figuras a seguir resumem posicionamento, arquitetura, ameaça controlada, "
        "rodada experimental, pipeline, métricas, matriz e roadmap. Elas são materiais "
        "de orientação; diagramas conceituais não representam resultados medidos."
    )
    for filename, caption in FIGURES:
        pdf.figure(filename, caption, w=166)


def add_orientation(pdf: Doc):
    pdf.h1_plain("Como usar este guia", accent=CYAN2)
    pdf.lead(
        "Este PDF consolida o material de estudo do FLIDS Resilience para leitura offline. "
        "Ele deve ser usado junto do repositório, porque experimentos, testes e artefatos "
        "somente podem ser verificados executando o código localmente."
    )
    pdf.h2("Sequência segura de estudo")
    pdf.numbered([
        "Entenda a fronteira de uso responsável e o threat model antes de executar qualquer configuração adversarial controlada.",
        "Estude conceitos e métricas antes de interpretar BSR, CAD ou detecção.",
        "Execute primeiro o smoke test; depois compare uma célula benigna com uma célula de estresse emparelhada.",
        "Use o catálogo defensivo para escolher comparações e registrar pressupostos.",
        "Consulte as armadilhas antes de transformar qualquer padrão em resultado ou claim.",
        "Separe sempre evidência científica de blueprint de produto.",
    ])
    pdf.h2("O que este material não é")
    pdf.bullets([
        "Não é manual operacional ofensivo.",
        "Não é prova de segurança em redes reais.",
        "Não é validação comercial do produto proposto.",
        "Não substitui leitura crítica das referências bibliográficas.",
        "Não autoriza teste fora do simulador local ou de ambiente explicitamente autorizado.",
    ])
    pdf.warn(
        "Resultados sintéticos e smoke tests servem para verificar engenharia e formar intuição. "
        "Conclusões científicas exigem matriz, seeds, controles, análise estatística e relato de limitações."
    )


def content(pdf: Doc):
    add_orientation(pdf)
    add_visual_overview(pdf)
    for chapter, filename in FILES:
        path = os.path.join(ROOT, filename)
        if os.path.exists(path):
            pdf.h1_plain(chapter, accent=TEAL)
            display_name = filename.replace(os.sep, "/")
            pdf.lead(f"Esta seção reproduz o conteúdo de {display_name} em formato de leitura contínua.")
            render_markdown(pdf, path)
        else:
            pdf.h1_plain(chapter, accent=RED)
            pdf.warn(f"Arquivo não encontrado: {filename}")


def make_cover(pdf: Doc):
    pdf.cover(
        kicker="MATERIAL DE ESTUDO — DETECÇÃO FEDERADA DE INTRUSÃO E ROBUSTEZ",
        title="FLIDS Resilience",
        subtitle=(
            "Guia autocontido para compreender, executar e avaliar um benchmark local de "
            "resiliência em FL-NIDS: conceitos, ameaça controlada, agregação robusta, "
            "métricas, implementação, reprodutibilidade, armadilhas e blueprint de produto."
        ),
        meta_lines=[
            "Versão de trabalho — 2026",
            "Pesquisador responsável: Pedro Nonato",
            "Público: alunos iniciantes em pesquisa científica",
            "Companheiro: FLIDSResilience_Bibliografia_Anotada.pdf",
        ],
        accent=CYAN2,
    )


def build():
    first = Doc("FLIDS Resilience — Guia", "FLIDS Resilience — material de estudo")
    make_cover(first)
    content(first)
    entries_all = first.sections
    entries = [entry for entry in entries_all if entry[0] <= 2]

    probe = Doc("probe", "probe")
    probe.toc_page([(level, title, 1) for level, title, _ in entries], title="Sumário")
    toc_pages = probe.pages_count

    final = Doc("FLIDS Resilience — Guia", "FLIDS Resilience — material de estudo")
    make_cover(final)
    shifted = [(level, title, page + toc_pages) for level, title, page in entries]
    final.toc_page(shifted, title="Sumário")
    content(final)
    final.output(OUT)
    print("OK ->", OUT, "| pages:", final.pages_count, "| sections:", len(entries), "| toc:", toc_pages)


if __name__ == "__main__":
    build()
