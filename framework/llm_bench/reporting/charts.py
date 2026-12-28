from __future__ import annotations

import os
import warnings
from pathlib import Path

import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch

STEEL_BLUE = "#1F5A8C"
MUTED_ORANGE = "#E8A33D"

CATEGORICAL_PALETTE = [
    "#1F5A8C",  # 1 steel blue (dark)
    "#E8A33D",  # 2 muted orange (dark)
    "#6FA3CC",  # 3 steel blue (mid)
    "#F0C583",  # 4 muted orange (mid)
    "#123A5C",  # 5 steel blue (deep)
    "#B87A1E",  # 6 muted orange (deep)
    "#A9C6E0",  # 7 steel blue (light)
    "#F5D9AD",  # 8 muted orange (light)
]
FOLD_COLOR = "#898781"  # for any model past the eighth

SEQUENTIAL_BLUE_STEPS = [
    "#dbe7f2", "#b7cfe4", "#93b7d7", "#6fa3cc", "#3d7aad", "#1F5A8C", "#123a5c",
]

PRIMARY_INK = "#0b0b0b"
SECONDARY_INK = "#52514e"
MUTED_INK = "#898781"
GRIDLINE = "#e9e8e3"
AXIS = "#c3c2b7"
SURFACE = "#ffffff"
SCATTER_EDGE = "#ffffff"

plt.rcParams["hatch.linewidth"] = 0.5

FONT_FAMILY = "sans-serif"


def _register_custom_font() -> None:
    """Use the .ttf files in $LLM_BENCH_FONT_DIR, if set (regular style first by name)."""
    global FONT_FAMILY
    font_dir = os.getenv("LLM_BENCH_FONT_DIR")
    if not font_dir:
        return
    fonts = sorted(Path(font_dir).glob("*.ttf"), key=lambda f: (len(f.name), f.name))
    if not fonts:
        warnings.warn(f"No .ttf files in LLM_BENCH_FONT_DIR={font_dir}; using the default font.", stacklevel=2)
        return
    for font in fonts:
        fm.fontManager.addfont(str(font))
    FONT_FAMILY = fm.FontProperties(fname=str(fonts[0])).get_name()
    plt.rcParams["font.family"] = FONT_FAMILY


_register_custom_font()


def _sequential_cmap(task_id: str | None = None):
    return LinearSegmentedColormap.from_list("seq_steel_blue", SEQUENTIAL_BLUE_STEPS)


# Filled from the optional display_name of model, task and dataset configs
# and the family of model configs (register_*); unregistered names are prettified.
MODEL_DISPLAY_NAMES: dict[str, str] = {}
MODEL_FAMILY: dict[str, str] = {}
DATASET_DISPLAY_NAMES: dict[str, str] = {}
TASK_DISPLAY_NAMES: dict[str, str] = {}
# Rubric item names, so "<rubric_item>_<metric>" keys can be split (register_rubric_items).
RUBRIC_ITEMS: set[str] = set()

METRIC_DISPLAY_NAMES: dict[str, str] = {
    "accuracy": "Accuracy",
    "precision": "Precision",
    "recall": "Recall",
    "f1": "F1",
    "token_f1": "Token F1",
    "rouge1": "ROUGE-1",
    "rouge2": "ROUGE-2",
    "rougeL": "ROUGE-L",
    "bertscore_precision": "BERTScore (Precision, Rescaled)",
    "bertscore_recall": "BERTScore (Recall, Rescaled)",
    "bertscore_f1": "BERTScore (F1, Rescaled)",
    # Judge-agreement keys carry a "<family>." prefix.
    "rouge.rouge1": "ROUGE-1",
    "rouge.rouge2": "ROUGE-2",
    "rouge.rougeL": "ROUGE-L",
    "bertscore.bertscore_precision": "BERTScore (Precision, Rescaled)",
    "bertscore.bertscore_recall": "BERTScore (Recall, Rescaled)",
    "bertscore.bertscore_f1": "BERTScore (F1, Rescaled)",
    "compression_ratio": "Compression Ratio",
    "total_latency_ms": "Total Latency (ms)",
    "total_latency_ms_p99": "Total Latency, p99 (ms)",
    "total_latency_ms_cov": "Total Latency CoV",
    "ttft_ms": "TTFT (ms)",
    "ttft_ms_p99": "TTFT, p99 (ms)",
    "ttft_ms_cov": "TTFT CoV",
    "e2e_throughput": "End-to-End Throughput (output tok/s)",
    "prefill_throughput": "Prefill Throughput (input tok/s)",
    "decoding_throughput": "Decoding Throughput (output tok/s)",
    "pct_in_range": "Within-range accuracy",
    "median_output_tokens": "Median Output Tokens",
    "inter_token_latency_ms": "Inter-Token Latency (ms)",
    "inter_token_latency_ms_p99": "Inter-Token Latency, p99 (ms)",
}

