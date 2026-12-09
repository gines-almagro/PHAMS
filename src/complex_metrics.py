# complex_metrics_framework.py
import argparse
import json
import math
import os
import sys
import time
from typing import Dict, List, Any, Tuple, Optional
import warnings
import concurrent.futures # Importado para paralelización

import numpy as np
import matplotlib
matplotlib.use('Agg') # Usar backend no interactivo
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

try:
    from scipy import stats as scipy_stats
    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False
    print("WARNING: scipy no disponible. Los tests de normalidad usarán fallback o se omitirán.")

THING_IRI = "http://www.w3.org/2002/07/owl#Thing"

# ============================================================================
# CONFIGURACIÓN DE MÉTRICAS Y FEATURES
# ============================================================================

METRICS_CONFIG = {
    "Z_DIT":  {"group": "hierarchy",  "type": "defect",  "bounds": [2, 4, 6, 8], "desc": "Depth of Inheritance Tree", "dispersion": "norm_sd"},
    "Z_NAC":  {"group": "hierarchy",  "type": "defect",  "bounds": [2, 4, 6, 8], "desc": "Number of Ancestor Classes", "dispersion": "cv"},
    "Z_NOC":  {"group": "hierarchy",  "type": "defect",  "bounds": [3, 6, 8, 12], "desc": "Number of Children Classes", "dispersion": "cv"},
    "Z_WMC":  {"group": "hierarchy",  "type": "defect",  "bounds": [5, 8, 11, 15], "desc": "Weighted Method per Class", "dispersion": "cv"},
    "Z_WMC2": {"group": "hierarchy",  "type": "defect",  "bounds": [1, 2, 4, 5], "desc": "Weighted Method per Class 2", "dispersion": "cv"},
    "Z_LCOM": {"group": "modularity", "type": "defect",  "bounds": [2, 4, 6, 8], "desc": "Lack of Cohesion in Methods", "dispersion": "cv"},
    "Z_CBO":  {"group": "modularity", "type": "defect",  "bounds": [2, 4, 6, 8], "desc": "Coupling Between Objects", "dispersion": "cv"},
    "Z_CBO2": {"group": "modularity", "type": "defect",  "bounds": [1, 2, 4, 6], "desc": "Coupling Between Objects (Alt.)", "dispersion": "cv"},
    "Z_RFC":  {"group": "modularity", "type": "defect",  "bounds": [3, 6, 8, 12], "desc": "Response for a Class", "dispersion": "cv"},
    "Z_NOM":  {"group": "modularity", "type": "defect",  "bounds": [2, 4, 6, 8], "desc": "Number of Usage of Properties", "dispersion": "cv"},
    "Z_TM":   {"group": "modularity", "type": "defect",  "bounds": [0.10, 0.20, 0.30, 0.40], "desc": "Tangledness", "dispersion": "gini"},
    "Z_TM2":  {"group": "modularity", "type": "defect",  "bounds": [2, 4, 6, 8], "desc": "Tangledness 2", "dispersion": "cv"},
    "Z_PR":   {"group": "semantics",  "type": "quality", "bounds": [0.20, 0.40, 0.60, 0.80], "desc": "Properties Richness", "dispersion": "gini"},
    "Z_INR":  {"group": "semantics",  "type": "quality", "bounds": [1, 2, 4, 6], "desc": "Relationships per Class", "dispersion": "cv"},
    "Z_AR":   {"group": "semantics",  "type": "quality", "bounds": [2, 4, 6, 8], "desc": "Attribute Richness", "dispersion": "cv"},
    "Z_RR":   {"group": "semantics",  "type": "quality", "bounds": [0.20, 0.40, 0.60, 0.80], "desc": "Relationship Richness", "dispersion": "gini"},
    "Z_AN":   {"group": "metadata",   "type": "quality", "bounds": [2, 4, 6, 8], "desc": "Annotation Richness", "dispersion": "cv"},
    "Z_CR":   {"group": "metadata",   "type": "quality", "bounds": [2, 4, 6, 8], "desc": "Class Richness", "dispersion": "cv"},
}

FEATURE_GROUPS = {
    "hierarchy":  ["Z_DIT", "Z_NAC", "Z_NOC", "Z_WMC", "Z_WMC2"],
    "modularity": ["Z_LCOM", "Z_CBO", "Z_CBO2", "Z_RFC", "Z_NOM", "Z_TM", "Z_TM2"],
    "semantics":  ["Z_PR", "Z_INR", "Z_AR", "Z_RR"],
    "metadata":   ["Z_AN", "Z_CR"],
}

FEATURE_COLORS = {
    "hierarchy": "red", 
    "modularity": "blue", 
    "semantics": "orange", 
    "metadata": "purple"
}

# ============================================================================
# 1. CORE HELPERS
# ============================================================================

def map_score(val: float, bounds: List[float]) -> int:
    B1, B2, B3, B4 = bounds
    if val <= B1: return 1
    if val <= B2: return 2
    if val <= B3: return 3
    if val <= B4: return 4
    return 5

def apply_scaling(rho_raw: float, bounds: List[float], scaling_type: str) -> float:
    if rho_raw == 0.0:
        return 0.0
    if scaling_type == "oquare":
        return float(map_score(rho_raw, bounds))
    elif scaling_type == "max":
        return rho_raw / bounds[3] if bounds[3] > 0 else 0.0
    return rho_raw

def compute_normality(values: List[float]) -> Dict[str, Any]:
    if len(values) < 3:
        return {"n": len(values), "is_normal": False, "assessment": "insufficient_data"}
    vals = np.array(values, dtype=float)
    if np.max(vals) == np.min(vals):
        return {"n": len(values), "is_normal": True, "assessment": "normal_zero_variance", "skewness": 0.0, "kurtosis_excess": 0.0}
    
    result = {"n": len(values), "is_normal": False, "assessment": "non_normal", "skewness": float(scipy_stats.skew(vals, bias=False)) if HAS_SCIPY else None, "kurtosis_excess": float(scipy_stats.kurtosis(vals, bias=False)) if HAS_SCIPY else None}
    if not HAS_SCIPY:
        result["assessment"] = "scipy_unavailable"
        return result
    
    normal_votes = 0
    total_votes = 0
    if len(values) <= 5000:
        try:
            sw_stat, sw_p = scipy_stats.shapiro(vals)
            result["shapiro_wilk"] = {"statistic": float(sw_stat), "p_value": float(sw_p)}
            total_votes += 1
            if sw_p > 0.05: normal_votes += 1
        except: pass
    try:
        jb_stat, jb_p = scipy_stats.jarque_bera(vals)
        result["jarque_bera"] = {"statistic": float(jb_stat), "p_value": float(jb_p)}
        total_votes += 1
        if jb_p > 0.05: normal_votes += 1
    except: pass
    if total_votes > 0 and normal_votes >= total_votes / 2:
        result["is_normal"] = True
        result["assessment"] = "normal"
    return result

def compute_decomposition(elements: List[Dict[str, Any]], agg_rho: float, agg_theta: float, metric_name: str) -> List[Dict[str, Any]]:
    if not elements: return []
    
    # Usamos directamente el valor de la métrica (agg_rho) como referencia estructural.
    # Esto es válido para medias, conteos, proporciones y máximos.
    ref_val = agg_rho if agg_rho > 0 else 0.0
    
    raw_data = []
    for el in elements:
        m_val = float(el["m"])
        # Option B (linear) per Remark~\ref{rem:zero_observations}:
        #   phi(d) = (pi/2) * min(d, 1), with d = |m - r| / r
        # Guarantees:
        #   m = 0   ->  d = 1   ->  theta = pi/2   (structural maximum dispersion;
        #                                         unit phase vector (0,1), non-zero)
        #   m = r   ->  d = 0   ->  theta = 0      (no dispersion)
        #   m >= 2r ->  d >= 1  ->  theta = pi/2   (saturates, treated as structural outlier)
        # The clamping at d = 1 (rather than atan) is required so that the unit phase
        # vector (cos(theta), sin(theta)) = (0, 1) EXACTLY when m = 0, matching the
        # formal definition of zero-valued observation in Remark~\ref{rem:zero_observations}
        # and ensuring consistency with the asymmetric-presence scenarios of
        # Table~\ref{suptab:asymmetric_scenarios} (A0B, AB0, 00).
        if ref_val > 0.0:
            d_dev = abs(m_val - ref_val) / ref_val
            theta_raw = (math.pi / 2.0) * min(d_dev, 1.0)
        else:
            theta_raw = 0.0
        a_raw = m_val * math.cos(theta_raw)
        b_raw = m_val * math.sin(theta_raw)
        # Guardamos los componentes del unscaled raw observation vector en el elemento
        el["theta_raw"] = float(theta_raw)
        el["theta_raw_deg"] = float(math.degrees(theta_raw))
        el["a_raw"] = float(a_raw)
        el["b_raw"] = float(b_raw)
        
        raw_data.append({'el': el, 'a_raw': a_raw, 'b_raw': b_raw})
        
    a_agg, b_agg = agg_rho * math.cos(agg_theta), agg_rho * math.sin(agg_theta)
    sum_a_raw = sum(d['a_raw'] for d in raw_data)
    sum_b_raw = sum(d['b_raw'] for d in raw_data)
    
    scale_a = a_agg / sum_a_raw if sum_a_raw != 0 else 0
    scale_b = b_agg / sum_b_raw if sum_b_raw != 0 else 0
    
    for data in raw_data:
        el = data['el']
        # Calculamos los componentes escalados que aseguran el cierre algebraico
        el["a_k"] = float(data['a_raw'] * scale_a)
        el["b_k"] = float(data['b_raw'] * scale_b)
        el["rho_k"] = float(math.sqrt(el["a_k"]**2 + el["b_k"]**2))
        el["theta_k"] = float(math.atan2(el["b_k"], el["a_k"]))
        
    elements.sort(key=lambda x: abs(x["a_k"]), reverse=True)
    A_cum, B_cum = 0.0, 0.0
    for el in elements:
        A_cum += el["a_k"]; B_cum += el["b_k"]
        el["A_cum"], el["B_cum"] = float(A_cum), float(B_cum)
        el["arg_cum"] = float(math.atan2(B_cum, A_cum))
    return elements

