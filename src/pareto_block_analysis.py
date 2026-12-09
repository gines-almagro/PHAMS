"""pareto_block_analysis.py
PHAMS Element-Level Pareto and Block-Weight Analysis (Unified).

Merges the former pareto_block_analysis_phaseI.py (static, Phase I/II) and
pareto_block_analysis_difference.py (dynamic, Phase III/IV) into a single
script that auto-detects the mode from the number of input files.

Usage:
  STATIC mode (Phase I/II, single entity):
    python pareto_block_analysis.py <json_A> <metric> <component> <percentage> [--bins N] [--out_dir DIR] [--entity_name NAME]

  DYNAMIC mode (Phase III/IV, B - A comparison):
    python pareto_block_analysis.py <json_A> <json_B> <metric> <comp1> <comp2> <percentage> [--bins N] [--out_dir DIR] [--entity_name NAME]

Static mode components (from elements_decomposition.json):
    a_k, b_k, rho_k, theta_k

Dynamic mode components (computed as B - A deltas):
    delta_a_k, delta_b_k, delta_rho_k, delta_theta_k,
    percent_complex, percent_magnitude, percent_phase

In dynamic mode, comp1 is the PRIMARY component (used for Pareto threshold
and block-weight binning, left axis); comp2 is the SECONDARY component
(cumulative curve on right axis for comparison).

The script outputs:
  - Markdown tables (Pareto elements + Block-Weight distribution) to stdout
  - A dual-axis Pareto + Block-Weight plot saved as PNG
"""
import argparse
import json
import math
import os
import sys
from typing import Any, Dict, List, Optional

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def get_c(a: float, b: float) -> complex:
    return complex(a, b)


# ============================================================================
# DYNAMIC ATTRIBUTION COMPUTATION (for Phase III/IV mode)
# ============================================================================
def compute_dynamic_attributions(elements_A: Dict[str, Dict], elements_B: Dict[str, Dict]) -> List[Dict[str, Any]]:
    """Compute deltas (B - A) in raw and scaled spaces, plus three-dimension
    dynamic attributions (% complex, % magnitude, % phase) over the scaled
    delta space. Mirrors the logic in element_drilldown.py."""
    all_ids = set(elements_A.keys()) | set(elements_B.keys())
    results = []

    delta_z_agg_scaled = 0.0j
    delta_R_agg_scaled = 0.0
    delta_C_agg_scaled = 0.0
    delta_S_agg_scaled = 0.0
    raw_deltas = []

    for eid in all_ids:
        default_el = {"m": 0, "a_raw": 0, "b_raw": 0, "theta_raw": 0,
                      "a_k": 0, "b_k": 0, "rho_k": 0, "theta_k": 0}
        el_A = elements_A.get(eid, default_el)
        el_B = elements_B.get(eid, default_el)

        delta_m = el_B["m"] - el_A["m"]
        z_A_raw = get_c(el_A.get("a_raw", 0), el_A.get("b_raw", 0))
        z_B_raw = get_c(el_B.get("a_raw", 0), el_B.get("b_raw", 0))
        delta_z_raw = z_B_raw - z_A_raw

        a_diff = delta_z_raw.real
        b_diff = delta_z_raw.imag
        rho_diff = abs(delta_z_raw)
        theta_diff = math.atan2(b_diff, a_diff) if (a_diff != 0 or b_diff != 0) else 0.0

        if abs(z_A_raw) > 0:
            ratio_z = z_B_raw / z_A_raw
            rho_ratio = abs(ratio_z)
            theta_ratio = math.atan2(ratio_z.imag, ratio_z.real)
        else:
            rho_ratio = float('inf') if abs(z_B_raw) > 0 else 0.0
            theta_ratio = 0.0

        delta_a_k = el_B["a_k"] - el_A["a_k"]
        delta_b_k = el_B["b_k"] - el_A["b_k"]
        z_delta_scaled = get_c(delta_a_k, delta_b_k)
        delta_rho_k = abs(z_delta_scaled)
        delta_theta_k = math.atan2(delta_b_k, delta_a_k) if (delta_a_k != 0 or delta_b_k != 0) else 0.0

        raw_deltas.append({
            "element_id": eid, "delta_m": delta_m,
            "a_diff": a_diff, "b_diff": b_diff,
            "rho_diff": rho_diff, "theta_diff": theta_diff,
            "rho_ratio": rho_ratio, "theta_ratio": theta_ratio,
            "delta_a_k": delta_a_k, "delta_b_k": delta_b_k,
            "delta_rho_k": delta_rho_k, "delta_theta_k": delta_theta_k,
        })

        delta_z_agg_scaled += z_delta_scaled
        delta_R_agg_scaled += delta_rho_k
        delta_C_agg_scaled += math.cos(delta_theta_k)
        delta_S_agg_scaled += math.sin(delta_theta_k)

    norm_delta_z_sq = abs(delta_z_agg_scaled) ** 2
    norm_delta_R = delta_R_agg_scaled
    norm_delta_phase_sq = delta_C_agg_scaled ** 2 + delta_S_agg_scaled ** 2

    for d in raw_deltas:
        if norm_delta_z_sq > 0:
            d["percent_complex"] = (
                (d["delta_a_k"] * delta_z_agg_scaled.real + d["delta_b_k"] * delta_z_agg_scaled.imag)
                / norm_delta_z_sq
            ) * 100
        else:
            d["percent_complex"] = 0.0

        if norm_delta_R > 0:
            d["percent_magnitude"] = (d["delta_rho_k"] / norm_delta_R) * 100
        else:
            d["percent_magnitude"] = 0.0

        if norm_delta_phase_sq > 0:
            d["percent_phase"] = (
                (math.cos(d["delta_theta_k"]) * delta_C_agg_scaled
                 + math.sin(d["delta_theta_k"]) * delta_S_agg_scaled)
                / norm_delta_phase_sq
            ) * 100
        else:
            d["percent_phase"] = 0.0

        results.append(d)

    return results