def _prettify(slug: str) -> str:
    return slug.replace("_", " ").replace(".", " ").strip().title()


def register_models(configs: dict[str, dict]) -> None:
    """Take display names and families from model configs (model key -> config)."""
    for key, cfg in configs.items():
        if cfg.get("display_name"):
            MODEL_DISPLAY_NAMES[key] = cfg["display_name"]
        if cfg.get("family"):
            MODEL_FAMILY[key] = cfg["family"]


def register_tasks(configs: dict[str, dict]) -> None:
    """Take display names from task configs (task_id -> config)."""
    for key, cfg in configs.items():
        if cfg.get("display_name"):
            TASK_DISPLAY_NAMES[key] = cfg["display_name"]


def register_datasets(configs: dict[str, dict]) -> None:
    """Take display names from dataset configs (dataset name -> config)."""
    for key, cfg in configs.items():
        if cfg.get("display_name"):
            DATASET_DISPLAY_NAMES[key] = cfg["display_name"]


def register_rubric_items(names) -> None:
    RUBRIC_ITEMS.update(names)


def display_model(name: str) -> str:
    return MODEL_DISPLAY_NAMES.get(name, _prettify(name))


def display_dataset(name: str) -> str:
    return DATASET_DISPLAY_NAMES.get(name, _prettify(name))


def display_task(name: str) -> str:
    return TASK_DISPLAY_NAMES.get(name, _prettify(name))


def display_metric(name: str) -> str:
    """Human-readable metric label; "<rubric_item>_<metric>" keys become "<Item> x <Metric>"."""
    if name in METRIC_DISPLAY_NAMES:
        return METRIC_DISPLAY_NAMES[name]
    for rubric_item in sorted(RUBRIC_ITEMS, key=len, reverse=True):
        prefix = f"{rubric_item}_"
        if name.startswith(prefix):
            auto_metric = name[len(prefix):]
            return f"{_prettify(rubric_item)} x {display_metric(auto_metric)}"
    return _prettify(name)


# One group per model family, given to the registered families in sorted order.
FAMILY_SHADES: list[list[str]] = [
    ["#123A5C", "#A9C6E0", "#1F5A8C", "#6FA3CC"],
    ["#B87A1E", "#F5D9AD", "#E8A33D", "#F0C583"],
]
_FAMILY_SHADE_POOL = [c for shades in FAMILY_SHADES for c in shades]
_FALLBACK_POOL = [c for c in CATEGORICAL_PALETTE if c not in _FAMILY_SHADE_POOL]

# Hatch per family member, so models stay distinguishable in grayscale.
FAMILY_HATCHES: list[list[str]] = [["", "///"], ["", "xxx"]]
_HATCH_FALLBACK_POOL = ["", "///", "xxx", "..."]

# Scatter marker per family member (the scatter counterpart of FAMILY_HATCHES).
FAMILY_MARKERS: list[list[str]] = [["o", "^"], ["s", "D"]]
_MARKER_FALLBACK_POOL = ["o", "s", "^", "D", "v", "P"]


