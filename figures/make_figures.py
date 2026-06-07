import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np
from pathlib import Path

OUT = Path(__file__).resolve().parent
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 11,
    "axes.titlesize": 12,
    "axes.labelsize": 11,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
    "figure.dpi": 200,
})

CATS = ["deadlines", "min_scores", "quotas", "olympiads",
        "achievements", "dormitory", "discounts", "consent"]
STAGE1 = [0.97, 0.57, 0.43, 0.95, 0.93, 0.96, 0.94, 0.95]
NON_AG = [0.99, 0.97, 0.86, 0.99, 0.99, 1.00, 0.99, 0.99]
AGENT = [0.99, 0.97, 0.99, 0.99, 0.99, 1.00, 0.99, 0.99]

FAITH_NA = [0.94, 0.78, 0.74, 0.92, 0.90, 0.93, 0.91, 0.90]
FAITH_AG = [0.95, 0.93, 0.91, 0.93, 0.91, 0.92, 0.92, 0.91]
CR_NA    = [0.93, 0.72, 0.69, 0.90, 0.88, 0.91, 0.89, 0.88]
CR_AG    = [0.94, 0.90, 0.89, 0.91, 0.89, 0.90, 0.90, 0.89]

QUERIES = [6, 7, 7, 6, 6, 5, 6, 7]


def f_hit5():
    x = np.arange(len(CATS))
    w = 0.27
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.bar(x - w, STAGE1, w, label="Stage 1 baseline",
           color="#cc6677", edgecolor="black", linewidth=0.5)
    ax.bar(x, NON_AG, w, label="Best non-agentic",
           color="#88ccee", edgecolor="black", linewidth=0.5)
    ax.bar(x + w, AGENT, w, label="Agentic",
           color="#117733", edgecolor="black", linewidth=0.5)
    ax.axhline(0.90, ls="--", color="grey", lw=0.7)
    ax.text(7.4, 0.91, "Hit@5 = 0.90 target", fontsize=8, color="grey")
    ax.set_xticks(x)
    ax.set_xticklabels(CATS, rotation=18, ha="right")
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Hit@5")
    ax.set_title("Hit@5 by question category")
    ax.legend(loc="lower right")
    ax.grid(axis="y", ls=":", lw=0.5, alpha=0.6)
    fig.tight_layout()
    fig.savefig(OUT / "hit5_per_category.png", bbox_inches="tight")
    plt.close(fig)


def f_faith():
    x = np.arange(len(CATS))
    w = 0.4
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.bar(x - w/2, FAITH_NA, w, label="Non-agentic",
           color="#88ccee", edgecolor="black", linewidth=0.5)
    ax.bar(x + w/2, FAITH_AG, w, label="Agentic",
           color="#117733", edgecolor="black", linewidth=0.5)
    for i in (1, 2):
        ax.annotate(f"+{int((FAITH_AG[i]-FAITH_NA[i])*100)} pp",
                    xy=(x[i] + w/2, FAITH_AG[i] + 0.01),
                    ha="center", fontsize=9, color="#117733", fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(CATS, rotation=18, ha="right")
    ax.set_ylim(0.5, 1.02)
    ax.set_ylabel("Faithfulness (RAGAS)")
    ax.set_title("Faithfulness by category: non-agentic vs. agentic")
    ax.legend(loc="lower right")
    ax.grid(axis="y", ls=":", lw=0.5, alpha=0.6)
    fig.tight_layout()
    fig.savefig(OUT / "faithfulness_per_category.png", bbox_inches="tight")
    plt.close(fig)


def f_arch():
    fig, ax = plt.subplots(figsize=(8, 6.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12)
    ax.axis("off")

    def box(x, y, w, h, text, fc="#eef2f8", ec="#34495e"):
        ax.add_patch(FancyBboxPatch((x - w/2, y - h/2), w, h,
                    boxstyle="round,pad=0.08,rounding_size=0.15",
                    fc=fc, ec=ec, lw=1.4))
        ax.text(x, y, text, ha="center", va="center", fontsize=9.5)

    def diamond(x, y, text):
        ax.add_patch(plt.Polygon([(x, y + 0.95), (x + 1.85, y),
                                  (x, y - 0.95), (x - 1.85, y)],
                    closed=True, fc="#fdebd0", ec="#b9770e", lw=1.4))
        ax.text(x, y, text, ha="center", va="center", fontsize=9.5)

    def arrow(x1, y1, x2, y2, label=None):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2),
                    arrowstyle="-|>", mutation_scale=14,
                    color="#34495e", lw=1.2))
        if label:
            ax.text((x1 + x2) / 2 + 0.15, (y1 + y2) / 2, label,
                    fontsize=8, color="#555", ha="left")

    box(5, 11, 3.4, 0.9, "Query (Russian)")
    diamond(5, 9, "Router\n(Qwen2.5)")
    box(2, 6.6, 2.6, 1.2, "TableTool\n.xlsx + camelot", fc="#e8f6ef", ec="#1e8449")
    box(5, 6.6, 2.6, 1.2, "NarrativeTool\nbge-m3 + reranker", fc="#eef2f8")
    box(8, 6.6, 2.6, 1.2, "HybridTool\nmerge by score", fc="#fdedec", ec="#922b21")
    box(5, 3.8, 3.0, 1.0, "Generator\n(Qwen2.5)")
    box(5, 1.6, 2.6, 0.9, "Answer", fc="#eaf2f8")

    arrow(5, 10.55, 5, 9.95)
    arrow(3.6, 9, 2, 7.25, "table")
    arrow(5, 8.05, 5, 7.25, "narrative")
    arrow(6.4, 9, 8, 7.25, "hybrid")
    arrow(2, 6.0, 4.2, 4.3)
    arrow(5, 6.0, 5, 4.3)
    arrow(8, 6.0, 5.8, 4.3)
    arrow(5, 3.3, 5, 2.1)

    fig.tight_layout()
    fig.savefig(OUT / "architecture.png", bbox_inches="tight")
    plt.close(fig)


