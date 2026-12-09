"""phams_comparison.py
PHAMS Dynamic Comparison Framework (Phases III, IV, V).

Modified version: per-level (metric / feature / global) auto-detection of the
entity relationship class (R1–R4), with proper implementation of all four
relationship types including R3 (partially overlapping) split paired/independent
analysis.

Implements the dynamic comparison layer between two characterized entities
(System A and System B), as defined in the article's Section on Dynamic
Characterization (Phases III & IV) and the Statistical Inference Protocol
(Phase V).

Phase V    : Relationship-aware statistical inference per Phase V protocol:
             R1 (Independent):    Welch / Mann-Whitney / Fisher / permutation
             R2 (Nested):         Subset-vs-complement comparison as R1
             R3 (Partial overlap): Split paired/independent with Stouffer combination
             R4 (Longitudinal):   Paired t / Wilcoxon / McNemar / paired permutation
             Detection is performed PER METRIC, PER FEATURE, and PER GLOBAL,
             so different metrics within the same comparison can fall into
             different relationship classes.
"""
import argparse
import json
import math
import os
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

try:
    from scipy import stats as scipy_stats
    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False
    print("WARNING: scipy no disponible. Los tests estadísticos serán omitidos.")

# ============================================================================
# CONFIGURATION (must match complex_metrics_framework.py)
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
    "metadata": "purple",
}

RELATIONSHIP_CLASSES = {
    "R1": "independent",
    "R2": "nested",
    "R3": "partially_overlapping",
    "R4": "longitudinal_paired",
}

# Thresholds for auto-detection of relationship from element overlap
OVERLAP_THRESHOLD_R1 = 0.10   # < 10% overlap → R1 (independent)
CONTAINMENT_THRESHOLD_R2 = 0.90  # > 90% containment → R2 (nested)
MUTUAL_OVERLAP_THRESHOLD_R4 = 0.80  # > 80% of BOTH sets → R4 (paired)

# Effect size thresholds per Phase V Effect Size Mandate
EFFECT_SIZE_THRESHOLD_D = 0.2     # |d| ≥ 0.2 for magnitude
EFFECT_SIZE_THRESHOLD_THETA = 0.05  # |Δθ| ≥ 0.05 rad for phase


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================
def get_c(obj) -> complex:
    """Reconstruct a complex number from its JSON dict representation
    {"real": ..., "imag": ...} or pass through if already complex."""
    if isinstance(obj, dict):
        return complex(obj.get("real", 0.0), obj.get("imag", 0.0))
    if isinstance(obj, complex):
        return obj
    return 0.0j


def get_w_F(res: Dict[str, Any], fname: str) -> float:
    """Recover the density weight w_F used for entity's feature."""
    dw = res.get("density_weight", "cumulative")
    fdata = res["Phase1_Raw_Aggregation"]["Features"].get(fname, {})
    N_live = fdata.get("N_live", 0)
    if dw == "homogeneous":
        return 1.0 / N_live if N_live > 0 else 0.0
    return 1.0


def _extract_element_map(elem_decomp: Optional[Dict[str, Any]], metric_name: str) -> Dict[str, Dict[str, Any]]:
    """Build {element_id -> element_dict} for a metric from elements_decomposition JSON."""
    if not elem_decomp:
        return {}
    el_list = elem_decomp.get("elements_decomposition", {}).get(metric_name, [])
    return {e["element_id"]: e for e in el_list}


def _extract_element_values(elem_decomp: Optional[Dict[str, Any]], metric_name: str) -> Dict[str, float]:
    """Build {element_id -> m_value} for a metric from elements_decomposition JSON."""
    emap = _extract_element_map(elem_decomp, metric_name)
    return {eid: float(e.get("m", 0.0)) for eid, e in emap.items()}


def classify_asymmetric_scenario(elem_in_A: bool, elem_in_B: bool,
                                 m_A: Optional[float], m_B: Optional[float]) -> str:
    """Classify an element into one of the six scenarios of Table S1."""
    if elem_in_A and elem_in_B:
        mA_zero = (m_A is None) or (m_A == 0.0)
        mB_zero = (m_B is None) or (m_B == 0.0)
        if mA_zero and mB_zero: return "00"
        if mA_zero and not mB_zero: return "A0B"
        if not mA_zero and mB_zero: return "AB0"
        return "AB+"
    elif elem_in_B and not elem_in_A:
        return "only-B"
    elif elem_in_A and not elem_in_B:
        return "only-A"
    return "absent_both"


# ============================================================================
# PHASE III: COMPLEX GAPS AND RATIOS
# ============================================================================
def compute_phase3(res_A: Dict, res_B: Dict) -> Dict[str, Any]:
    """Compute complex gaps (Δz = z_B - z_A) and complex ratios at metric,
    feature, and global levels."""
    out = {"Metric": {}, "Feature": {}, "Global": {}}

    # --- Metric level (raw space) ---
    for mname in METRICS_CONFIG:
        mA = res_A["metrics"].get(mname, {})
        mB = res_B["metrics"].get(mname, {})
        if not mA.get("available") or not mB.get("available"):
            out["Metric"][mname] = {"status": "undefined", "reason": "metric_unavailable"}
            continue
        z_A = get_c(mA["z_raw"])
        z_B = get_c(mB["z_raw"])
        dz = z_B - z_A
        rho_A, rho_B = abs(z_A), abs(z_B)
        rho_ratio = (rho_B / rho_A) if rho_A > 0 else (float("inf") if rho_B > 0 else 1.0)
        delta_theta_true = (math.atan2(z_B.imag, z_B.real) - math.atan2(z_A.imag, z_A.real)) if (rho_A > 0 and rho_B > 0) else None
        out["Metric"][mname] = {
            "status": "defined",
            "z_A": z_A, "z_B": z_B,
            "delta_z": dz,
            "rho_A": rho_A, "rho_B": rho_B,
            "delta_rho": rho_B - rho_A,
            "rho_ratio_B_over_A": rho_ratio,
            "delta_theta_true": delta_theta_true,
            "theta_A": mA["theta"], "theta_B": mB["theta"],
        }

    # --- Feature level (normalized space) ---
    for fname in FEATURE_GROUPS:
        fA = res_A["Phase1_Raw_Aggregation"]["Features"].get(fname, {})
        fB = res_B["Phase1_Raw_Aggregation"]["Features"].get(fname, {})
        if not fA or not fB:
            out["Feature"][fname] = {"status": "undefined", "reason": "feature_unavailable"}
            continue
        z_A = get_c(fA.get("z_norm", 0+0j))
        z_B = get_c(fB.get("z_norm", 0+0j))
        dz = z_B - z_A
        rho_A, rho_B = abs(z_A), abs(z_B)
        rho_ratio = (rho_B / rho_A) if rho_A > 0 else (float("inf") if rho_B > 0 else 1.0)
        delta_theta_true = (math.atan2(z_B.imag, z_B.real) - math.atan2(z_A.imag, z_A.real)) if (rho_A > 0 and rho_B > 0) else None
        out["Feature"][fname] = {
            "status": "defined",
            "z_A_norm": z_A, "z_B_norm": z_B,
            "delta_z_norm": dz,
            "rho_A_norm": rho_A, "rho_B_norm": rho_B,
            "delta_rho_norm": rho_B - rho_A,
            "rho_ratio_B_over_A": rho_ratio,
            "delta_theta_true": delta_theta_true,
        }

    # --- Global level (normalized space) ---
    g_A = res_A["Phase1_Raw_Aggregation"]["Global"]
    g_B = res_B["Phase1_Raw_Aggregation"]["Global"]
    z_A = get_c(g_A["z_norm"])
    z_B = get_c(g_B["z_norm"])
    dz = z_B - z_A
    rho_A, rho_B = abs(z_A), abs(z_B)
    rho_ratio = (rho_B / rho_A) if rho_A > 0 else (float("inf") if rho_B > 0 else 1.0)
    delta_theta_true = (math.atan2(z_B.imag, z_B.real) - math.atan2(z_A.imag, z_A.real)) if (rho_A > 0 and rho_B > 0) else None
    out["Global"] = {
        "z_A_norm": z_A, "z_B_norm": z_B,
        "delta_z_norm": dz,
        "rho_A_norm": rho_A, "rho_B_norm": rho_B,
        "delta_rho_norm": rho_B - rho_A,
        "rho_ratio_B_over_A": rho_ratio,
        "delta_theta_true": delta_theta_true,
    }
    return out


# ============================================================================
# PHASE IV: THREE-DIMENSION DYNAMIC ATTRIBUTION WITH L1 NORMALIZATION
# ============================================================================
def _l1_attribution(numerators: Dict[str, float]) -> Tuple[Dict[str, float], Dict[str, float], float, float]:
    """Compute L1-normalized attribution from a dict of signed numerators."""
    keys = list(numerators.keys())
    if not keys:
        return {}, {}, 1.0, 0.0
    D_x = sum(numerators.values())
    sum_abs_N = sum(abs(numerators[k]) for k in keys)
    if sum_abs_N == 0:
        net_attr = {k: 0.0 for k in keys}
        l1_attr = {k: 0.0 for k in keys}
        sigma_x = 1.0
    else:
        net_attr = {k: (numerators[k] / D_x * 100) if D_x != 0 else 0.0 for k in keys}
        l1_attr = {k: (numerators[k] / sum_abs_N * 100) for k in keys}
        sigma_x = abs(D_x) / sum_abs_N
    return net_attr, l1_attr, sigma_x, D_x


def compute_phase4(res_A: Dict, res_B: Dict) -> Dict[str, Any]:
    """Compute three-dimension dynamic attribution with L1 normalization."""
    out = {
        "Metrics_to_Feature": {},
        "Feature_to_Global": {},
        "Global_State": {},
    }

    feature_deltas: Dict[str, Dict[str, Any]] = {}
    for fname in FEATURE_GROUPS:
        wFA = get_w_F(res_A, fname)
        wFB = get_w_F(res_B, fname)
        shared_active = []
        for m in FEATURE_GROUPS[fname]:
            if (res_A["metrics"][m]["available"] and res_B["metrics"][m]["available"]
                and res_A["metrics"][m]["rho_raw"] > 0 and res_B["metrics"][m]["rho_raw"] > 0):
                shared_active.append(m)
        if not shared_active:
            feature_deltas[fname] = None
            continue
        delta_zF = 0+0j
        delta_RF = 0.0
        delta_CF, delta_SF = 0.0, 0.0
        per_metric_deltas: Dict[str, Dict[str, Any]] = {}
        for m in shared_active:
            zAj = get_c(res_A["metrics"][m]["z_norm"])
            zBj = get_c(res_B["metrics"][m]["z_norm"])
            rAj = res_A["metrics"][m]["rho_normalized"]
            rBj = res_B["metrics"][m]["rho_normalized"]
            thAj = res_A["metrics"][m]["theta"]
            thBj = res_B["metrics"][m]["theta"]
            wA_zA = wFA * zAj
            wB_zB = wFB * zBj
            delta_z_j = wB_zB - wA_zA
            delta_zF += delta_z_j
            delta_r_j = wFB * rBj - wFA * rAj
            delta_RF += delta_r_j
            delta_c_j = wFB * math.cos(thBj) - wFA * math.cos(thAj)
            delta_s_j = wFB * math.sin(thBj) - wFA * math.sin(thAj)
            delta_CF += delta_c_j
            delta_SF += delta_s_j
            per_metric_deltas[m] = {
                "delta_z_j": delta_z_j,
                "delta_r_j": delta_r_j,
                "delta_c_j": delta_c_j,
                "delta_s_j": delta_s_j,
            }
        feature_deltas[fname] = {
            "wFA": wFA, "wFB": wFB,
            "shared_active": shared_active,
            "per_metric_deltas": per_metric_deltas,
            "delta_zF_norm": delta_zF,
            "delta_RF": delta_RF,
            "delta_CF": delta_CF,
            "delta_SF": delta_SF,
            "norm_delta_RF_sq": delta_CF**2 + delta_SF**2,
            "abs_delta_zF_sq": abs(delta_zF)**2,
        }

    # ---- METRIC-TO-FEATURE ----
    for fname, fd in feature_deltas.items():
        if fd is None:
            out["Metrics_to_Feature"][fname] = {"status": "undefined", "reason": "no_shared_active_metrics"}
            continue
        delta_zF = fd["delta_zF_norm"]
        delta_RF = fd["delta_RF"]
        delta_CF, delta_SF = fd["delta_CF"], fd["delta_SF"]

        numerators_z = {}
        numerators_r = {}
        numerators_theta = {}
        for m, d in fd["per_metric_deltas"].items():
            numerators_z[m] = float(np.real(d["delta_z_j"] * np.conj(delta_zF)))
            numerators_r[m] = d["delta_r_j"]
            numerators_theta[m] = d["delta_c_j"] * delta_CF + d["delta_s_j"] * delta_SF

        net_z, l1_z, sigma_z, D_z = _l1_attribution(numerators_z)
        net_r, l1_r, sigma_r, D_r = _l1_attribution(numerators_r)
        net_theta, l1_theta, sigma_theta, D_theta = _l1_attribution(numerators_theta)

        metric_contribs = {}
        for m in fd["shared_active"]:
            metric_contribs[m] = {
                "N_z": numerators_z[m],
                "N_r": numerators_r[m],
                "N_theta": numerators_theta[m],
                "A_full_net": net_z[m],
                "A_r_net": net_r[m],
                "A_theta_net": net_theta[m],
                "A_full_L1": l1_z[m],
                "A_r_L1": l1_r[m],
                "A_theta_L1": l1_theta[m],
            }
        out["Metrics_to_Feature"][fname] = {
            "status": "defined",
            "shared_active_metrics": fd["shared_active"],
            "wFA": fd["wFA"], "wFB": fd["wFB"],
            "delta_zF_norm": delta_zF,
            "delta_RF": delta_RF,
            "delta_CF": delta_CF,
            "delta_SF": delta_SF,
            "D_z": D_z, "D_r": D_r, "D_theta": D_theta,
            "sigma_z": sigma_z, "sigma_r": sigma_r, "sigma_theta": sigma_theta,
            "metric_contribs": metric_contribs,
        }

    # ---- FEATURE-TO-GLOBAL ----
    delta_zG = 0+0j
    delta_RG = 0.0
    delta_CG, delta_SG = 0.0, 0.0
    feature_deltas_for_global = {}
    for fname in FEATURE_GROUPS:
        fd = feature_deltas.get(fname)
        if fd is None:
            continue
        delta_zG += fd["delta_zF_norm"]
        delta_RG += fd["delta_RF"]
        delta_CG += fd["delta_CF"]
        delta_SG += fd["delta_SF"]
        feature_deltas_for_global[fname] = {
            "delta_zF": fd["delta_zF_norm"],
            "delta_RF": fd["delta_RF"],
            "delta_CF": fd["delta_CF"],
            "delta_SF": fd["delta_SF"],
        }

    numerators_z_glob = {fn: float(np.real(d["delta_zF"] * np.conj(delta_zG))) for fn, d in feature_deltas_for_global.items()}
    numerators_r_glob = {fn: d["delta_RF"] for fn, d in feature_deltas_for_global.items()}
    numerators_theta_glob = {fn: d["delta_CF"] * delta_CG + d["delta_SF"] * delta_SG for fn, d in feature_deltas_for_global.items()}

    net_z_g, l1_z_g, sigma_z_g, D_z_g = _l1_attribution(numerators_z_glob)
    net_r_g, l1_r_g, sigma_r_g, D_r_g = _l1_attribution(numerators_r_glob)
    net_theta_g, l1_theta_g, sigma_theta_g, D_theta_g = _l1_attribution(numerators_theta_glob)

    for fname in feature_deltas_for_global:
        out["Feature_to_Global"][fname] = {
            "status": "defined",
            "N_z": numerators_z_glob[fname],
            "N_r": numerators_r_glob[fname],
            "N_theta": numerators_theta_glob[fname],
            "A_full_net": net_z_g[fname],
            "A_r_net": net_r_g[fname],
            "A_theta_net": net_theta_g[fname],
            "A_full_L1": l1_z_g[fname],
            "A_r_L1": l1_r_g[fname],
            "A_theta_L1": l1_theta_g[fname],
        }
    out["Global_State"] = {
        "delta_zG_norm": delta_zG,
        "delta_RG": delta_RG,
        "delta_CG": delta_CG,
        "delta_SG": delta_SG,
        "D_z": D_z_g, "D_r": D_r_g, "D_theta": D_theta_g,
        "sigma_z": sigma_z_g, "sigma_r": sigma_r_g, "sigma_theta": sigma_theta_g,
        "mean_phase_theta": math.atan2(delta_SG, delta_CG) if (delta_CG != 0 or delta_SG != 0) else 0.0,
    }
    return out


# ============================================================================
# PHASE V: RELATIONSHIP-AWARE STATISTICAL INFERENCE
# ============================================================================
# ---- Bootstrap CI helpers ----