def _family_group(family: str, groups: list[list[str]]) -> list[str] | None:
    families = sorted(set(MODEL_FAMILY.values()))
    i = families.index(family) if family in families else -1
    return groups[i] if 0 <= i < len(groups) else None


def model_color_map(model_names: list[str], task_id: str | None = None) -> dict[str, str]:
    """Fixed model -> color assignment, stable across figures and across runs."""
    ordered = sorted(model_names)
    family_members: dict[str, list[str]] = {}
    for name in ordered:
        family_members.setdefault(MODEL_FAMILY.get(name, name), []).append(name)

    fallback_iter = iter(_FALLBACK_POOL)
    colors: dict[str, str] = {}
    for family, members in family_members.items():
        shades = _family_group(family, FAMILY_SHADES)
        for i, name in enumerate(members):
            if shades and i < len(shades):
                colors[name] = shades[i]
            else:
                colors[name] = next(fallback_iter, FOLD_COLOR)
    return colors


def _family_indexed_map(model_names: list[str], family_table: list[list[str]], fallback_pool: list[str]) -> dict[str, str]:
    """Group models by MODEL_FAMILY and assign the family's entries in
    alphabetical order; anything left over draws from fallback_pool."""
    ordered = sorted(model_names)
    family_members: dict[str, list[str]] = {}
    for name in ordered:
        family_members.setdefault(MODEL_FAMILY.get(name, name), []).append(name)

    fallback_iter = iter(fallback_pool)
    assigned: dict[str, str] = {}
    for family, members in family_members.items():
        table = _family_group(family, family_table)
        for i, name in enumerate(members):
            if table and i < len(table):
                assigned[name] = table[i]
            else:
                assigned[name] = next(fallback_iter, fallback_pool[-1] if fallback_pool else "")
    return assigned


def model_hatch_map(model_names: list[str]) -> dict[str, str]:
    """Hatch pattern per model - see FAMILY_HATCHES. A secondary identity
    channel independent of color, for bar charts."""
    return _family_indexed_map(model_names, FAMILY_HATCHES, _HATCH_FALLBACK_POOL)


def model_marker_map(model_names: list[str]) -> dict[str, str]:
    """Marker shape per model - see FAMILY_MARKERS. The scatter-chart
    analogue of model_hatch_map."""
    return _family_indexed_map(model_names, FAMILY_MARKERS, _MARKER_FALLBACK_POOL)


def metric_color_map(metric_names: list[str], task_id: str | None = None) -> dict[str, str]:
    """Fixed metric -> color assignment, for charts where color identifies the metric."""
    palette = CATEGORICAL_PALETTE
    ordered = sorted(metric_names)
    colors: dict[str, str] = {}
    for i, name in enumerate(ordered):
        colors[name] = palette[i] if i < len(palette) else FOLD_COLOR
    return colors


def _style_axes(ax, grid: bool = False) -> None:
    """Left and bottom spines only, in soft gray; gridlines only when grid=True."""
    ax.set_facecolor(SURFACE)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(True)
    ax.spines["left"].set_color(AXIS)
    ax.spines["bottom"].set_color(AXIS)
    ax.tick_params(colors=SECONDARY_INK, labelsize=9)
    if grid:
        ax.yaxis.grid(True, color=GRIDLINE, linewidth=0.6, linestyle="-")
        ax.xaxis.grid(True, color=GRIDLINE, linewidth=0.6, linestyle="-")
    else:
        # matplotlib force-enables the grid if style kwargs are passed
        # alongside b=False, so the off case must call grid() bare.
        ax.yaxis.grid(False)
        ax.xaxis.grid(False)
    ax.set_axisbelow(True)


_LABEL_BBOX = dict(boxstyle="square,pad=0.15", facecolor=SURFACE, edgecolor="none", alpha=0.75)