# ============================================================================
# 2. PLOTS 
# ============================================================================

# def plot_element_decomposition(entity_name: str, metric_name: str, elements: List[Dict[str, Any]], output_dir: str, a_unscaled: float, b_unscaled: float):
    # if not elements: return
    # fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10), gridspec_kw={'height_ratios': [2, 1]})
    # x_vals = range(1, len(elements)+1)
    # a_cum_vals = [el["A_cum"] for el in elements]
    # arg_cum_vals = [math.degrees(el["arg_cum"]) for el in elements]
    
    # color_a, color_theta = 'tab:blue', 'tab:orange'
    # ax1.set_xlabel("Number of elements (sorted by $|a_k|$ desc)")
    # ax1.set_ylabel("Cumulative Real Impact $A^{(j)}$", color=color_a)
    # line1 = ax1.plot(x_vals, a_cum_vals, color=color_a, linewidth=2, label='$A^{(j)}$')
    # ax1.tick_params(axis='y', labelcolor=color_a)
    # ax1.grid(True, linestyle=':', alpha=0.7)
    # ax1.axhline(y=a_unscaled, color='gray', linestyle='-.', alpha=0.6, label=f'Unscaled $a$ = {a_unscaled:.2f}')
    
    # ax1_twin = ax1.twinx()
    # ax1_twin.set_ylabel("Cumulative Phase $\\theta^{(j)}$ (degrees)", color=color_theta)
    # line2 = ax1_twin.plot(x_vals, arg_cum_vals, color=color_theta, linewidth=2, linestyle='--', label='$\\theta^{(j)}$')
    # ax1_twin.tick_params(axis='y', labelcolor=color_theta)
    # ax1_twin.set_ylim(0, 90)  
    
    # total_a = a_cum_vals[-1] if a_cum_vals else 0
    # if total_a != 0:
        # target_80 = 0.80 * total_a
        # idx_80 = next((i for i, val in enumerate(a_cum_vals) if (total_a > 0 and val >= target_80) or (total_a < 0 and val <= target_80)), None)
        # if idx_80 is not None:
            # element_count_80 = idx_80 + 1
            # percentage_of_elements = (element_count_80 / len(elements)) * 100
            # ax1.axvline(x=element_count_80, color='purple', linestyle='--', linewidth=1.5, label=f'80% $a$ ({percentage_of_elements:.1f}% elements)')
    
    # lns = line1 + line2
    # handles, labels = ax1.get_legend_handles_labels()
    # lns += handles[2:]
    # labs = [l.get_label() for l in lns]
    # ax1.legend(lns, labs, loc='lower right')
    # ax1.set_title(f"{entity_name} - {metric_name} - Cumulative Diagnosis")
    
    # norm_a_k = [el["a_k"] / total_a for el in elements] if total_a != 0 else [0 for el in elements]
    # ax2.hist(norm_a_k, bins=20, color='green', alpha=0.7)
    # ax2.set_title(f"{entity_name} - {metric_name} - Distribution of Normalized Contributions $\\hat{{a}}_k = a_k / a$")
    # ax2.set_xlabel("Normalized Contribution $\\hat{a}_k$")
    # ax2.set_ylabel("Count of elements")
    # plt.tight_layout()
    # plt.savefig(os.path.join(output_dir, f"decomposition_{entity_name}_{metric_name}.png"), dpi=600, bbox_inches='tight')
    # plt.close()

def plot_element_decomposition(entity_name: str, metric_name: str, elements: List[Dict[str, Any]], output_dir: str, a_unscaled: float, b_unscaled: float):
    if not elements: return
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10), gridspec_kw={'height_ratios': [2, 1]})
    x_vals = range(1, len(elements)+1)
    a_cum_vals = [el["A_cum"] for el in elements]
    arg_cum_vals = [math.degrees(el["arg_cum"]) for el in elements]
    
    color_a, color_theta = 'tab:blue', 'tab:orange'
    ax1.set_xlabel("Number of elements (sorted by $|a_k|$ desc)")
    ax1.set_ylabel("Cumulative Real Impact $A^{(j)}$", color=color_a)
    line1 = ax1.plot(x_vals, a_cum_vals, color=color_a, linewidth=2, label='$A^{(j)}$')
    ax1.tick_params(axis='y', labelcolor=color_a)
    ax1.grid(True, linestyle=':', alpha=0.7)
    ax1.axhline(y=a_unscaled, color='gray', linestyle='-.', alpha=0.6, label=f'Unscaled $a$ = {a_unscaled:.2f}')
    
    ax1_twin = ax1.twinx()
    ax1_twin.set_ylabel("Cumulative Phase $\\theta^{(j)}$ (degrees)", color=color_theta)
    line2 = ax1_twin.plot(x_vals, arg_cum_vals, color=color_theta, linewidth=2, linestyle='--', label='$\\theta^{(j)}$')
    ax1_twin.tick_params(axis='y', labelcolor=color_theta)
    ax1_twin.set_ylim(0, 90)  
    
    total_a = a_cum_vals[-1] if a_cum_vals else 0
    if total_a != 0:
        target_80 = 0.80 * total_a
        idx_80 = next((i for i, val in enumerate(a_cum_vals) if (total_a > 0 and val >= target_80) or (total_a < 0 and val <= target_80)), None)
        if idx_80 is not None:
            element_count_80 = idx_80 + 1
            percentage_of_elements = (element_count_80 / len(elements)) * 100
            ax1.axvline(x=element_count_80, color='purple', linestyle='--', linewidth=1.5, label=f'80% $a$ ({percentage_of_elements:.1f}% elements)')
    
    lns = line1 + line2
    handles, labels = ax1.get_legend_handles_labels()
    lns += handles[2:]
    labs = [l.get_label() for l in lns]
    ax1.legend(lns, labs, loc='lower right')
    ax1.set_title(f"{entity_name} - {metric_name} - Cumulative Diagnosis")
    
    norm_a_k = [el["a_k"] / total_a for el in elements] if total_a != 0 else [0 for el in elements]
    
    # CAMBIO 1: Aumentado el número de bloques (bins) por defecto a 25
    # CAMBIO 2: Añadido el parámetro `weights=norm_a_k` para que la altura de la barra 
    # represente el Block Weight (suma de contribuciones) en lugar del mero conteo de elementos.
    ax2.hist(norm_a_k, bins=25, weights=norm_a_k, color='green', alpha=0.7, edgecolor='black', linewidth=0.5)
    
    # CAMBIO 3: Actualizado los títulos y etiquetas para reflejar el Block-Weight
    ax2.set_title(f"{entity_name} - {metric_name} - Block-Weight Distribution of $\\hat{{a}}_k$")
    ax2.set_xlabel("Block Range (Normalized Contribution $\\hat{a}_k = a_k / a$)")
    ax2.set_ylabel("Block Weight (Sum of $\\hat{a}_k$)")
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, f"decomposition_{entity_name}_{metric_name}.png"), dpi=600, bbox_inches='tight')
    plt.close()