def _bootstrap_ci_cohens_d_independent(x_A: np.ndarray, x_B: np.ndarray,
                                        ci_level: float = 0.95,
                                        n_boot: int = 2000, seed: int = 42) -> Tuple[float, float]:
    if len(x_A) < 2 or len(x_B) < 2:
        return (float('nan'), float('nan'))
    rng = np.random.default_rng(seed)
    n_A, n_B = len(x_A), len(x_B)
    boot_ds = np.empty(n_boot)
    for i in range(n_boot):
        bs_A = x_A[rng.integers(0, n_A, size=n_A)]
        bs_B = x_B[rng.integers(0, n_B, size=n_B)]
        s_A = float(np.var(bs_A, ddof=1))
        s_B = float(np.var(bs_B, ddof=1))
        pooled_sd = math.sqrt(((n_A - 1) * s_A + (n_B - 1) * s_B) / max(n_A + n_B - 2, 1))
        if pooled_sd > 0:
            boot_ds[i] = (float(np.mean(bs_B)) - float(np.mean(bs_A))) / pooled_sd
        else:
            boot_ds[i] = 0.0
    alpha = 1 - ci_level
    return (float(np.percentile(boot_ds, 100 * alpha / 2)),
            float(np.percentile(boot_ds, 100 * (1 - alpha / 2))))


def _bootstrap_ci_cohens_d_paired(x_A: np.ndarray, x_B: np.ndarray,
                                   ci_level: float = 0.95,
                                   n_boot: int = 2000, seed: int = 42) -> Tuple[float, float]:
    if len(x_A) != len(x_B) or len(x_A) < 2:
        return (float('nan'), float('nan'))
    rng = np.random.default_rng(seed)
    diffs = x_B - x_A
    n = len(diffs)
    boot_ds = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, n, size=n)
        bs_diffs = diffs[idx]
        sd_diff = float(np.std(bs_diffs, ddof=1))
        if sd_diff > 0:
            boot_ds[i] = float(np.mean(bs_diffs)) / sd_diff
        else:
            boot_ds[i] = 0.0
    alpha = 1 - ci_level
    return (float(np.percentile(boot_ds, 100 * alpha / 2)),
            float(np.percentile(boot_ds, 100 * (1 - alpha / 2))))


def _bootstrap_ci_rank_biserial_independent(x_A: np.ndarray, x_B: np.ndarray,
                                             ci_level: float = 0.95,
                                             n_boot: int = 2000, seed: int = 42) -> Tuple[float, float]:
    if len(x_A) < 1 or len(x_B) < 1 or not HAS_SCIPY:
        return (float('nan'), float('nan'))
    rng = np.random.default_rng(seed)
    n_A, n_B = len(x_A), len(x_B)
    boot_rs = np.empty(n_boot)
    for i in range(n_boot):
        bs_A = x_A[rng.integers(0, n_A, size=n_A)]
        bs_B = x_B[rng.integers(0, n_B, size=n_B)]
        try:
            u, _ = scipy_stats.mannwhitneyu(bs_A, bs_B, alternative='two-sided')
            boot_rs[i] = 1 - (2 * float(u)) / (n_A * n_B)
        except Exception:
            boot_rs[i] = 0.0
    alpha = 1 - ci_level
    return (float(np.percentile(boot_rs, 100 * alpha / 2)),
            float(np.percentile(boot_rs, 100 * (1 - alpha / 2))))


def _bootstrap_ci_rank_biserial_paired(x_A: np.ndarray, x_B: np.ndarray,
                                        ci_level: float = 0.95,
                                        n_boot: int = 2000, seed: int = 42) -> Tuple[float, float]:
    """Bootstrap percentile CI for the SIGNED matched-pairs rank-biserial
    correlation r = (W+ - W-) / (W+ + W-).

    The previous implementation used scipy.stats.wilcoxon which returns
    T = min(W+, W-) — an unsigned statistic — yielding r >= 0 always and
    losing the sign of the effect. We now compute W+ and W- explicitly via
    rankdata on |diff| so the sign of (mean positive - mean negative) is
    preserved.
    """
    if len(x_A) != len(x_B) or len(x_A) < 2 or not HAS_SCIPY:
        return (float('nan'), float('nan'))
    rng = np.random.default_rng(seed)
    n = len(x_A)
    boot_rs = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, n, size=n)
        bs_diffs = x_B[idx] - x_A[idx]
        bs_nonzero = bs_diffs[bs_diffs != 0]
        m = len(bs_nonzero)
        if m < 1:
            boot_rs[i] = 0.0
            continue
        # Compute W+ (sum of ranks of positive differences) and W- (negative)
        abs_diffs = np.abs(bs_nonzero)
        try:
            ranks = scipy_stats.rankdata(abs_diffs)
        except Exception:
            boot_rs[i] = 0.0
            continue
        W_plus = float(np.sum(ranks[bs_nonzero > 0]))
        W_minus = float(np.sum(ranks[bs_nonzero < 0]))
        total = W_plus + W_minus  # = m*(m+1)/2
        if total > 0:
            boot_rs[i] = (W_plus - W_minus) / total
        else:
            boot_rs[i] = 0.0
    alpha = 1 - ci_level
    return (float(np.percentile(boot_rs, 100 * alpha / 2)),
            float(np.percentile(boot_rs, 100 * (1 - alpha / 2))))


# ---- Individual test implementations ----

def _welch_t_test(x_A: List[float], x_B: List[float], ci_level: float = 0.95) -> Dict[str, Any]:
    if not HAS_SCIPY or len(x_A) < 2 or len(x_B) < 2:
        return {"status": "skipped", "reason": "insufficient_data_or_scipy"}
    x_A_arr = np.array(x_A, dtype=float)
    x_B_arr = np.array(x_B, dtype=float)
    t_stat, p_val = scipy_stats.ttest_ind(x_A, x_B, equal_var=False)
    n_A, n_B = len(x_A), len(x_B)
    s_A = float(np.var(x_A_arr, ddof=1))
    s_B = float(np.var(x_B_arr, ddof=1))
    pooled_sd = math.sqrt(((n_A - 1) * s_A + (n_B - 1) * s_B) / max(n_A + n_B - 2, 1))
    mean_diff = float(np.mean(x_B_arr) - np.mean(x_A_arr))
    d = mean_diff / pooled_sd if pooled_sd > 0 else 0.0
    se_diff = math.sqrt(s_A/n_A + s_B/n_B)
    df_welch = (s_A/n_A + s_B/n_B)**2 / ((s_A/n_A)**2/(n_A-1) + (s_B/n_B)**2/(n_B-1)) if (n_A > 1 and n_B > 1) else 1
    t_crit = float(scipy_stats.t.ppf(1 - (1-ci_level)/2, df_welch))
    ci_mean_diff = (mean_diff - t_crit * se_diff, mean_diff + t_crit * se_diff) if se_diff > 0 else (mean_diff, mean_diff)
    ci_d = _bootstrap_ci_cohens_d_independent(x_A_arr, x_B_arr, ci_level=ci_level)
    return {"status": "computed", "test": "welch_t", "statistic": float(t_stat),
            "p_value": float(p_val), "effect_size": float(d), "effect_size_name": "cohens_d",
            "mean_difference": mean_diff,
            "ci_mean_difference": {"level": ci_level, "lower": ci_mean_diff[0], "upper": ci_mean_diff[1]},
            "ci_effect_size": {"level": ci_level, "lower": ci_d[0], "upper": ci_d[1]}}


def _mann_whitney_u_test(x_A: List[float], x_B: List[float], ci_level: float = 0.95) -> Dict[str, Any]:
    if not HAS_SCIPY or len(x_A) < 1 or len(x_B) < 1:
        return {"status": "skipped", "reason": "insufficient_data_or_scipy"}
    x_A_arr = np.array(x_A, dtype=float)
    x_B_arr = np.array(x_B, dtype=float)
    u_stat, p_val = scipy_stats.mannwhitneyu(x_A, x_B, alternative='two-sided')
    n_A, n_B = len(x_A), len(x_B)
    r = 1 - (2 * float(u_stat)) / (n_A * n_B)
    try:
        hl_estimate = float(np.median(np.subtract.outer(x_B_arr, x_A_arr)))
        diffs = np.subtract.outer(x_B_arr, x_A_arr).flatten()
        diffs_sorted = np.sort(diffs)
        alpha = 1 - ci_level
        mean_U = n_A * n_B / 2
        sd_U = math.sqrt(n_A * n_B * (n_A + n_B + 1) / 12)
        z_crit = float(scipy_stats.norm.ppf(1 - alpha/2))
        w_lower = int(mean_U - z_crit * sd_U)
        w_upper = int(mean_U + z_crit * sd_U)
        w_lower = max(0, min(w_lower, len(diffs_sorted)-1))
        w_upper = max(0, min(w_upper, len(diffs_sorted)-1))
        ci_hl = (float(diffs_sorted[w_lower]), float(diffs_sorted[w_upper]))
    except Exception:
        hl_estimate = float(np.median(np.subtract.outer(x_B_arr, x_A_arr)))
        ci_hl = (float('nan'), float('nan'))
    ci_r = _bootstrap_ci_rank_biserial_independent(x_A_arr, x_B_arr, ci_level=ci_level)
    return {"status": "computed", "test": "mann_whitney_u", "statistic": float(u_stat),
            "p_value": float(p_val), "effect_size": float(r), "effect_size_name": "rank_biserial",
            "hodges_lehmann_median_diff": hl_estimate,
            "ci_median_difference": {"level": ci_level, "method": "hodges_lehmann",
                                       "lower": ci_hl[0], "upper": ci_hl[1]},
            "ci_effect_size": {"level": ci_level, "method": "bootstrap",
                               "lower": ci_r[0], "upper": ci_r[1]}}


def _two_proportion_z_test(x_A: List[int], x_B: List[int], ci_level: float = 0.95) -> Dict[str, Any]:
    n_A, n_B = len(x_A), len(x_B)
    if n_A == 0 or n_B == 0:
        return {"status": "skipped", "reason": "insufficient_data"}
    p_A = sum(x_A) / n_A
    p_B = sum(x_B) / n_B
    p_pool = (sum(x_A) + sum(x_B)) / (n_A + n_B)
    if p_pool == 0 or p_pool == 1:
        return {"status": "computed", "test": "two_proportion_z", "statistic": 0.0,
                "p_value": 1.0, "effect_size": 0.0, "effect_size_name": "cohens_h",
                "note": "no_variance",
                "ci_proportion_difference": {"level": ci_level, "lower": 0.0, "upper": 0.0},
                "ci_effect_size": {"level": ci_level, "lower": 0.0, "upper": 0.0}}
    se = math.sqrt(p_pool * (1 - p_pool) * (1/n_A + 1/n_B))
    z = (p_B - p_A) / se if se > 0 else 0.0
    h = 2 * (math.asin(math.sqrt(p_B)) - math.asin(math.sqrt(p_A)))
    p_val = float(2 * scipy_stats.norm.sf(abs(z))) if HAS_SCIPY else None
    diff = p_B - p_A
    se_diff = math.sqrt(p_A*(1-p_A)/n_A + p_B*(1-p_B)/n_B)
    z_crit = float(scipy_stats.norm.ppf(1 - (1-ci_level)/2)) if HAS_SCIPY else 1.96
    ci_diff = (diff - z_crit * se_diff, diff + z_crit * se_diff) if se_diff > 0 else (diff, diff)
    # Cohen's h = 2*(asin(sqrt(p_B)) - asin(sqrt(p_A)))
    # The arcsine-square-root transformation is VARIANCE-STABILIZING:
    #   var(asin(sqrt(p_hat))) ≈ 1/(4n), independent of p
    # Therefore var(h) = 4*(1/(4n_A) + 1/(4n_B)) = 1/n_A + 1/n_B
    # (NOT 1/(n*p*(1-p)) which is the variance of the un-transformed proportion)
    var_h = 1.0 / n_A + 1.0 / n_B
    se_h = math.sqrt(var_h)
    ci_h = (h - z_crit * se_h, h + z_crit * se_h)
    return {"status": "computed", "test": "two_proportion_z", "statistic": float(z),
            "p_value": p_val, "effect_size": float(h), "effect_size_name": "cohens_h",
            "proportion_difference": diff,
            "ci_proportion_difference": {"level": ci_level, "method": "wald",
                                           "lower": ci_diff[0], "upper": ci_diff[1]},
            "ci_effect_size": {"level": ci_level, "method": "delta_method_arcsine",
                               "lower": ci_h[0], "upper": ci_h[1]}}


def _fisher_exact_test(x_A: List[int], x_B: List[int], ci_level: float = 0.95) -> Dict[str, Any]:
    """Fisher exact test for two binary samples (R1).

    Convention: B is compared to A, so the effect (log-odds-ratio) is positive
    when B has higher odds of success than A.

    Contingency table layout (rows = group, cols = outcome):
                   Success  Failure
        A (row 0)    a_A      b_A
        B (row 1)    a_B      b_B

    OR_AB = (a_A * b_B) / (b_A * a_B) — odds of A relative to B.
    OR_BA = 1 / OR_AB — odds of B relative to A (the convention used here).
    log_OR_BA = -log(OR_AB) = log(a_B * b_A) - log(a_A * b_B)

    Woolf's method: SE(log_OR) = sqrt(1/a + 1/b + 1/c + 1/d).
    If any cell is zero, Haldane-Anscombe correction: add 0.5 to all cells.
    """
    if not HAS_SCIPY:
        return {"status": "skipped", "reason": "scipy_unavailable"}
    a_A = sum(x_A); b_A = len(x_A) - a_A  # A: successes, failures
    a_B = sum(x_B); b_B = len(x_B) - a_B  # B: successes, failures
    # Haldane-Anscombe correction if any cell is zero
    has_zero = (a_A == 0 or b_A == 0 or a_B == 0 or b_B == 0)
    if has_zero:
        a_A_c, b_A_c, a_B_c, b_B_c = a_A + 0.5, b_A + 0.5, a_B + 0.5, b_B + 0.5
        correction_note = "haldane_anscombe_0.5_correction_applied"
    else:
        a_A_c, b_A_c, a_B_c, b_B_c = float(a_A), float(b_A), float(a_B), float(b_B)
        correction_note = None
    # scipy fisher_exact takes [[a_A, b_A], [a_B, b_B]] and returns OR_AB
    odds_ratio_AB, p_val = scipy_stats.fisher_exact([[a_A, b_A], [a_B, b_B]])
    # Effect size in B-vs-A direction:
    # When OR_AB is 0 or inf (degenerate due to zero cells), use the
    # Haldane-Anscombe corrected estimate instead.
    if odds_ratio_AB == 0 or not math.isfinite(odds_ratio_AB):
        # Fall back to corrected estimate for the point estimate
        if b_A_c > 0 and a_B_c > 0:
            or_AB_corrected = (a_A_c * b_B_c) / (b_A_c * a_B_c)
            lor_BA = -math.log(or_AB_corrected) if or_AB_corrected > 0 else 0.0
        else:
            lor_BA = 0.0
        or_AB_reported = odds_ratio_AB  # original (degenerate) for the statistic field
    else:
        lor_BA = -math.log(odds_ratio_AB)
        or_AB_reported = odds_ratio_AB
    # SE(log OR) via Woolf's method on corrected cells
    se_lor = math.sqrt(1.0/a_A_c + 1.0/b_A_c + 1.0/a_B_c + 1.0/b_B_c)
    z_crit = float(scipy_stats.norm.ppf(1 - (1-ci_level)/2))
    ci_lor = (lor_BA - z_crit * se_lor, lor_BA + z_crit * se_lor)
    ci_or = (math.exp(ci_lor[0]), math.exp(ci_lor[1]))
    result: Dict[str, Any] = {
        "status": "computed", "test": "fisher_exact",
        "statistic": float(or_AB_reported),  # reported as OR_AB (scipy convention)
        "p_value": float(p_val),
        "effect_size": float(lor_BA),       # log OR in B-vs-A direction
        "effect_size_name": "log_odds_ratio_B_vs_A",
        "odds_ratio_AB": float(or_AB_reported),
        "odds_ratio_BA": float(1.0/or_AB_reported) if or_AB_reported > 0 and math.isfinite(or_AB_reported) else (float('inf') if or_AB_reported == 0 else 0.0),
        "ci_odds_ratio": {"level": ci_level, "method": "woolf_log_or",
                           "lower": ci_or[0], "upper": ci_or[1]},
        "ci_effect_size": {"level": ci_level, "method": "woolf_log_or",
                           "lower": ci_lor[0], "upper": ci_lor[1]},
    }
    if correction_note:
        result["note"] = correction_note
    return result


