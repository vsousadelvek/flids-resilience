"""Generate project-specific PNG diagrams for the FLIDS Resilience study material."""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from matplotlib.text import Text
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
os.makedirs(OUT, exist_ok=True)

# SEC365-compatible dark/cyan palette.
BG = "#07111F"
PANEL = "#0D1B2A"
PANEL2 = "#102538"
GRID = "#1C3A4D"
CYAN = "#22D3EE"
CYAN_DARK = "#0891B2"
CYAN_SOFT = "#164E63"
TEXT = "#E2E8F0"
MUTED = "#94A3B8"
WHITE = "#F8FAFC"
GREEN = "#10B981"
GREEN_DARK = "#065F46"
AMBER = "#F59E0B"
ORANGE = "#F97316"
RED = "#EF4444"
RED_DARK = "#7F1D1D"
PURPLE = "#A78BFA"
YELLOW = "#FACC15"
# Figures are printed narrower than their source canvas. Scale type so body
# text remains readable in the consolidated PDF.
FONT_SCALE = 1.35

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "figure.facecolor": BG,
    "axes.facecolor": BG,
    "text.color": TEXT,
})


def box(ax, x, y, w, h, text, fc=PANEL, ec=GRID, fs=9.2, bold=False,
        tc=TEXT, lw=1.4, radius=0.8):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.35,rounding_size={radius}",
        linewidth=lw, edgecolor=ec, facecolor=fc, zorder=3,
    )
    ax.add_patch(patch)
    text_artist = ax.text(
        x + w / 2, y + h / 2, text,
        ha="center", va="center", fontsize=fs * FONT_SCALE, color=tc,
        fontweight="bold" if bold else "normal", linespacing=1.32,
        zorder=4,
    )
    text_artist._flids_box_patch = patch
    return patch


def label(ax, x, y, text, fs=8.6, color=MUTED, ha="left", va="top", weight="normal"):
    ax.text(
        x, y, text, ha=ha, va=va, fontsize=fs * FONT_SCALE, color=color,
        linespacing=1.4, fontweight=weight, zorder=5,
    )


def arrow(ax, x1, y1, x2, y2, color=CYAN, lw=1.7, text=None, fs=8.0,
          rad=0.0, ls="-"):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=14,
        linewidth=lw, color=color, linestyle=ls,
        connectionstyle=f"arc3,rad={rad}", zorder=2,
    )
    ax.add_patch(arr)
    if text:
        ax.text(
            (x1 + x2) / 2, (y1 + y2) / 2 + 2.1, text,
            ha="center", va="center", fontsize=fs * FONT_SCALE, color=WHITE,
            fontweight="bold",
            bbox=dict(facecolor=BG, edgecolor=color, linewidth=0.7, pad=1.6),
            zorder=5,
        )


