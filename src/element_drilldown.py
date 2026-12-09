# element_drilldown.py
import argparse
import json
import math
import sys
from typing import Dict, List, Any, Optional

def get_c(a: float, b: float) -> complex:
    return complex(a, b)

def compute_attributions(elements: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Calcula la aportación (%) de cada elemento a la métrica total.
    Modo Estático (Fase I/II) - Opera sobre el espacio raw escalado.
    Calcula 3 dimensiones: Compleja Completa, Magnitud Aislada y Fase Aislada.
    """
    z_agg = 0.0j
    R_agg = 0.0
    C_agg = 0.0
    S_agg = 0.0
    
    # 1. Agregar los componentes a nivel de métrica
    for el in elements:
        z_j = get_c(el["a_k"], el["b_k"])
        z_agg += z_j
        R_agg += el["rho_k"]
        C_agg += math.cos(el["theta_k"])
        S_agg += math.sin(el["theta_k"])
        
    norm_z_sq = abs(z_agg)**2
    norm_R = R_agg
    norm_phase_sq = C_agg**2 + S_agg**2
    
    # 2. Calcular aportaciones individuales
    for el in elements:
        # Aportación Compleja Completa (Hermitiana)
        if norm_z_sq > 0:
            el["percent_complex"] = ( (el["a_k"] * z_agg.real + el["b_k"] * z_agg.imag) / norm_z_sq ) * 100
        else:
            el["percent_complex"] = 0.0
            
        # Aportación de Magnitud Aislada
        if norm_R > 0:
            el["percent_magnitude"] = (el["rho_k"] / norm_R) * 100
        else:
            el["percent_magnitude"] = 0.0
            
        # Aportación de Fase Aislada (Proyección en R^2)
        if norm_phase_sq > 0:
            el["percent_phase"] = ( (math.cos(el["theta_k"]) * C_agg + math.sin(el["theta_k"]) * S_agg) / norm_phase_sq ) * 100
        else:
            el["percent_phase"] = 0.0
        
    return elements

def classify_asymmetric_scenario(elem_in_A: bool, elem_in_B: bool,
                                 m_A: Optional[float], m_B: Optional[float]) -> str:
    """Classify an element into one of the six presence-and-valuation scenarios
    of Table S1 (Supplementary Material):

        AB+    : present in both, both with m > 0
        A0B    : present in both, A has m = 0, B has m > 0  (zero-valued observation in A)
        AB0    : present in both, A has m > 0, B has m = 0  (zero-valued observation in B)
        00     : present in both, both with m = 0           (zero-valued observation in both)
        only-B : present in B only (structural absence in A)
        only-A : present in A only (structural absence in B)

    This distinction is critical to distinguish a STRUCTURAL ZERO (absence,
    z = 0 + i·0 with û = (0,0)) from a ZERO-VALUED OBSERVATION (presence with
    m=0, z = 0 + i·0 but û = (0,1) ≠ (0,0)), per Remark 2.5 and Table S1.
    """
    if elem_in_A and elem_in_B:
        mA_zero = (m_A is None) or (m_A == 0.0)
        mB_zero = (m_B is None) or (m_B == 0.0)
        if mA_zero and mB_zero:
            return "00"
        if mA_zero and not mB_zero:
            return "A0B"
        if not mA_zero and mB_zero:
            return "AB0"
        return "AB+"
    elif elem_in_B and not elem_in_A:
        return "only-B"
    elif elem_in_A and not elem_in_B:
        return "only-A"
    return "absent_both"


def compute_dynamic_attributions(elements_A: Dict[str, Dict], elements_B: Dict[str, Dict]) -> List[Dict[str, Any]]:
    """
    Calcula los deltas (B-A) raw y la aportación al delta de la métrica.
    Modo Dinámico (Fase III/IV) - Opera sobre los espacios raw y escalado.
    
    Cada elemento se clasifica en uno de los seis escenarios de la Tabla S1
    (AB+, A0B, AB0, 00, only-A, only-B) para distinguir el cero estructural
    (ausencia) del valor cero observado (presencia con m=0).
    """
    all_ids = set(elements_A.keys()) | set(elements_B.keys())
    results = []
    
    delta_z_agg_scaled = 0.0j
    delta_R_agg_scaled = 0.0
    delta_C_agg_scaled = 0.0
    delta_S_agg_scaled = 0.0
    
    raw_deltas = []
    
    for eid in all_ids:
        default_el = {"m": 0, "a_raw": 0, "b_raw": 0, "theta_raw": 0, "a_k": 0, "b_k": 0, "rho_k": 0, "theta_k": 0}
        el_A = elements_A.get(eid, default_el)
        el_B = elements_B.get(eid, default_el)
        in_A = eid in elements_A
        in_B = eid in elements_B
        m_A_val = float(el_A["m"]) if in_A else None
        m_B_val = float(el_B["m"]) if in_B else None
        
        # --- Clasificación de escenario (Table S1) ---
        scenario = classify_asymmetric_scenario(in_A, in_B, m_A_val, m_B_val)
        
        # --- 1. Diferencia Escalar (Para comparación con métricas tradicionales) ---
        delta_m = el_B["m"] - el_A["m"]
        
        # --- 2. Vector Diferencia (Raw Unscaled) ---
        z_A_raw = get_c(el_A.get("a_raw", 0), el_A.get("b_raw", 0))
        z_B_raw = get_c(el_B.get("a_raw", 0), el_B.get("b_raw", 0))
        delta_z_raw = z_B_raw - z_A_raw
        
        a_diff = delta_z_raw.real
        b_diff = delta_z_raw.imag
        rho_diff = abs(delta_z_raw)
        theta_diff = math.atan2(b_diff, a_diff) if (a_diff != 0 or b_diff != 0) else 0.0
        
        # --- 3. Vector Ratio (Raw Unscaled) ---
        if abs(z_A_raw) > 0:
            ratio_z = z_B_raw / z_A_raw
            rho_ratio = abs(ratio_z)
            theta_ratio = math.atan2(ratio_z.imag, ratio_z.real)
        else:
            rho_ratio = float('inf') if abs(z_B_raw) > 0 else 0.0
            theta_ratio = 0.0
            
        # --- 4. Vector Diferencia (Escalado para Atribuciones Fase IV) ---
        delta_a_k = el_B["a_k"] - el_A["a_k"]
        delta_b_k = el_B["b_k"] - el_A["b_k"]
        z_delta_scaled = get_c(delta_a_k, delta_b_k)
        delta_rho_k = abs(z_delta_scaled)
        delta_theta_k = math.atan2(delta_b_k, delta_a_k) if (delta_a_k != 0 or delta_b_k != 0) else 0.0
        
        raw_deltas.append({
            "element_id": eid,
            "scenario": scenario,
            "present_in_A": in_A,
            "present_in_B": in_B,
            "m_A": el_A["m"], "m_B": el_B["m"], "delta_m": delta_m,
            
            # Raw Difference Vector
            "a_diff": a_diff, "b_diff": b_diff, 
            "rho_diff": rho_diff, "theta_diff": theta_diff,
            
            # Raw Ratio Vector
            "rho_ratio": rho_ratio, "theta_ratio": theta_ratio,
            
            # Scaled Difference Vector
            "delta_a_k": delta_a_k, "delta_b_k": delta_b_k, 
            "delta_rho_k": delta_rho_k, "delta_theta_k": delta_theta_k
        })
        
        # Acumular deltas escalados para los vectores agregados del Gap
        delta_z_agg_scaled += z_delta_scaled
        delta_R_agg_scaled += delta_rho_k
        delta_C_agg_scaled += math.cos(delta_theta_k)
        delta_S_agg_scaled += math.sin(delta_theta_k)
        
    norm_delta_z_sq = abs(delta_z_agg_scaled)**2
    norm_delta_R = delta_R_agg_scaled
    norm_delta_phase_sq = delta_C_agg_scaled**2 + delta_S_agg_scaled**2
    
    for d in raw_deltas:
        # Aportación Compleja Dinámica (Sobre vector escalado)
        if norm_delta_z_sq > 0:
            d["percent_complex"] = ( (d["delta_a_k"] * delta_z_agg_scaled.real + d["delta_b_k"] * delta_z_agg_scaled.imag) / norm_delta_z_sq ) * 100
        else:
            d["percent_complex"] = 0.0
            
        # Aportación de Magnitud Aislada Dinámica
        if norm_delta_R > 0:
            d["percent_magnitude"] = (d["delta_rho_k"] / norm_delta_R) * 100
        else:
            d["percent_magnitude"] = 0.0
            
        # Aportación de Fase Aislada Dinámica
        if norm_delta_phase_sq > 0:
            d["percent_phase"] = ( (math.cos(d["delta_theta_k"]) * delta_C_agg_scaled + math.sin(d["delta_theta_k"]) * delta_S_agg_scaled) / norm_delta_phase_sq ) * 100
        else:
            d["percent_phase"] = 0.0
            
        results.append(d)
        
    return results

def generate_markdown_table(data: List[Dict[str, Any]], is_dynamic: bool) -> str:
    if not data:
        return "No data found for the specified criteria."
    
    if not is_dynamic:
        headers = ["Element ID", "m", "theta_raw (rad)", "a_raw", "b_raw", "rho_k", "theta_k (rad)", "a_k", "b_k", "% Complex", "% Magnitude", "% Phase"]
        rows = []
        for d in data:
            rows.append([
                d["element_id"], f"{d.get('m', 0):.4f}", f"{d.get('theta_raw', 0):.6f}", 
                f"{d.get('a_raw', 0):.6f}", f"{d.get('b_raw', 0):.6f}",
                f"{d['rho_k']:.6f}", f"{d['theta_k']:.6f}", 
                f"{d['a_k']:.6f}", f"{d['b_k']:.6f}", 
                f"{d['percent_complex']:.6f}%", f"{d['percent_magnitude']:.6f}%", f"{d['percent_phase']:.6f}%"
            ])
    else:
        headers = [
            "Element ID", "Scenario", "m_A", "m_B", "Δm", 
            "rho_diff", "θ_diff (rad)", "a_diff", "b_diff", 
            "rho_ratio", "θ_ratio (rad)", 
            "Δrho_k", "Δθ_k (rad)", "Δa_k", "Δb_k", 
            "% Complex", "% Magnitude", "% Phase"
        ]
        rows = []
        for d in data:
            # Format m_A and m_B, handling None (structural absence)
            m_A_str = f"{d.get('m_A', 0):.4f}" if d.get('present_in_A', True) else "---"
            m_B_str = f"{d.get('m_B', 0):.4f}" if d.get('present_in_B', True) else "---"
            rows.append([
                d["element_id"], d.get("scenario", "N/A"), m_A_str, m_B_str, f"{d['delta_m']:.4f}", 
                f"{d['rho_diff']:.6f}", f"{d['theta_diff']:.6f}", f"{d['a_diff']:.6f}", f"{d['b_diff']:.6f}",
                f"{d['rho_ratio']:.6f}" if d['rho_ratio'] != float('inf') else "inf",
                f"{d['theta_ratio']:.6f}",
                f"{d['delta_rho_k']:.6f}", f"{d['delta_theta_k']:.6f}", f"{d['delta_a_k']:.6f}", f"{d['delta_b_k']:.6f}",
                f"{d['percent_complex']:.6f}%", f"{d['percent_magnitude']:.6f}%", f"{d['percent_phase']:.6f}%"
            ])
            
    md = f"| {' | '.join(headers)} |\n"
    md += f"|{'|'.join(['---'] * len(headers))}|\n"
    for row in rows:
        md += f"| {' | '.join(map(str, row))} |\n"
    return md

def main():
    parser = argparse.ArgumentParser(description="PHAMS Element-Level Drill-Down Analysis (Raw Space)")
    parser.add_argument("json_A", help="Path to elements_decomposition JSON of Entity A")
    parser.add_argument("json_B", nargs='?', default=None, help="Path to elements_decomposition JSON of Entity B (Optional, triggers B-A dynamic mode)")
    parser.add_argument("--metric", "-m", required=True, help="Metric to analyze (e.g., Z_DIT)")
    parser.add_argument("--component", "-c", 
                        choices=[
                            "m", "theta_raw", "a_raw", "b_raw", 
                            "rho_diff", "theta_diff", "a_diff", "b_diff",
                            "rho_ratio", "theta_ratio",
                            "rho_k", "theta_k", "a_k", "b_k", 
                            "percent_complex", "percent_magnitude", "percent_phase",
                            "scenario"
                        ], 
                        default="percent_complex", 
                        help="Component to filter and sort by. Defaults to full complex attribution. Use 'scenario' to sort by asymmetric-presence classification (AB+, A0B, AB0, 00, only-A, only-B).")
    parser.add_argument("--limit", "-l", type=int, default=10, help="Number of elements to return")
    parser.add_argument("--order", "-o", choices=["ascending", "descending"], default="descending", help="Sort order")
    parser.add_argument("--element_id", "-eid", default=None, help="Specific element ID to search (overrides limit and order)")
    args = parser.parse_args()

    # Load JSONs
    with open(args.json_A, "r", encoding="utf-8") as f:
        data_A = json.load(f)
        
    data_B = None
    if args.json_B:
        with open(args.json_B, "r", encoding="utf-8") as f:
            data_B = json.load(f)

    # Extract metric elements
    elements_A_list = data_A.get("elements_decomposition", {}).get(args.metric, [])
    if not elements_A_list:
        print(f"ERROR: Metric {args.metric} not found in {args.json_A}")
        sys.exit(1)

    if not data_B:
        # STATIC MODE (Phase I/II)
        # Calcular baseline estático: 1 / número de elementos usados para la métrica
        n_elements_static = len(elements_A_list)
        static_baseline = 1.0 / n_elements_static if n_elements_static > 0 else 0.0
        
        elements_A = compute_attributions(elements_A_list)
        
        if args.element_id:
            result = [el for el in elements_A if el["element_id"] == args.element_id]
            if not result:
                print(f"Element ID {args.element_id} not found in metric {args.metric}.")
                sys.exit(0)
        else:
            reverse = True if args.order == "descending" else False
            elements_A.sort(key=lambda x: x.get(args.component, 0), reverse=reverse)
            result = elements_A[:args.limit]
            
        print(f"\n### Drill-Down for Metric: {args.metric} (Static) | Baseline: {static_baseline:.6f} (1/{n_elements_static})\n")
        print(generate_markdown_table(result, is_dynamic=False))

    else:
        # DYNAMIC MODE (Phase III/IV: B - A)
        elements_B_list = data_B.get("elements_decomposition", {}).get(args.metric, [])
        
        map_A = {el["element_id"]: el for el in elements_A_list}
        map_B = {el["element_id"]: el for el in elements_B_list}
        
        # Calcular baseline dinámico: 1 / unión de elementos en ambas entidades
        all_ids = set(map_A.keys()) | set(map_B.keys())
        n_elements_dynamic = len(all_ids)
        dynamic_baseline = 1.0 / n_elements_dynamic if n_elements_dynamic > 0 else 0.0
        
        deltas = compute_dynamic_attributions(map_A, map_B)
        
        # Map component names to dynamic keys (some keys share names, some are delta specific)
        sort_key_map = {
            "m": "delta_m",
            "theta_raw": "theta_diff", # Sort by raw phase difference
            "a_raw": "a_diff",
            "b_raw": "b_diff",
            "rho_diff": "rho_diff",
            "theta_diff": "theta_diff",
            "a_diff": "a_diff",
            "b_diff": "b_diff",
            "rho_ratio": "rho_ratio",
            "theta_ratio": "theta_ratio",
            "rho_k": "delta_rho_k",
            "theta_k": "delta_theta_k",
            "a_k": "delta_a_k",
            "b_k": "delta_b_k",
            "percent_complex": "percent_complex",
            "percent_magnitude": "percent_magnitude",
            "percent_phase": "percent_phase",
            "scenario": "scenario"
        }
        sort_key = sort_key_map.get(args.component, args.component)
        
        if args.element_id:
            result = [el for el in deltas if el["element_id"] == args.element_id]
            if not result:
                print(f"Element ID {args.element_id} not found in metric {args.metric}.")
                sys.exit(0)
        else:
            reverse = True if args.order == "descending" else False
            deltas.sort(key=lambda x: x.get(sort_key, 0), reverse=reverse)
            result = deltas[:args.limit]
            
        # Scenario summary (Table S1)
        scenario_counts = {"AB+": 0, "A0B": 0, "AB0": 0, "00": 0, "only-A": 0, "only-B": 0}
        for el in deltas:
            s = el.get("scenario", "")
            if s in scenario_counts:
                scenario_counts[s] += 1
        n_A = len(map_A)
        n_B = len(map_B)
        n_inter = len(set(map_A.keys()) & set(map_B.keys()))
        
        print(f"\n### Drill-Down for Metric: {args.metric} (Dynamic: B - A) | Baseline: {dynamic_baseline:.6f} (1/{n_elements_dynamic})\n")
        print(f"**Dynamic Domain Decomposition (Table S1):**")
        print(f"  |X(A)| = {n_A}  |  |X(B)| = {n_B}  |  |X(A)∩X(B)| = {n_inter}  |  |X(A)∪X(B)| = {n_elements_dynamic}")
        print(f"  AB+ = {scenario_counts['AB+']}  |  A0B = {scenario_counts['A0B']}  |  AB0 = {scenario_counts['AB0']}  |  00 = {scenario_counts['00']}  |  only-A = {scenario_counts['only-A']}  |  only-B = {scenario_counts['only-B']}")
        print(f"  (A0B/AB0/00 = zero-valued observation: z=0 but û≠0  |  only-A/only-B = structural absence: z=0 and û=0)")
        print()
        print(generate_markdown_table(result, is_dynamic=True))

if __name__ == "__main__":
    main()