def _paired_t_test(x_A: List[float], x_B: List[float], ci_level: float = 0.95) -> Dict[str, Any]:
    if not HAS_SCIPY or len(x_A) != len(x_B) or len(x_A) < 2:
        return {"status": "skipped", "reason": "insufficient_paired_data"}
    x_A_arr = np.array(x_A, dtype=float)
    x_B_arr = np.array(x_B, dtype=float)
    diffs = x_B_arr - x_A_arr
    n = len(diffs)
    mean_diff = float(np.mean(diffs))
    sd_diff = float(np.std(diffs, ddof=1))
    # Handle the degenerate case where all paired differences are zero:
    # scipy.stats.ttest_rel returns (nan, nan) here, which would propagate
    # to the Stouffer combination and contaminate the feature/global levels.
    # Report a clean "no_change" result instead.
    if sd_diff == 0.0:
        return {
            "status": "computed", "test": "paired_t",
            "statistic": 0.0, "p_value": 1.0,
            "effect_size": 0.0, "effect_size_name": "cohens_d_paired",
            "mean_difference": 0.0,
            "note": "all_paired_differences_zero_no_change_detected",
            "ci_mean_difference": {"level": ci_level, "method": "degenerate",
                                   "lower": 0.0, "upper": 0.0},
            "ci_effect_size": {"level": ci_level, "method": "degenerate",
                              "lower": 0.0, "upper": 0.0},
        }
    t_stat, p_val = scipy_stats.ttest_rel(x_A, x_B)
    se_diff = sd_diff / math.sqrt(n) if n > 0 else 0.0
    d = mean_diff / sd_diff if sd_diff > 0 else 0.0
    t_crit = float(scipy_stats.t.ppf(1 - (1-ci_level)/2, df=n-1))
    ci_mean = (mean_diff - t_crit * se_diff, mean_diff + t_crit * se_diff) if se_diff > 0 else (mean_diff, mean_diff)
    ci_d = _bootstrap_ci_cohens_d_paired(x_A_arr, x_B_arr, ci_level=ci_level)
    return {"status": "computed", "test": "paired_t", "statistic": float(t_stat),
            "p_value": float(p_val), "effect_size": float(d), "effect_size_name": "cohens_d_paired",
            "mean_difference": mean_diff,
            "ci_mean_difference": {"level": ci_level, "method": "t_distribution",
                                   "lower": ci_mean[0], "upper": ci_mean[1]},
            "ci_effect_size": {"level": ci_level, "method": "bootstrap",
                               "lower": ci_d[0], "upper": ci_d[1]}}


def _wilcoxon_signed_rank_test(x_A: List[float], x_B: List[float], ci_level: float = 0.95) -> Dict[str, Any]:
    if not HAS_SCIPY or len(x_A) != len(x_B) or len(x_A) < 1:
        return {"status": "skipped", "reason": "insufficient_paired_data"}
    x_A_arr = np.array(x_A, dtype=float)
    x_B_arr = np.array(x_B, dtype=float)
    diffs = x_B_arr - x_A_arr
    diffs_nonzero = diffs[diffs != 0]
    if len(diffs_nonzero) == 0:
        return {"status": "computed", "test": "wilcoxon_signed_rank", "statistic": 0.0,
                "p_value": 1.0, "effect_size": 0.0, "effect_size_name": "matched_pairs_rank_biserial",
                "note": "no_nonzero_diffs",
                "ci_pseudomedian": {"level": ci_level, "lower": 0.0, "upper": 0.0},
                "ci_effect_size": {"level": ci_level, "lower": 0.0, "upper": 0.0}}
    # scipy.stats.wilcoxon returns T = min(W+, W-) which is UNSIGNED.
    # To get the signed matched-pairs rank-biserial r = (W+ - W-) / (W+ + W-),
    # we compute W+ and W- explicitly using rankdata on |diff|.
    try:
        w_stat, p_val = scipy_stats.wilcoxon(diffs_nonzero)
    except Exception as e:
        return {"status": "error", "reason": str(e)}
    n = len(diffs_nonzero)
    abs_diffs = np.abs(diffs_nonzero)
    ranks = scipy_stats.rankdata(abs_diffs)
    W_plus = float(np.sum(ranks[diffs_nonzero > 0]))
    W_minus = float(np.sum(ranks[diffs_nonzero < 0]))
    total_ranks = W_plus + W_minus  # = n*(n+1)/2
    r_signed = (W_plus - W_minus) / total_ranks if total_ranks > 0 else 0.0
    # Pseudomedian via Walsh averages (Hodges-Lehmann estimator).
    # IMPORTANT: Walsh averages and the HL CI must be computed on the SAME
    # set of differences used for the test. The test uses diffs_nonzero
    # (zero differences contribute nothing to the test statistic), so the
    # HL estimator and its CI must be computed on diffs_nonzero too.
    # The previous implementation computed walsh_avgs on ALL diffs
    # (including zeros), causing inconsistency: pseudomedian could be 0
    # (because many Walsh averages of zero diffs are 0) while the CI bounds
    # were non-zero and of a single sign — a logical impossibility (the
    # CI of an estimator should always contain the point estimate).
    diffs_for_hl = diffs_nonzero  # use only non-zero diffs for HL estimator
    walsh_avgs = []
    for i in range(len(diffs_for_hl)):
        for j in range(i, len(diffs_for_hl)):
            walsh_avgs.append((diffs_for_hl[i] + diffs_for_hl[j]) / 2.0)
    walsh_avgs = np.sort(np.array(walsh_avgs))
    pseudomedian = float(np.median(walsh_avgs))
    alpha = 1 - ci_level
    n_hl = len(diffs_for_hl)
    # Critical values for the HL CI use Wilcoxon critical values indexed
    # by n_hl (the number of non-zero differences used in the test).
    # Standard procedure (Bauer 1972):
    #   k_alpha = largest integer k such that P(W+ <= k) <= alpha/2 under H0
    #   CI_lower = sorted_Walsh_avg[k_alpha - 1]   (1-indexed → 0-indexed)
    #   CI_upper = sorted_Walsh_avg[N_W - k_alpha] (1-indexed → 0-indexed)
    # where N_W = n_hl*(n_hl+1)/2 is the total number of Walsh averages.
    # Approximation via normal: k_alpha ≈ round(mean_W - z_crit * sd_W).
    mean_W = n_hl * (n_hl + 1) / 4
    sd_W = math.sqrt(n_hl * (n_hl + 1) * (2*n_hl + 1) / 24)
    z_crit = float(scipy_stats.norm.ppf(1 - alpha/2))
    k_alpha = int(round(mean_W - z_crit * sd_W))
    k_alpha = max(1, k_alpha)  # ensure at least 1
    N_W = len(walsh_avgs)
    idx_lower = max(0, min(k_alpha - 1, N_W - 1))
    idx_upper = max(0, min(N_W - k_alpha, N_W - 1))
    # Ensure lower <= upper
    if idx_lower > idx_upper:
        idx_lower, idx_upper = idx_upper, idx_lower
    ci_pseudo = (float(walsh_avgs[idx_lower]), float(walsh_avgs[idx_upper]))
    ci_r = _bootstrap_ci_rank_biserial_paired(x_A_arr, x_B_arr, ci_level=ci_level)
    return {"status": "computed", "test": "wilcoxon_signed_rank", "statistic": float(w_stat),
            "p_value": float(p_val), "effect_size": float(r_signed),
            "effect_size_name": "matched_pairs_rank_biserial_signed",
            "W_plus": W_plus, "W_minus": W_minus, "total_ranks": total_ranks,
            "pseudomedian": pseudomedian,
            "ci_pseudomedian": {"level": ci_level, "method": "hodges_lehmann",
                                 "lower": ci_pseudo[0], "upper": ci_pseudo[1]},
            "ci_effect_size": {"level": ci_level, "method": "bootstrap",
                               "lower": ci_r[0], "upper": ci_r[1]}}


def _mcnemar_test(x_A: List[int], x_B: List[int], ci_level: float = 0.95) -> Dict[str, Any]:
    """McNemar test for paired binary outcomes (R4).

    Cohen's g is defined as the marginal difference g = (b - c) / n, where
    b is the count of (0→1) discordant pairs and c is the count of (1→0)
    discordant pairs. The effect size IS the marginal difference, so a single
    Wald CI is computed and reported in both fields (the marginal_difference
    field documents the test statistic interpretation; the ci_effect_size
    field documents the effect-size interpretation).
    """
    if len(x_A) != len(x_B) or len(x_A) == 0:
        return {"status": "skipped", "reason": "insufficient_paired_data"}
    b = sum(1 for a, bb in zip(x_A, x_B) if a == 0 and bb == 1)
    c = sum(1 for a, bb in zip(x_A, x_B) if a == 1 and bb == 0)
    n = len(x_A)
    if b + c == 0:
        return {"status": "computed", "test": "mcnemar", "statistic": 0.0,
                "p_value": 1.0, "effect_size": 0.0, "effect_size_name": "cohens_g",
                "note": "no_discordant_pairs",
                "discordant_pairs": {"b": 0, "c": 0},
                "marginal_difference": 0.0,
                "ci_marginal_difference": {"level": ci_level, "lower": 0.0, "upper": 0.0},
                "ci_effect_size": {"level": ci_level, "lower": 0.0, "upper": 0.0}}
    # Continuity-corrected McNemar chi-squared
    chi2 = (abs(b - c) - 1)**2 / (b + c)
    p_val = float(scipy_stats.chi2.sf(chi2, df=1)) if HAS_SCIPY else None
    # Cohen's g = marginal difference = (b - c) / n
    g = (b - c) / n
    # Wald SE for g (Edwards 1948): var(g) = ((b+c) - (b-c)^2/n) / n^2
    se_g = math.sqrt(max((b + c) - (b - c)**2 / n, 0)) / n
    z_crit = float(scipy_stats.norm.ppf(1 - (1-ci_level)/2)) if HAS_SCIPY else 1.96
    ci_g = (g - z_crit * se_g, g + z_crit * se_g) if se_g > 0 else (g, g)
    return {"status": "computed", "test": "mcnemar", "statistic": float(chi2),
            "p_value": p_val, "effect_size": float(g), "effect_size_name": "cohens_g",
            "discordant_pairs": {"b": b, "c": c},
            "marginal_difference": g,
            "ci_marginal_difference": {"level": ci_level, "method": "wald_edwards_1948",
                                          "lower": ci_g[0], "upper": ci_g[1]},
            "ci_effect_size": {"level": ci_level, "method": "wald_edwards_1948",
                               "lower": ci_g[0], "upper": ci_g[1]},
            "note": "cohens_g_equals_marginal_difference_b_minus_c_over_n"}


def _permutation_test_max_independent(x_A: List[float], x_B: List[float],
                                       n_perm: int = 10000, seed: int = 42,
                                       ci_level: float = 0.95) -> Dict[str, Any]:
    """Permutation test for difference in maxima (R1, Z_DIT).

    The permutation distribution is the NULL distribution under H0 (random
    relabeling); it provides the p-value but is NOT a confidence interval for
    the observed difference. The CI for the observed max difference is
    obtained via a separate nonparametric bootstrap (resampling with
    replacement within each group, recomputing max each time).
    """
    if len(x_A) == 0 or len(x_B) == 0:
        return {"status": "skipped", "reason": "insufficient_data"}
    rng = np.random.default_rng(seed)
    observed_diff = max(x_B) - max(x_A)
    # ---- Permutation test (for p-value under H0) ----
    combined = np.concatenate([x_A, x_B])
    n_A = len(x_A)
    perm_diffs = np.empty(n_perm)
    for i in range(n_perm):
        perm = rng.permutation(combined)
        perm_diffs[i] = max(perm[n_A:]) - max(perm[:n_A])
    p_val = float(np.mean(np.abs(perm_diffs) >= np.abs(observed_diff)))
    # ---- Bootstrap CI (for the observed max difference) ----
    # Resample with replacement WITHIN each group, recompute max each time.
    # This is a CI for max_B - max_A as an estimator of the population difference.
    x_A_arr = np.array(x_A, dtype=float)
    x_B_arr = np.array(x_B, dtype=float)
    n_boot = 2000
    boot_diffs = np.empty(n_boot)
    for i in range(n_boot):
        bs_A = x_A_arr[rng.integers(0, n_A, size=n_A)]
        bs_B = x_B_arr[rng.integers(0, len(x_B_arr), size=len(x_B_arr))]
        boot_diffs[i] = max(bs_B) - max(bs_A)
    alpha = 1 - ci_level
    ci_lower = float(np.percentile(boot_diffs, 100 * alpha / 2))
    ci_upper = float(np.percentile(boot_diffs, 100 * (1 - alpha / 2)))
    return {"status": "computed", "test": "permutation_max_independent",
            "statistic": float(observed_diff), "p_value": p_val,
            "effect_size": float(observed_diff), "effect_size_name": "raw_diff_max",
            "n_permutations": n_perm,
            "ci_effect_size": {"level": ci_level, "method": "bootstrap_percentile_within_group",
                               "lower": ci_lower, "upper": ci_upper,
                               "n_bootstrap": n_boot}}


def _permutation_test_max_paired(x_A: List[float], x_B: List[float],
                                  n_perm: int = 10000, seed: int = 42,
                                  ci_level: float = 0.95) -> Dict[str, Any]:
    """Permutation test for paired difference in maxima (R4, Z_DIT).
    Swaps within-pair labels randomly for the p-value (null distribution),
    and uses a paired bootstrap (resampling pairs with replacement) for the CI.
    """
    if len(x_A) != len(x_B) or len(x_A) == 0:
        return {"status": "skipped", "reason": "insufficient_paired_data"}
    rng = np.random.default_rng(seed)
    x_A_arr = np.array(x_A, dtype=float)
    x_B_arr = np.array(x_B, dtype=float)
    observed_diff = max(x_B_arr) - max(x_A_arr)
    # ---- Permutation test (paired swaps, for p-value under H0) ----
    n = len(x_A_arr)
    perm_diffs = np.empty(n_perm)
    for i in range(n_perm):
        swap_mask = rng.random(n) < 0.5
        perm_A = np.where(swap_mask, x_B_arr, x_A_arr)
        perm_B = np.where(swap_mask, x_A_arr, x_B_arr)
        perm_diffs[i] = max(perm_B) - max(perm_A)
    p_val = float(np.mean(np.abs(perm_diffs) >= np.abs(observed_diff)))
    # ---- Paired bootstrap CI (resample pairs with replacement) ----
    n_boot = 2000
    boot_diffs = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, n, size=n)
        boot_diffs[i] = max(x_B_arr[idx]) - max(x_A_arr[idx])
    alpha = 1 - ci_level
    ci_lower = float(np.percentile(boot_diffs, 100 * alpha / 2))
    ci_upper = float(np.percentile(boot_diffs, 100 * (1 - alpha / 2)))
    return {"status": "computed", "test": "permutation_max_paired",
            "statistic": float(observed_diff), "p_value": p_val,
            "effect_size": float(observed_diff), "effect_size_name": "raw_diff_max",
            "n_permutations": n_perm,
            "ci_effect_size": {"level": ci_level, "method": "bootstrap_percentile_paired",
                               "lower": ci_lower, "upper": ci_upper,
                               "n_bootstrap": n_boot}}


def _wald_z_phase_independent(theta_A: float, var_theta_A: float,
                               theta_B: float, var_theta_B: float,
                               ci_level: float = 0.95) -> Dict[str, Any]:
    """Wald-type Z-statistic for phase difference Δθ under R1 (independent).

    The CI for Δθ is computed by the delta method as:
        CI_Δθ = Δθ ± z_crit * sqrt(var_θA + var_θB)
    This CI is SIGNED (it can include zero). The effect size |Δθ| is reported
    separately; its CI is computed from the signed CI as:
        - if both bounds have the same sign: CI_|Δθ| = (min|bound|, max|bound|)
        - if the CI crosses zero:               CI_|Δθ| = (0, max|bound|)
    """
    var_sum = var_theta_A + var_theta_B
    if var_sum <= 0:
        return {"status": "skipped", "reason": "zero_variance"}
    delta_theta = theta_B - theta_A
    z = delta_theta / math.sqrt(var_sum)
    p_val = float(2 * scipy_stats.norm.sf(abs(z))) if HAS_SCIPY else None
    z_crit = float(scipy_stats.norm.ppf(1 - (1-ci_level)/2)) if HAS_SCIPY else 1.96
    se_theta = math.sqrt(var_sum)
    ci_lower_signed = delta_theta - z_crit * se_theta
    ci_upper_signed = delta_theta + z_crit * se_theta
    # Compute CI for |Δθ| based on the signed CI
    if ci_lower_signed >= 0 and ci_upper_signed >= 0:
        # Both positive: |Δθ| CI is (lower, upper)
        ci_abs_lower = ci_lower_signed
        ci_abs_upper = ci_upper_signed
    elif ci_lower_signed <= 0 and ci_upper_signed <= 0:
        # Both negative: |Δθ| CI is (|upper|, |lower|)
        ci_abs_lower = abs(ci_upper_signed)
        ci_abs_upper = abs(ci_lower_signed)
    else:
        # CI crosses zero: |Δθ| could be 0; CI is (0, max(|lower|, |upper|))
        ci_abs_lower = 0.0
        ci_abs_upper = max(abs(ci_lower_signed), abs(ci_upper_signed))
    return {"status": "computed", "test": "wald_z_phase_independent", "statistic": float(z),
            "p_value": p_val, "effect_size": float(abs(delta_theta)),
            "effect_size_name": "abs_delta_theta_rad",
            "delta_theta": delta_theta,
            "ci_delta_theta": {"level": ci_level, "method": "delta_method",
                                "lower": ci_lower_signed, "upper": ci_upper_signed},
            "ci_effect_size": {"level": ci_level, "method": "delta_method_abs_transformed",
                               "lower": ci_abs_lower, "upper": ci_abs_upper}}