# ============================================================================
# STATIC ANALYSIS (Phase I/II)
# ============================================================================
def analyze_static(elements: List[Dict[str, Any]], metric: str, component: str,
                   percentage: float, bins: int, out_dir: str, entity_name: str) -> None:
    """Static Pareto + Block-Weight analysis on a single component."""
    valid_elements = [el for el in elements if component in el and isinstance(el[component], (int, float))]
    if not valid_elements:
        print(f"Component {component} not found or invalid in elements for metric {metric}.")
        return

    total_sum = sum(el[component] for el in valid_elements)
    if total_sum == 0:
        print(f"Total sum of {component} is 0. Cannot compute Pareto or Block-Weight analysis.")
        return

    for el in valid_elements:
        el["_norm_contrib"] = el[component] / total_sum

    # --- Pareto Analysis ---
    sorted_elements = sorted(valid_elements, key=lambda x: x["_norm_contrib"], reverse=True)
    target = percentage / 100.0
    cumulative = 0.0
    pareto_elements = []
    for el in sorted_elements:
        cumulative += el["_norm_contrib"]
        pareto_elements.append({
            "element_id": el.get("element_id", "N/A"),
            "raw_value": el[component],
            "norm_contrib": el["_norm_contrib"],
            "cumulative": cumulative,
        })
        if cumulative >= target:
            break

    num_needed = len(pareto_elements)
    total_elements = len(valid_elements)
    pct_needed = (num_needed / total_elements) * 100 if total_elements > 0 else 0

    print(f"\n### Pareto Analysis for Metric: {metric} | Component: {component} | Threshold: {percentage}% ###")
    print(f"Total Elements Analyzed: {total_elements}")
    print(f"Elements needed to reach {percentage}% of total {component}: {num_needed} ({pct_needed:.2f}% of total elements)\n")

    headers = ["Element ID", f"Raw {component}", "Norm. Contrib. (%)", "Cumulative (%)"]
    print(f"| {' | '.join(headers)} |")
    print(f"|{'|'.join(['---'] * len(headers))}|")
    for pe in pareto_elements:
        row = [
            pe["element_id"],
            f"{pe['raw_value']:.6f}",
            f"{pe['norm_contrib']*100:.4f}%",
            f"{pe['cumulative']*100:.4f}%",
        ]
        print(f"| {' | '.join(row)} |")

    # --- Block-Weight Analysis ---
    _print_block_weight_static(valid_elements, component, bins)

    # --- Plot ---
    _plot_static(sorted_elements, component, percentage, num_needed, pct_needed,
                 valid_elements, bins, metric, entity_name, out_dir)