def plot_complex_plane(metrics_res: Dict[str, Any], global_agg: Dict[str, Any], entity_name: str, output_dir: str):
    """Complex plane in the RAW space (Phase I, Definition~\ref{def:feature_global}).
    
    Plots each metric's z_raw = rho_raw * e^{i*theta} and the global aggregate
    z_glob^raw = sum_F z_F^raw (linearly scaled to fit the metric range for
    visualization). This view preserves the native scales of the metrics and
    reflects the joint physical volume of the system in its native units
    (Axiom~\ref{ax:compositionality}); it is NOT commensurable across metrics
    of heterogeneous types.
    """
    fig, ax = plt.subplots(figsize=(10, 10))
    
    ax.axhline(0, color='black', linewidth=1)
    ax.axvline(0, color='black', linewidth=1)
    
    max_metric_rho = 0.0
    for name, res in metrics_res.items():
        if res["available"] and res["rho_raw"] > 0:
            if res["rho_raw"] > max_metric_rho:
                max_metric_rho = res["rho_raw"]
                
    if max_metric_rho == 0: max_metric_rho = 1.0 
    
    ax.plot([0, max_metric_rho], [0, max_metric_rho], 'k--', alpha=0.3)
    
    for name, res in metrics_res.items():
        if not res["available"] or res["rho_raw"] == 0: continue
        color = FEATURE_COLORS.get(res["group"], "gray")
        a_val = res["z_raw"].real
        b_val = res["z_raw"].imag
        ax.scatter(a_val, b_val, color=color, s=60, zorder=5)
        ax.annotate(name, (a_val, b_val), xytext=(5, 5), textcoords='offset points', fontsize=9)
        
    global_rho = abs(complex(global_agg["z_raw"].real, global_agg["z_raw"].imag))
    if global_rho > 0:
        scale_factor = max_metric_rho / global_rho
        scaled_a = global_agg["z_raw"].real * scale_factor
        scaled_b = global_agg["z_raw"].imag * scale_factor
        ax.plot([0, scaled_a], [0, scaled_b], color='green', linewidth=2.5, zorder=9)
        ax.scatter(scaled_a, scaled_b, color='green', marker='*', s=300, zorder=10, label='Global Aggregate (Scaled)')
    
    ax.set_xlabel("a (Effective Quality / Homogeneous Volume) -- raw space")
    ax.set_ylabel("b (Structural Noise / Localized Volume) -- raw space")
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)
    ax.set_aspect('equal')
    plt.title(f"Complex Plane (Raw Space) - {entity_name}")
    
    legend_elements = [Line2D([0], [0], marker='o', color='w', label=g.capitalize(), markerfacecolor=c, markersize=8) for g, c in FEATURE_COLORS.items()]
    legend_elements.append(Line2D([0], [0], marker='*', color='green', label='Global Aggregate', markersize=12, linestyle='None'))
    ax.legend(handles=legend_elements, loc='upper right')
    plt.grid(True, linestyle=':', alpha=0.3)
    plt.savefig(os.path.join(output_dir, f"complex_plane_raw_{entity_name}.png"), dpi=300, bbox_inches='tight')
    plt.close()

def plot_complex_plane_normalized(metrics_res: Dict[str, Any], global_agg: Dict[str, Any], features_res: Dict[str, Any], entity_name: str, output_dir: str, scaling_type: str):
    """Complex plane in the NORMALIZED space (Phase II attribution space).
    
    Plots each metric's z_norm = rho_norm * e^{i*theta} (after admissible
    normalization u_k), the feature aggregates z_F^norm = w_F * sum_j z_j^norm,
    and the global aggregate z_glob^norm = sum_F z_F^norm. This view is the
    commensurable object used for cross-metric attribution (Phase II) and
    cross-entity statistical inference (Phase V). The feature vectors are
    rendered at their true normalized magnitudes (no rescaling), so the
    geometric relationships between features and the global aggregate are
    faithful to the algebraic closure of Axiom~\ref{ax:compositionality}
    in the normalized space.
    """
    fig, ax = plt.subplots(figsize=(10, 10))
    
    ax.axhline(0, color='black', linewidth=1)
    ax.axvline(0, color='black', linewidth=1)
    
    # Determine plot bounds from normalized metric magnitudes (these are
    # commensurable since u_k is applied identically across entities).
    max_metric_rho = 0.0
    for name, res in metrics_res.items():
        if res["available"] and res["rho_normalized"] > 0:
            if res["rho_normalized"] > max_metric_rho:
                max_metric_rho = res["rho_normalized"]
    max_feature_rho = 0.0
    for fname, fres in features_res.items():
        if fres["rho_norm"] > max_feature_rho:
            max_feature_rho = fres["rho_norm"]
    max_val = max(max_metric_rho, max_feature_rho, abs(global_agg["z_norm"])) if (max_metric_rho or max_feature_rho) else 1.0
    if max_val == 0: max_val = 1.0
    plot_lim = max_val * 1.15
    
    # Reference diagonal a = b (theta = pi/4, structural midpoint per Remark~\ref{rem:phase_calibration})
    ax.plot([0, plot_lim], [0, plot_lim], 'k--', alpha=0.3, label=r'$\theta = \pi/4$ (structural midpoint)')
    
    # Plot metrics (small markers)
    for name, res in metrics_res.items():
        if not res["available"] or res["rho_normalized"] == 0: continue
        color = FEATURE_COLORS.get(res["group"], "gray")
        a_val = res["z_norm"].real
        b_val = res["z_norm"].imag
        ax.scatter(a_val, b_val, color=color, s=40, zorder=5, alpha=0.7)
        ax.annotate(name, (a_val, b_val), xytext=(4, 4), textcoords='offset points', fontsize=8, alpha=0.8)
    
    # Plot feature vectors (medium markers + lines from origin)
    for fname, fres in features_res.items():
        if fres["rho_norm"] == 0: continue
        color = FEATURE_COLORS.get(fname, "gray")
        a_val = fres["z_norm"].real
        b_val = fres["z_norm"].imag
        ax.plot([0, a_val], [0, b_val], color=color, linewidth=1.8, alpha=0.6, zorder=6)
        ax.scatter(a_val, b_val, color=color, s=120, marker='^', zorder=8, edgecolors='black', linewidths=0.8)
        ax.annotate(fname.capitalize(), (a_val, b_val), xytext=(8, -12), textcoords='offset points', fontsize=9, fontweight='bold')
    
    # Plot global vector (large marker + bold line)
    global_rho = abs(global_agg["z_norm"])
    if global_rho > 0:
        a_glob = global_agg["z_norm"].real
        b_glob = global_agg["z_norm"].imag
        ax.plot([0, a_glob], [0, b_glob], color='green', linewidth=3.0, zorder=10)
        ax.scatter(a_glob, b_glob, color='green', marker='*', s=400, zorder=11, edgecolors='black', linewidths=1.0)
        theta_glob_deg = math.degrees(math.atan2(b_glob, a_glob))
        ax.annotate(f"Global ($\\rho$={global_rho:.2f}, $\\theta$={theta_glob_deg:.1f}°)",
                    (a_glob, b_glob), xytext=(10, 10), textcoords='offset points',
                    fontsize=10, fontweight='bold', color='green')
    
    ax.set_xlabel("a (Effective Quality / Homogeneous Volume) -- normalized space")
    ax.set_ylabel("b (Structural Noise / Localized Volume) -- normalized space")
    ax.set_xlim(left=0, right=plot_lim)
    ax.set_ylim(bottom=0, top=plot_lim)
    ax.set_aspect('equal')
    title_ext = f"({scaling_type} scaling)"
    plt.title(f"Complex Plane (Normalized Space) {title_ext} - {entity_name}")
    
    legend_elements = [Line2D([0], [0], marker='o', color='w', label=f'{g.capitalize()} metric', markerfacecolor=c, markersize=7) for g, c in FEATURE_COLORS.items()]
    legend_elements += [Line2D([0], [0], marker='^', color='w', label=f'{g.capitalize()} feature', markerfacecolor=c, markersize=10, linestyle='-', linewidth=1.5) for g, c in FEATURE_COLORS.items()]
    legend_elements.append(Line2D([0], [0], marker='*', color='green', label='Global aggregate', markersize=14, linestyle='-', linewidth=2))
    legend_elements.append(Line2D([0], [0], color='black', linestyle='--', alpha=0.3, label=r'$\theta = \pi/4$ (midpoint)'))
    ax.legend(handles=legend_elements, loc='upper right', fontsize=8)
    plt.grid(True, linestyle=':', alpha=0.3)
    plt.savefig(os.path.join(output_dir, f"complex_plane_normalized_{entity_name}.png"), dpi=300, bbox_inches='tight')
    plt.close()