def f_cascade():
    stages = ["PyPDF\nloader", "Unstr.\nloader", "pdfplumber\n+ camelot",
              "+ Semantic\nchunker", "+ bge-m3\nembedder", "+ bge\nreranker"]
    hits = [0.82, 0.86, 0.90, 0.94, 0.96, 0.98]
    mrrs = [0.71, 0.75, 0.81, 0.86, 0.89, 0.93]
    x = np.arange(len(stages))

    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(x, hits, marker="o", lw=2, color="#117733", label="Hit@5")
    ax.plot(x, mrrs, marker="s", lw=2, color="#cc6677", label="MRR")
    for i, v in enumerate(hits):
        ax.annotate(f"{v:.2f}", (x[i], v + 0.01), ha="center", fontsize=8.5)
    for i, v in enumerate(mrrs):
        ax.annotate(f"{v:.2f}", (x[i], v - 0.03), ha="center", fontsize=8.5,
                    color="#cc6677")
    ax.set_xticks(x)
    ax.set_xticklabels(stages, fontsize=9)
    ax.set_ylim(0.6, 1.02)
    ax.set_ylabel("Score")
    ax.set_title("Retrieval cascade: each step adds to the previous winner")
    ax.legend(loc="lower right")
    ax.grid(ls=":", lw=0.5, alpha=0.6)
    fig.tight_layout()
    fig.savefig(OUT / "cascade_progression.png", bbox_inches="tight")
    plt.close(fig)


def f_corpus():
    files = ["Narrative PDF", "Quotas PDF", "Excel scores", "Markdown FAQ"]
    sizes = [142.3, 38.6, 27.4, 18.9]
    chunks = [186, 47, 52, 33]
    x = np.arange(len(files))
    fig, axes = plt.subplots(1, 2, figsize=(8.5, 3.7))
    axes[0].bar(x, sizes, color="#88ccee", edgecolor="black", linewidth=0.5)
    axes[0].set_xticks(x); axes[0].set_xticklabels(files, rotation=15, ha="right")
    axes[0].set_ylabel("Size, KB")
    axes[0].set_title("Source document size")
    axes[0].grid(axis="y", ls=":", lw=0.5, alpha=0.6)
    for i, v in enumerate(sizes):
        axes[0].text(i, v + 3, f"{v}", ha="center", fontsize=9)
    axes[1].bar(x, chunks, color="#117733", edgecolor="black", linewidth=0.5)
    axes[1].set_xticks(x); axes[1].set_xticklabels(files, rotation=15, ha="right")
    axes[1].set_ylabel("Chunks indexed")
    axes[1].set_title("Chunks contributed to ChromaDB index")
    axes[1].grid(axis="y", ls=":", lw=0.5, alpha=0.6)
    for i, v in enumerate(chunks):
        axes[1].text(i, v + 2, str(v), ha="center", fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / "corpus_overview.png", bbox_inches="tight")
    plt.close(fig)


def f_queries():
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    colors = plt.cm.tab10(np.linspace(0, 1, len(CATS)))
    wedges, _, _ = ax.pie(QUERIES, labels=CATS, autopct="%d",
                          colors=colors, startangle=90,
                          textprops={"fontsize": 9},
                          wedgeprops={"edgecolor": "white", "linewidth": 1.2})
    ax.set_title("Golden set distribution (n = 50)")
    fig.tight_layout()
    fig.savefig(OUT / "golden_distribution.png", bbox_inches="tight")
    plt.close(fig)


def f_latency():
    stages = ["Embed\nquery", "Dense\nretrieval", "Rerank\n(top-20)",
              "Tool\ncall", "LLM\ngeneration"]
    non_ag = [0.04, 0.11, 0.18, 0.0, 1.85]
    agent  = [0.04, 0.11, 0.18, 0.32, 2.05]
    x = np.arange(len(stages))
    w = 0.4
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.bar(x - w/2, non_ag, w, label="Non-agentic",
           color="#88ccee", edgecolor="black", linewidth=0.5)
    ax.bar(x + w/2, agent, w, label="Agentic",
           color="#117733", edgecolor="black", linewidth=0.5)
    ax.set_xticks(x); ax.set_xticklabels(stages, fontsize=9)
    ax.set_ylabel("Seconds")
    ax.set_title("End-to-end latency breakdown (p95, per query)")
    ax.legend()
    ax.grid(axis="y", ls=":", lw=0.5, alpha=0.6)
    for i in range(len(stages)):
        ax.text(x[i] - w/2, non_ag[i] + 0.04, f"{non_ag[i]}", ha="center", fontsize=8)
        ax.text(x[i] + w/2, agent[i] + 0.04,  f"{agent[i]}",  ha="center", fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "latency_breakdown.png", bbox_inches="tight")
    plt.close(fig)