def _print_block_weight_static(valid_elements: List[Dict], component: str, bins: int) -> None:
    """Compute and print block-weight distribution for static mode."""
    norm_vals = [el["_norm_contrib"] for el in valid_elements]
    min_val = min(norm_vals) if norm_vals else 0
    max_val = max(norm_vals) if norm_vals else 0

    if min_val == max_val:
        bin_edges = [min_val, min_val + 0.0001]
        actual_bins = 1
    else:
        actual_bins = bins
        bin_width = (max_val - min_val) / actual_bins
        bin_edges = [min_val + i * bin_width for i in range(actual_bins + 1)]
        bin_edges[-1] += 0.0001

    blocks = [[] for _ in range(actual_bins)]
    for el in valid_elements:
        val = el["_norm_contrib"]
        placed = False
        for i in range(actual_bins):
            if bin_edges[i] <= val < bin_edges[i + 1]:
                blocks[i].append(el)
                placed = True
                break
        if not placed:
            blocks[-1].append(el)

    print(f"\n### Block-Weight Analysis | Component: {component} | Bins: {actual_bins} ###")
    print("Block Weight is calculated as the sum of normalized contributions of elements in the block.\n")

    headers = ["Block Range (Norm. Contrib.)", "Element Count", "Block Weight (Sum Norm. Contrib.)", "Block Raw Sum"]
    print(f"| {' | '.join(headers)} |")
    print(f"|{'|'.join(['---'] * len(headers))}|")
    for i, block in enumerate(blocks):
        if not block:
            continue
        count = len(block)
        block_weight = sum(el["_norm_contrib"] for el in block)
        block_raw_sum = sum(el[component] for el in block)
        range_str = f"[{bin_edges[i]:.6f}, {bin_edges[i+1]:.6f})"
        print(f"| {range_str} | {count} | {block_weight:.6f} | {block_raw_sum:.6f} |")