def plot_radar_comparison(metrics_results: Dict[str, Any], entity_name: str, output_dir: str, scaling_type: str):
    """Radar plot with explicit N-1 triangle area accounting per group.
    
    The radar lays out the active metrics (rho_raw > 0) in a single circle
    partitioned into two contiguous sectors:
      * Quality sector: spans N_q consecutive metric slots
      * Defect sector:  spans N_d consecutive metric slots
    The area filled by each sector's fan is the sum of (N_q - 1) and (N_d - 1)
    triangles of the form (origin, m_i, m_{i+1}), each with area
    0.5 * r_i * r_{i+1} * sin(Delta_angle). The percentage reported in the
    annotation is the ratio of the actual fan area to the corresponding
    reference fan area (constant rho = ref_val) over the SAME N-1 triangles.
    
    For the EDAM/GO use cases this typically yields:
      * Quality: 5 active metrics -> 4 triangles
      * Defect:  11 active metrics -> 10 triangles
    (or 6/5 and 12/11 if all metrics are active). The exact counts depend on
    which metrics have rho_raw > 0 in the entity under analysis.
    """
    canonical_order = list(METRICS_CONFIG.keys())
    
    quality_names = [n for n in canonical_order if n in metrics_results and metrics_results[n].get("type") == "quality" and metrics_results[n]["rho_raw"] > 0]
    defect_names = [n for n in canonical_order if n in metrics_results and metrics_results[n].get("type") == "defect" and metrics_results[n]["rho_raw"] > 0]
    
    categories = quality_names + defect_names
    N = len(categories)
    if N == 0: return
    
    N_q = len(quality_names)
    N_d = len(defect_names)
    n_tri_q = max(N_q - 1, 0)
    n_tri_d = max(N_d - 1, 0)
    
    fig, ax = plt.subplots(figsize=(11, 11), subplot_kw=dict(polar=True))
    angles = [n / float(N) * 2 * np.pi for n in range(N)]
    ax.set_xticks(angles)
    ax.set_xticklabels(categories, fontsize=9)
    
    is_oquare = (scaling_type == "oquare")
    is_max = (scaling_type == "max")
    
    max_val = 0.0
    if is_oquare:
        max_val = 5.0
    else:
        for n in categories:
            max_val = max(max_val, metrics_results[n]["rho_radar"], metrics_results[n]["a_radar"])
        max_val = max_val * 1.1 if max_val > 0 else 1.0
        if is_max and max_val < 1.0: max_val = 1.0 
        
    ax.set_ylim(0, max_val)
    
    def plot_group(names, color_fill, color_line, label_rho, label_a):
        if not names: return 0.0, 0.0, 0.0, 0.0, 0
        idxs = [categories.index(n) for n in names]
        angs = [angles[i] for i in idxs]
        rho = [metrics_results[n]["rho_radar"] for n in names]
        a_vals = [metrics_results[n]["a_radar"] for n in names]
        plot_angs = [angs[0]] + angs + [angs[-1]]
        plot_rho = [0.0] + rho + [0.0]
        plot_a = [0.0] + a_vals + [0.0]
        
        ax.fill(plot_angs, plot_rho, alpha=0.3, color=color_fill)
        ax.plot(plot_angs, plot_rho, 'o-', linewidth=2, color=color_line, label=label_rho)
        ax.plot(plot_angs, plot_a, 's--', linewidth=2, color=color_line, label=label_a, alpha=0.7)
        
        # Area = sum over (N-1) triangles (origin, m_i, m_{i+1})
        # Each triangle area = 0.5 * r_i * r_{i+1} * sin(Delta_angle)
        n_tri = len(angs) - 1
        actual_area_rho = sum(0.5 * rho[i] * rho[i+1] * math.sin(angs[i+1] - angs[i]) for i in range(n_tri))
        actual_area_a = sum(0.5 * a_vals[i] * a_vals[i+1] * math.sin(angs[i+1] - angs[i]) for i in range(n_tri))
        
        ref_val = 5.0 if is_oquare else 1.0 if is_max else max_val
        ref_area = sum(0.5 * ref_val * ref_val * math.sin(angs[i+1] - angs[i]) for i in range(n_tri))
        
        return actual_area_rho, actual_area_a, ref_area, ref_val, n_tri
        
    q_actual_rho, q_actual_a, q_ref_area, q_ref_val, q_n_tri = plot_group(quality_names, '#2ecc71', '#27ae60', r'Quality $\rho$', r'Quality $|a|$')
    d_actual_rho, d_actual_a, d_ref_area, d_ref_val, d_n_tri = plot_group(defect_names, '#e74c3c', '#c0392b', r'Defect $\rho$', r'Defect $|a|$')
    
    if is_max and q_ref_val > 0:
        if quality_names:
            q_plot_angs = [angles[categories.index(n)] for n in quality_names]
            q_ref_plot_angs = [q_plot_angs[0]] + q_plot_angs + [q_plot_angs[-1]]
            q_ref_plot_rho = [0.0] + [q_ref_val]*len(quality_names) + [0.0]
            ax.plot(q_ref_plot_angs, q_ref_plot_rho, ':', color='#27ae60', linewidth=3.0, alpha=0.8, label='Ref (1.0)')
            
        if defect_names:
            d_plot_angs = [angles[categories.index(n)] for n in defect_names]
            d_ref_plot_angs = [d_plot_angs[0]] + d_plot_angs + [d_plot_angs[-1]]
            d_ref_plot_rho = [0.0] + [d_ref_val]*len(defect_names) + [0.0]
            ax.plot(d_ref_plot_angs, d_ref_plot_rho, ':', color='#c0392b', linewidth=3.0, alpha=0.8, label='Ref (1.0)')
            
    if is_oquare or is_max:
        q_rho_pct = q_actual_rho / q_ref_area * 100 if q_ref_area > 0 else 0
        q_a_pct = q_actual_a / q_ref_area * 100 if q_ref_area > 0 else 0
        d_rho_pct = d_actual_rho / d_ref_area * 100 if d_ref_area > 0 else 0
        d_a_pct = d_actual_a / d_ref_area * 100 if d_ref_area > 0 else 0
        
        ref_text = "1.0" if is_max else "5.0"
        # Triangle-count annotation made explicit per reviewer request
        text_str = (
            f"Quality sector: {N_q} metrics -> {q_n_tri} triangles (Ref={ref_text})\n"
            f"  $\\rho$: {q_rho_pct:.1f}%  |  $|a|$: {q_a_pct:.1f}%\n"
            f"Defect sector: {N_d} metrics -> {d_n_tri} triangles (Ref={ref_text})\n"
            f"  $\\rho$: {d_rho_pct:.1f}%  |  $|a|$: {d_a_pct:.1f}%"
        )
        ax.text(0.5, -0.08, text_str, transform=ax.transAxes, ha='center', va='top', fontsize=10,
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="gray", alpha=0.8))
        
        title_ext = "Scaled 1-5" if is_oquare else "Scaled Max (Ref=1.0)"
        plt.title(f"Radar: Quality ({N_q}m/{q_n_tri}t) vs Defect ({N_d}m/{d_n_tri}t) ({title_ext}) - {entity_name}")
    else:
        plt.title(f"Radar Comparison: Quality vs Defect Areas (Unscaled) - {entity_name}")
        
    plt.legend(loc='upper right', bbox_to_anchor=(1.25, 1.1))
    plt.savefig(os.path.join(output_dir, f"radar_comparison_{entity_name}.png"), dpi=300, bbox_inches='tight')
    plt.close()

# ============================================================================
# 3. DATA EXTRACTION & METRIC CHARACTERIZATION
# ============================================================================