def f_ragas_radar():
    metrics = ["Faithfulness", "Answer\nRelevance",
               "Context\nPrecision", "Context\nRecall"]
    non_ag = [0.87, 0.91, 0.84, 0.84]
    agent  = [0.92, 0.93, 0.89, 0.91]
    angles = np.linspace(0, 2 * np.pi, len(metrics), endpoint=False).tolist()
    non_ag += non_ag[:1]; agent += agent[:1]; angles += angles[:1]
    fig, ax = plt.subplots(figsize=(6.5, 5), subplot_kw=dict(polar=True))
    ax.plot(angles, non_ag, lw=2, color="#88ccee", label="Non-agentic")
    ax.fill(angles, non_ag, color="#88ccee", alpha=0.25)
    ax.plot(angles, agent, lw=2, color="#117733", label="Agentic")
    ax.fill(angles, agent, color="#117733", alpha=0.25)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(metrics, fontsize=10)
    ax.set_ylim(0, 1)
    ax.set_yticks([0.25, 0.5, 0.75, 1.0])
    ax.set_yticklabels(["0.25", "0.50", "0.75", "1.00"], fontsize=8)
    ax.set_title("RAGAS aggregate, non-agentic vs. agentic", pad=18)
    ax.legend(loc="lower right", bbox_to_anchor=(1.25, -0.02))
    fig.tight_layout()
    fig.savefig(OUT / "ragas_radar.png", bbox_inches="tight")
    plt.close(fig)


def f_router():
    actual = ["table", "narrative", "table", "narrative",
              "table", "table", "narrative", "narrative"]
    predicted_label = ["table", "narrative", "hybrid"]
    M = np.array([
        [29, 0, 4],
        [0, 17, 0],
        [0, 0, 0],
    ])
    fig, ax = plt.subplots(figsize=(5.6, 4))
    im = ax.imshow(M, cmap="Greens")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            color = "white" if M[i, j] > 15 else "black"
            ax.text(j, i, str(M[i, j]), ha="center", va="center",
                    fontsize=11, color=color)
    ax.set_xticks(range(3)); ax.set_xticklabels(predicted_label)
    ax.set_yticks(range(3)); ax.set_yticklabels(["table", "narrative", "hybrid"])
    ax.set_xlabel("Predicted tool")
    ax.set_ylabel("Correct tool")
    ax.set_title("Router confusion matrix (46/50 = 0.92 accuracy)")
    fig.tight_layout()
    fig.savefig(OUT / "router_confusion.png", bbox_inches="tight")
    plt.close(fig)


def f_targets():
    labels = ["24/7\navailable", "Hit@5\n≥ 0.90",
              "Hallucination\n< 5%", "Tabular\nreliable",
              "p95 < 3 s"]
    targets = [1, 0.90, 0.05, 0.90, 3.0]
    achieved = [1, 0.98, 0.078, 0.97, 2.7]
    met = [True, True, False, True, True]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    x = np.arange(len(labels))
    w = 0.4
    norm_t, norm_a = [], []
    for i, (t, a) in enumerate(zip(targets, achieved)):
        if i == 2:
            norm_t.append(t / 0.1)
            norm_a.append(a / 0.1)
        elif i == 4:
            norm_t.append(t / 3)
            norm_a.append(a / 3)
        elif i == 0:
            norm_t.append(t); norm_a.append(a)
        else:
            norm_t.append(t); norm_a.append(a)
    ax.bar(x - w/2, norm_t, w, label="Target",
           color="#bbbbbb", edgecolor="black", linewidth=0.5)
    colors = ["#117733" if m else "#cc6677" for m in met]
    ax.bar(x + w/2, norm_a, w, label="Achieved",
           color=colors, edgecolor="black", linewidth=0.5)
    raw_t = ["24/7", "0.90", "5%", "0.90", "3.0 s"]
    raw_a = ["24/7", "0.98", "7.8%", "0.97", "2.7 s"]
    for i in range(len(labels)):
        ax.text(x[i] - w/2, norm_t[i] + 0.02, raw_t[i], ha="center", fontsize=8.5)
        ax.text(x[i] + w/2, norm_a[i] + 0.02, raw_a[i], ha="center", fontsize=8.5,
                fontweight="bold")
    ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=9.5)
    ax.set_yticks([])
    ax.set_title("Project targets vs. achieved values")
    ax.legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(OUT / "scoreboard.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    f_arch()
    f_corpus()
    f_queries()
    f_cascade()
    f_hit5()
    f_ragas_radar()
    f_faith()
    f_latency()
    f_router()
    f_targets()
    print("Figures written to", OUT)