def _plot_static(sorted_elements: List[Dict], component: str, percentage: float,
                 num_needed: int, pct_needed: float, valid_elements: List[Dict],
                 bins: int, metric: str, entity_name: str, out_dir: str) -> None:
    """Generate dual-axis Pareto + Block-Weight plot for static mode."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10), gridspec_kw={'height_ratios': [2, 1]})
    x_vals = range(1, len(sorted_elements) + 1)
    cum_vals = []
    cum = 0.0
    for el in sorted_elements:
        cum += el["_norm_contrib"]
        cum_vals.append(cum * 100)

    color_1 = 'tab:blue'
    ax1.set_xlabel(f"Number of elements (sorted by |{component}| desc)")
    ax1.set_ylabel(f"Cumulative {component} (%)", color=color_1)
    ax1.plot(x_vals, cum_vals, color=color_1, linewidth=2, label=f'Cumulative {component}')
    ax1.tick_params(axis='y', labelcolor=color_1)
    ax1.grid(True, linestyle=':', alpha=0.7)
    ax1.axhline(y=percentage, color='red', linestyle='--', linewidth=1.5, label=f'{percentage}% Threshold')
    ax1.axvline(x=num_needed, color='purple', linestyle='--', linewidth=1.5,
                label=f'{percentage}% reached ({pct_needed:.1f}% elements)')
    ax1.set_ylim(0, 105)
    ax1.legend(loc='lower right')
    ax1.set_title(f"{entity_name} - {metric} - Pareto & Block-Weight\nComponent: {component}")

    # Block-Weight bar chart
    norm_vals = [el["_norm_contrib"] for el in valid_elements]
    min_val = min(norm_vals) if norm_vals else 0
    max_val = max(norm_vals) if norm_vals else 0
    if min_val == max_val:
        bin_edges = [min_val, min_val + 0.0001]
        actual_bins = 1
    else:
        actual_bins = bins
        bin_width = (max_val - min_val) / actual_bins
        bin_edges = [min_val + i * bin_width for i in range(actual_bins + 1)]
        bin_edges[-1] += 0.0001

    blocks = [[] for _ in range(actual_bins)]
    for el in valid_elements:
        val = el["_norm_contrib"]
        placed = False
        for i in range(actual_bins):
            if bin_edges[i] <= val < bin_edges[i + 1]:
                blocks[i].append(el)
                placed = True
                break
        if not placed:
            blocks[-1].append(el)

    bin_centers = []
    block_weights = []
    for i, block in enumerate(blocks):
        if not block:
            continue
        bin_centers.append((bin_edges[i] + bin_edges[i + 1]) / 2)
        block_weights.append(sum(el["_norm_contrib"] for el in block))

    if bin_centers:
        bar_width = (bin_edges[1] - bin_edges[0]) * 0.8 if len(bin_edges) > 1 else 0.001
        ax2.bar(bin_centers, block_weights, width=bar_width, color='green', alpha=0.7,
                edgecolor='black', linewidth=0.5)
    ax2.set_xlabel(f"Block Range (Normalized Contribution to {component})")
    ax2.set_ylabel("Block Weight (Sum of Norm. Contrib.)")

    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"pareto_blockweight_{entity_name}_{metric}_{component}.png")
    plt.tight_layout()
    plt.savefig(out_path, dpi=600, bbox_inches='tight')
    plt.close()
    print(f"\nPlot saved to: {out_path}")


# ============================================================================
# DYNAMIC ANALYSIS (Phase III/IV)
# ============================================================================
def analyze_dynamic(elements_A_list: List[Dict], elements_B_list: List[Dict],
                    metric: str, comp1: str, comp2: str, percentage: float,
                    bins: int, out_dir: str, entity_name: str) -> None:
    """Dynamic Pareto + Block-Weight analysis on two components (dual-axis)."""
    map_A = {el["element_id"]: el for el in elements_A_list}
    map_B = {el["element_id"]: el for el in elements_B_list}
    deltas = compute_dynamic_attributions(map_A, map_B)

    valid_elements = [el for el in deltas if comp1 in el and comp2 in el]
    if not valid_elements:
        print(f"Components {comp1}/{comp2} not found in dynamic deltas.")
        return

    # Compute absolute values and normalized contributions for BOTH components
    for el in valid_elements:
        el["_abs_1"] = abs(el[comp1])
        el["_abs_2"] = abs(el[comp2])

    total_abs_1 = sum(el["_abs_1"] for el in valid_elements)
    total_abs_2 = sum(el["_abs_2"] for el in valid_elements)

    if total_abs_1 == 0 or total_abs_2 == 0:
        print("Total absolute sum is 0 for one of the components. No change detected.")
        return

    for el in valid_elements:
        el["_norm_1"] = el["_abs_1"] / total_abs_1
        el["_norm_2"] = el["_abs_2"] / total_abs_2

    # Sort by primary component
    sorted_elements = sorted(valid_elements, key=lambda x: x["_norm_1"], reverse=True)
    target = percentage / 100.0

    cum_1 = 0.0
    cum_2 = 0.0
    pareto_elements = []
    cum_vals_1 = []
    cum_vals_2 = []

    for el in sorted_elements:
        cum_1 += el["_norm_1"]
        cum_2 += el["_norm_2"]
        cum_vals_1.append(cum_1 * 100)
        cum_vals_2.append(cum_2 * 100)
        if len(pareto_elements) < 15 or cum_1 <= target:
            pareto_elements.append({
                "element_id": el.get("element_id", "N/A"),
                f"signed_{comp1}": el[comp1],
                f"signed_{comp2}": el[comp2],
                "cum_1": cum_1 * 100,
                "cum_2": cum_2 * 100,
            })

    idx_target = next((i for i, val in enumerate(cum_vals_1) if val >= percentage), None)
    num_needed = idx_target + 1 if idx_target is not None else len(sorted_elements)
    total_elements = len(valid_elements)
    pct_needed = (num_needed / total_elements) * 100 if total_elements > 0 else 0

    print(f"\n### Dynamic Pareto Analysis for Metric: {metric} ###")
    print(f"Primary Component (Left Axis): |{comp1}|")
    print(f"Secondary Component (Right Axis): |{comp2}|")
    print(f"Elements needed to reach {percentage}% of |{comp1}| effort: {num_needed} ({pct_needed:.2f}% of total elements)\n")

    headers = ["Element ID", f"Signed {comp1}", f"Signed {comp2}", f"Cum. |{comp1}| (%)", f"Cum. |{comp2}| (%)"]
    print(f"| {' | '.join(headers)} |")
    print(f"|{'|'.join(['---'] * len(headers))}|")
    for pe in pareto_elements[:15]:
        row = [
            pe["element_id"],
            f"{pe[f'signed_{comp1}']:.6f}",
            f"{pe[f'signed_{comp2}']:.6f}",
            f"{pe['cum_1']:.4f}%",
            f"{pe['cum_2']:.4f}%",
        ]
        print(f"| {' | '.join(row)} |")

    # Block-Weight (using comp1 as reference)
    _print_block_weight_dynamic(valid_elements, comp1, bins)

    # Plot
    _plot_dynamic(sorted_elements, cum_vals_1, cum_vals_2, comp1, comp2,
                  percentage, num_needed, pct_needed, valid_elements, bins,
                  metric, entity_name, out_dir)


def _print_block_weight_dynamic(valid_elements: List[Dict], comp1: str, bins: int) -> None:
    """Compute and print block-weight distribution for dynamic mode."""
    norm_vals = [el["_norm_1"] for el in valid_elements]
    min_val = min(norm_vals) if norm_vals else 0
    max_val = max(norm_vals) if norm_vals else 0

    if min_val == max_val:
        bin_edges = [min_val, min_val + 0.0001]
        actual_bins = 1
    else:
        actual_bins = bins
        bin_width = (max_val - min_val) / actual_bins
        bin_edges = [min_val + i * bin_width for i in range(actual_bins + 1)]
        bin_edges[-1] += 0.0001

    blocks = [[] for _ in range(actual_bins)]
    for el in valid_elements:
        val = el["_norm_1"]
        placed = False
        for i in range(actual_bins):
            if bin_edges[i] <= val < bin_edges[i + 1]:
                blocks[i].append(el)
                placed = True
                break
        if not placed:
            blocks[-1].append(el)

    print(f"\n### Dynamic Block-Weight Analysis (|{comp1}|) | Bins: {actual_bins} ###")
    print(f"  (Block Weight = Block Abs Sum / Total Abs Sum -- exact proportionality)")
    print(f"  (Block Signed Sum = net signed contribution -- diagnostic of direction)\n")
    headers = ["Block Range (Norm. |Contrib|)", "Element Count", "Block Weight (Sum Norm.)", "Block Abs Sum", "Block Signed Sum"]
    print(f"| {' | '.join(headers)} |")
    print(f"|{'|'.join(['---'] * len(headers))}|")
    for i, block in enumerate(blocks):
        count = len(block)
        if count == 0:
            continue
        block_weight = sum(el["_norm_1"] for el in block)
        block_abs_sum = sum(abs(el[comp1]) for el in block)
        block_signed_sum = sum(el[comp1] for el in block)
        range_str = f"[{bin_edges[i]:.6f}, {bin_edges[i+1]:.6f})"
        print(f"| {range_str} | {count} | {block_weight:.6f} | {block_abs_sum:.6f} | {block_signed_sum:.6f} |")


def _plot_dynamic(sorted_elements: List[Dict], cum_vals_1: List[float], cum_vals_2: List[float],
                  comp1: str, comp2: str, percentage: float, num_needed: int, pct_needed: float,
                  valid_elements: List[Dict], bins: int, metric: str, entity_name: str,
                  out_dir: str) -> None:
    """Generate dual-axis Pareto + Block-Weight plot for dynamic mode."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10), gridspec_kw={'height_ratios': [2, 1]})
    x_vals = range(1, len(sorted_elements) + 1)

    color_1, color_2 = 'tab:blue', 'tab:orange'
    ax1.set_xlabel(f"Number of elements (sorted by |{comp1}| desc)")
    ax1.set_ylabel(f"Cumulative |{comp1}| (%)", color=color_1)
    line1 = ax1.plot(x_vals, cum_vals_1, color=color_1, linewidth=2, label=f'Cumulative |{comp1}|')
    ax1.tick_params(axis='y', labelcolor=color_1)
    ax1.grid(True, linestyle=':', alpha=0.7)
    ax1.axhline(y=percentage, color='red', linestyle='--', linewidth=1.5, label=f'{percentage}% Threshold')
    if num_needed:
        ax1.axvline(x=num_needed, color='purple', linestyle='--', linewidth=1.5,
                     label=f'{percentage}% reached ({pct_needed:.1f}% elements)')

    ax1_twin = ax1.twinx()
    ax1_twin.set_ylabel(f"Cumulative |{comp2}| (%)", color=color_2)
    line2 = ax1_twin.plot(x_vals, cum_vals_2, color=color_2, linewidth=2, linestyle='--',
                          label=f'Cumulative |{comp2}|')
    ax1_twin.tick_params(axis='y', labelcolor=color_2)
    ax1_twin.set_ylim(0, 105)
    ax1.set_ylim(0, 105)

    lns = line1 + line2
    handles, labels = ax1.get_legend_handles_labels()
    lns += handles[1:]
    labs = [l.get_label() for l in lns]
    ax1.legend(lns, labs, loc='lower right')
    ax1.set_title(f"{entity_name} - {metric} - Dynamic Pareto & Block-Weight\nPrimary: |{comp1}| vs Secondary: |{comp2}|")

    # Block-Weight bar chart
    norm_vals = [el["_norm_1"] for el in valid_elements]
    min_val = min(norm_vals) if norm_vals else 0
    max_val = max(norm_vals) if norm_vals else 0
    if min_val == max_val:
        bin_edges = [min_val, min_val + 0.0001]
        actual_bins = 1
    else:
        actual_bins = bins
        bin_width = (max_val - min_val) / actual_bins
        bin_edges = [min_val + i * bin_width for i in range(actual_bins + 1)]
        bin_edges[-1] += 0.0001

    blocks = [[] for _ in range(actual_bins)]
    for el in valid_elements:
        val = el["_norm_1"]
        placed = False
        for i in range(actual_bins):
            if bin_edges[i] <= val < bin_edges[i + 1]:
                blocks[i].append(el)
                placed = True
                break
        if not placed:
            blocks[-1].append(el)

    bin_centers = []
    block_weights = []
    for i, block in enumerate(blocks):
        if not block:
            continue
        bin_centers.append((bin_edges[i] + bin_edges[i + 1]) / 2)
        block_weights.append(sum(el["_norm_1"] for el in block))

    if bin_centers:
        bar_width = (bin_edges[1] - bin_edges[0]) * 0.8 if len(bin_edges) > 1 else 0.001
        ax2.bar(bin_centers, block_weights, width=bar_width, color='green', alpha=0.7,
                edgecolor='black', linewidth=0.5)
    ax2.set_xlabel(f"Block Range (Absolute Normalized Contribution to |{comp1}|)")
    ax2.set_ylabel("Block Weight (Sum of |Norm. Contrib.|)")

    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"dynamic_pareto_blockweight_{entity_name}_{metric}_{comp1}_vs_{comp2}.png")
    plt.tight_layout()
    plt.savefig(out_path, dpi=600, bbox_inches='tight')
    plt.close()
    print(f"\nPlot saved to: {out_path}")