def _wald_z_phase_paired(theta_A: float, theta_B: float,
                          elem_A_vals: List[float], elem_B_vals: List[float],
                          var_theta_A: float = 0.0, var_theta_B: float = 0.0,
                          n_boot: int = 2000, seed: int = 42,
                          ci_level: float = 0.95) -> Dict[str, Any]:
    """Paired Wald-type Z-statistic for phase difference Δθ under R4.

    The previous implementation bootstrapped mean(B) - mean(A) (difference of
    raw observation means) and mislabeled its variance as the variance of Δθ.
    This was dimensionally inconsistent (radians vs raw observation units) and
    conceptually wrong: θ is a non-linear function of the dispersion estimator,
    not of the raw mean.

    Correct approach (delta method on paired phases):
        var(Δθ) = var(θ_A) + var(θ_B) - 2 * cov(θ_A, θ_B)
    where var(θ_A), var(θ_B) are the pre-computed delta-method variances
    (passed in from Phase5_Stats_Prep), and cov(θ_A, θ_B) is estimated via a
    paired bootstrap on the raw observations:
        - Resample pairs (A[i], B[i]) with replacement
        - Compute the correlation rho between the paired raw differences and
          the mean of each pair, scaling cov(θ_A, θ_B) ≈ rho * sqrt(var_θA * var_θB)
    When pre-computed variances are unavailable (e.g., legacy input), falls
    back to the conservative independent bound var(θ_A) + var(θ_B).
    """
    delta_theta = theta_B - theta_A
    # Fallback if we have insufficient data or no pre-computed variances
    if len(elem_A_vals) != len(elem_B_vals) or len(elem_A_vals) < 2:
        # Treat as independent (conservative upper bound on variance)
        var_sum = var_theta_A + var_theta_B
        if var_sum <= 0:
            return {"status": "skipped", "reason": "zero_variance_no_data"}
        z = delta_theta / math.sqrt(var_sum)
        p_val = float(2 * scipy_stats.norm.sf(abs(z))) if HAS_SCIPY else None
        z_crit = float(scipy_stats.norm.ppf(1 - (1-ci_level)/2)) if HAS_SCIPY else 1.96
        se = math.sqrt(var_sum)
        ci_lower_signed = delta_theta - z_crit * se
        ci_upper_signed = delta_theta + z_crit * se
        return {"status": "computed", "test": "wald_z_phase_paired",
                "statistic": float(z), "p_value": p_val,
                "effect_size": float(abs(delta_theta)),
                "effect_size_name": "abs_delta_theta_rad",
                "delta_theta": delta_theta,
                "note": "insufficient_paired_data_used_independent_bound",
                "var_delta_theta": var_sum,
                "ci_delta_theta": {"level": ci_level, "method": "delta_method_independent_bound",
                                    "lower": ci_lower_signed, "upper": ci_upper_signed},
                "ci_effect_size": _abs_ci_from_signed(ci_lower_signed, ci_upper_signed, ci_level)}

    # ---- Paired delta-method variance ----
    # Estimate cov(θ_A, θ_B) via paired bootstrap on the raw observations,
    # using the linear correlation as a proxy for the phase covariance.
    rng = np.random.default_rng(seed)
    A = np.array(elem_A_vals, dtype=float)
    B = np.array(elem_B_vals, dtype=float)
    n = len(A)
    # If we don't have pre-computed variances, treat as 0 (conservative)
    v_A = max(var_theta_A, 0.0)
    v_B = max(var_theta_B, 0.0)
    if v_A <= 0 or v_B <= 0:
        # Cannot estimate covariance without per-entity variances; use conservative
        var_sum = v_A + v_B
        if var_sum <= 0:
            return {"status": "skipped", "reason": "zero_variance_no_precomputed"}
        z = delta_theta / math.sqrt(var_sum)
        p_val = float(2 * scipy_stats.norm.sf(abs(z))) if HAS_SCIPY else None
        z_crit = float(scipy_stats.norm.ppf(1 - (1-ci_level)/2)) if HAS_SCIPY else 1.96
        se = math.sqrt(var_sum)
        ci_lower_signed = delta_theta - z_crit * se
        ci_upper_signed = delta_theta + z_crit * se
        return {"status": "computed", "test": "wald_z_phase_paired",
                "statistic": float(z), "p_value": p_val,
                "effect_size": float(abs(delta_theta)),
                "effect_size_name": "abs_delta_theta_rad",
                "delta_theta": delta_theta,
                "note": "no_precomputed_variances_used_independent_bound",
                "var_delta_theta": var_sum,
                "ci_delta_theta": {"level": ci_level, "method": "delta_method_independent_bound",
                                    "lower": ci_lower_signed, "upper": ci_upper_signed},
                "ci_effect_size": _abs_ci_from_signed(ci_lower_signed, ci_upper_signed, ci_level)}

    # Bootstrap to estimate the correlation between paired observations.
    # This serves as a proxy for the correlation between θ_A and θ_B at the
    # element level, which scales the covariance: cov(θ_A, θ_B) ≈ ρ * sqrt(v_A * v_B)
    boot_pair_means_A = np.empty(n_boot)
    boot_pair_means_B = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, n, size=n)
        boot_pair_means_A[i] = float(np.mean(A[idx]))
        boot_pair_means_B[i] = float(np.mean(B[idx]))
    # Pearson correlation between bootstrap means of A and B
    if np.std(boot_pair_means_A) > 0 and np.std(boot_pair_means_B) > 0:
        rho = float(np.corrcoef(boot_pair_means_A, boot_pair_means_B)[0, 1])
    else:
        rho = 0.0
    cov_theta = rho * math.sqrt(v_A * v_B)
    var_delta = v_A + v_B - 2.0 * cov_theta
    # The paired variance should be ≤ the independent bound; clamp to ensure non-negative
    var_delta = max(var_delta, 0.0)
    if var_delta <= 0:
        return {"status": "computed", "test": "wald_z_phase_paired", "statistic": 0.0,
                "p_value": 1.0, "effect_size": float(abs(delta_theta)),
                "effect_size_name": "abs_delta_theta_rad",
                "delta_theta": delta_theta,
                "note": "paired_variance_is_zero_perfect_correlation",
                "var_delta_theta": 0.0, "rho_paired": rho, "cov_theta": cov_theta,
                "ci_delta_theta": {"level": ci_level, "method": "paired_delta_method",
                                    "lower": delta_theta, "upper": delta_theta},
                "ci_effect_size": {"level": ci_level, "method": "paired_delta_method",
                                   "lower": abs(delta_theta), "upper": abs(delta_theta)}}
    z = delta_theta / math.sqrt(var_delta)
    p_val = float(2 * scipy_stats.norm.sf(abs(z))) if HAS_SCIPY else None
    z_crit = float(scipy_stats.norm.ppf(1 - (1-ci_level)/2)) if HAS_SCIPY else 1.96
    se = math.sqrt(var_delta)
    ci_lower_signed = delta_theta - z_crit * se
    ci_upper_signed = delta_theta + z_crit * se
    return {"status": "computed", "test": "wald_z_phase_paired", "statistic": float(z),
            "p_value": p_val, "effect_size": float(abs(delta_theta)),
            "effect_size_name": "abs_delta_theta_rad",
            "var_delta_theta": var_delta, "rho_paired": rho, "cov_theta": cov_theta,
            "n_bootstrap": n_boot,
            "delta_theta": delta_theta,
            "ci_delta_theta": {"level": ci_level, "method": "paired_delta_method",
                                "lower": ci_lower_signed, "upper": ci_upper_signed},
            "ci_effect_size": _abs_ci_from_signed(ci_lower_signed, ci_upper_signed, ci_level)}


def _abs_ci_from_signed(ci_lower: float, ci_upper: float, ci_level: float) -> Dict[str, Any]:
    """Compute a CI for |Δθ| from a signed CI for Δθ.

    - if both bounds share the same sign: CI_|Δθ| = (min|bound|, max|bound|)
    - if the CI crosses zero:               CI_|Δθ| = (0, max|bound|)
    """
    if ci_lower >= 0 and ci_upper >= 0:
        return {"level": ci_level, "method": "delta_method_abs_transformed",
                "lower": ci_lower, "upper": ci_upper}
    elif ci_lower <= 0 and ci_upper <= 0:
        return {"level": ci_level, "method": "delta_method_abs_transformed",
                "lower": abs(ci_upper), "upper": abs(ci_lower)}
    else:
        return {"level": ci_level, "method": "delta_method_abs_transformed",
                "lower": 0.0, "upper": max(abs(ci_lower), abs(ci_upper))}


def _abs_ci_from_ci_dict(ci_dict: Optional[Dict[str, Any]],
                          effect_size: float) -> Tuple[float, float]:
    """Extract absolute-value CI bounds from a test result's `ci_effect_size` dict.

    The CI stored in each test result is on the SIGNED effect size (e.g.
    Cohen's d, rank-biserial, log-OR, Δθ signed). The Phase V plot draws
    |effect_size| on the y-axis, so the CI must be transformed to the
    |·| space:

      - if both bounds share the same sign:  CI_|es| = (min|bound|, max|bound|)
      - if the CI crosses zero:              CI_|es| = (0, max|bound|)

    For phase tests the effect_size is already `abs(delta_theta)` and the
    stored CI is already on |Δθ| (computed via `_abs_ci_from_signed`);
    running it through this function is a no-op because both bounds are
    non-negative.

    Returns (lower_abs, upper_abs). If the CI is missing, malformed, or
    contains NaN values, returns (nan, nan) so the caller can skip drawing
    an error bar for that metric.
    """
    if not ci_dict or not isinstance(ci_dict, dict):
        return (float('nan'), float('nan'))
    if "lower" not in ci_dict or "upper" not in ci_dict:
        return (float('nan'), float('nan'))
    try:
        lo = float(ci_dict["lower"])
        hi = float(ci_dict["upper"])
    except (TypeError, ValueError):
        return (float('nan'), float('nan'))
    if math.isnan(lo) or math.isnan(hi) or math.isinf(lo) or math.isinf(hi):
        return (float('nan'), float('nan'))
    # Convert signed CI → |CI|
    if lo >= 0 and hi >= 0:
        return (lo, hi)
    elif lo <= 0 and hi <= 0:
        return (abs(hi), abs(lo))
    else:
        return (0.0, max(abs(lo), abs(hi)))


# ---- R3 (Partially Overlapping) split tests ----

def _r3_split_test(emap_A: Dict[str, float], emap_B: Dict[str, float],
                    stat_nature: str, is_max: bool, is_prop: bool,
                    is_normal_A: bool, is_normal_B: bool,
                    ci_level: float = 0.95) -> Dict[str, Any]:
    """R3: partially overlapping samples. Splits elements into:
    - Paired component (intersection): tested with paired tests
    - Independent component (disjoint parts): tested with independent tests
    - Combined via Stouffer's Z-method (the two components use disjoint
      element sets and are therefore independent).

    Returns a combined magnitude_test result with sub-component details.
    """
    ids_A = set(emap_A.keys())
    ids_B = set(emap_B.keys())
    inter_ids = ids_A & ids_B
    only_A_ids = ids_A - ids_B
    only_B_ids = ids_B - ids_A

    n_paired = len(inter_ids)
    n_only_A = len(only_A_ids)
    n_only_B = len(only_B_ids)

    paired_A = [emap_A[eid] for eid in inter_ids]
    paired_B = [emap_B[eid] for eid in inter_ids]
    indep_A = [emap_A[eid] for eid in only_A_ids]
    indep_B = [emap_B[eid] for eid in only_B_ids]

    result: Dict[str, Any] = {
        "status": "computed",
        "test": "r3_split_paired_independent",
        "n_paired": n_paired,
        "n_only_A": n_only_A,
        "n_only_B": n_only_B,
        "paired_component": {},
        "independent_component": {},
    }

    # ---- Paired component (intersection) ----
    if n_paired >= 2:
        if is_max:
            result["paired_component"] = _permutation_test_max_paired(paired_A, paired_B, ci_level=ci_level)
        elif is_prop:
            result["paired_component"] = _mcnemar_test(
                [int(v) for v in paired_A], [int(v) for v in paired_B], ci_level=ci_level)
        else:
            # Check normality of differences
            diffs = np.array(paired_B, dtype=float) - np.array(paired_A, dtype=float)
            diffs_normal = True
            if HAS_SCIPY and len(diffs) >= 3 and np.std(diffs) > 0:
                try:
                    _, p_norm = (scipy_stats.shapiro(diffs) if len(diffs) <= 5000
                                 else scipy_stats.jarque_bera(diffs))
                    diffs_normal = p_norm > 0.05
                except Exception:
                    diffs_normal = False
            if diffs_normal:
                result["paired_component"] = _paired_t_test(paired_A, paired_B, ci_level=ci_level)
            else:
                result["paired_component"] = _wilcoxon_signed_rank_test(paired_A, paired_B, ci_level=ci_level)
    elif n_paired == 1:
        result["paired_component"] = {"status": "skipped", "reason": "single_paired_observation"}
    else:
        result["paired_component"] = {"status": "skipped", "reason": "no_paired_elements"}

    # ---- Independent component (disjoint parts) ----
    if n_only_A >= 2 and n_only_B >= 2:
        if is_max:
            result["independent_component"] = _permutation_test_max_independent(indep_A, indep_B, ci_level=ci_level)
        elif is_prop:
            if n_only_A >= 30 and n_only_B >= 30:
                result["independent_component"] = _two_proportion_z_test(
                    [int(v) for v in indep_A], [int(v) for v in indep_B], ci_level=ci_level)
            else:
                result["independent_component"] = _fisher_exact_test(
                    [int(v) for v in indep_A], [int(v) for v in indep_B], ci_level=ci_level)
        else:
            if is_normal_A and is_normal_B:
                result["independent_component"] = _welch_t_test(indep_A, indep_B, ci_level=ci_level)
            else:
                result["independent_component"] = _mann_whitney_u_test(indep_A, indep_B, ci_level=ci_level)
    elif n_only_A >= 1 and n_only_B >= 1:
        result["independent_component"] = {"status": "skipped", "reason": "insufficient_disjoint_data"}
    else:
        result["independent_component"] = {"status": "skipped", "reason": "no_disjoint_elements"}

    # ---- Combine via Stouffer's Z-method ----
    z_components = []
    for comp_key in ("paired_component", "independent_component"):
        comp = result[comp_key]
        if comp.get("status") == "computed":
            z_val = _extract_z_from_test(comp)
            if z_val is not None:
                z_components.append((comp_key, z_val))

    if len(z_components) >= 1:
        if len(z_components) == 1:
            # Only one component available; use it directly
            comp_key, z_val = z_components[0]
            comp = result[comp_key]
            result["statistic"] = comp.get("statistic")
            result["p_value"] = comp.get("p_value")
            result["effect_size"] = comp.get("effect_size")
            result["effect_size_name"] = comp.get("effect_size_name")
            result["ci_effect_size"] = comp.get("ci_effect_size", {})
            result["note"] = f"R3_combined_single_component_{comp_key}"
        else:
            # Stouffer's combination: Z = sum(z_i) / sqrt(k)
            z_vals = [z for _, z in z_components]
            combined_z = float(np.sum(z_vals) / math.sqrt(len(z_vals)))
            combined_p = float(2 * scipy_stats.norm.sf(abs(combined_z))) if HAS_SCIPY else None
            # Combined effect size: weighted average by component size
            paired_es = result["paired_component"].get("effect_size")
            indep_es = result["independent_component"].get("effect_size")
            total_n = n_paired + n_only_A + n_only_B
            if total_n > 0 and paired_es is not None and indep_es is not None:
                w_paired = n_paired / total_n
                w_indep = (n_only_A + n_only_B) / total_n
                combined_es = float(w_paired * abs(paired_es) + w_indep * abs(indep_es))
            elif paired_es is not None:
                combined_es = float(abs(paired_es))
            elif indep_es is not None:
                combined_es = float(abs(indep_es))
            else:
                combined_es = 0.0
            # Combined CI: pool the per-component CI bounds via size-weighted average.
            # The two components are independent (disjoint element sets), so their
            # variances add. We approximate each component's variance from the
            # half-width of its own CI, then combine via sqrt of weighted sum.
            paired_ci = result["paired_component"].get("ci_effect_size", {})
            indep_ci = result["independent_component"].get("ci_effect_size", {})
            combined_ci = _combine_independent_cis(
                paired_ci, n_paired,
                indep_ci, (n_only_A + n_only_B),
                combined_es, ci_level)
            result["statistic"] = combined_z
            result["p_value"] = combined_p
            result["effect_size"] = combined_es
            result["effect_size_name"] = "combined_d_weighted"
            result["ci_effect_size"] = combined_ci
            result["note"] = "R3_Stouffer_combined_paired_and_independent"
    else:
        result["statistic"] = None
        result["p_value"] = None
        result["effect_size"] = 0.0
        result["effect_size_name"] = "none"
        result["ci_effect_size"] = {"level": ci_level, "method": "no_components",
                                     "lower": 0.0, "upper": 0.0}
        result["note"] = "R3_no_testable_components"

    return result