def extract_metric_data(name: str, unified: Dict[str, Dict[str, Any]], counts: Dict[str, int], thing_total: int) -> Dict[str, Any]:
    config = METRICS_CONFIG[name]
    C_count = counts.get("C", 0)
    Croot_count = counts.get("Croot", 0)
    CDP_count = counts.get("CDP", 0)
    
    per_element = []
    rho = 0.0
    max_val = 0.0
    
    if name == "Z_RFC":
        for iri, c in unified.items():
            if c["is_named"]: per_element.append({"element_id": iri, "m": c["pro"] + c["sup"]})
        rho = float(np.mean([e["m"] for e in per_element])) if per_element else 0.0
    elif name == "Z_NOM":
        for iri, c in unified.items():
            if c["is_named"]: per_element.append({"element_id": iri, "m": c["pro"]})
        rho = float(np.mean([e["m"] for e in per_element])) if per_element else 0.0
    elif name == "Z_WMC":
        for iri, c in unified.items():
            if c["is_leaf"]:
                m = sum(p["length"] for p in c["paths"]) if c["paths"] else 0
                per_element.append({"element_id": iri, "m": m})
        rho = float(np.mean([e["m"] for e in per_element])) if per_element else 0.0
    elif name == "Z_WMC2":
        for iri, c in unified.items():
            if c["is_leaf"]: per_element.append({"element_id": iri, "m": c["num_paths"]})
        rho = float(np.mean([e["m"] for e in per_element])) if per_element else 0.0
    elif name == "Z_PR":
        sum_sub, sum_sub_pro = 0, 0
        for iri, c in unified.items():
            if c["is_named"]:
                s, p = c["sub"], c["pro"]
                sum_sub += s; sum_sub_pro += s + p
                per_element.append({"element_id": iri, "m": s / (s + p) if (s + p) > 0 else 0})
        rho = float(sum_sub / sum_sub_pro) if sum_sub_pro > 0 else 0.0
    elif name == "Z_INR":
        numerator = sum(c["sub"] for c in unified.values() if c["is_named"]) + Croot_count
        rho = float(numerator / thing_total) if thing_total > 0 else 0.0
        for iri, c in unified.items():
            if c["is_named"]: per_element.append({"element_id": iri, "m": c["sub"] + Croot_count})
    elif name == "Z_AR":
        for iri, c in unified.items():
            if c["is_named"]: per_element.append({"element_id": iri, "m": c["att"]})
        rho = float(np.mean([e["m"] for e in per_element])) if per_element else 0.0
    elif name == "Z_RR":
        sum_pro, sum_sub_pro = 0, 0
        for iri, c in unified.items():
            if c["is_named"]:
                s, p = c["sub"], c["pro"]
                sum_pro += p; sum_sub_pro += s + p
                per_element.append({"element_id": iri, "m": p / (s + p) if (s + p) > 0 else 0})
        rho = float(sum_pro / sum_sub_pro) if sum_sub_pro > 0 else 0.0
    elif name == "Z_CR":
        for iri, c in unified.items():
            if c["is_named"]: per_element.append({"element_id": iri, "m": c["ind"]})
        rho = float(np.mean([e["m"] for e in per_element])) if per_element else 0.0
    elif name == "Z_AN":
        for iri, c in unified.items():
            if c["is_named"]: per_element.append({"element_id": iri, "m": c["ann"]})
        rho = float(np.mean([e["m"] for e in per_element])) if per_element else 0.0
    elif name == "Z_LCOM":
        for iri, c in unified.items():
            if c["is_leaf"] and c["paths"]:
                m_val = float(np.mean([p["length"] for p in c["paths"]]))
                per_element.append({"element_id": iri, "m": m_val, "weight": len(c["paths"])})
        if per_element:
            weights = np.array([e["weight"] for e in per_element], dtype=float)
            rho = float(np.average([e["m"] for e in per_element], weights=weights))
        else:
            rho = 0.0
    elif name == "Z_CBO":
        for iri, c in unified.items():
            if c["is_named"] and not c["is_root"]: per_element.append({"element_id": iri, "m": c["sup"]})
        sum_sup_all = sum(c["sup"] for c in unified.values() if c["is_named"])
        sum_sup_root = sum(c["sup"] for c in unified.values() if c["is_root"])
        n_root = sum(1 for c in unified.values() if c["is_root"])
        denominator = C_count - n_root
        rho = float((sum_sup_all - sum_sup_root) / denominator) if denominator > 0 else 0.0
    elif name == "Z_CBO2":
        for iri, c in unified.items():
            if c["is_named"]: per_element.append({"element_id": iri, "m": c["sup"]})
        rho = float(np.mean([e["m"] for e in per_element])) if per_element else 0.0
    elif name == "Z_TM":
        # Modificación clave: usamos valor binario (1 o 0) para que la media de los elementos 
        # sea exactamente la proporción global (rho), alineando la dispersión.
        for iri, c in unified.items():
            if c["is_named"]:
                m_val = 1 if c["is_multi_inheritance"] else 0
                per_element.append({"element_id": iri, "m": m_val})
        rho = float(CDP_count / C_count) if C_count > 0 else 0.0
    elif name == "Z_TM2":
        for iri, c in unified.items():
            if c["is_multi_inheritance"]: per_element.append({"element_id": iri, "m": c["sup"]})
        rho = float(np.mean([e["m"] for e in per_element])) if per_element else 0.0
    elif name == "Z_DIT":
        for iri, c in unified.items():
            if c["is_leaf"]: per_element.append({"element_id": iri, "m": c["max_path"]})
        rho = float(max(e["m"] for e in per_element)) if per_element else 0.0
        max_val = rho 
    elif name == "Z_NAC":
        for iri, c in unified.items():
            if c["is_leaf"]: per_element.append({"element_id": iri, "m": c["sup"]})
        rho = float(np.mean([e["m"] for e in per_element])) if per_element else 0.0
    elif name == "Z_NOC":
        for iri, c in unified.items():
            if c["is_named"] and not c["is_leaf"]: per_element.append({"element_id": iri, "m": c["sub"]})
        per_element.append({"element_id": THING_IRI, "m": Croot_count})
        rho = float(np.mean([e["m"] for e in per_element])) if per_element else 0.0

    n_k = len(per_element)
    raw_values = [float(e["m"]) for e in per_element]
    
    zero_type = "none"
    available = n_k > 0
    sd = 0.0
    se = None
    theta = 0.0
    var_theta = 0.0
    
    if n_k == 0:
        available = False
        zero_type = "absolute"
        rho = 0.0
    elif rho == 0.0:
        zero_type = "structural"
        sd, se, theta, var_theta = 0.0, 0.0, 0.0, 0.0
    elif n_k == 1:
        zero_type = "single"
        sd, se, theta, var_theta = 0.0, None, 0.0, 0.0
    else:
        if "weight" in per_element[0]:
            weights = np.array([e["weight"] for e in per_element], dtype=float)
            mean_v = rho 
            variance = np.average((np.array(raw_values) - mean_v)**2, weights=weights)
            sd = math.sqrt(variance * (n_k / (n_k - 1))) if n_k > 1 else 0.0
            se = float(sd / math.sqrt(n_k))
        else:
            mean_v = float(np.mean(raw_values))
            sd = float(np.std(raw_values, ddof=1))
            se = float(sd / math.sqrt(n_k))
        
        # --- MODIFICACIONES PARA ORTODOXIA GEOMÉTRICA ---
        
        # 1. Para Z_DIT (métrica de máximo): La dispersión se calcula respecto al máximo (rho)
        if name == "Z_DIT":
            variance_max = sum((rho - float(m))**2 for m in raw_values) / n_k
            sd = math.sqrt(variance_max)
            se = float(sd / math.sqrt(n_k))
            cv_max = sd / rho if rho > 0 else 0.0
            theta = float(math.atan(cv_max))
            var_theta = (1.0 / (1 + cv_max ** 2) ** 2) * (cv_max ** 2 / n_k) * (0.5 + cv_max ** 2)
            
        # 2. Para métricas CV (medias): rho es matemáticamente igual a mean_v
        elif config["dispersion"] == "cv" and mean_v > 0:
            cv = sd / mean_v
            theta = float(math.atan(cv))
            var_theta = (1.0 / (1 + cv ** 2) ** 2) * (cv ** 2 / n_k) * (0.5 + cv ** 2)
            
        # 3. Para métricas Gini (proporciones): Se usa rho (proporción global) en lugar de mean_v
        elif config["dispersion"] == "gini" and rho > 0:
            sorted_vals = sorted(raw_values)
            n = len(sorted_vals)
            sum_diff = sum(abs(sorted_vals[i] - sorted_vals[j]) for i in range(n) for j in range(n))
            g = sum_diff / (2 * n * n * rho) if n > 0 else 0.0
            theta = float((math.pi / 2) * g)
            cv = sd / mean_v if mean_v > 0 else 0.0
            var_g = (cv**2 + 1 - 2*g + g**2) / n_k
            var_theta = (math.pi / 2)**2 * var_g
            
        # 4. Otras métricas (como norm_sd genérico si se añadiesen)
        elif config["dispersion"] == "norm_sd":
            sigma_max = (max_val - 1) / 2 if max_val > 1 else 0.0
            if sigma_max > 0:
                theta = float((math.pi / 2) * (sd / sigma_max))
                var_theta = (theta ** 2) / (2 * (n_k - 1))
            else:
                theta, var_theta = 0.0, 0.0
        else:
            theta, var_theta = 0.0, 0.0

    return {
        "per_element": per_element, "rho_raw": rho, "theta": theta, "n_k": n_k,
        "sd": sd, "se": se, "var_theta": var_theta, "available": available, "zero_type": zero_type
    }