# ============================================================================
# MAIN
# ============================================================================
def main():
    parser = argparse.ArgumentParser(
        description="PHAMS Element-Level Pareto and Block-Weight Analysis (Unified).\n"
                    "Static mode (Phase I/II): 4 positional args (json_A metric component percentage)\n"
                    "Dynamic mode (Phase III/IV): 6 positional args (json_A json_B metric comp1 comp2 percentage)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("positional", nargs="+",
                        help="Static: json_A metric component percentage\n"
                             "Dynamic: json_A json_B metric comp1 comp2 percentage")
    parser.add_argument("--bins", type=int, default=25, help="Number of bins for block-weight analysis (default: 25)")
    parser.add_argument("--out_dir", default=".", help="Directory to save the plot (default: current dir)")
    parser.add_argument("--entity_name", default=None, help="Name for the plot title (default: derived from input)")

    args = parser.parse_args()

    n_args = len(args.positional)
    if n_args == 4:
        # Static mode
        json_A, metric, component, percentage_str = args.positional
        json_B = None
        comp2 = None
    elif n_args == 6:
        # Dynamic mode
        json_A, json_B, metric, comp1, comp2, percentage_str = args.positional
        component = comp1
    else:
        parser.error(f"Expected 4 (static) or 6 (dynamic) positional arguments, got {n_args}.\n"
                     f"Static:  json_A metric component percentage\n"
                     f"Dynamic: json_A json_B metric comp1 comp2 percentage")

    try:
        percentage = float(percentage_str)
    except ValueError:
        parser.error(f"Percentage must be a number, got '{percentage_str}'")
    if not (0 <= percentage <= 100):
        parser.error("Percentage must be between 0 and 100.")

    # Load JSON(s)
    def load_json(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Error: File {path} not found.")
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in {path}: {e}")
            sys.exit(1)

    data_A = load_json(json_A)
    elements_A = data_A.get("elements_decomposition", {}).get(metric, [])
    if not elements_A:
        print(f"ERROR: Metric {metric} not found in {json_A}")
        sys.exit(1)

    if json_B is None:
        # === STATIC MODE (Phase I/II) ===
        entity_name = args.entity_name or data_A.get("entity_name", "Entity")
        print(f"\n{'='*70}")
        print(f"STATIC MODE (Phase I/II) | Entity: {entity_name} | Metric: {metric}")
        print(f"Component: {component} | Pareto Threshold: {percentage}% | Bins: {args.bins}")
        print(f"{'='*70}")
        analyze_static(elements_A, metric, component, percentage, args.bins, args.out_dir, entity_name)
    else:
        # === DYNAMIC MODE (Phase III/IV) ===
        data_B = load_json(json_B)
        elements_B = data_B.get("elements_decomposition", {}).get(metric, [])
        if not elements_B:
            print(f"ERROR: Metric {metric} not found in {json_B}")
            sys.exit(1)
        entity_name = args.entity_name or f"{data_A.get('entity_name', 'A')}_vs_{data_B.get('entity_name', 'B')}"
        print(f"\n{'='*70}")
        print(f"DYNAMIC MODE (Phase III/IV: B - A) | Entities: {entity_name} | Metric: {metric}")
        print(f"Primary: |{comp1}| | Secondary: |{comp2}| | Pareto Threshold: {percentage}% | Bins: {args.bins}")
        print(f"{'='*70}")
        analyze_dynamic(elements_A, elements_B, metric, comp1, comp2, percentage, args.bins, args.out_dir, entity_name)


if __name__ == "__main__":
    main()