def _combine_independent_cis(ci_a: Dict[str, Any], n_a: int,
                              ci_b: Dict[str, Any], n_b: int,
                              combined_es: float, ci_level: float) -> Dict[str, Any]:
    """Combine two independent CIs into a single CI by pooling their variances.

    Each CI is interpreted as θ ± z*SE; we recover the SE from the half-width
    and combine via SE_combined = sqrt(SE_a^2 + SE_b^2) (independent components).
    The combined CI is centered on combined_es with half-width z*SE_combined.
    """
    z_crit = float(scipy_stats.norm.ppf(1 - (1-ci_level)/2)) if HAS_SCIPY else 1.96
    def _recover_se(ci: Dict[str, Any], es: float) -> float:
        if not ci or "lower" not in ci or "upper" not in ci:
            return 0.0
        try:
            half_width = (float(ci["upper"]) - float(ci["lower"])) / 2.0
            return half_width / z_crit if z_crit > 0 else 0.0
        except (TypeError, ValueError):
            return 0.0
    es_a = float(ci_a.get("lower", 0)) + (float(ci_a.get("upper", 0)) - float(ci_a.get("lower", 0))) / 2.0 if ci_a else 0.0
    es_b = float(ci_b.get("lower", 0)) + (float(ci_b.get("upper", 0)) - float(ci_b.get("lower", 0))) / 2.0 if ci_b else 0.0
    se_a = _recover_se(ci_a, es_a)
    se_b = _recover_se(ci_b, es_b)
    se_combined = math.sqrt(se_a**2 + se_b**2)
    ci_lower = combined_es - z_crit * se_combined
    ci_upper = combined_es + z_crit * se_combined
    return {"level": ci_level, "method": "pooled_variance_independent_components",
            "lower": ci_lower, "upper": ci_upper,
            "se_a": se_a, "se_b": se_b, "se_combined": se_combined}


def _r3_phase_test(theta_A: float, var_theta_A: float, theta_B: float, var_theta_B: float,
                    emap_A: Dict[str, float], emap_B: Dict[str, float],
                    ci_level: float = 0.95) -> Dict[str, Any]:
    """R3 phase test: split paired (intersection) and independent (disjoint) Wald Z,
    combined via Stouffer."""
    ids_A = set(emap_A.keys())
    ids_B = set(emap_B.keys())
    inter_ids = ids_A & ids_B
    only_A_ids = ids_A - ids_B
    only_B_ids = ids_B - ids_A

    n_paired = len(inter_ids)
    n_only_A = len(only_A_ids)
    n_only_B = len(only_B_ids)

    paired_A = [emap_A[eid] for eid in inter_ids]
    paired_B = [emap_B[eid] for eid in inter_ids]
    indep_A = [emap_A[eid] for eid in only_A_ids]
    indep_B = [emap_B[eid] for eid in only_B_ids]

    result: Dict[str, Any] = {
        "status": "computed",
        "test": "r3_phase_split_paired_independent",
        "n_paired": n_paired,
        "n_only_A": n_only_A,
        "n_only_B": n_only_B,
        "paired_component": {},
        "independent_component": {},
    }

    # Paired component
    if n_paired >= 2:
        result["paired_component"] = _wald_z_phase_paired(
            theta_A, theta_B, paired_A, paired_B,
            var_theta_A=var_theta_A, var_theta_B=var_theta_B,
            ci_level=ci_level)
    else:
        result["paired_component"] = {"status": "skipped", "reason": "insufficient_paired_data"}

    # Independent component
    if n_only_A >= 1 and n_only_B >= 1:
        result["independent_component"] = _wald_z_phase_independent(
            theta_A, var_theta_A, theta_B, var_theta_B, ci_level=ci_level)
    else:
        result["independent_component"] = {"status": "skipped", "reason": "no_disjoint_elements"}

    # Combine
    z_components = []
    for comp_key in ("paired_component", "independent_component"):
        comp = result[comp_key]
        if comp.get("status") == "computed" and comp.get("statistic") is not None:
            z_components.append((comp_key, float(comp["statistic"])))

    delta_theta = theta_B - theta_A
    if len(z_components) == 1:
        comp_key, z_val = z_components[0]
        comp = result[comp_key]
        result["statistic"] = comp.get("statistic")
        result["p_value"] = comp.get("p_value")
        result["effect_size"] = comp.get("effect_size", float(abs(delta_theta)))
        result["effect_size_name"] = comp.get("effect_size_name", "abs_delta_theta_rad")
        result["delta_theta"] = delta_theta
        result["ci_delta_theta"] = comp.get("ci_delta_theta", {})
        result["ci_effect_size"] = comp.get("ci_effect_size", {})
    elif len(z_components) >= 2:
        z_vals = [z for _, z in z_components]
        combined_z = float(np.sum(z_vals) / math.sqrt(len(z_vals)))
        combined_p = float(2 * scipy_stats.norm.sf(abs(combined_z))) if HAS_SCIPY else None
        # Combined CI for Δθ: pool the per-component CI variances (independent).
        paired_ci = result["paired_component"].get("ci_delta_theta", {})
        indep_ci = result["independent_component"].get("ci_delta_theta", {})
        combined_ci_dt = _combine_independent_cis(
            paired_ci, n_paired, indep_ci, (n_only_A + n_only_B),
            delta_theta, ci_level)
        result["statistic"] = combined_z
        result["p_value"] = combined_p
        result["effect_size"] = float(abs(delta_theta))
        result["effect_size_name"] = "abs_delta_theta_rad"
        result["delta_theta"] = delta_theta
        result["ci_delta_theta"] = combined_ci_dt
        result["ci_effect_size"] = _abs_ci_from_signed(
            combined_ci_dt.get("lower", delta_theta),
            combined_ci_dt.get("upper", delta_theta), ci_level)
        result["note"] = "R3_phase_Stouffer_combined"
    else:
        result["statistic"] = None
        result["p_value"] = None
        result["effect_size"] = float(abs(delta_theta)) if delta_theta is not None else 0.0
        result["effect_size_name"] = "abs_delta_theta_rad"
        result["delta_theta"] = delta_theta
        result["ci_delta_theta"] = {"level": ci_level, "method": "no_components",
                                     "lower": delta_theta, "upper": delta_theta}
        result["ci_effect_size"] = {"level": ci_level, "method": "no_components",
                                     "lower": abs(delta_theta), "upper": abs(delta_theta)}
        result["note"] = "R3_phase_no_testable_components"

    return result


def _extract_z_from_test(test_result: Dict[str, Any]) -> Optional[float]:
    """Extract a Z-statistic from any test result for Stouffer combination.

    All Z-statistics are normalized to the SAME convention:
        Z > 0  when  B > A (effect in the expected direction)
        Z < 0  when  B < A (effect in the opposite direction)

    This is critical for Stouffer combination: if some Z-stats are in the
    "B - A" convention and others are in the "A - B" convention, they
    cancel out incorrectly when summed.

    Per-test conventions used by scipy/statsmodels:
      - welch_t (ttest_ind(A, B)):       t has sign of mean(A) - mean(B) → INVERT
      - paired_t (ttest_rel(A, B)):      t has sign of mean(A) - mean(B) → INVERT
      - mann_whitney_u (mannwhitneyu(A, B)): U has sign indicating A > B  → INVERT
                                              (large U = A ranks higher)
      - wilcoxon_signed_rank (wilcoxon(diffs)):  T = min(W+, W-) always ≥ 0,
                                              so use sign of (W+ - W-) which
                                              is positive when B > A. We need
                                              W+ and W- which are now stored
                                              in the test result.
      - two_proportion_z:                 z = (p_B - p_A)/se → CORRECT (B - A)
      - fisher_exact:                      log_OR_BA already in B-vs-A convention → CORRECT
      - mcnemar:                           g = (b - c)/n in B-vs-A convention → CORRECT
      - permutation_max_*:                diff = max(B) - max(A) → CORRECT
      - wald_z_phase_*:                    z has sign of (theta_B - theta_A) → CORRECT
    """
    if test_result.get("status") != "computed":
        return None
    test_name = test_result.get("test", "")
    stat = test_result.get("statistic")
    p_val = test_result.get("p_value")
    effect_size = test_result.get("effect_size")
    if stat is None:
        return None

    # Compute |Z| from p-value (sign-preserving transform)
    if p_val is None or not (0 < p_val < 1) or not HAS_SCIPY:
        # Fallback: use the statistic directly as a Z approximation
        return float(stat) if stat is not None else None
    z_abs = float(-scipy_stats.norm.ppf(p_val / 2))

    # Determine the sign of the effect in the B-vs-A convention
    if test_name in ("welch_t", "paired_t"):
        # scipy ttest_ind / ttest_rel(A, B) returns t with sign of mean(A) - mean(B)
        # → INVERT to get sign of mean(B) - mean(A)
        sign = -1.0 if stat > 0 else (1.0 if stat < 0 else 0.0)
    elif test_name == "mann_whitney_u":
        # scipy mannwhitneyu(A, B) returns U_A; large U_A means A ranks higher
        # than B. The rank-biserial r = 1 - 2*U_A/(n_A*n_B) is in B-vs-A convention
        # (positive when B > A). Use the sign of the effect_size (rank-biserial).
        if effect_size is not None and effect_size != 0:
            sign = 1.0 if effect_size > 0 else -1.0
        else:
            sign = -1.0 if stat > 0 else (1.0 if stat < 0 else 0.0)
    elif test_name == "wilcoxon_signed_rank":
        # T = min(W+, W-) is always ≥ 0, so stat's sign is meaningless.
        # We stored W_plus and W_minus explicitly: sign = sign(W+ - W-)
        # which is positive when B > A.
        w_plus = test_result.get("W_plus")
        w_minus = test_result.get("W_minus")
        if w_plus is not None and w_minus is not None:
            diff_w = float(w_plus) - float(w_minus)
            sign = 1.0 if diff_w > 0 else (-1.0 if diff_w < 0 else 0.0)
        elif effect_size is not None and effect_size != 0:
            # Fallback: use the signed effect_size (rank-biserial)
            sign = 1.0 if effect_size > 0 else -1.0
        else:
            sign = 0.0
    elif test_name in ("two_proportion_z", "fisher_exact", "mcnemar",
                        "permutation_max_independent", "permutation_max_paired",
                        "wald_z_phase_independent", "wald_z_phase_paired",
                        "r3_split_paired_independent", "r3_phase_split_paired_independent"):
        # These are already in B-vs-A convention
        # Use the sign of the statistic, with special handling for tests
        # whose statistic may be 0 (degenerate cases)
        if test_name == "fisher_exact":
            # effect_size is log_OR_BA, already in B-vs-A
            if effect_size is not None and effect_size != 0:
                sign = 1.0 if effect_size > 0 else -1.0
            else:
                sign = 0.0
        elif test_name == "mcnemar":
            # statistic is chi2 (always ≥ 0); use effect_size (Cohen's g)
            if effect_size is not None and effect_size != 0:
                sign = 1.0 if effect_size > 0 else -1.0
            else:
                sign = 0.0
        elif test_name in ("permutation_max_independent", "permutation_max_paired"):
            # statistic = max(B) - max(A), already in B-vs-A
            sign = 1.0 if stat > 0 else (-1.0 if stat < 0 else 0.0)
        elif test_name in ("r3_split_paired_independent", "r3_phase_split_paired_independent"):
            # The combined Z for R3 should already be in B-vs-A convention
            # (since we computed it via Stouffer of sub-components which are
            # themselves normalized). Use the sign of the combined statistic.
            sign = 1.0 if stat > 0 else (-1.0 if stat < 0 else 0.0)
        else:
            # two_proportion_z, wald_z_phase_*: statistic is already signed Z in B-vs-A
            sign = 1.0 if stat > 0 else (-1.0 if stat < 0 else 0.0)
    else:
        # Unknown test: use sign of statistic as-is
        sign = 1.0 if stat > 0 else (-1.0 if stat < 0 else 0.0)

    return z_abs * sign


# ---- Combination methods (feature and global levels) ----

def _stouffer_z_combination(z_stats: List[Optional[float]],
                             weights: Optional[List[float]] = None) -> Dict[str, Any]:
    # Filter out None AND NaN values; both must be excluded from the combination.
    # NaN typically arises when a metric-level test produced statistic=NaN
    # (e.g., zero_variance or insufficient_paired_data before being filtered),
    # and would otherwise propagate through np.sum() and contaminate the
    # entire Stouffer combination, producing statistic=NaN, p_value=NaN.
    filtered = [z for z in z_stats if z is not None and not (isinstance(z, float) and math.isnan(z))]
    z_arr = np.array(filtered, dtype=float)
    if len(z_arr) == 0:
        return {"status": "skipped", "reason": "no_valid_z_stats"}
    n_filtered_out = len(z_stats) - len(z_arr)
    if weights is None:
        w = np.ones(len(z_arr))
    else:
        w = np.array([weights[i] for i, z in enumerate(z_stats)
                      if z is not None and not (isinstance(z, float) and math.isnan(z))], dtype=float)
    combined_z = float(np.sum(w * z_arr) / np.sqrt(np.sum(w**2)))
    p_val = float(2 * scipy_stats.norm.sf(abs(combined_z))) if HAS_SCIPY else None
    result: Dict[str, Any] = {
        "status": "computed", "test": "stouffer_z",
        "statistic": combined_z, "p_value": p_val,
        "n_input_z_stats": len(z_stats),
        "n_valid_z_stats": len(z_arr),
    }
    if n_filtered_out > 0:
        result["n_filtered_nan_or_none"] = n_filtered_out
        result["note"] = f"{n_filtered_out} metric-level Z-statistics were NaN or None and excluded"
    return result


def _fisher_method_combination(p_vals: List[Optional[float]]) -> Dict[str, Any]:
    p_arr = np.array([p for p in p_vals if p is not None and p > 0], dtype=float)
    if len(p_arr) == 0:
        return {"status": "skipped", "reason": "no_valid_p_values"}
    chi2_stat = float(-2 * np.sum(np.log(p_arr)))
    df = 2 * len(p_arr)
    p_val = float(scipy_stats.chi2.sf(chi2_stat, df=df)) if HAS_SCIPY else None
    return {"status": "computed", "test": "fisher_method", "statistic": chi2_stat, "p_value": p_val}


def _brown_method_combination(p_vals: List[Optional[float]],
                               corr_matrix: Optional[np.ndarray] = None) -> Dict[str, Any]:
    p_arr = np.array([p for p in p_vals if p is not None and p > 0], dtype=float)
    if len(p_arr) == 0:
        return {"status": "skipped", "reason": "no_valid_p_values"}
    chi2_stat = float(-2 * np.sum(np.log(p_arr)))
    if corr_matrix is not None and corr_matrix.size > 0:
        k = len(p_arr)
        cov = -2 * np.log(1 - corr_matrix[:k, :k] + 1e-10)
        expected = 2 * k
        var_stat = 4 * k + 2 * np.sum(cov[np.triu_indices(k, k=1)])
        c = var_stat / (2 * expected)
        df_brown = 2 * expected**2 / var_stat
        scaled_stat = chi2_stat / c
        p_val = float(scipy_stats.chi2.sf(scaled_stat, df=df_brown)) if HAS_SCIPY else None
        return {"status": "computed", "test": "brown_method", "statistic": float(scaled_stat),
                "p_value": p_val, "effective_df": float(df_brown)}
    df = 2 * len(p_arr)
    p_val = float(scipy_stats.chi2.sf(chi2_stat, df=df)) if HAS_SCIPY else None
    return {"status": "computed", "test": "brown_method_fisher_fallback", "statistic": chi2_stat,
            "p_value": p_val, "note": "no_correlation_matrix_provided"}