def _annotate_bar(ax, bar, value: float, fontsize: int = 8, rotation: int = 0, decimals: int = 3) -> None:
    """Value label outside the bar, on the side away from zero."""
    is_negative = value < 0
    ax.annotate(
        f"{value:.{decimals}f}",
        xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
        xytext=(0, -4 if is_negative else 4),
        textcoords="offset points",
        ha="center",
        va="top" if is_negative else "bottom",
        rotation=rotation,
        fontsize=fontsize,
        color=PRIMARY_INK,
        bbox=_LABEL_BBOX,
    )


def _set_categorical_xlim(ax, n: int) -> None:
    """Fixed margins around the bar cluster, independent of the bar count."""
    ax.set_xlim(-0.65, n - 0.35)


def _padded_range(values, pad_frac: float = 0.15) -> tuple[float, float]:
    """Axis range that includes 0, padded by pad_frac of the value span above
    the maximum and, when a value is negative, below the minimum."""
    values = list(values)
    vmax = max(max(values), 0.0)
    vmin = min(min(values), 0.0)
    span = vmax - vmin
    pad = span * pad_frac if span > 0 else (abs(vmax) or 1.0) * pad_frac
    return (vmin - pad if vmin < 0 else 0.0), vmax + pad


def _padded_data_range(values, pad_frac: float = 0.15) -> tuple[float, float]:
    """Like _padded_range, but fitted to the data's min/max, not anchored at 0."""
    values = list(values)
    vmax, vmin = max(values), min(values)
    span = vmax - vmin
    pad = span * pad_frac if span > 0 else (abs(vmax) or 1.0) * pad_frac
    return vmin - pad, vmax + pad


def _draw_bar_panel(
    ax,
    subset: pd.DataFrame,
    colors_by_model: dict[str, str],
    ylabel: str | None = None,
    emphasize_zero: bool = False,
    annotate_decimals: int = 3,
    tick_labels: bool = True,
    hatches_by_model: dict[str, str] | None = None,
) -> None:
    """Draw one bar panel (model on x, value on y) onto an already-styled ax."""
    colors = [colors_by_model[m] for m in subset["model_name"]]

    bar_kwargs: dict = {"width": 0.6, "zorder": 3}
    if hatches_by_model:
        hatches = [hatches_by_model.get(m, "") for m in subset["model_name"]]
        bar_kwargs["hatch"] = hatches
        bar_kwargs["edgecolor"] = [PRIMARY_INK if h else "none" for h in hatches]
        bar_kwargs["linewidth"] = 0.5

    bars = ax.bar(range(len(subset)), subset["value"], color=colors, **bar_kwargs)
    ax.set_xticks(range(len(subset)))
    if tick_labels:
        display_labels = [display_model(m) for m in subset["model_name"]]
        ax.set_xticklabels(display_labels)
        plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    else:
        ax.set_xticklabels([])
        ax.tick_params(axis="x", length=0)
    _set_categorical_xlim(ax, len(subset))
    ax.set_ylim(*_padded_range(subset["value"]))

    if emphasize_zero:
        ax.axhline(0, color=PRIMARY_INK, linewidth=1.2, zorder=4)

    for bar, value in zip(bars, subset["value"]):
        _annotate_bar(ax, bar, float(value), decimals=annotate_decimals)

    if ylabel:
        ax.set_ylabel(ylabel, color=PRIMARY_INK, fontsize=10)