# Función trabajadora que ejecutará todo el cálculo independiente de una métrica
def _process_metric_worker(name: str, unified: Dict[str, Any], counts: Dict[str, int], thing_total: int, scaling_type: str) -> Tuple[str, Dict, List, Dict, Dict]:
    data = extract_metric_data(name, unified, counts, thing_total)
    config = METRICS_CONFIG[name]
    
    rho_raw = data["rho_raw"]
    theta = data["theta"]
    per_element = data["per_element"]
    
    # Phase 1
    z_raw = complex(rho_raw * math.cos(theta), rho_raw * math.sin(theta))
    
    pareto = []
    if data["available"] and rho_raw > 0:
        elements_copy = [dict(e) for e in per_element]
        pareto = compute_decomposition(elements_copy, rho_raw, theta, name)
        
    # Normalization
    rho_norm = apply_scaling(rho_raw, config["bounds"], scaling_type)
    z_norm = complex(rho_norm * math.cos(theta), rho_norm * math.sin(theta))
    
    metric_res = {
        "name": name, "group": config["group"], "type": config["type"], "available": data["available"],
        "zero_type": data["zero_type"],
        "rho_raw": rho_raw, "rho_normalized": rho_norm, "theta": theta,
        "z_raw": z_raw, "z_norm": z_norm,
        "rho_radar": rho_norm,
        "a_radar": abs(z_norm.real)
    }
    
    # Phase 5 Metric Level Stats
    # Extended per Phase V requirements (relationship-aware inference):
    #   * is_maximum_metric: True for Z_DIT (extreme order statistic; classical
    #     tests for means/proportions are structurally inadmissible; use
    #     permutation test or descriptive-only report per Phase V protocol).
    #   * effect_size_baseline: 1/sqrt(n_k) -- the expected Cohen's d under
    #     the null hypothesis of uniform element contributions (Phase V
    #     Effect-Size Mandate).
    #   * admissible_test_families: list of test families admissible for this
    #     metric, given its statistical nature (mean / proportion / max /
    #     count). The actual test choice depends on the (A,B) relationship
    #     type, classified downstream by the comparison script.
    # NOTE: element_ids and element_values_sorted are intentionally NOT
    # included here -- they are already present in the elements_decomposition
    # JSON (one entry per element with its element_id, m, a_raw, b_raw, a_k,
    # b_k, A_cum, B_cum, etc.). The comparison script reads element_ids from
    # that file directly, avoiding redundant duplication that bloats this JSON.
    is_maximum_metric = (name == "Z_DIT")
    is_proportion_metric = (config["dispersion"] == "gini")  # PR, RR, TM
    if is_maximum_metric:
        stat_nature = "maximum"
        admissible_test_families = ["permutation", "descriptive_only"]
    elif is_proportion_metric:
        stat_nature = "proportion"
        admissible_test_families = ["welch", "mann_whitney", "fisher_exact", "paired_t", "wilcoxon", "mcnemar"]
    else:
        stat_nature = "mean"
        admissible_test_families = ["welch", "mann_whitney", "paired_t", "wilcoxon"]
    
    n_k_val = data["n_k"] if data["n_k"] else 0
    effect_size_baseline = 1.0 / math.sqrt(n_k_val) if n_k_val > 0 else 0.0
    
    phase5_metric = {
        "n": data["n_k"],
        "mean": data["rho_raw"],
        "sd": data["sd"],
        "se": data["se"],
        "var_theta": data["var_theta"],
        "normality": compute_normality([e["m"] for e in per_element]),
        "zero_type": data["zero_type"],
        "stat_nature": stat_nature,
        "is_maximum_metric": is_maximum_metric,
        "is_proportion_metric": is_proportion_metric,
        "effect_size_baseline": effect_size_baseline,
        "admissible_test_families": admissible_test_families,
        "n_k": n_k_val
    }
    
    elem_map = {e["element_id"]: e["m"] for e in per_element}
    
    return name, metric_res, pareto, phase5_metric, elem_map