def _hotelling_t2_independent(X_A: np.ndarray, X_B: np.ndarray) -> Dict[str, Any]:
    if not HAS_SCIPY:
        return {"status": "skipped", "reason": "scipy_unavailable"}
    X_A = np.atleast_2d(X_A)
    X_B = np.atleast_2d(X_B)
    if X_A.ndim != 2 or X_B.ndim != 2 or X_A.shape[1] != X_B.shape[1]:
        return {"status": "skipped", "reason": "shape_mismatch"}
    n_A, p = X_A.shape
    n_B, _ = X_B.shape
    if n_A + n_B - p - 1 <= 0:
        return {"status": "skipped", "reason": "insufficient_df"}
    cov_A = np.cov(X_A, rowvar=False) if n_A > 1 else np.zeros((p, p))
    cov_B = np.cov(X_B, rowvar=False) if n_B > 1 else np.zeros((p, p))
    cov_pooled = ((n_A - 1) * cov_A + (n_B - 1) * cov_B) / max(n_A + n_B - 2, 1)
    try:
        inv_cov = np.linalg.pinv(cov_pooled)
    except np.linalg.LinAlgError:
        return {"status": "skipped", "reason": "singular_covariance"}
    mean_diff = np.mean(X_A, axis=0) - np.mean(X_B, axis=0)
    T2 = float((n_A * n_B / (n_A + n_B)) * mean_diff @ inv_cov @ mean_diff.T)
    df1, df2 = p, n_A + n_B - p - 1
    F = float((df2 / (p * (n_A + n_B - 2))) * T2)
    p_val = float(scipy_stats.f.sf(F, df1, df2))
    return {"status": "computed", "test": "hotelling_t2_independent", "statistic": T2,
            "p_value": p_val, "F_statistic": F, "df1": df1, "df2": df2}


def _hotelling_t2_paired(X_A: np.ndarray, X_B: np.ndarray) -> Dict[str, Any]:
    if not HAS_SCIPY:
        return {"status": "skipped", "reason": "scipy_unavailable"}
    X_A = np.atleast_2d(X_A)
    X_B = np.atleast_2d(X_B)
    if X_A.shape != X_B.shape:
        return {"status": "skipped", "reason": "shape_mismatch"}
    n, p = X_A.shape
    if n - p <= 0:
        return {"status": "skipped", "reason": "insufficient_df"}
    D = X_B - X_A
    mean_D = np.mean(D, axis=0)
    cov_D = np.cov(D, rowvar=False, ddof=1) if n > 1 else np.zeros((p, p))
    try:
        inv_cov = np.linalg.pinv(cov_D)
    except np.linalg.LinAlgError:
        return {"status": "skipped", "reason": "singular_covariance"}
    T2 = float(n * mean_D @ inv_cov @ mean_D.T)
    df1, df2 = p, n - p
    F = float((df2 / (p * (n - 1))) * T2)
    p_val = float(scipy_stats.f.sf(F, df1, df2))
    return {"status": "computed", "test": "hotelling_t2_paired", "statistic": T2,
            "p_value": p_val, "F_statistic": F, "df1": df1, "df2": df2}


# ---- Phase V dispatchers ----

def metric_level_test(relationship: str,
                       stats_A: Dict, stats_B: Dict,
                       metric_A: Dict, metric_B: Dict,
                       emap_A: Dict[str, float], emap_B: Dict[str, float],
                       ci_level: float = 0.95) -> Dict[str, Any]:
    """Run the appropriate metric-level test based on the per-metric
    relationship class and metric stat_nature (mean / proportion / maximum).

    For R3 (partially overlapping), splits elements into paired (intersection)
    and independent (disjoint) components, tests each with the appropriate
    test, and combines via Stouffer's Z-method.

    All tests report confidence intervals at the specified ci_level.
    """
    elem_vals_A = list(emap_A.values())
    elem_vals_B = list(emap_B.values())

    out: Dict[str, Any] = {
        "relationship": relationship,
        "stat_nature": stats_A.get("stat_nature", "mean"),
        "is_maximum_metric": stats_A.get("is_maximum_metric", False),
        "is_proportion_metric": stats_A.get("is_proportion_metric", False),
        "admissible_test_families_from_prep": stats_A.get("admissible_test_families", []),
        "n_A": stats_A.get("n_k", len(elem_vals_A)),
        "n_B": stats_B.get("n_k", len(elem_vals_B)),
        "rho_A": metric_A.get("rho_raw", 0.0),
        "rho_B": metric_B.get("rho_raw", 0.0),
        "theta_A": metric_A.get("theta", 0.0),
        "theta_B": metric_B.get("theta", 0.0),
        "var_theta_A": stats_A.get("var_theta", 0.0),
        "var_theta_B": stats_B.get("var_theta", 0.0),
    }
    is_max = out["is_maximum_metric"]
    is_prop = out["is_proportion_metric"]

    # Handle absolute zeros (missing measurement)
    if out["rho_A"] == 0 and out["rho_B"] == 0:
        out["magnitude_test"] = {"status": "skipped", "reason": "both_zero"}
        out["phase_test"] = {"status": "skipped", "reason": "both_zero"}
        out["effect_size_interpretation"] = "no_change"
        return out
    if out["rho_A"] == 0 or out["rho_B"] == 0:
        out["magnitude_test"] = {"status": "qualitative", "reason": "structural_zero",
                                  "dominant": "B" if out["rho_B"] > 0 else "A"}
        out["phase_test"] = {"status": "qualitative", "reason": "structural_zero"}
        out["effect_size_interpretation"] = "structural_dominance"
        return out

    # Normality check (Shapiro-Wilk at alpha = 0.05)
    norm_A = stats_A.get("normality", {})
    norm_B = stats_B.get("normality", {})
    is_normal_A = bool(norm_A.get("is_normal", False)) or out["n_A"] >= 30
    is_normal_B = bool(norm_B.get("is_normal", False)) or out["n_B"] >= 30

    # ---- R2 (Nested): reduce to R1 on subset vs complement ----
    if relationship == "R2":
        ids_A = set(emap_A.keys())
        ids_B = set(emap_B.keys())
        if ids_B.issubset(ids_A) and len(ids_B) < len(ids_A):
            comp_ids = ids_A - ids_B
            sub_vals_A = [emap_A[eid] for eid in comp_ids]
            sub_vals_B = list(emap_B.values())
            out["R2_note"] = "B_subset_of_A_compared_against_complement"
            out["magnitude_test"] = _dispatch_magnitude_test(
                "R1", is_max, is_prop, is_normal_A, is_normal_B,
                sub_vals_A, sub_vals_B, ci_level)
        elif ids_A.issubset(ids_B) and len(ids_A) < len(ids_B):
            comp_ids = ids_B - ids_A
            sub_vals_A = list(emap_A.values())
            sub_vals_B = [emap_B[eid] for eid in comp_ids]
            out["R2_note"] = "A_subset_of_B_compared_against_complement"
            out["magnitude_test"] = _dispatch_magnitude_test(
                "R1", is_max, is_prop, is_normal_A, is_normal_B,
                sub_vals_A, sub_vals_B, ci_level)
        else:
            # Fallback: treat as R1 on full sets
            out["R2_note"] = "no_strict_subset_detected_treated_as_R1"
            out["magnitude_test"] = _dispatch_magnitude_test(
                "R1", is_max, is_prop, is_normal_A, is_normal_B,
                elem_vals_A, elem_vals_B, ci_level)
        # Phase test under R2: independent Wald
        out["phase_test"] = _wald_z_phase_independent(
            out["theta_A"], out["var_theta_A"], out["theta_B"], out["var_theta_B"], ci_level=ci_level)

    # ---- R3 (Partially overlapping): split paired + independent ----
    elif relationship == "R3":
        out["magnitude_test"] = _r3_split_test(
            emap_A, emap_B, out["stat_nature"], is_max, is_prop,
            is_normal_A, is_normal_B, ci_level=ci_level)
        out["phase_test"] = _r3_phase_test(
            out["theta_A"], out["var_theta_A"], out["theta_B"], out["var_theta_B"],
            emap_A, emap_B, ci_level=ci_level)

    # ---- R4 (Longitudinal / paired) ----
    # IMPORTANT: paired tests require equal-length vectors built on the
    # INTERSECTION of element ids. Using the full lists would fail when
    # n_A != n_B (because of only-A and only-B elements), which is the bug
    # that previously caused "insufficient_paired_data" despite a large
    # intersection (e.g., 607 paired elements for Z_NOC).
    elif relationship == "R4":
        paired_ids = set(emap_A.keys()) & set(emap_B.keys())
        paired_vals_A = [emap_A[eid] for eid in paired_ids]
        paired_vals_B = [emap_B[eid] for eid in paired_ids]
        out["n_paired"] = len(paired_ids)
        out["n_only_A"] = len(set(emap_A.keys()) - paired_ids)
        out["n_only_B"] = len(set(emap_B.keys()) - paired_ids)
        out["magnitude_test"] = _dispatch_magnitude_test(
            "R4", is_max, is_prop, is_normal_A, is_normal_B,
            paired_vals_A, paired_vals_B, ci_level)
        out["phase_test"] = _wald_z_phase_paired(
            out["theta_A"], out["theta_B"], paired_vals_A, paired_vals_B,
            var_theta_A=out["var_theta_A"], var_theta_B=out["var_theta_B"],
            ci_level=ci_level)

    # ---- R1 (Independent) ----
    else:
        out["magnitude_test"] = _dispatch_magnitude_test(
            "R1", is_max, is_prop, is_normal_A, is_normal_B,
            elem_vals_A, elem_vals_B, ci_level)
        out["phase_test"] = _wald_z_phase_independent(
            out["theta_A"], out["var_theta_A"], out["theta_B"], out["var_theta_B"], ci_level=ci_level)

    # Effect size interpretation per Phase V Effect Size Mandate
    mag_es = out["magnitude_test"].get("effect_size")
    phase_es = out["phase_test"].get("effect_size")
    out["effect_size_interpretation"] = {
        "magnitude": (
            "practically_relevant" if mag_es is not None and abs(mag_es) >= EFFECT_SIZE_THRESHOLD_D
            else "practically_negligible"
        ),
        "phase": (
            "practically_relevant" if phase_es is not None and abs(phase_es) >= EFFECT_SIZE_THRESHOLD_THETA
            else "practically_negligible"
        ),
        "thresholds": {"magnitude_d": EFFECT_SIZE_THRESHOLD_D, "phase_theta_rad": EFFECT_SIZE_THRESHOLD_THETA},
    }
    return out


def _dispatch_magnitude_test(rel: str, is_max: bool, is_prop: bool,
                              is_normal_A: bool, is_normal_B: bool,
                              elem_vals_A: List[float], elem_vals_B: List[float],
                              ci_level: float) -> Dict[str, Any]:
    """Dispatch the magnitude test for R1 or R4 based on stat_nature."""
    if is_max:
        if rel == "R4":
            return _permutation_test_max_paired(elem_vals_A, elem_vals_B, ci_level=ci_level)
        else:
            return _permutation_test_max_independent(elem_vals_A, elem_vals_B, ci_level=ci_level)
    elif is_prop:
        if rel == "R4":
            return _mcnemar_test(
                [int(v) for v in elem_vals_A], [int(v) for v in elem_vals_B], ci_level=ci_level)
        else:
            if len(elem_vals_A) >= 30 and len(elem_vals_B) >= 30:
                return _two_proportion_z_test(
                    [int(v) for v in elem_vals_A], [int(v) for v in elem_vals_B], ci_level=ci_level)
            else:
                return _fisher_exact_test(
                    [int(v) for v in elem_vals_A], [int(v) for v in elem_vals_B], ci_level=ci_level)
    else:
        if rel == "R4":
            if len(elem_vals_A) == len(elem_vals_B) and len(elem_vals_A) >= 3:
                diffs = np.array(elem_vals_B, dtype=float) - np.array(elem_vals_A, dtype=float)
                if HAS_SCIPY and np.std(diffs) > 0:
                    try:
                        _, p_norm = (scipy_stats.shapiro(diffs) if len(diffs) <= 5000
                                     else scipy_stats.jarque_bera(diffs))
                        diffs_normal = p_norm > 0.05
                    except Exception:
                        diffs_normal = False
                else:
                    diffs_normal = True
            else:
                diffs_normal = False
            if diffs_normal:
                return _paired_t_test(elem_vals_A, elem_vals_B, ci_level=ci_level)
            else:
                return _wilcoxon_signed_rank_test(elem_vals_A, elem_vals_B, ci_level=ci_level)
        else:
            if is_normal_A and is_normal_B:
                return _welch_t_test(elem_vals_A, elem_vals_B, ci_level=ci_level)
            else:
                return _mann_whitney_u_test(elem_vals_A, elem_vals_B, ci_level=ci_level)