def _draw_model_grouped_bar_panel(
    ax,
    group_labels: list[str],
    models: list[str],
    colors_by_model: dict[str, str],
    values_by_model: dict[str, list[float]],
    ylabel: str | None = None,
    emphasize_zero: bool = False,
    annotate: bool = True,
    annotate_decimals: int = 3,
    annotate_rotation: int = 90,
    hatches_by_model: dict[str, str] | None = None,
) -> None:
    """Grouped bar panel: one cluster per group_labels entry, one bar per model."""
    n_groups = len(group_labels)
    n_models = len(models)
    bar_width = 0.8 / n_models

    all_values: list[float] = []
    for i, model in enumerate(models):
        offset = (i - (n_models - 1) / 2) * bar_width
        xs = [g + offset for g in range(n_groups)]
        values = values_by_model[model]
        all_values.extend(values)
        hatch = hatches_by_model.get(model, "") if hatches_by_model else ""
        bars = ax.bar(
            xs, values, width=bar_width * 0.9, color=colors_by_model[model], zorder=3,
            hatch=hatch or None, edgecolor=PRIMARY_INK if hatch else "none", linewidth=0.5 if hatch else 0,
        )
        if annotate:
            for bar, value in zip(bars, values):
                _annotate_bar(ax, bar, float(value), fontsize=7, rotation=annotate_rotation, decimals=annotate_decimals)

    ax.set_xticks(range(n_groups))
    ax.set_xticklabels(group_labels)
    _set_categorical_xlim(ax, n_groups)
    ax.set_ylim(*_padded_range(all_values, pad_frac=0.25 if annotate else 0.15))

    if emphasize_zero:
        ax.axhline(0, color=PRIMARY_INK, linewidth=1.2, zorder=4)

    if ylabel:
        ax.set_ylabel(ylabel, color=PRIMARY_INK, fontsize=10)


def plot_headline_bar_chart(
    headline_df: pd.DataFrame,
    task_id: str,
    dataset: str,
    metric_name: str,
    out_path: str | Path,
    ylabel: str | None = None,
    emphasize_zero: bool = False,
) -> Path:
    """One bar per model for a single task+dataset+metric - the core comparison chart."""
    subset = headline_df[
        (headline_df["task_id"] == task_id)
        & (headline_df["dataset"] == dataset)
        & (headline_df["metric_name"] == metric_name)
    ].sort_values("model_name")

    if subset.empty:
        raise ValueError(f"No data for {task_id}/{dataset}/{metric_name}")

    colors_by_model = model_color_map(subset["model_name"].tolist(), task_id=task_id)
    hatches_by_model = model_hatch_map(subset["model_name"].tolist())

    fig, ax = plt.subplots(figsize=(max(4, 0.9 * len(subset)), 4))
    fig.patch.set_facecolor(SURFACE)
    _style_axes(ax)

    _draw_bar_panel(
        ax, subset, colors_by_model, ylabel=ylabel or display_metric(metric_name), emphasize_zero=emphasize_zero,
        hatches_by_model=hatches_by_model,
    )

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out_path, dpi=200, facecolor=SURFACE, bbox_inches="tight")
    plt.close(fig)
    return out_path


