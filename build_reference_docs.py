"""Gera 03-referencias.md e arquivos auxiliares a partir de refs_data."""
import csv
import os
import re

import refs_data

ROOT = os.path.dirname(os.path.abspath(__file__))
BIBDIR = os.path.join(ROOT, "bibliografia")
os.makedirs(BIBDIR, exist_ok=True)


def venue_year(venue):
    year_match = re.search(r"(19|20)\d{2}", venue)
    return year_match.group(0) if year_match else "nd"


def keyify(title, venue):
    year = venue_year(venue)
    words = re.sub(r"[^A-Za-z0-9 ]", " ", title).split()
    stopwords = {
        "a", "an", "and", "by", "for", "from", "in", "of", "on", "the", "through", "to", "with"
    }
    significant = [word for word in words if word.lower() not in stopwords]
    chosen = (significant or words)[:4]
    stem = "".join(word[:1].upper() + word[1:] for word in chosen)[:40]
    return f"{stem or 'Referencia'}{year}"


VALID_TAGS = {
    "FUNDAMENTO", "BACKDOOR", "POISONING", "AGREGACAO", "DETECCAO",
    "PRIVACIDADE", "IDS", "METODOLOGIA", "PRODUTO",
}


def all_rows():
    rows = []
    for section, intro, refs in refs_data.SECOES:
        for title, venue, url, rel, tag, core in refs:
            rows.append({
                "secao": section,
                "titulo": title,
                "venue": venue,
                "url": url,
                "relevancia": rel,
                "tag": tag,
                "nuclear": "sim" if core else "nao",
                "bibkey": keyify(title, venue),
            })
    return rows