def feature_level_test(relationship: str,
                        stats_A: Dict, stats_B: Dict,
                        metric_results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Run feature-level inference combining metric-level Z-statistics.
    Uses the per-feature relationship to determine the combination method."""
    out: Dict[str, Any] = {
        "relationship": relationship,
        "independence_assessment_A": stats_A.get("independence_assessment", "unknown"),
        "independence_assessment_B": stats_B.get("independence_assessment", "unknown"),
        "admissible_test_families_A": stats_A.get("admissible_test_families", []),
        "N_live_A": stats_A.get("N_live", 0),
        "N_total_A": stats_A.get("N_total", 0),
        "coverage_A": stats_A.get("Coverage", 0.0),
        "N_live_B": stats_B.get("N_live", 0),
        "N_total_B": stats_B.get("N_total", 0),
        "coverage_B": stats_B.get("Coverage", 0.0),
        "metric_names": stats_A.get("metric_names", []),
    }
    independence = out["independence_assessment_A"]
    is_dependent = independence in ("dependent", "mixed", "mixed_disjoint_and_shared")

    # Collect metric-level Z-statistics and effect sizes for combination
    z_mags = []
    z_thetas = []
    d_mags = []
    d_thetas = []
    for m in out["metric_names"]:
        mres = metric_results.get(m, {})
        mt = mres.get("magnitude_test", {})
        pt = mres.get("phase_test", {})
        if mt.get("status") == "computed" and mt.get("statistic") is not None:
            z_val = _extract_z_from_test(mt)
            if z_val is not None:
                z_mags.append(float(z_val))
        if pt.get("status") == "computed" and pt.get("statistic") is not None:
            z_thetas.append(float(pt["statistic"]))
        if mt.get("effect_size") is not None:
            d_mags.append(float(mt["effect_size"]))
        if pt.get("effect_size") is not None:
            d_thetas.append(float(pt["effect_size"]))

    # Magnitude combination
    if is_dependent:
        out["magnitude_test"] = _stouffer_z_combination(z_mags)
        out["magnitude_test"]["note"] = "dependence_detected_stouffer_with_bonferroni_implicit"
        out["magnitude_test"]["bonferroni_corrected_alpha"] = 0.05 / max(len(z_mags), 1)
    else:
        out["magnitude_test"] = _stouffer_z_combination(z_mags)

    # Phase combination (always Stouffer's on phase Z-stats)
    out["phase_test"] = _stouffer_z_combination(z_thetas)

    # Feature-level magnitude effect size: RMS of metric-level magnitude effect sizes
    # (Cohen's d, rank-biserial, Cohen's h, ... — all dimensionless, on the same scale)
    if d_mags:
        out["feature_effect_size_RMS"] = float(math.sqrt(sum(d**2 for d in d_mags) / len(d_mags)))
    else:
        out["feature_effect_size_RMS"] = None
    # Feature-level phase effect size: RMS of metric-level phase effect sizes
    # (|Δθ| in radians, all on the same scale, not mixed with magnitude)
    if d_thetas:
        out["feature_phase_effect_size_RMS"] = float(math.sqrt(sum(dt**2 for dt in d_thetas) / len(d_thetas)))
    else:
        out["feature_phase_effect_size_RMS"] = None
    return out


def global_level_test(relationship: str,
                       feature_results: Dict[str, Dict[str, Any]],
                       stats_global_A: Dict, stats_global_B: Dict) -> Dict[str, Any]:
    """Combine feature-level Z-statistics for global inference.
    Uses the global relationship to determine the combination method."""
    out: Dict[str, Any] = {
        "relationship": relationship,
        "N_features_active_A": stats_global_A.get("N_features_active", 0),
        "N_features_total": stats_global_A.get("N_features_total", 0),
        "inter_feature_cv_A": stats_global_A.get("inter_feature_cv"),
        "admissible_test_families_independent": stats_global_A.get("admissible_test_families_independent", []),
        "admissible_test_families_dependent": stats_global_A.get("admissible_test_families_dependent", []),
    }
    cv = out["inter_feature_cv_A"]
    is_dependent = cv is not None and cv > 0.3

    # Collect feature-level Z-statistics
    z_mags_feat = []
    z_thetas_feat = []
    d_feats = []
    d_thetas_feat = []
    for fname, fres in feature_results.items():
        mt = fres.get("magnitude_test", {})
        pt = fres.get("phase_test", {})
        if mt.get("status") == "computed" and mt.get("statistic") is not None:
            z_mags_feat.append(float(mt["statistic"]))
        if pt.get("status") == "computed" and pt.get("statistic") is not None:
            z_thetas_feat.append(float(pt["statistic"]))
        if fres.get("feature_effect_size_RMS") is not None:
            d_feats.append(float(fres["feature_effect_size_RMS"]))
        if fres.get("feature_phase_effect_size_RMS") is not None:
            d_thetas_feat.append(float(fres["feature_phase_effect_size_RMS"]))

    if is_dependent:
        out["magnitude_test"] = _stouffer_z_combination(z_mags_feat)
        out["magnitude_test"]["note"] = "inter_feature_dependence_detected_brown_recommended"
    else:
        out["magnitude_test"] = _stouffer_z_combination(z_mags_feat)
    out["phase_test"] = _stouffer_z_combination(z_thetas_feat)

    # Global magnitude effect size: RMS of feature-level magnitude RMS
    if d_feats:
        out["global_effect_size_RMS"] = float(math.sqrt(sum(d**2 for d in d_feats) / len(d_feats)))
    else:
        out["global_effect_size_RMS"] = None
    # Global phase effect size: RMS of feature-level phase RMS (in radians)
    if d_thetas_feat:
        out["global_phase_effect_size_RMS"] = float(math.sqrt(sum(dt**2 for dt in d_thetas_feat) / len(d_thetas_feat)))
    else:
        out["global_phase_effect_size_RMS"] = None

    coverages = [feature_results[f].get("coverage_A", 0.0) for f in feature_results]
    out["global_coverage_mean"] = float(np.mean(coverages)) if coverages else 0.0
    return out


def compute_phaseV(res_A: Dict, res_B: Dict,
                    elem_A: Optional[Dict], elem_B: Optional[Dict],
                    relationships: Dict[str, Any],
                    ci_level: float = 0.95) -> Dict[str, Any]:
    """Compute Phase V inference at metric, feature, and global levels per
    the relationship-aware protocol, with PER-LEVEL relationship detection.

    Args:
        relationships: a dict with keys:
            "per_metric": {metric_name: (rel_code, diagnostics)}
            "per_feature": {feature_name: (rel_code, diagnostics)}
            "global": (rel_code, diagnostics)
          Or a single string "R1"/"R2"/"R3"/"R4" applied uniformly to all levels
          (backward compatibility).
    """
    # Normalize relationships to per-level structure
    if isinstance(relationships, str):
        rel_code = relationships
        relationships = {
            "per_metric": {m: (rel_code, {}) for m in METRICS_CONFIG},
            "per_feature": {f: (rel_code, {}) for f in FEATURE_GROUPS},
            "global": (rel_code, {}),
        }

    per_metric_rel = relationships.get("per_metric", {})
    per_feature_rel = relationships.get("per_feature", {})
    global_rel = relationships.get("global", ("R1", {}))

    # Summary of relationships detected at each level
    rel_summary = {
        "metric": {m: r[0] if isinstance(r, tuple) else r for m, r in per_metric_rel.items()},
        "feature": {f: r[0] if isinstance(r, tuple) else r for f, r in per_feature_rel.items()},
        "global": global_rel[0] if isinstance(global_rel, tuple) else global_rel,
    }

    out = {
        "relationship_per_level": rel_summary,
        "convention": "super_population_interpretation",
        "confidence_level": ci_level,
        "effect_size_thresholds": {
            "magnitude_d": EFFECT_SIZE_THRESHOLD_D,
            "phase_theta_rad": EFFECT_SIZE_THRESHOLD_THETA,
        },
        "Metric_Level": {},
        "Feature_Level": {},
        "Global_Level": {},
    }

    # ---- METRIC LEVEL ----
    for mname in METRICS_CONFIG:
        if mname not in res_A["metrics"] or mname not in res_B["metrics"]:
            continue
        mA = res_A["metrics"][mname]
        mB = res_B["metrics"][mname]
        sA = res_A["Phase5_Stats_Prep"].get(mname, {})
        sB = res_B["Phase5_Stats_Prep"].get(mname, {})
        if not mA.get("available") or not mB.get("available"):
            out["Metric_Level"][mname] = {"status": "undefined", "reason": "metric_unavailable"}
            continue

        emap_A = _extract_element_values(elem_A, mname) if elem_A else {}
        emap_B = _extract_element_values(elem_B, mname) if elem_B else {}

        # Get per-metric relationship
        metric_rel_entry = per_metric_rel.get(mname, ("R1", {}))
        metric_rel = metric_rel_entry[0] if isinstance(metric_rel_entry, tuple) else metric_rel_entry

        out["Metric_Level"][mname] = metric_level_test(
            metric_rel, sA, sB, mA, mB, emap_A, emap_B, ci_level=ci_level)

    # ---- FEATURE LEVEL ----
    for fname in FEATURE_GROUPS:
        sA = res_A["Phase5_Stats_Prep"].get(f"Feature_{fname}", {})
        sB = res_B["Phase5_Stats_Prep"].get(f"Feature_{fname}", {})
        feature_rel_entry = per_feature_rel.get(fname, ("R1", {}))
        feature_rel = feature_rel_entry[0] if isinstance(feature_rel_entry, tuple) else feature_rel_entry
        out["Feature_Level"][fname] = feature_level_test(
            feature_rel, sA, sB, out["Metric_Level"])

    # ---- GLOBAL LEVEL ----
    sG_A = res_A["Phase5_Stats_Prep"].get("Global", {})
    sG_B = res_B["Phase5_Stats_Prep"].get("Global", {})
    g_rel = global_rel[0] if isinstance(global_rel, tuple) else global_rel
    out["Global_Level"] = global_level_test(g_rel, out["Feature_Level"], sG_A, sG_B)

    return out


# ============================================================================
# PLOTS
# ============================================================================
def plot_complex_difference(phase3: Dict, entity_A: str, entity_B: str, output_dir: str) -> None:
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.axhline(0, color='black', linewidth=1)
    ax.axvline(0, color='black', linewidth=1)
    for name, mres in phase3.get("Metric", {}).items():
        if mres.get("status") != "defined": continue
        dz = mres["delta_z"]
        group = METRICS_CONFIG.get(name, {}).get("group", "unknown")
        color = FEATURE_COLORS.get(group, "gray")
        ax.scatter(dz.real, dz.imag, color=color, s=60, zorder=5)
        ax.annotate(name, (dz.real, dz.imag), xytext=(5, 5), textcoords='offset points', fontsize=9)
    g = phase3.get("Global", {})
    if g:
        dz_g = g["delta_z_norm"]
        ax.plot([0, dz_g.real], [0, dz_g.imag], color='green', linewidth=2.5, zorder=9)
        ax.scatter(dz_g.real, dz_g.imag, color='green', marker='*', s=300, zorder=10, label='Global Δz (normalized)')
    ax.set_xlabel(r"$\Delta a$ (homogeneous shift)")
    ax.set_ylabel(r"$\Delta b$ (heterogeneous shift)")
    ax.set_aspect('equal')
    plt.title(f"Complex Difference (B - A): {entity_B} vs {entity_A}")
    legend_elements = [Line2D([0], [0], marker='o', color='w', label=g.capitalize(),
                              markerfacecolor=c, markersize=8) for g, c in FEATURE_COLORS.items()]
    legend_elements.append(Line2D([0], [0], marker='*', color='green', label='Global Δz', markersize=12, linestyle='None'))
    ax.legend(handles=legend_elements, loc='center left', bbox_to_anchor=(1.05, 0.5))
    plt.grid(True, linestyle=':', alpha=0.3)
    plt.savefig(os.path.join(output_dir, f"complex_difference_{entity_A}_vs_{entity_B}.png"),
                dpi=300, bbox_inches='tight')
    plt.close()


def plot_l1_attribution_heatmap(phase4: Dict, entity_A: str, entity_B: str, output_dir: str) -> None:
    features = list(FEATURE_GROUPS.keys())
    metrics_in_order = [m for f in features for m in FEATURE_GROUPS[f]]
    dims = ["A_full_L1", "A_r_L1", "A_theta_L1"]
    dim_labels = [r"$|\tilde{\mathcal{A}}_z|$", r"$|\tilde{\mathcal{A}}_r|$", r"$|\tilde{\mathcal{A}}_\theta|$"]

    matrix = np.zeros((len(metrics_in_order), len(dims)))
    sigmas = np.zeros((len(metrics_in_order), 3))
    for i, m in enumerate(metrics_in_order):
        for fname in FEATURE_GROUPS:
            fdata = phase4["Metrics_to_Feature"].get(fname, {})
            if fdata.get("status") != "defined": continue
            mc = fdata.get("metric_contribs", {}).get(m, {})
            for j, d in enumerate(dims):
                if d in mc:
                    matrix[i, j] = abs(mc[d])
            if i < len(metrics_in_order):
                sigmas[i, 0] = fdata.get("sigma_z", 0)
                sigmas[i, 1] = fdata.get("sigma_r", 0)
                sigmas[i, 2] = fdata.get("sigma_theta", 0)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 10), gridspec_kw={'width_ratios': [3, 1]})
    im = ax1.imshow(matrix, aspect='auto', cmap='YlOrRd', vmin=0, vmax=100)
    ax1.set_xticks(range(len(dim_labels)))
    ax1.set_xticklabels(dim_labels, fontsize=11)
    ax1.set_yticks(range(len(metrics_in_order)))
    ax1.set_yticklabels(metrics_in_order, fontsize=8)
    for i in range(len(metrics_in_order)):
        for j in range(len(dims)):
            ax1.text(j, i, f"{matrix[i, j]:.1f}", ha='center', va='center',
                     color='black' if matrix[i, j] < 50 else 'white', fontsize=7)
    ax1.set_title(r"$|\tilde{\mathcal{A}}_x|$ L1-Normalized Attribution (metric $\to$ feature)")
    plt.colorbar(im, ax=ax1, label=r"$|\tilde{\mathcal{A}}_x|$ (%)")

    im2 = ax2.imshow(sigmas, aspect='auto', cmap='RdYlGn', vmin=0, vmax=1)
    ax2.set_xticks(range(3))
    ax2.set_xticklabels([r"$\sigma_z$", r"$\sigma_r$", r"$\sigma_\theta$"], fontsize=10)
    ax2.set_yticks(range(len(metrics_in_order)))
    ax2.set_yticklabels(['' for _ in metrics_in_order])
    for i in range(len(metrics_in_order)):
        for j in range(3):
            ax2.text(j, i, f"{sigmas[i, j]:.2f}", ha='center', va='center',
                     color='black' if sigmas[i, j] > 0.5 else 'red', fontsize=7)
    ax2.set_title(r"Stability indicator $\sigma_x$")
    plt.colorbar(im2, ax=ax2, label=r"$\sigma_x \in [0, 1]$")

    plt.suptitle(f"L1-Normalized Attribution & Stability: {entity_A} vs {entity_B}", fontsize=12)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, f"l1_attribution_heatmap_{entity_A}_vs_{entity_B}.png"),
                dpi=300, bbox_inches='tight')
    plt.close()


def plot_phaseV_summary(phase5: Dict, entity_A: str, entity_B: str, output_dir: str) -> None:
    """Plot Phase V effect sizes with 95% CIs (error bars) for both
    magnitude (|d|) and phase (|Δθ|).

    The CI stored in each test result is on the SIGNED effect size; here we
    convert it to the |·| space via `_abs_ci_from_ci_dict` so it matches the
    y-axis of the bars. Metrics whose CI is missing or NaN are drawn without
    error bars.
    """
    metrics = []
    d_mags = []
    p_mags = []
    d_phases = []
    p_phases = []
    ci_mag_lower = []
    ci_mag_upper = []
    ci_phase_lower = []
    ci_phase_upper = []
    colors = []
    for mname in METRICS_CONFIG:
        mres = phase5.get("Metric_Level", {}).get(mname, {})
        mt = mres.get("magnitude_test", {})
        pt = mres.get("phase_test", {})
        if mt.get("status") == "computed" and mt.get("effect_size") is not None:
            metrics.append(mname)
            es_mag_signed = float(mt["effect_size"])
            d_mags.append(abs(es_mag_signed))
            p_mags.append(mt.get("p_value"))
            # Magnitude CI on |d|
            lo_m, hi_m = _abs_ci_from_ci_dict(mt.get("ci_effect_size"), es_mag_signed)
            ci_mag_lower.append(lo_m)
            ci_mag_upper.append(hi_m)
            # Phase CI on |Δθ|
            if pt.get("status") == "computed" and pt.get("effect_size") is not None:
                es_phase_signed = float(pt["effect_size"])
                d_phases.append(abs(es_phase_signed))
                p_phases.append(pt.get("p_value"))
                lo_p, hi_p = _abs_ci_from_ci_dict(pt.get("ci_effect_size"), es_phase_signed)
                ci_phase_lower.append(lo_p)
                ci_phase_upper.append(hi_p)
            else:
                d_phases.append(0.0)
                p_phases.append(None)
                ci_phase_lower.append(float('nan'))
                ci_phase_upper.append(float('nan'))
            colors.append(FEATURE_COLORS.get(METRICS_CONFIG[mname]["group"], "gray"))

    if not metrics:
        return

    # Build yerr arrays for matplotlib: shape (2, N) with [lower_errs; upper_errs]
    # where each entry is the distance from the bar top to the corresponding
    # CI bound. NaN CIs → 0 error (no whisker drawn).
    def _build_yerr(heights: List[float],
                    ci_lo: List[float], ci_hi: List[float]) -> np.ndarray:
        n = len(heights)
        lower_err = np.zeros(n)
        upper_err = np.zeros(n)
        for i in range(n):
            h = heights[i]
            lo = ci_lo[i]
            hi = ci_hi[i]
            if (h is None or math.isnan(h)
        or math.isnan(lo) or math.isnan(hi)):
                lower_err[i] = 0.0
                upper_err[i] = 0.0
                continue
            # Clip negative whisker lengths to 0 (e.g., when |es| is at the
            # boundary of the CI due to the abs-transform).
            lower_err[i] = max(h - lo, 0.0)
            upper_err[i] = max(hi - h, 0.0)
        return np.vstack([lower_err, upper_err])

    yerr_mag = _build_yerr(d_mags, ci_mag_lower, ci_mag_upper)
    yerr_phase = _build_yerr(d_phases, ci_phase_lower, ci_phase_upper)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 9), sharex=True)
    x = np.arange(len(metrics))

    # ---- Magnitude panel ----
    bars1 = ax1.bar(x, d_mags, color=colors, alpha=0.7,
                    yerr=yerr_mag, capsize=3,
                    error_kw={'elinewidth': 1.0, 'ecolor': 'black',
                              'capthick': 1.0})
    ax1.axhline(y=EFFECT_SIZE_THRESHOLD_D, color='red', linestyle='--',
                linewidth=1, label=f"|d| ≥ {EFFECT_SIZE_THRESHOLD_D}")
    ax1.set_ylabel("Magnitude effect size |d|")
    ax1.set_title(f"Phase V Effect Sizes with 95% CI: {entity_A} vs {entity_B}")
    # Custom legend: significance threshold + 95% CI marker
    ci_handle = Line2D([0], [0], color='black', linewidth=1.0,
                       marker='_', markersize=8, label='95% CI')
    thr_handle = Line2D([0], [0], color='red', linestyle='--', linewidth=1,
                        label=f"|d| ≥ {EFFECT_SIZE_THRESHOLD_D}")
    sig_handle = Line2D([0], [0], marker='*', color='red', linestyle='None',
                        markersize=10, label='p < 0.05')
    ax1.legend(handles=[thr_handle, ci_handle, sig_handle], loc='upper left', bbox_to_anchor=(1.01, 1.0), borderaxespad=0.0)
    ax1.grid(True, linestyle=':', alpha=0.3)
    for i, (d, p) in enumerate(zip(d_mags, p_mags)):
        if p is not None and p < 0.05:
            ax1.text(i, d + yerr_mag[1, i] + 0.01, '*', ha='center', va='bottom',
                     fontsize=10, color='red')

    # ---- Phase panel ----
    bars2 = ax2.bar(x, d_phases, color=colors, alpha=0.7,
                    yerr=yerr_phase, capsize=3,
                    error_kw={'elinewidth': 1.0, 'ecolor': 'black',
                              'capthick': 1.0})
    ax2.axhline(y=EFFECT_SIZE_THRESHOLD_THETA, color='red', linestyle='--',
                linewidth=1, label=f"|Δθ| ≥ {EFFECT_SIZE_THRESHOLD_THETA} rad")
    ax2.set_ylabel("Phase effect size |Δθ| (rad)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(metrics, rotation=45, ha='right', fontsize=8)
    ci_handle2 = Line2D([0], [0], color='black', linewidth=1.0,
                        marker='_', markersize=8, label='95% CI')
    thr_handle2 = Line2D([0], [0], color='red', linestyle='--', linewidth=1,
                         label=f"|Δθ| ≥ {EFFECT_SIZE_THRESHOLD_THETA} rad")
    sig_handle2 = Line2D([0], [0], marker='*', color='red', linestyle='None',
                         markersize=10, label='p < 0.05')
    ax2.legend(handles=[thr_handle2, ci_handle2, sig_handle2], loc='upper left', bbox_to_anchor=(1.01, 1.0), borderaxespad=0.0)
    ax2.grid(True, linestyle=':', alpha=0.3)
    for i, (d, p) in enumerate(zip(d_phases, p_phases)):
        if p is not None and p < 0.05:
            ax2.text(i, d + yerr_phase[1, i] + 0.001, '*', ha='center', va='bottom',
                     fontsize=10, color='red')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, f"phaseV_effect_sizes_{entity_A}_vs_{entity_B}.png"),
                dpi=300, bbox_inches='tight')
    plt.close()


# ============================================================================
# PER-LEVEL AUTO-DETECTION OF RELATIONSHIP
# ============================================================================
def _classify_overlap(ids_A: set, ids_B: set) -> Tuple[str, Dict[str, Any]]:
    """Classify the overlap between two element sets into R1/R2/R3/R4.

    Classification logic (revised):
      R1 (Independent):       overlap / min(|X_A|, |X_B|) < 0.10
      R2 (Nested):            one set is a STRICT SUBSET of the other
                             (issubset) AND the subset's containment
                             in the container is >= 0.90.
                             When the containment is high but neither set is a
                             strict subset of the other (there are elements
                             only in A and only in B), this is NOT a true
                             nested relationship and should fall through to R4
                             or R3.
      R4 (Longitudinal/paired): mutual overlap >= 0.80 of BOTH sets, regardless
                             of whether one is a subset of the other. This
                             captures the case where two temporal versions of
                             the same entity share most of their elements but
                             have small additions/removals on both sides.
      R3 (Partially overlapping): everything else (overlap >= 0.10 but
                             neither R2 nor R4 conditions met).
    """
    n_A = len(ids_A)
    n_B = len(ids_B)
    n_inter = len(ids_A & ids_B)
    n_union = len(ids_A | ids_B)

    if n_A == 0 or n_B == 0:
        return "R1", {"reason": "empty_element_set", "n_A": n_A, "n_B": n_B}

    overlap_ratio = n_inter / min(n_A, n_B)
    containment_A_in_B = n_inter / n_A
    containment_B_in_A = n_inter / n_B

    # Boolean: is one set a strict subset of the other?
    A_strict_subset_of_B = ids_A.issubset(ids_B) and len(ids_A) < len(ids_B)
    B_strict_subset_of_A = ids_B.issubset(ids_A) and len(ids_B) < len(ids_A)

    diagnostics = {
        "n_elements_A": n_A,
        "n_elements_B": n_B,
        "n_intersection": n_inter,
        "n_union": n_union,
        "overlap_ratio": overlap_ratio,
        "containment_A_in_B": containment_A_in_B,
        "containment_B_in_A": containment_B_in_A,
        "A_strict_subset_of_B": A_strict_subset_of_B,
        "B_strict_subset_of_A": B_strict_subset_of_A,
    }

    if overlap_ratio < OVERLAP_THRESHOLD_R1:
        rel = "R1"
        diagnostics["reason"] = f"overlap_ratio ({overlap_ratio:.3f}) < {OVERLAP_THRESHOLD_R1}"
    elif B_strict_subset_of_A and containment_B_in_A >= CONTAINMENT_THRESHOLD_R2:
        # B is a strict subset of A, and B covers >= 90% of itself in A
        rel = "R2"
        diagnostics["reason"] = (f"B is a strict subset of A "
                                  f"(issubset=True, containment_B_in_A={containment_B_in_A:.3f} >= {CONTAINMENT_THRESHOLD_R2})")
    elif A_strict_subset_of_B and containment_A_in_B >= CONTAINMENT_THRESHOLD_R2:
        # A is a strict subset of B, and A covers >= 90% of itself in B
        rel = "R2"
        diagnostics["reason"] = (f"A is a strict subset of B "
                                  f"(issubset=True, containment_A_in_B={containment_A_in_B:.3f} >= {CONTAINMENT_THRESHOLD_R2})")
    elif containment_A_in_B >= MUTUAL_OVERLAP_THRESHOLD_R4 and containment_B_in_A >= MUTUAL_OVERLAP_THRESHOLD_R4:
        # High mutual overlap (both >= 0.80), but neither is a strict subset:
        # two temporal versions of the same entity with small additions/removals.
        rel = "R4"
        diagnostics["reason"] = (f"mutual overlap >= {MUTUAL_OVERLAP_THRESHOLD_R4} "
                                  f"(A_in_B={containment_A_in_B:.3f}, B_in_A={containment_B_in_A:.3f}); "
                                  f"no strict subset, treated as paired/longitudinal")
    else:
        rel = "R3"
        diagnostics["reason"] = (f"partial overlap (overlap_ratio={overlap_ratio:.3f}; "
                                  f"A_in_B={containment_A_in_B:.3f}, B_in_A={containment_B_in_A:.3f})")

    return rel, diagnostics


def auto_detect_relationship_per_metric(elem_A: Optional[Dict], elem_B: Optional[Dict]
                                        ) -> Dict[str, Tuple[str, Dict[str, Any]]]:
    """Detect the relationship class (R1–R4) for EACH METRIC separately,
    based on the element overlap within that metric.

    Returns: {metric_name: (relationship_code, diagnostics)}
    """
    per_metric: Dict[str, Tuple[str, Dict[str, Any]]] = {}
    for mname in METRICS_CONFIG:
        ids_A = set(_extract_element_values(elem_A, mname).keys()) if elem_A else set()
        ids_B = set(_extract_element_values(elem_B, mname).keys()) if elem_B else set()
        if not elem_A or not elem_B:
            per_metric[mname] = ("R4", {"reason": "no_element_data_assumed_R4",
                                         "warning": "Element data not provided; defaulting to R4."})
        else:
            per_metric[mname] = _classify_overlap(ids_A, ids_B)
    return per_metric


def auto_detect_relationship_per_feature(elem_A: Optional[Dict], elem_B: Optional[Dict]
                                         ) -> Dict[str, Tuple[str, Dict[str, Any]]]:
    """Detect the relationship class for EACH FEATURE separately,
    by aggregating element IDs across all metrics in that feature.

    Returns: {feature_name: (relationship_code, diagnostics)}
    """
    per_feature: Dict[str, Tuple[str, Dict[str, Any]]] = {}
    for fname, metric_list in FEATURE_GROUPS.items():
        ids_A = set()
        ids_B = set()
        if elem_A:
            for m in metric_list:
                ids_A |= set(_extract_element_values(elem_A, m).keys())
        if elem_B:
            for m in metric_list:
                ids_B |= set(_extract_element_values(elem_B, m).keys())
        if not elem_A or not elem_B:
            per_feature[fname] = ("R4", {"reason": "no_element_data_assumed_R4"})
        else:
            per_feature[fname] = _classify_overlap(ids_A, ids_B)
    return per_feature


def auto_detect_relationship_global(elem_A: Optional[Dict], elem_B: Optional[Dict]
                                    ) -> Tuple[str, Dict[str, Any]]:
    """Detect the relationship class at the GLOBAL level, by aggregating
    element IDs across ALL metrics.

    Returns: (relationship_code, diagnostics)
    """
    if not elem_A or not elem_B:
        return "R4", {"reason": "no_element_data_assumed_R4",
                       "warning": "Element data not provided; defaulting to R4."}
    ids_A = set()
    ids_B = set()
    for mname in METRICS_CONFIG:
        ids_A |= set(_extract_element_values(elem_A, mname).keys())
        ids_B |= set(_extract_element_values(elem_B, mname).keys())
    return _classify_overlap(ids_A, ids_B)


def auto_detect_relationship_all_levels(elem_A: Optional[Dict], elem_B: Optional[Dict]
                                        ) -> Dict[str, Any]:
    """Detect the relationship class at ALL THREE LEVELS (metric, feature, global)
    independently. Different metrics within the same comparison may fall into
    different relationship classes.

    Returns:
        {
            "per_metric": {metric_name: (rel_code, diagnostics)},
            "per_feature": {feature_name: (rel_code, diagnostics)},
            "global": (rel_code, diagnostics),
        }
    """
    return {
        "per_metric": auto_detect_relationship_per_metric(elem_A, elem_B),
        "per_feature": auto_detect_relationship_per_feature(elem_A, elem_B),
        "global": auto_detect_relationship_global(elem_A, elem_B),
    }


# Backward-compatible single-level detection (kept for reference / manual mode)
def auto_detect_relationship(elem_A: Optional[Dict], elem_B: Optional[Dict]) -> Tuple[str, Dict[str, Any]]:
    """Auto-detect the GLOBAL relationship class from element overlap.
    (Legacy single-level version; prefer auto_detect_relationship_all_levels.)
    """
    return auto_detect_relationship_global(elem_A, elem_B)


# ============================================================================
# MAIN EXECUTION
# ============================================================================
def _load_json(path: str) -> Dict[str, Any]:
    if not os.path.exists(path):
        print(f"ERROR: El fichero '{path}' no existe.")
        sys.exit(1)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _print_relationship_report(rel_structure: Dict[str, Any]) -> None:
    """Print a human-readable summary of per-level relationship detection."""
    per_metric = rel_structure.get("per_metric", {})
    per_feature = rel_structure.get("per_feature", {})
    global_rel = rel_structure.get("global", ("?", {}))

    print("\n--- Per-Metric Relationship Detection ---")
    for mname in METRICS_CONFIG:
        entry = per_metric.get(mname, ("?", {}))
        rel = entry[0] if isinstance(entry, tuple) else entry
        diag = entry[1] if isinstance(entry, tuple) and len(entry) > 1 else {}
        reason = diag.get("reason", "") if isinstance(diag, dict) else ""
        n_A = diag.get("n_elements_A", "?") if isinstance(diag, dict) else "?"
        n_B = diag.get("n_elements_B", "?") if isinstance(diag, dict) else "?"
        n_i = diag.get("n_intersection", "?") if isinstance(diag, dict) else "?"
        print(f"  {mname:8s}: {rel}  |A|={n_A}  |B|={n_B}  |A∩B|={n_i}  ({reason})")

    print("\n--- Per-Feature Relationship Detection ---")
    for fname in FEATURE_GROUPS:
        entry = per_feature.get(fname, ("?", {}))
        rel = entry[0] if isinstance(entry, tuple) else entry
        diag = entry[1] if isinstance(entry, tuple) and len(entry) > 1 else {}
        reason = diag.get("reason", "") if isinstance(diag, dict) else ""
        n_A = diag.get("n_elements_A", "?") if isinstance(diag, dict) else "?"
        n_B = diag.get("n_elements_B", "?") if isinstance(diag, dict) else "?"
        n_i = diag.get("n_intersection", "?") if isinstance(diag, dict) else "?"
        print(f"  {fname:12s}: {rel}  |A|={n_A}  |B|={n_B}  |A∩B|={n_i}  ({reason})")

    g_rel = global_rel[0] if isinstance(global_rel, tuple) else global_rel
    g_diag = global_rel[1] if isinstance(global_rel, tuple) and len(global_rel) > 1 else {}
    g_reason = g_diag.get("reason", "") if isinstance(g_diag, dict) else ""
    g_nA = g_diag.get("n_elements_A", "?") if isinstance(g_diag, dict) else "?"
    g_nB = g_diag.get("n_elements_B", "?") if isinstance(g_diag, dict) else "?"
    g_ni = g_diag.get("n_intersection", "?") if isinstance(g_diag, dict) else "?"
    print(f"\n--- Global Relationship Detection ---")
    print(f"  GLOBAL: {g_rel}  |A|={g_nA}  |B|={g_nB}  |A∩B|={g_ni}  ({g_reason})")

    # Summary counts
    metric_rels = [r[0] if isinstance(r, tuple) else r for r in per_metric.values()]
    feature_rels = [r[0] if isinstance(r, tuple) else r for r in per_feature.values()]
    print(f"\n--- Summary ---")
    print(f"  Metric level:  " + ", ".join(f"{r}={metric_rels.count(r)}" for r in ["R1", "R2", "R3", "R4"] if metric_rels.count(r) > 0))
    print(f"  Feature level: " + ", ".join(f"{r}={feature_rels.count(r)}" for r in ["R1", "R2", "R3", "R4"] if feature_rels.count(r) > 0))
    print(f"  Global level:  {g_rel}")
    print()


def main():
    parser = argparse.ArgumentParser(
        description="PHAMS Dynamic Comparison (Phases III, IV, V). "
                    "Per-level (metric/feature/global) auto-detection of entity relationship."
    )
    parser.add_argument("--charA", required=True, help="Path to phams_characterization.json of entity A")
    parser.add_argument("--charB", required=True, help="Path to phams_characterization.json of entity B")
    parser.add_argument("--elemA", help="Path to elements_decomposition.json of entity A (required for auto-detection)")
    parser.add_argument("--elemB", help="Path to elements_decomposition.json of entity B (required for auto-detection)")
    parser.add_argument("--relationship", choices=list(RELATIONSHIP_CLASSES) + ["auto"], default="auto",
                        help="Relationship class: R1, R2, R3, R4, or 'auto' (default: auto-detect "
                             "PER METRIC, PER FEATURE, and PER GLOBAL independently)")
    parser.add_argument("--ci_level", type=float, default=0.95,
                        help="Confidence interval level (default: 0.95)")
    parser.add_argument("--output_dir", "-o", default="comparison_output", help="Directory for output JSON and Plots")
    args = parser.parse_args()

    plots_dir = os.path.join(args.output_dir, "plots")
    os.makedirs(plots_dir, exist_ok=True)

    res_A = _load_json(args.charA)
    res_B = _load_json(args.charB)
    elem_A = _load_json(args.elemA) if args.elemA else None
    elem_B = _load_json(args.elemB) if args.elemB else None
    name_A = res_A.get("entity_name", "A")
    name_B = res_B.get("entity_name", "B")

    # Detect relationship per level or use manual single-relationship
    if args.relationship == "auto":
        rel_structure = auto_detect_relationship_all_levels(elem_A, elem_B)
        print(f"=== PHAMS Comparison: {name_A} vs {name_B} ===")
        print(f"Auto-detected relationships (per level):")
        _print_relationship_report(rel_structure)
        relationship_diagnostics = rel_structure
    else:
        # Manual single relationship applied uniformly
        rel_code = args.relationship
        rel_structure = {
            "per_metric": {m: (rel_code, {}) for m in METRICS_CONFIG},
            "per_feature": {f: (rel_code, {}) for f in FEATURE_GROUPS},
            "global": (rel_code, {}),
        }
        relationship_diagnostics = {"mode": "manual_uniform", "code": rel_code}
        print(f"=== PHAMS Comparison: {name_A} vs {name_B} ===")
        print(f"Relationship class (manual, uniform): {rel_code} ({RELATIONSHIP_CLASSES[rel_code]})")
        print()

    start = time.time()
    print("Phase III: Complex gaps and ratios (metric/feature/global)...")
    phase3 = compute_phase3(res_A, res_B)

    print("Phase IV: Three-dimension attribution with L1 normalization (metric→feature, feature→global)...")
    phase4 = compute_phase4(res_A, res_B)

    print("Phase V: Per-level relationship-aware statistical inference...")
    phase5 = compute_phaseV(res_A, res_B, elem_A, elem_B, rel_structure, ci_level=args.ci_level)

    # Build the top-level relationship summary for the output JSON
    rel_summary = {
        "per_metric": {m: (r[0] if isinstance(r, tuple) else r) for m, r in rel_structure.get("per_metric", {}).items()},
        "per_feature": {f: (r[0] if isinstance(r, tuple) else r) for f, r in rel_structure.get("per_feature", {}).items()},
        "global": rel_structure["global"][0] if isinstance(rel_structure.get("global"), tuple) else rel_structure.get("global"),
    }

    results = {
        "entity_A": name_A, "entity_B": name_B,
        "relationship_per_level": rel_summary,
        "relationship_diagnostics": relationship_diagnostics,
        "Phase3_Complex_Gaps": phase3,
        "Phase4_Dynamic_Attribution": phase4,
        "Phase5_Inference": phase5,
    }
    end = time.time()
    print(f"Computation time: {end - start:.2f} seconds")

    out_file = os.path.join(args.output_dir, f"{name_A}_vs_{name_B}_phams_comparison.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False,
                  default=lambda o: {"real": o.real, "imag": o.imag} if isinstance(o, complex) else str(o))
    print(f"Results saved to {out_file}")

    print("Generating plots...")
    plot_complex_difference(phase3, name_A, name_B, plots_dir)
    plot_l1_attribution_heatmap(phase4, name_A, name_B, plots_dir)
    plot_phaseV_summary(phase5, name_A, name_B, plots_dir)
    print(f"Plots saved to {plots_dir}")


if __name__ == "__main__":
    main()