def plot_grouped_metric_bar_chart(
    headline_df: pd.DataFrame,
    task_id: str,
    dataset: str,
    metric_names: list[str],
    out_path: str | Path,
) -> Path:
    """Several metrics per model: one cluster per model, metrics shown as
    shades of the model's color, with a separate legend for the shades.
    """
    subset = headline_df[
        (headline_df["task_id"] == task_id)
        & (headline_df["dataset"] == dataset)
        & (headline_df["metric_name"].isin(metric_names))
    ]
    if subset.empty:
        raise ValueError(f"No data for {task_id}/{dataset}/{metric_names}")

    models = sorted(subset["model_name"].unique())
    colors_by_model = model_color_map(models, task_id=task_id)
    hatches_by_model = model_hatch_map(models)
    n_metrics = len(metric_names)
    # Opacity from 1.0 (first metric) down to 0.4 (last).
    alphas = [1.0 - i * (0.6 / max(1, n_metrics - 1)) for i in range(n_metrics)]
    bar_width = 0.8 / n_metrics
    x = range(len(models))

    fig, ax = plt.subplots(figsize=(max(5, 1.4 * len(models)), 4.5))
    fig.patch.set_facecolor(SURFACE)
    _style_axes(ax)

    all_values: list[float] = []
    for i, metric_name in enumerate(metric_names):
        values = []
        for model in models:
            row = subset[(subset["model_name"] == model) & (subset["metric_name"] == metric_name)]
            values.append(float(row["value"].iloc[0]) if not row.empty else 0.0)
        all_values.extend(values)
        offsets = [xi + (i - (n_metrics - 1) / 2) * bar_width for xi in x]
        for xi, model, value in zip(offsets, models, values):
            hatch = hatches_by_model.get(model, "")
            bar = ax.bar(
                xi, value, width=bar_width * 0.9, color=colors_by_model[model], alpha=alphas[i], zorder=3,
                hatch=hatch or None, edgecolor=PRIMARY_INK if hatch else "none", linewidth=0.5 if hatch else 0,
            )[0]
            _annotate_bar(ax, bar, value, fontsize=7, rotation=0, decimals=2)

    ax.set_xticks(list(x))
    ax.set_xticklabels([display_model(m) for m in models], rotation=30, ha="right")
    _set_categorical_xlim(ax, len(models))
    ax.set_ylim(*_padded_range(all_values, pad_frac=0.25))  # extra headroom for rotated labels
    ax.set_ylabel("Score", color=PRIMARY_INK, fontsize=10)
    legend_handles = [
        Patch(facecolor=SECONDARY_INK, alpha=alphas[i], label=display_metric(m))
        for i, m in enumerate(metric_names)
    ]
    ax.legend(
        handles=legend_handles, loc="lower center", bbox_to_anchor=(0.5, 1.0),
        ncol=len(metric_names), frameon=False, fontsize=9, handletextpad=0.4,
    )

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out_path, dpi=200, facecolor=SURFACE, bbox_inches="tight")
    plt.close(fig)
    return out_path


JUDGE_RAMP_LIGHT = "#77BDB0"
JUDGE_RAMP_DARK = "#174F44"
_JUDGE_RAMP_CMAP = LinearSegmentedColormap.from_list("judge_teal", [JUDGE_RAMP_LIGHT, JUDGE_RAMP_DARK])


def judge_ramp(n: int) -> list[str]:
    """n evenly spaced colors from light (first label) to dark (last label)."""
    if n == 1:
        return [JUDGE_RAMP_DARK]
    return [_JUDGE_RAMP_CMAP(i / (n - 1)) for i in range(n)]


def _ordinal_ramp(n: int, task_id: str | None = None) -> list[str]:
    """n evenly-spaced steps across the judge ramp, light (worst) -> dark (best)."""
    return judge_ramp(n)


def _draw_stacked_bar_panel(
    ax,
    subset: pd.DataFrame,
    labels: list[str],
    models: list[str],
    ramp: list[str],
    height: float = 0.6,
    colors_by_model: dict[str, str] | None = None,
) -> None:
    """100%-stacked horizontal bar panel: one bar per model, segments = judge label shares."""
    display_labels = [display_model(m) for m in models]

    left = [0.0] * len(models)
    for label, color in zip(labels, ramp):
        values = []
        for model in models:
            row = subset[(subset["model_name"] == model) & (subset["label"] == label)]
            values.append(float(row["percentage"].iloc[0]) if not row.empty else 0.0)
        ax.barh(display_labels, values, left=left, color=color, height=height, label=label, zorder=3)
        for i, (value, l) in enumerate(zip(values, left)):
            if value >= 0.08:
                text_color = "#ffffff" if labels.index(label) >= len(labels) / 2 else PRIMARY_INK
                ax.text(l + value / 2, i, f"{value:.0%}", ha="center", va="center", fontsize=8, color=text_color)
        left = [l + v for l, v in zip(left, values)]

    ax.set_xlim(0, 1)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])

    if colors_by_model:
        for tick_label, model in zip(ax.get_yticklabels(), models):
            tick_label.set_color(colors_by_model[model])
            tick_label.set_fontweight("bold")