def validate_rows(rows):
    """Fail generation early if bibliography metadata becomes malformed."""
    errors = []
    for index, row in enumerate(rows, 1):
        for field in ("secao", "titulo", "venue", "url", "relevancia", "tag", "nuclear", "bibkey"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                errors.append(f"row {index}: empty or non-string {field}")
        if row.get("tag") not in VALID_TAGS:
            errors.append(f"row {index}: unsupported tag {row.get('tag')}")
        if row.get("nuclear") not in {"sim", "nao"}:
            errors.append(f"row {index}: invalid nuclear marker")
        if not row.get("url", "").startswith(("https://", "http://")):
            errors.append(f"row {index}: invalid URL")
    for field in ("titulo", "url", "bibkey"):
        seen = {}
        for index, row in enumerate(rows, 1):
            value = row[field]
            if value in seen:
                errors.append(f"duplicate {field}: rows {seen[value]} and {index}")
            else:
                seen[value] = index
    if not rows:
        errors.append("bibliography is empty")
    if errors:
        raise ValueError("invalid bibliography data: " + "; ".join(errors))


def write_markdown(rows):
    total = len(rows)
    core = sum(1 for row in rows if row["nuclear"] == "sim")
    out = []
    out.append("# 03 — Referências e bibliografia anotada\n")
    out.append(
        f"Esta bibliografia contém **{total} referências organizadas por tema**, das quais **{core} são nucleares** para o projeto. "
        "Ela foi montada especificamente para resiliência, envenenamento, backdoor, agregação robusta, privacidade e detecção federada de intrusão. "
        "O centro do projeto é segurança adversarial em FL-NIDS e tradução defensiva para produto, com fundamentos de FL e metodologia usados como base de apoio.\n"
    )
    out.append("## Como ler sem se perder\n")
    out.append(
        "1. Comece pela **trilha nuclear sugerida** abaixo; use os demais itens marcados **[nuclear]** como consulta prioritária por tema, não como obrigação de leitura única.\n"
        "2. Comece por fundamentos de FL antes de estudar ataques; sem isso, heterogeneidade benigna pode ser confundida com comportamento malicioso.\n"
        "3. Leia Bagdasaryan, Bhagoji, Sun, Xie/DBA e Attack of the Tails antes de alterar qualquer estratégia controlada.\n"
        "4. Leia Krum, Yin, Bulyan, FLTrust, FoolsGold, FLAME e FLDetector antes de mexer em agregação robusta ou detecção.\n"
        "5. Antes de usar qualquer dataset real, leia as críticas de IDS e o guia Dos and Don'ts de ML em segurança.\n"
        "6. Antes de transformar resultado em produto, leia NIST AML, NIST RMF e MITRE ATLAS.\n"
    )
    out.append("## Trilha nuclear sugerida\n")
    out.append(
        "- FedAvg — baseline federada vulnerável.\n"
        "- Advances and Open Problems — mapa geral de FL.\n"
        "- How To Backdoor Federated Learning — model replacement e constrain-and-scale.\n"
        "- Analyzing Federated Learning through an Adversarial Lens — poisoning direcionado/não direcionado.\n"
        "- Can You Really Backdoor Federated Learning? — avaliação realista e mitigação por clipping/ruído.\n"
        "- DBA e Attack of the Tails — persistência, distribuição de triggers e edge cases.\n"
        "- Krum, Yin e Bulyan — fundamentos de agregação robusta.\n"
        "- Local Model Poisoning e A Little Is Enough — limites de defesas.\n"
        "- FLTrust, FoolsGold, FLAME e FLDetector — direções de mitigação e scoring.\n"
        "- Outside the Closed World e Dos and Don'ts — validade científica em segurança.\n"
        "- NIST AML/NIST RMF e MITRE ATLAS — tradução operacional e responsável.\n"
    )
    out.append("## Regra de uso neste repositório\n")
    out.append(
        "As referências sobre ataques são usadas para construir condições controladas de avaliação defensiva. "
        "Elas não autorizam teste contra sistemas reais, não substituem consentimento e não devem ser transformadas em procedimento operacional ofensivo. "
        "A fronteira obrigatória está em `docs/RESPONSIBLE_USE.md`.\n"
    )
    for section, intro, refs in refs_data.SECOES:
        out.append(f"\n## {section}\n")
        out.append(intro.strip() + "\n")
        for idx, (title, venue, url, rel, tag, core) in enumerate(refs, 1):
            mark = " **[nuclear]**" if core else ""
            out.append(f"{idx}. **{title}**{mark}")
            indent = " " * (len(str(idx)) + 2)
            out.append(f"{indent}- *{venue}* — `{tag}`")
            out.append(f"{indent}- {url}")
            out.append(f"{indent}- {rel}\n")
    out.append("\n## Arquivos auxiliares\n")
    out.append(
        "- `bibliografia/flids_resilience_refs.csv`: tabela estruturada com tags e anotações.\n"
        "- `bibliografia/flids_resilience_refs.bib`: esqueleto BibTeX; enriqueça com autores/DOI antes da submissão.\n"
        "- `FLIDSResilience_Bibliografia_Anotada.pdf`: versão PDF consolidada para leitura offline.\n"
    )
    with open(os.path.join(ROOT, "03-referencias.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out))


def write_csv(rows):
    path = os.path.join(BIBDIR, "flids_resilience_refs.csv")
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def bib_escape(text):
    escaped = str(text).replace("\\", "\\textbackslash{}")
    for char in ("&", "%", "#", "_"):
        escaped = escaped.replace(char, "\\" + char)
    return escaped


def write_bib(rows):
    used = set()
    lines = []
    for row in rows:
        key = row["bibkey"]
        base = key
        i = 2
        while key in used:
            key = f"{base}{i}"
            i += 1
        used.add(key)
        title = bib_escape(row["titulo"].replace("{", "").replace("}", ""))
        entry = [
            f"@misc{{{key},",
            f"  title = {{{title}}},",
            f"  howpublished = {{{bib_escape(row['venue'])}}},",
        ]
        year = venue_year(row["venue"])
        if year != "nd":
            entry.append(f"  year = {{{year}}},")
        entry.extend([
            f"  note = {{{bib_escape(row['tag'])}; {bib_escape(row['relevancia'])}}},",
            f"  url = {{{row['url']}}}",
            "}",
            "",
        ])
        lines.extend(entry)
    with open(os.path.join(BIBDIR, "flids_resilience_refs.bib"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))


def main():
    rows = all_rows()
    validate_rows(rows)
    write_markdown(rows)
    write_csv(rows)
    write_bib(rows)
    print(f"OK - {len(rows)} referencias documentadas")


if __name__ == "__main__":
    main()