def characterize_entity(entity_name: str, snapshot: Dict[str, Any], scaling_type: str, density_weight: str) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    unified = snapshot["unified_classes"]
    counts = snapshot["counts"]
    thing_total = counts.get("Cthing", len(unified))
    
    metrics_res = {}
    elements_decomposition_data = {}
    phase5_data = {}
    metric_elem_maps = {}
    
    # ==========================================
    # PARALLEL EXECUTION: METRICS LEVEL
    # ==========================================
    with concurrent.futures.ProcessPoolExecutor() as executor:
        futures = {
            executor.submit(_process_metric_worker, name, unified, counts, thing_total, scaling_type): name
            for name in METRICS_CONFIG
        }
        for future in concurrent.futures.as_completed(futures):
            name, metric_res, pareto, phase5_metric, elem_map = future.result()
            metrics_res[name] = metric_res
            if pareto:
                elements_decomposition_data[name] = pareto
            phase5_data[name] = phase5_metric
            metric_elem_maps[name] = elem_map

    # ==========================================
    # PHASE 1: FEATURE & GLOBAL AGGREGATION (RAW + NORMALIZED)
    # ==========================================
    # Per Definition~\ref{def:feature_global}, the feature and global vectors are
    # algebraic objects (linear complex sums of their constituents). They are
    # computed in BOTH spaces:
    #   * Raw space:        z_F^raw  = sum_j z_j^raw        (native scale; structural volume)
    #   * Normalized space: z_F^norm = w_F * sum_j z_j^norm (admissible-scaled; cross-metric comparable)
    # The two spaces are non-redundant: the raw vector reflects the joint
    # physical volume of the system in its native units (Axiom~\ref{ax:compositionality}),
    # while the normalized vector is the commensurable object used for attribution
    # (Phase~II) and cross-entity statistical inference (Phase~V).
    raw_metrics_complex = {k: v["z_raw"] for k, v in metrics_res.items()}
    norm_metrics_complex = {k: v["z_norm"] for k, v in metrics_res.items()}
    
    features_res = {}
    z_glob_raw = 0 + 0j
    z_glob_norm = 0 + 0j
    # Density-weight cache (reused by Phase II to avoid recomputation)
    features_density = {}
    
    for fname, fmetrics in FEATURE_GROUPS.items():
        avail_metrics_nonzero = [m for m in fmetrics if metrics_res[m]["available"] and metrics_res[m]["rho_raw"] > 0]
        N_live = len(avail_metrics_nonzero)
        N_total = len(fmetrics)
        if density_weight == "homogeneous":
            w_F = 1.0 / N_live if N_live > 0 else 0.0
        else:
            w_F = 1.0
        features_density[fname] = {"w_F": w_F, "N_live": N_live, "N_total": N_total,
                                  "coverage": N_live / N_total if N_total > 0 else 0}
        
        # Raw-space aggregation (linear complex sum, no density weighting)
        z_f_raw = sum(metrics_res[m]["z_raw"] for m in avail_metrics_nonzero)
        # Normalized-space aggregation (linear complex sum with density weighting)
        z_f_norm = w_F * sum(metrics_res[m]["z_norm"] for m in avail_metrics_nonzero)
        
        features_res[fname] = {
            "metrics": avail_metrics_nonzero,
            "z_raw": z_f_raw,
            "rho_raw": abs(z_f_raw),
            "theta_raw": math.atan2(z_f_raw.imag, z_f_raw.real),
            "z_norm": z_f_norm,
            "rho_norm": abs(z_f_norm),
            "theta_norm": math.atan2(z_f_norm.imag, z_f_norm.real),
            "w_F": w_F,
            "N_live": N_live,
            "N_total": N_total,
            "coverage": N_live / N_total if N_total > 0 else 0
        }
        z_glob_raw += z_f_raw
        z_glob_norm += z_f_norm
        
    sum_metrics_raw = sum(raw_metrics_complex.values())
    sum_metrics_norm = sum(norm_metrics_complex.values())
    
    phase1_data = {
        "Metrics": {k: {"z_raw": v["z_raw"], "rho_raw": v["rho_raw"], "theta": v["theta"],
                          "z_norm": v["z_norm"], "rho_norm": v["rho_normalized"], "theta_norm": v["theta"]}
                     for k, v in metrics_res.items()},
        "Features": features_res,
        "Global": {
            "z_raw": z_glob_raw,
            "rho_raw": abs(z_glob_raw), 
            "theta_raw": math.atan2(z_glob_raw.imag, z_glob_raw.real),
            "z_norm": z_glob_norm,
            "rho_norm": abs(z_glob_norm),
            "theta_norm": math.atan2(z_glob_norm.imag, z_glob_norm.real)
        },
        "Fractality_Check": {
            "sum_metrics_raw": sum_metrics_raw,
            "sum_features_raw": z_glob_raw,
            "is_consistent_raw": np.isclose(sum_metrics_raw, z_glob_raw),
            "sum_metrics_norm": sum_metrics_norm,
            "sum_features_norm": z_glob_norm,
            "is_consistent_norm": np.isclose(sum_metrics_norm, z_glob_norm)
        }
    }
    
    # ==========================================
    # PHASE 2: ATTRIBUTION MODULE (NORMALIZED SPACE)
    # ==========================================
    # Reuses the normalized feature vectors already computed in Phase 1
    # (phase1_data["Features"][fname]["z_norm"]) plus the auxiliary magnitude
    # R_f and phase components (C_f, S_f) computed here for the isolated
    # magnitude and isolated phase attributions.
    phase2_data = {"Metrics_to_Feature": {}, "Feature_to_Global": {}, "Feature_Phase_Stats": {}, "Global_State": {}}
    z_glob_norm = phase1_data["Global"]["z_norm"]   # reused from Phase 1
    C_sys, S_sys = 0.0, 0.0
    R_glob = 0.0
    
    features_config = {}
    for fname, fmetrics in FEATURE_GROUPS.items():
        active_metrics = features_res[fname]["metrics"]
        N_live = features_res[fname]["N_live"]
        N_total = features_res[fname]["N_total"]
        w_F = features_res[fname]["w_F"]
        coverage = features_res[fname]["coverage"]
        
        features_config[fname] = {"active": active_metrics, "w_F": w_F, "coverage": coverage, "N_live": N_live, "N_total": N_total}
        
        # Reuse z_f_norm from Phase 1 to avoid duplicate computation
        z_f_norm = features_res[fname]["z_norm"]
        R_f = w_F * sum(metrics_res[m]["rho_normalized"] for m in active_metrics)
        C_f = w_F * sum(math.cos(metrics_res[m]["theta"]) for m in active_metrics)
        S_f = w_F * sum(math.sin(metrics_res[m]["theta"]) for m in active_metrics)
        
        features_config[fname]["z_f_norm"] = z_f_norm
        features_config[fname]["R_f"] = R_f
        features_config[fname]["C_f"] = C_f
        features_config[fname]["S_f"] = S_f
        
        R_glob += R_f
        C_sys += C_f
        S_sys += S_f

    for fname, fconf in features_config.items():
        w_F = fconf["w_F"]
        z_f_norm = fconf["z_f_norm"]
        R_f = fconf["R_f"]
        C_f, S_f = fconf["C_f"], fconf["S_f"]
        norm_R_f_sq = C_f**2 + S_f**2
        
        metric_contribs = {}
        for m in fconf["active"]:
            z_m = metrics_res[m]["z_norm"]
            r_m = metrics_res[m]["rho_normalized"]
            theta_m = metrics_res[m]["theta"]
            
            if abs(z_f_norm)**2 > 0:
                A_full = (np.real(w_F * z_m * np.conj(z_f_norm)) / abs(z_f_norm)**2) * 100
            else:
                A_full = 0.0
            
            if R_f > 0:
                A_r = (w_F * r_m / R_f) * 100
            else:
                A_r = 0.0
                
            if norm_R_f_sq > 0:
                A_theta = (w_F * (math.cos(theta_m)*C_f + math.sin(theta_m)*S_f) / norm_R_f_sq) * 100
            else:
                A_theta = 0.0
                
            metric_contribs[m] = {"A_full": A_full, "A_r": A_r, "A_theta": A_theta}
            
        phase2_data["Metrics_to_Feature"][fname] = metric_contribs
        
    for fname, fconf in features_config.items():
        z_f = fconf["z_f_norm"]
        R_f = fconf["R_f"]
        C_f, S_f = fconf["C_f"], fconf["S_f"]
        
        if abs(z_glob_norm)**2 > 0:
            A_full_glob = (np.real(z_f * np.conj(z_glob_norm)) / abs(z_glob_norm)**2) * 100
        else:
            A_full_glob = 0.0
            
        if R_glob > 0:
            A_r_glob = (R_f / R_glob) * 100
        else:
            A_r_glob = 0.0
            
        norm_R_sys_sq = C_sys**2 + S_sys**2
        if norm_R_sys_sq > 0:
            A_theta_glob = ((C_f*C_sys + S_f*S_sys) / norm_R_sys_sq) * 100
        else:
            A_theta_glob = 0.0
            
        phase2_data["Feature_to_Global"][fname] = {
            "A_full": A_full_glob, "A_r": A_r_glob, "A_theta": A_theta_glob,
            "Coverage": fconf["coverage"]
        }

    for fname, fconf in features_config.items():
        C_f, S_f = fconf["C_f"], fconf["S_f"]
        N_live = fconf["N_live"]
        mean_phase_theta = math.atan2(S_f, C_f) if (C_f != 0 or S_f != 0) else 0.0
        mean_vector_magnitude = math.sqrt(C_f**2 + S_f**2) / N_live if N_live > 0 else 0.0
        phase2_data["Feature_Phase_Stats"][fname] = {
            "mean_phase_theta": mean_phase_theta,
            "mean_vector_magnitude": mean_vector_magnitude
        }

    N_metrics_global = sum(f["N_live"] for f in features_config.values() if f["N_live"] > 0)
    mean_vector_magnitude_glob = math.sqrt(C_sys**2 + S_sys**2) / N_metrics_global if N_metrics_global > 0 else 0.0
        
    mean_phase_theta_glob = math.atan2(S_sys, C_sys) if (C_sys != 0 or S_sys != 0) else 0.0
        
    phase2_data["Global_State"] = {
        "z_glob_norm": z_glob_norm, "R_glob": R_glob, "C_sys": C_sys, "S_sys": S_sys,
        "theta_glob": math.atan2(S_sys, C_sys),
        "mean_phase_theta": mean_phase_theta_glob,
        "mean_vector_magnitude": mean_vector_magnitude_glob
    }
    
    # ==========================================
    # PHASE 5: FEATURE LEVEL STATS
    # ==========================================
    for fname, fmetrics in FEATURE_GROUPS.items():
        active_metrics = [m for m in fmetrics if metrics_res[m]["available"] and metrics_res[m]["rho_raw"] > 0]
        N_live = len(active_metrics)
        N_total = len(fmetrics)
        coverage = N_live / N_total if N_total > 0 else 0
        
        elem_maps = {m: metric_elem_maps[m] for m in active_metrics}
        
        num_m = len(active_metrics)
        cov_matrix = [[0.0]*num_m for _ in range(num_m)]
        corr_matrix = [[0.0]*num_m for _ in range(num_m)]
        mean_vector = [0.0]*num_m
        
        none_count = 0
        valid_pairs = 0
        high_corr_count = 0
        total_pairs = 0
        
        if num_m > 0:
            for i, mi in enumerate(active_metrics):
                vals_i = np.array(list(elem_maps[mi].values()))
                mean_vector[i] = float(np.mean(vals_i)) if len(vals_i) > 0 else 0.0
                for j, mj in enumerate(active_metrics):
                    if i == j:
                        cov_matrix[i][j] = float(np.var(vals_i, ddof=1)) if len(vals_i) > 1 else 0.0
                        corr_matrix[i][j] = 1.0
                    elif j > i:
                        total_pairs += 1
                        shared = set(elem_maps[mi].keys()) & set(elem_maps[mj].keys())
                        if len(shared) >= 3:
                            v_mi = np.array([elem_maps[mi][eid] for eid in shared])
                            v_mj = np.array([elem_maps[mj][eid] for eid in shared])
                            if np.std(v_mi) > 0 and np.std(v_mj) > 0:
                                valid_pairs += 1
                                c_val = float(np.cov(v_mi, v_mj, ddof=1)[0, 1])
                                r_val = float(np.corrcoef(v_mi, v_mj)[0, 1])
                                cov_matrix[i][j] = cov_matrix[j][i] = c_val
                                corr_matrix[i][j] = corr_matrix[j][i] = r_val
                                if abs(r_val) >= 0.3: high_corr_count += 1
                            else:
                                cov_matrix[i][j] = cov_matrix[j][i] = 0.0
                                corr_matrix[i][j] = corr_matrix[j][i] = 0.0
                                valid_pairs += 1
                        else:
                            cov_matrix[i][j] = cov_matrix[j][i] = None
                            corr_matrix[i][j] = corr_matrix[j][i] = None
                            none_count += 1
                            
        if none_count == 0:
            independence_assessment = "independent" if high_corr_count == 0 else ("dependent" if high_corr_count > valid_pairs / 2 else "mixed")
        elif none_count == total_pairs:
            independence_assessment = "unmeasurable_disjoint"
        else:
            independence_assessment = "mixed_disjoint_and_shared"
            
        r_vals = [metrics_res[m]["rho_raw"] for m in active_metrics]
        intra_cv = float(np.std(r_vals, ddof=1) / np.mean(r_vals)) if len(r_vals) >= 2 and np.mean(r_vals) > 0 else None
        
        # Phase V admissible test families at feature level, based on
        # independence_assessment (intra-entity cross-metric dependence):
        #   * independent / unmeasurable_disjoint -> Stouffer's Z (meta-analytic)
        #   * dependent / mixed                  -> Hotelling's T^2 / MANOVA
        # The (A,B) relationship type (R1/R2/R3/R4) is resolved downstream
        # by compute_phaseV_pair_precomp, which selects the paired/nested
        # variant of each family.
        if independence_assessment in ("independent", "unmeasurable_disjoint"):
            feature_test_families = ["stouffer_z", "fisher_method"]
        elif independence_assessment in ("dependent", "mixed"):
            feature_test_families = ["hotelling_t2", "manova"]
        else:  # mixed_disjoint_and_shared
            feature_test_families = ["stouffer_z_with_bonferroni", "hotelling_t2"]
        
        # Catalogue of stat_nature per metric (max/proportion/mean) within feature
        stat_natures = [phase5_data[m]["stat_nature"] for m in active_metrics]
        has_maximum = any(s == "maximum" for s in stat_natures)
        if has_maximum:
            feature_test_families.append("descriptive_only_for_max_metrics")
        
        phase5_data[f"Feature_{fname}"] = {
            "N_live": N_live, 
            "N_total": N_total, 
            "Coverage": coverage,
            "covariance_matrix": cov_matrix,
            "correlation_matrix": corr_matrix,
            "mean_vector": mean_vector,
            "intra_feature_cv": intra_cv,
            "independence_assessment": independence_assessment,
            "metric_names": active_metrics,
            "stat_natures": stat_natures,
            "admissible_test_families": feature_test_families
        }

    # ==========================================
    # PHASE 5: GLOBAL LEVEL STATS
    # ==========================================
    # Global pre-stats: inter-feature dependency + admissible test families
    # for Phase V inference. The relationship type (R1/R2/R3/R4) is supplied
    # to compute_phaseV_pair_precomp by the caller, since it depends on the
    # pair (A, B), not on a single entity.
    global_feature_rhos = [features_res[f]["rho_raw"] for f in FEATURE_GROUPS if features_res[f]["rho_raw"] > 0]
    inter_feature_cv = float(np.std(global_feature_rhos, ddof=1) / np.mean(global_feature_rhos)) if len(global_feature_rhos) >= 2 and np.mean(global_feature_rhos) > 0 else None
    N_features_active = len(global_feature_rhos)
    
    phase5_data["Global"] = {
        "N_features_active": N_features_active,
        "N_features_total": len(FEATURE_GROUPS),
        "inter_feature_cv": inter_feature_cv,
        "global_rho_raw": phase1_data["Global"]["rho_raw"],
        "global_theta_raw": phase1_data["Global"]["theta_raw"],
        "global_rho_norm": phase1_data["Global"]["rho_norm"],
        "global_theta_norm": phase1_data["Global"]["theta_norm"],
        "admissible_test_families_independent": ["stouffer_z", "fisher_method"],
        "admissible_test_families_dependent": ["manova", "brown_method"],
        "note": "Relationship class (R1/R2/R3/R4) must be supplied by the caller via compute_phaseV_pair_precomp."
    }

    main_results = {
        "entity_name": entity_name, 
        "scaling_type": scaling_type,
        "density_weight": density_weight,
        "metrics": metrics_res,
        "Phase1_Raw_Aggregation": phase1_data,
        "Phase2_Attribution": phase2_data,
        "Phase5_Stats_Prep": phase5_data
    }
    
    elements_json = {
        "entity_name": entity_name,
        "elements_decomposition": elements_decomposition_data
    }
    
    return main_results, elements_json