def plot_judge_distribution(
    judge_df: pd.DataFrame,
    task_id: str,
    dataset: str,
    rubric_item: str,
    out_path: str | Path,
) -> Path:
    """100%-stacked horizontal bar: one bar per model, segments = judge label share."""
    subset = judge_df[
        (judge_df["task_id"] == task_id)
        & (judge_df["dataset"] == dataset)
        & (judge_df["rubric_item"] == rubric_item)
    ]
    if subset.empty:
        raise ValueError(f"No judge data for {task_id}/{dataset}/{rubric_item}")

    labels = subset.sort_values("label_order")["label"].unique().tolist()
    models = sorted(subset["model_name"].unique())
    ramp = _ordinal_ramp(len(labels), task_id=task_id)

    fig, ax = plt.subplots(figsize=(7, max(2.5, 0.5 * len(models) + 1)))
    fig.patch.set_facecolor(SURFACE)
    _style_axes(ax)  # no grid - every segment already carries a printed % label

    _draw_stacked_bar_panel(ax, subset, labels, models, ramp)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=len(labels), frameon=False, fontsize=9)

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out_path, dpi=200, facecolor=SURFACE, bbox_inches="tight")
    plt.close(fig)
    return out_path


def _draw_scatter_panel_plain(
    ax, merged: pd.DataFrame, colors_by_model: dict[str, str], markers_by_model: dict[str, str] | None = None,
) -> None:
    """Scatter panel with markers only, for multi-panel figures with a shared legend."""
    for _, row in merged.iterrows():
        marker = markers_by_model.get(row["model_name"], "o") if markers_by_model else "o"
        ax.scatter(
            row["x"], row["y"], s=70, color=colors_by_model[row["model_name"]], zorder=3,
            edgecolors=SCATTER_EDGE, linewidths=1.2, marker=marker,
        )
    ax.set_xlim(*_padded_data_range(merged["x"]))
    ax.set_ylim(*_padded_data_range(merged["y"]))


def plot_tradeoff_scatter(
    systems_df: pd.DataFrame,
    headline_df: pd.DataFrame,
    task_id: str,
    dataset: str,
    x_metric: str,
    y_metric: str,
    out_path: str | Path,
) -> Path:
    """One point per model: x = a systems metric (latency/throughput), y = a quality metric."""
    x_subset = systems_df[
        (systems_df["task_id"] == task_id) & (systems_df["dataset"] == dataset) & (systems_df["metric_name"] == x_metric)
    ][["model_name", "value"]].rename(columns={"value": "x"})
    y_subset = headline_df[
        (headline_df["task_id"] == task_id) & (headline_df["dataset"] == dataset) & (headline_df["metric_name"] == y_metric)
    ][["model_name", "value"]].rename(columns={"value": "y"})

    merged = x_subset.merge(y_subset, on="model_name", how="inner")
    if merged.empty:
        raise ValueError(f"No overlapping data for {task_id}/{dataset}: {x_metric} vs {y_metric}")

    colors_by_model = model_color_map(merged["model_name"].tolist(), task_id=task_id)
    markers_by_model = model_marker_map(merged["model_name"].tolist())

    fig, ax = plt.subplots(figsize=(6, 5))
    fig.patch.set_facecolor(SURFACE)
    _style_axes(ax, grid=True)  # points carry no printed value, so keep a grid

    xlim = _padded_data_range(merged["x"])
    ylim = _padded_data_range(merged["y"])

    xspan = (xlim[1] - xlim[0]) or 1.0
    yspan = (ylim[1] - ylim[0]) or 1.0
    points = list(merged[["model_name", "x", "y"]].itertuples(index=False, name=None))

    def _normed(x: float, y: float) -> tuple[float, float]:
        return (x - xlim[0]) / xspan, (y - ylim[0]) / yspan

    label_placement: dict[str, tuple[tuple[float, float], str, str]] = {}
    for i, (name_i, xi, yi) in enumerate(points):
        nxi, nyi = _normed(xi, yi)
        dx_sum = dy_sum = 0.0
        n_neighbors = 0
        for j, (name_j, xj, yj) in enumerate(points):
            if i == j:
                continue
            nxj, nyj = _normed(xj, yj)
            if ((nxi - nxj) ** 2 + (nyi - nyj) ** 2) ** 0.5 < 0.12:
                dx_sum += nxi - nxj
                dy_sum += nyi - nyj
                n_neighbors += 1
        if n_neighbors == 0:
            label_placement[name_i] = ((10, 8), "left", "bottom")
            continue
        dx, dy = dx_sum / n_neighbors, dy_sum / n_neighbors
        mag = (dx**2 + dy**2) ** 0.5
        if mag < 1e-6:
            dx, dy = 1.0, 1.0
            mag = 2**0.5
        ux, uy = dx / mag, dy / mag
        offset_pts = 16
        label_placement[name_i] = (
            (ux * offset_pts, uy * offset_pts),
            "left" if ux >= 0 else "right",
            "bottom" if uy >= 0 else "top",
        )

    for _, row in merged.iterrows():
        ax.scatter(
            row["x"], row["y"], s=90, color=colors_by_model[row["model_name"]], zorder=3,
            edgecolors=SCATTER_EDGE, linewidths=1.5, marker=markers_by_model[row["model_name"]],
        )
        xytext, ha, va = label_placement[row["model_name"]]
        ax.annotate(
            display_model(row["model_name"]), xy=(row["x"], row["y"]),
            xytext=xytext, textcoords="offset points",
            ha=ha, va=va,
            fontsize=8, color=SECONDARY_INK, bbox=_LABEL_BBOX,
        )

    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_xlabel(display_metric(x_metric), color=PRIMARY_INK, fontsize=10)
    ax.set_ylabel(display_metric(y_metric), color=PRIMARY_INK, fontsize=10)

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out_path, dpi=200, facecolor=SURFACE, bbox_inches="tight")
    plt.close(fig)
    return out_path