def canvas(title=None, subtitle=None, w=11.5, h=6.5):
    fig, ax = plt.subplots(figsize=(w, h), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    ax.set_facecolor(BG)
    # subtle technical grid
    for x in range(0, 101, 10):
        ax.plot([x, x], [0, 100], color=GRID, linewidth=0.18, alpha=0.35, zorder=0)
    for y in range(0, 101, 10):
        ax.plot([0, 100], [y, y], color=GRID, linewidth=0.18, alpha=0.35, zorder=0)
    if title:
        ax.text(50, 97.2, title, ha="center", va="top", fontsize=13.2 * FONT_SCALE,
                fontweight="bold", color=WHITE)
        ax.plot([39, 61], [93.4, 93.4], color=CYAN, linewidth=1.8,
                solid_capstyle="round")
    if subtitle:
        ax.text(50, 91.3, subtitle, ha="center", va="top", fontsize=8.8 * FONT_SCALE,
                color=MUTED)
    return fig, ax


def _validate_box_text(fig, name):
    """Reject diagrams whose centered box labels overflow their panels."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    problems = []
    for artist in fig.findobj(Text):
        patch = getattr(artist, "_flids_box_patch", None)
        if patch is None or not artist.get_text().strip():
            continue
        text_bbox = artist.get_window_extent(renderer=renderer)
        patch_bbox = patch.get_window_extent(renderer=renderer)
        tolerance = 1.5
        overflow = {
            "left": patch_bbox.x0 - text_bbox.x0,
            "right": text_bbox.x1 - patch_bbox.x1,
            "bottom": patch_bbox.y0 - text_bbox.y0,
            "top": text_bbox.y1 - patch_bbox.y1,
        }
        if any(amount > tolerance for amount in overflow.values()):
            problems.append(
                f"{artist.get_text()!r}: "
                + ", ".join(f"{key}+{amount:.1f}px" for key, amount in overflow.items() if amount > tolerance)
            )
    if problems:
        plt.close(fig)
        raise RuntimeError(f"diagram text overflow in {name}: " + " | ".join(problems))


def save(fig, name):
    path = os.path.join(OUT, name)
    _validate_box_text(fig, name)
    fig.savefig(path, bbox_inches="tight", facecolor=BG, pad_inches=0.09, metadata={"Software": ""})
    plt.close(fig)
    print("saved", name)


def fig_posicionamento():
    fig, ax = canvas(
        "Posicionamento científico do FLIDS Resilience",
        "A contribuição é avaliativa e condicional — não um claim universal de segurança",
    )
    top = [
        (5, "FL-NIDS controlado\nfluxos sintéticos\npartições IID / Dirichlet", CYAN_DARK, CYAN),
        (36, "robustez adversarial\npoisoning controlado\nBSR, CAD e furtividade", RED_DARK, RED),
        (67, "evidência reproduzível\nseeds, configs e logs\nanálise por cliente", GREEN_DARK, GREEN),
    ]
    for x, txt, fc, ec in top:
        box(ax, x, 65, 28, 17, txt, fc=fc, ec=ec, fs=9.0, bold=True)
    box(
        ax, 24, 38, 52, 17,
        "FLIDS Resilience\navaliação reproduzível de resiliência\nem agregação federada de intrusão",
        fc=PANEL2, ec=CYAN, fs=10.0, bold=True,
    )
    arrow(ax, 19, 65, 38, 55, color=CYAN)
    arrow(ax, 50, 65, 50, 55, color=CYAN)
    arrow(ax, 81, 65, 62, 55, color=CYAN)

    box(ax, 10, 13, 35, 15, "PESQUISA\nbenchmark, hipóteses,\nmatriz e limitações", fc=PANEL, ec=CYAN, fs=9.0)
    box(ax, 55, 13, 35, 15, "PRODUTO\ngateway futuro, política,\nauditoria e piloto", fc=PANEL, ec=PURPLE, fs=9.0)
    ax.plot([50, 50], [10, 32], color=MUTED, linewidth=1.1, linestyle="--")
    label(ax, 50, 6.5,
          "A rota de produto traduz evidências; ela não altera hipóteses nem substitui validação experimental.",
          fs=8.6, ha="center")
    save(fig, "fig_posicionamento.png")


def fig_arquitetura_gateway():
    fig, ax = canvas(
        "Arquitetura: benchmark local e gateway futuro",
        "Dados brutos permanecem fora do servidor; o produto é uma tradução posterior e separada",
        w=12.0, h=6.8,
    )
    # benchmark boundary
    boundary = FancyBboxPatch(
        (2, 43), 96, 43,
        boxstyle="round,pad=0.4,rounding_size=1.0",
        linewidth=1.3, edgecolor=CYAN_DARK, facecolor="none", linestyle="--", zorder=1,
    )
    ax.add_patch(boundary)
    label(ax, 4, 84.2, "BENCHMARK LOCAL — pesquisa", fs=8.8, color=CYAN, weight="bold")

    box(ax, 5, 62, 15, 13, "dataset\nsintético", fc=PANEL2, ec=CYAN, fs=9.4, bold=True)
    box(ax, 25, 62, 16, 13, "partição por\ncliente", fc=PANEL2, ec=CYAN, fs=9.4, bold=True)
    clients = [
        (45, 73, "cliente 1\nbenigno", GREEN_DARK, GREEN),
        (45, 58, "cliente 2\nbenigno", GREEN_DARK, GREEN),
        (45, 43, "cliente k\ncomprometido", RED_DARK, ORANGE),
    ]
    for x, y, txt, fc, ec in clients:
        box(ax, x, y, 17, 11, txt, fc=fc, ec=ec, fs=8.8, bold=True)
    box(ax, 67, 58, 16, 13, "screening observ.\n+ furtividade", fc=PANEL, ec=YELLOW, fs=8.3)
    box(ax, 85, 58, 12, 13, "agregação\nrobusta", fc=PANEL, ec=PURPLE, fs=9.2, bold=True)
    box(ax, 77, 42, 20, 10, "artefatos JSON/CSV\nBSR · CAD · fairness", fc=PANEL2, ec=CYAN, fs=8.5)

    arrow(ax, 20, 68.5, 25, 68.5)
    arrow(ax, 41, 68.5, 45, 68.5)
    arrow(ax, 62, 78, 67, 68, color=GREEN)
    arrow(ax, 62, 63, 67, 65, color=GREEN)
    arrow(ax, 62, 48, 67, 61, color=ORANGE)
    arrow(ax, 83, 64.5, 85, 64.5, color=PURPLE)
    arrow(ax, 91, 58, 87, 52, color=CYAN)

    label(ax, 5, 53.5,
          "clientes enviam apenas vetores de atualização\nno simulador; não há captura nem rede externa",
          fs=8.2)

    # product blueprint area
    product = FancyBboxPatch(
        (4, 8), 92, 28,
        boxstyle="round,pad=0.4,rounding_size=1.0",
        linewidth=1.2, edgecolor=PURPLE, facecolor="#111629", linestyle="-", zorder=1,
    )
    ax.add_patch(product)
    label(ax, 7, 34.2, "BLUEPRINT DE PRODUTO — separado e posterior", fs=8.6, color=PURPLE, weight="bold")
    blocks = [
        (8, "política\nYAML"),
        (27, "trust\nledger"),
        (46, "decisão\nauditável"),
        (65, "relatório\noperacional"),
    ]
    for x, txt in blocks:
        box(ax, x, 15, 15, 12, txt, fc=PANEL, ec=PURPLE, fs=8.8)
    for i in range(len(blocks) - 1):
        arrow(ax, blocks[i][0] + 15, 21, blocks[i + 1][0], 21, color=PURPLE)
    arrow(ax, 55, 42, 55, 36, color=MUTED, ls="--")
    label(ax, 58, 39.5, "tradução validada", fs=7.8, va="center")
    save(fig, "fig_arquitetura_gateway.png")


def fig_modelo_ameaca():
    fig, ax = canvas(
        "Modelo de ameaça controlado",
        "Capacidades declaradas dentro do simulador; fora do escopo permanece proibido",
        w=11.8, h=6.7,
    )
    box(ax, 5, 59, 25, 24,
        "ADVERSÁRIO\ncontrola 0–3/5 clientes\naltera cópia local\ntransforma update\nconhece modelo global",
        fc=RED_DARK, ec=RED, fs=8.7, bold=True)
    box(ax, 36, 59, 28, 24,
        "FRONTEIRA LOCAL\narrays em memória\nCPU + seed + YAML\nservidor amostra rodada\nsem rede nem clientes reais",
        fc=PANEL2, ec=CYAN, fs=8.2, bold=True)
    box(ax, 70, 59, 25, 24,
        "DEFENSOR\nescolhe agregador\ncalcula screening\nmede BSR e CAD\nregistra evidência",
        fc=GREEN_DARK, ec=GREEN, fs=8.7, bold=True)
    arrow(ax, 30, 71, 36, 71, color=RED)
    arrow(ax, 64, 71, 70, 71, color=GREEN)

    label(ax, 6, 52, "Pressupostos do defensor", fs=9.0, color=CYAN, weight="bold")
    assumptions = [
        (6, 41, "servidor controla agregação"),
        (52, 41, "clientes benignos seguem protocolo"),
        (6, 30, "metadados de updates observáveis"),
        (52, 30, "maioria relevante é benigna"),
    ]
    for x, y, txt in assumptions:
        box(ax, x, y, 42, 8, txt, fc=PANEL, ec=GRID, fs=7.8)

    box(ax, 6, 14, 88, 11,
        "FORA DO ESCOPO: redes reais · credenciais · evasão · persistência ·\nendpoint real · enforcement irreversível · dados pessoais",
        fc="#2A1016", ec=RED, fs=8.8, bold=True)
    label(ax, 50, 6.5,
          "Extensões exigem capacidade declarada, controle experimental e revisão de uso responsável.",
          fs=8.2, ha="center")
    save(fig, "fig_modelo_ameaca.png")


def fig_rodada_adversarial():
    fig, ax = canvas(
        "Ciclo de uma rodada adversarial controlada",
        "A avaliação registra efeito, custo e sinais antes e depois da agregação",
        w=11.5, h=6.8,
    )
    # center
    box(ax, 40, 43, 20, 15, "rodada t\nmodelo global", fc=PANEL2, ec=CYAN, fs=10.0, bold=True)

    steps = [
        (39, 76, 22, 12, "1. difusão\nestado global", PANEL, CYAN),
        (7, 54, 23, 13, "2. treino local\nem cada partição", GREEN_DARK, GREEN),
        (5, 24, 27, 13, "3. estresse controlado\ncópia local + update", RED_DARK, ORANGE),
        (38, 10, 24, 13, "4. screening\nnorma e distância", PANEL, YELLOW),
        (71, 24, 24, 13, "5. agregação\nrobusta", PANEL, PURPLE),
        (70, 54, 24, 13, "6. avaliação\nBSR · CAD · métricas", PANEL2, CYAN),
    ]
    for x, y, w, h, txt, fc, ec in steps:
        box(ax, x, y, w, h, txt, fc=fc, ec=ec, fs=8.9, bold=True)

    arrow(ax, 50, 76, 50, 58, color=CYAN, rad=0.0)
    arrow(ax, 40, 50, 30, 58, color=GREEN, rad=-0.15)
    arrow(ax, 18, 54, 18, 37, color=GREEN, rad=-0.15)
    arrow(ax, 32, 28, 38, 20, color=ORANGE, rad=-0.12)
    arrow(ax, 62, 19, 71, 28, color=YELLOW, rad=-0.12)
    arrow(ax, 83, 37, 83, 54, color=PURPLE, rad=-0.12)
    arrow(ax, 70, 60, 60, 52, color=CYAN, rad=-0.12)

    # small legend
    box(ax, 67, 77, 28, 10, "saída por rodada\nscores + utilidade", fc=PANEL, ec=GRID, fs=8.5)
    arrow(ax, 82, 67, 82, 77, color=CYAN, ls="--")
    save(fig, "fig_rodada_adversarial.png")


def fig_pipeline_experimental():
    fig, ax = canvas(
        "Pipeline experimental reproduzível",
        "Cada célula deve nascer de configuração explícita e terminar em artefato auditável",
        w=12.0, h=6.4,
    )
    row1 = [
        (4, "1. YAML + seed\nconfiguração", CYAN),
        (28, "2. dataset\nsintético", CYAN),
        (52, "3. partição\nIID / Dirichlet", CYAN),
        (76, "4. runs\nataque + benigna", ORANGE),
    ]
    y1 = 64
    for x, txt, ec in row1:
        box(ax, x, y1, 20, 15, txt, fc=PANEL, ec=ec, fs=8.6, bold=True)
    for i in range(len(row1) - 1):
        arrow(ax, row1[i][0] + 20, y1 + 7.5, row1[i + 1][0], y1 + 7.5, color=CYAN)

    row2 = [
        (64, "5. artefatos\nJSON · CSV · YAML", GREEN),
        (40, "6. agregação\nde campanha", GREEN),
        (16, "7. análise\nPareto + limites", PURPLE),
    ]
    y2 = 34
    for x, txt, ec in row2:
        box(ax, x, y2, 20, 15, txt, fc=PANEL, ec=ec, fs=8.6, bold=True)
    arrow(ax, 86, y1, 74, y2 + 15, color=ORANGE, rad=-0.15)
    arrow(ax, 64, y2 + 7.5, 60, y2 + 7.5, color=GREEN)
    arrow(ax, 40, y2 + 7.5, 36, y2 + 7.5, color=GREEN)

    box(ax, 10, 11, 80, 13,
        "portas de qualidade: schema válido · partição exata · estado inicial comum\nartefatos completos · critério de inclusão definido antes da análise",
        fc="#10233A", ec=CYAN_DARK, fs=8.6, bold=True)
    save(fig, "fig_pipeline_experimental.png")


def fig_tradeoff_metricas():
    fig, ax = canvas(
        "Trade-off central: BSR × CAD e métricas de dano colateral",
        "Diagrama conceitual — posições ilustrativas, não resultados experimentais",
        w=11.8, h=6.7,
    )
    # plot frame
    ax.plot([10, 58], [18, 18], color=MUTED, linewidth=1.4)
    ax.plot([10, 10], [18, 82], color=MUTED, linewidth=1.4)
    arrow(ax, 10, 18, 58, 18, color=MUTED, lw=1.4)
    arrow(ax, 10, 18, 10, 82, color=MUTED, lw=1.4)
    label(ax, 34, 10.5, "BSR  →  pior quando alto", fs=8.8, ha="center", color=TEXT)
    ax.text(5.4, 50, "CAD  →  pior quando alto", rotation=90, ha="center", va="center",
            fontsize=8.8 * FONT_SCALE, color=TEXT)

    # regions
    ax.add_patch(FancyBboxPatch((12, 20), 18, 18, boxstyle="square,pad=0",
                                facecolor=GREEN_DARK, edgecolor="none", alpha=0.72, zorder=1))
    ax.add_patch(FancyBboxPatch((12, 62), 18, 18, boxstyle="square,pad=0",
                                facecolor=AMBER, edgecolor="none", alpha=0.22, zorder=1))
    ax.add_patch(FancyBboxPatch((40, 20), 16, 18, boxstyle="square,pad=0",
                                facecolor=ORANGE, edgecolor="none", alpha=0.20, zorder=1))
    ax.add_patch(FancyBboxPatch((40, 62), 16, 18, boxstyle="square,pad=0",
                                facecolor=RED, edgecolor="none", alpha=0.25, zorder=1))
    label(ax, 21, 34, "preferível\nbaixo BSR\nbaixo CAD", fs=8.7, ha="center", color=WHITE, weight="bold")
    label(ax, 21, 76, "defesa cara\nbaixo BSR\nalto CAD", fs=8.2, ha="center", color=TEXT)
    label(ax, 48, 34, "pouca proteção\nalto BSR\nbaixo CAD", fs=8.2, ha="center", color=TEXT)
    label(ax, 48, 76, "falha\nalto BSR\nalto CAD", fs=8.2, ha="center", color=TEXT)

    # illustrative points, numbered to avoid overlapping quadrant labels
    points = [
        (14.5, 23.5, GREEN, "1"),
        (14.5, 64.5, AMBER, "2"),
        (53.5, 23.5, ORANGE, "3"),
        (53.5, 64.5, RED, "4"),
    ]
    for x, y, c, number in points:
        ax.scatter([x], [y], s=88, color=c, edgecolor=WHITE, linewidth=0.8, zorder=6)
        ax.text(x, y, number, ha="center", va="center", fontsize=7.6 * FONT_SCALE,
                color=WHITE, fontweight="bold", zorder=7)
    label(ax, 10, 5.8,
          "1 robusta promissora   ·   2 restritiva cara",
          fs=7.6, color=MUTED, va="center")
    label(ax, 10, 1.8,
          "3 frágil   ·   4 inaceitável",
          fs=7.6, color=MUTED, va="center")

    # metric checklist
    label(ax, 64, 82, "nunca interpretar BSR sozinho", fs=8.9, color=CYAN, weight="bold")
    cards = [
        (70, "utilidade — accuracy / macro-F1", CYAN),
        (61, "efeito — BSR / delta baseline", RED),
        (52, "furtividade — L2 / cosseno", YELLOW),
        (43, "detecção — recall / FPR", GREEN),
        (34, "fairness — cliente / classe", PURPLE),
        (25, "custo — bytes idealizados", ORANGE),
    ]
    for y, txt, ec in cards:
        box(ax, 64, y, 32, 7.2, txt, fc=PANEL, ec=ec, fs=7.7, bold=True)
    label(ax, 64, 15,
          "A região preferível depende da fração\ncomprometida, da heterogeneidade,\nda estratégia e do orçamento.",
          fs=7.9)
    save(fig, "fig_tradeoff_metricas.png")


def fig_matriz_experimental():
    fig, ax = canvas(
        "Matriz experimental: do fatorial ao piloto responsável",
        "Deduplicar controles e pilotar antes de pagar o custo completo",
        w=11.8, h=6.6,
    )
    dims = [
        (5, 72, 17, "fração\n0, 1, 2, 3 / 5", RED),
        (25, 72, 18, "partição\nIID + α .1/.5/1", CYAN),
        (46, 72, 17, "estratégia\n3 controladas", ORANGE),
        (66, 72, 15, "agregador\n6 regras", PURPLE),
        (84, 72, 11, "seeds\n3+", GREEN),
    ]
    for x, y, w, txt, ec in dims:
        box(ax, x, y, w, 13, txt, fc=PANEL, ec=ec, fs=8.6, bold=True)

    # funnel
    levels = [
        (13, 53, 74, 11, "864 execuções — contagem fatorial ingênua", RED_DARK, RED),
        (18, 39, 64, 11, "720 células primárias após deduplicar controles", PANEL2, ORANGE),
        (25, 25, 50, 11, "piloto A: sanidade + tempo", PANEL, CYAN),
        (29, 11, 42, 11, "piloto B: variância + sensibilidade", GREEN_DARK, GREEN),
    ]
    for x, y, w, h, txt, fc, ec in levels:
        box(ax, x, y, w, h, txt, fc=fc, ec=ec, fs=9.0, bold=True)
    for i in range(len(levels) - 1):
        x1 = levels[i][0] + levels[i][2] / 2
        x2 = levels[i + 1][0] + levels[i + 1][2] / 2
        arrow(ax, x1, levels[i][1], x2, levels[i + 1][1] + levels[i + 1][3], color=MUTED, lw=1.4)

    label(ax, 50, 9.0,
          "A campanha principal só deve ser dimensionada depois de custo, variância e critérios documentados.\nExecuções atacadas com CAD incluem baseline emparelhada; orçar essas trajetórias adicionais antes de escalar.",
          fs=7.8, ha="center")
    save(fig, "fig_matriz_experimental.png")


def fig_trilha_roadmap():
    fig, ax = canvas(
        "Trilha e roadmap de 24 semanas",
        "Marcos só contam quando existe evidência verificável",
        w=12.0, h=6.2,
    )
    phases = [
        (73, "semanas 1–4", "fundamentos + reprodução", "reprodução verificada", CYAN),
        (62, "semanas 5–8", "backdoor, CAD e robustez inicial", "efeito medido", RED),
        (51, "semanas 9–12", "Krum, stealth, detecção e revisão", "defesas comparadas", PURPLE),
        (40, "semanas 13–18", "matriz, piloto e campanha", "campanha analisada", ORANGE),
        (29, "semanas 19–24", "análise, escrita e produto", "manuscrito + blueprint", GREEN),
    ]
    ax.plot([6, 6], [31, 79], color=GRID, linewidth=1.5, zorder=1)
    for y, weeks, focus, milestone, ec in phases:
        cy = y + 4
        ax.scatter([6], [cy], s=80, color=ec, edgecolor=WHITE, linewidth=0.9, zorder=5)
        box(ax, 10, y, 56, 8, f"{weeks}  ·  {focus}", fc=PANEL, ec=ec, fs=8.1, bold=True)
        box(ax, 70, y, 24, 8, milestone, fc=PANEL2, ec=ec, fs=8.0)

    box(ax, 10, 8, 84, 11,
        "evidência mínima por marco: teste, configuração, partição, log, tabela,\nfigura, resumo crítico ou decisão documentada",
        fc=PANEL2, ec=CYAN_DARK, fs=8.6, bold=True)
    save(fig, "fig_trilha_roadmap.png")


EXPECTED_DIAGRAMS = (
    "fig_posicionamento.png",
    "fig_arquitetura_gateway.png",
    "fig_modelo_ameaca.png",
    "fig_rodada_adversarial.png",
    "fig_pipeline_experimental.png",
    "fig_tradeoff_metricas.png",
    "fig_matriz_experimental.png",
    "fig_trilha_roadmap.png",
)


def validate_outputs():
    """Validate raster dimensions and non-trivial visual content after generation."""
    for name in EXPECTED_DIAGRAMS:
        path = os.path.join(OUT, name)
        if not os.path.exists(path):
            raise RuntimeError(f"missing generated diagram: {name}")
        if os.path.getsize(path) < 100_000:
            raise RuntimeError(f"diagram is suspiciously small: {name}")
        with Image.open(path) as image:
            if image.width < 1800 or image.height < 1000:
                raise RuntimeError(f"diagram has insufficient resolution: {name} {image.size}")
            array = np.asarray(image)
        if array.ndim != 3 or array.shape[2] != 4:
            raise RuntimeError(f"diagram is not RGBA PNG data: {name}")
        if int(array[:, :, 3].min()) != 255:
            raise RuntimeError(f"diagram has unexpected transparency: {name}")
        rgb = array[:, :, :3].astype(np.float64)
        if float(rgb.std()) < 25.0:
            raise RuntimeError(f"diagram appears visually flat or blank: {name}")
        sampled = array[::20, ::20, :3].reshape(-1, 3)
        if len(np.unique(sampled, axis=0)) < 75:
            raise RuntimeError(f"diagram has too little color/content diversity: {name}")
    print(f"validated {len(EXPECTED_DIAGRAMS)} diagrams: resolution, opacity, content diversity")


def main():
    fig_posicionamento()
    fig_arquitetura_gateway()
    fig_modelo_ameaca()
    fig_rodada_adversarial()
    fig_pipeline_experimental()
    fig_tradeoff_metricas()
    fig_matriz_experimental()
    fig_trilha_roadmap()
    validate_outputs()


if __name__ == "__main__":
    main()