# ============================================================================
# 4. MAIN EXECUTION (Single-Entity: Phase I + Phase II + Phase V Stats Prep)
# ============================================================================
# NOTE: This script performs single-entity characterization ONLY.
# System comparison (Phase III/IV + Phase V pair pre-stats) is handled by
# the companion script `complex_metrics_comparison.py`, which imports
# characterize_entity from this module and adds the pair-comparison layer.

def _load_json(path: str) -> Dict[str, Any]:
    if not os.path.exists(path):
        print(f"ERROR: El fichero de entrada '{path}' no existe.")
        sys.exit(1)
    if os.path.getsize(path) == 0:
        print(f"ERROR: El fichero de entrada '{path}' está vacío (0 KB).")
        sys.exit(1)
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        print(f"ERROR: El fichero '{path}' no contiene un JSON válido. Detalles del error: {e}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="PHAMS Framework: Phase I (Raw+Normalized Aggregation), Phase II (Attribution), Phase V Stats Prep (single-entity)"
    )
    parser.add_argument("json_file", help="Path to the basic_metrics.json file of the entity")
    parser.add_argument("--scaling", "-s", choices=["oquare", "max"], default="oquare",
                        help="Scaling method: 'oquare' (1-5) or 'max' (raw / threshold_5)")
    parser.add_argument("--density_weight", "-dw", choices=["cumulative", "homogeneous"], default="cumulative",
                        help="Density weight: 'cumulative' (w_k=1) or 'homogeneous' (w_k=1/N_k)")
    parser.add_argument("--output_dir", "-o", default="output", help="Directory for output JSONs and Plots")
    args = parser.parse_args()
    
    plots_dir = os.path.join(args.output_dir, "plots")
    os.makedirs(args.output_dir, exist_ok=True)
    os.makedirs(plots_dir, exist_ok=True)
    
    snapshot = _load_json(args.json_file)
    scaling_type = args.scaling
    density_weight = args.density_weight
    entity_name = snapshot.get("ontology_iri", "Entity").split("/")[-2] if "ontology_iri" in snapshot else "Entity"
    
    start_char = time.time()
    print(f"Caracterizando {entity_name} con escalado '{scaling_type}' y peso '{density_weight}' (Paralelizado)...")
    res, elements_json = characterize_entity(entity_name, snapshot, scaling_type, density_weight)
    
    out_file_main = os.path.join(args.output_dir, f"{entity_name}_phams_characterization.json")
    with open(out_file_main, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2, ensure_ascii=False,
                  default=lambda o: {"real": o.real, "imag": o.imag} if isinstance(o, complex) else str(o))
    print(f"Caracterización principal guardada en {out_file_main}")
    
    out_file_elements = os.path.join(args.output_dir, f"{entity_name}_elements_decomposition.json")
    with open(out_file_elements, "w", encoding="utf-8") as f:
        json.dump(elements_json, f, indent=2, ensure_ascii=False)
    print(f"Descomposición por elementos guardada en {out_file_elements}")
    
    end_char = time.time()
    print(f"Tiempo de caracterización: {end_char - start_char:.2f} segundos.")
    
    start_plot = time.time()
    print(f"Generando plots para {entity_name}...")
    
    for name, m_res in res["metrics"].items():
        if name in elements_json["elements_decomposition"] and elements_json["elements_decomposition"][name]:
            plot_element_decomposition(entity_name, name, elements_json["elements_decomposition"][name], plots_dir, m_res["z_raw"].real, m_res["z_raw"].imag)
    # Raw-space complex plane (Phase I, native scale)
    plot_complex_plane(res["metrics"], res["Phase1_Raw_Aggregation"]["Global"], entity_name, plots_dir)
    # Normalized-space complex plane (Phase I/II, admissible-scaled)
    plot_complex_plane_normalized(res["metrics"], res["Phase1_Raw_Aggregation"]["Global"], res["Phase1_Raw_Aggregation"]["Features"], entity_name, plots_dir, scaling_type)
    # Radar with explicit (N-1)-triangle area accounting per group
    plot_radar_comparison(res["metrics"], entity_name, plots_dir, scaling_type)
    
    end_plot = time.time()
    print(f"Tiempo de generación de plots: {end_plot - start_plot:.2f} segundos.")

if __name__ == "__main__":
    main()