def plot_group_by_heatmap(
    group_df: pd.DataFrame,
    task_id: str,
    dataset: str,
    group_field: str,
    metric_name: str,
    out_path: str | Path,
) -> Path:
    """Model x subgroup-value grid, cell color = metric magnitude (sequential blue)."""
    subset = group_df[
        (group_df["task_id"] == task_id)
        & (group_df["dataset"] == dataset)
        & (group_df["group_field"] == group_field)
        & (group_df["metric_name"] == metric_name)
    ]
    if subset.empty:
        raise ValueError(f"No group_by data for {task_id}/{dataset}/{group_field}/{metric_name}")

    wide = subset.pivot_table(index="model_name", columns="group_value", values="value").sort_index()

    fig, ax = plt.subplots(figsize=(max(5, 1.1 * len(wide.columns)), max(3, 0.6 * len(wide.index) + 1.5)))
    fig.patch.set_facecolor(SURFACE)

    im = ax.imshow(wide.values, cmap=_sequential_cmap(task_id), vmin=0, vmax=1, aspect="auto")

    ax.set_xticks(range(len(wide.columns)))
    ax.set_xticklabels(wide.columns, rotation=30, ha="right", color=SECONDARY_INK, fontsize=9)
    ax.set_yticks(range(len(wide.index)))
    ax.set_yticklabels([display_model(m) for m in wide.index], color=SECONDARY_INK, fontsize=9)

    for i in range(len(wide.index)):
        for j in range(len(wide.columns)):
            value = wide.values[i, j]
            if pd.isna(value):
                continue
            text_color = PRIMARY_INK if value < 0.6 else "#ffffff"
            ax.text(j, i, f"{value:.2f}", ha="center", va="center", fontsize=8, color=text_color)

    for spine in ax.spines.values():
        spine.set_visible(False)

    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.ax.tick_params(colors=SECONDARY_INK, labelsize=8)
    cbar.outline.set_visible(False)

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out_path, dpi=200, facecolor=SURFACE, bbox_inches="tight")
    plt.close(fig)
    return out_path
