# PHAMS Framework – Z-OQuare Ontology Metrics & Complex-Attribution Toolkit

Z-OQuare is an instantiation of phasorial assessment and measurement space (PHAMS) for analyzing OWL ontologies based on an advanced characterization that projects metrics onto the complex plane
($z = m·e^{iθ}$) and decomposes the contribution of each element (class, path
or axiom) to each aggregated metric. It includes a dynamic comparison pipeline
between two entities (two versions of the same ontology, two different
ontologies, etc.).

---

## Table of Contents

1. [Overview](#overview)
2. [Installation](#installation)
3. [Execution Pipeline](#execution-pipeline)
4. [Script Reference](#script-reference)
   - 1. `main.py` – Basic Metrics
   - 2. `complex_metrics_parall.py` – Derived Metrics + Characterization (Phases I–II)
   - 3. `pareto_block_analysis_phaseI.py` – Pareto & Block-Weight (static)
   - 4. `element_drilldown.py` – Element Drill-Down (static mode)
   - 5. `phams_comparison.py` – Dynamic Comparison (Phases III–V)
   - 6. `element_drilldown.py` – Element Drill-Down (dynamic B−A mode)
   - 7. `pareto_block_analysis_difference.py` – Pareto & Block-Weight (difference)
5. [Output Structure](#output-structure)

---

## Overview

The PHAMS pipeline is organized into five logical phases grouped into two
blocks:

| Phase | Output | Responsible script |
|-------|--------|---------------------|
| **Phase 0 – Capture** | Basic metrics per element | `main.py` |
| **Phase I – Geometric Identity Module: Raw aggregation and Structural Decomposition** | Characterization per element (raw), metric (raw), feature (norm) and global (norm). Pareto analysis and bloc-weight profiling per metric | `complex_metrics.py` + `pareto_block_analysis.py`|
| **Phase II – Attribution Module: Structural Decomposition** | $A_{\theta}$, $A_{\rho}$, $A_{z}$ contributions per element $\to$ metric, metric $\to$ feature, metric $\to$ global, feature $\to$ global | `complex_metrics.py` + `element_drilldown.py` |
| **Phase III – Dynamic Characterization: Difference** | Δz, Δρ, Δθ, $\rho_B / \rho_A$ per element (raw), metric (raw), feature (norm) and global (norm) | `phams_comparison.py`|
| **Phase IV – Dynamic Attribution** | $A_{\theta}$, $A_{\rho}$, $A_{z}$ contributions per $\Delta$ element, $\Delta$ metric and $\Delta$ feature to $\Delta$ global | `phams_comparison.py` + `element_drilldown.py` |
| **Phase V – Global aggregation of the difference** | Global z_diff, L1 normalization and statistical tests| `phams_comparison.py` |

Phases I–II operate on a single entity. Phases III–V compare two entities
(A vs B).

---

## Installation

```bash
# 1. Create a virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate         # Linux / macOS
# .venv\Scripts\activate          # Windows

# 2. Install dependencies
pip install -r requirements.txt
```

External dependencies:

| Package       | Purpose                                                |
|---------------|--------------------------------------------------------|
| `owlready2`   | Loading and navigating OWL/RDF ontologies              |
| `numpy`       | Numerical computing and complex arithmetic             |
| `matplotlib`  | Plot generation (`Agg` backend, non-interactive)        |
| `scipy`       | Normality tests and Hotelling T² (optional but recommended) |

> If `scipy` is not installed, the scripts emit a `WARNING` and fall back to
> an alternative path or skip the test altogether.

---

## Execution Pipeline

### Static flow (single entity)

```
ontology.owl
     │
     ▼
[1] main.py                       →  output/metrics.json  (basic metrics)
     │
     ▼
[2] complex_metrics_parall.py     →  output/<entity>_phams_characterization.json   (Phases I + II metrics + Global)
                                   →  output/<entity>_elements_decomposition.json  (Phase II per element)
                                   →  output/plots/complex_plane.png
                                   →  output/plots/radar_<scaling>.png
                                   →  output/plots/<metric>_decomposition.png (one per metric)
     │
     ▼
[3] pareto_block_analysis_phaseI.py   →  Pareto plots + Block-Weight plot + block-weight table
     │
     ▼
[4] element_drilldown.py (static mode)  →  Markdown table with top-N elements
```

### Dynamic flow (A vs B comparison)

Requires the static flow to have been executed for **both** entities (A and B):

```
<entity_A>_phams_characterization.json
<entity_B>_phams_characterization.json
<entity_A>_elements_decomposition.json
<entity_B>_elements_decomposition.json
                │
                ▼
[5] phams_comparison.py            →  comparison_output/phams_comparison_results.json  (Phases III, IV, V)
                                      comparison_output/complex_difference.png
                │
                ▼
[6] element_drilldown.py (B−A)    →  Markdown table with top-N elements of the difference
                │
                ▼
[7] pareto_block_analysis_difference.py   →  Pareto + Block-Weight plots of the difference + table
```

---

## Script Reference

### 1. `main.py` – Basic Metrics

**Purpose:** Loads an OWL ontology using `owlready2` and produces a JSON
snapshot with all the basic metrics (class counts, hierarchy depth, properties,
axiomatics, etc.). It is the entry point for the entire PHAMS pipeline.

**Parameters:**

| Parameter        | Type     | Default                  | Description |
|------------------|----------|--------------------------|-------------|
| `owl_file`       | positional | –                      | Path or URL of the OWL ontology file |
| `--output`, `-o`| optional | `output/metrics.json`    | Destination JSON file for the snapshot |
| `--csv`          | optional | `None`                   | Additionally exports the class table as CSV |
| `--verbose`, `-v`| flag    | `False`                  | Enable DEBUG-level logging |

**Examples:**

```bash
python main.py ontology.owl
python main.py ontology.owl --output output/metrics.json --csv output/classes.csv
python main.py https://w3id.org/example/ontology.owl --verbose
```

---

### 2. `complex_metrics_parall.py` – Derived metrics, features and global system (Phases I & II)

**Purpose:** Starting from the `metrics.json` produced by `main.py`, it computes:

1. **Phase I – Raw aggregation:** for each metric, a complex value
   `z_raw = m·e^{iθ}` and a Global `z_raw` aggregating all metrics.
2. **Phase II – Per-element decomposition:** for each metric, a list of
   elements with their contribution `{element_id, m_k, θ_k, a_k, b_k, ρ_k}`.
3. Plots:
   - Complex plane of all metrics + Global.
   - Radar chart (1–5 or raw, depending on `--scaling`).
   - Per-element decomposition for each metric.

It uses **parallelization** via `concurrent.futures` to accelerate the
characterization.

**Parameters:**

| Parameter                  | Type     | Default      | Description |
|----------------------------|----------|--------------|-------------|
| `json_file`                | positional | –          | Path to the entity's `metrics.json` |
| `--scaling`, `-s`          | choice   | `oquare`     | Scaling method: `oquare` (1–5) or `max` (raw / threshold_5) |
| `--density_weight`, `-dw`  | choice   | `cumulative`| Density weight: `cumulative` (`w_k=1`) or `homogeneous` (`w_k=1/N_k`) |
| `--output_dir`, `-o`       | optional | `output`     | Output directory for JSONs and plots |

**Outputs:**

- `<output_dir>/<entity>_phams_characterization.json` – Main characterization (Phases I & II metrics + Global).
- `<output_dir>/<entity>_elements_decomposition.json` – Per-element decomposition.
- `<output_dir>/plots/complex_plane.png`
- `<output_dir>/plots/radar_<scaling>.png`
- `<output_dir>/plots/<metric>_decomposition.png` (one per metric).

**Example:**

```bash
python complex_metrics_parall.py output/metrics.json \
    --scaling oquare \
    --density_weight cumulative \
    --output_dir output
```

---

### 3. `pareto_block_analysis_phaseI.py` – Static Pareto & Block-Weight

**Purpose:** Starting from `<entity>_elements_decomposition.json`, it produces
for a given metric and component (`a_k`, `b_k`, `ρ_k` or `θ_k`):

- **Pareto** chart (cumulative curve with percentage threshold).
- **Block-Weight** plot and table: histogram of element weights grouped into
  `--bins` buckets, showing how the contribution mass is distributed.

**Parameters:**

| Parameter     | Type     | Default | Description |
|---------------|----------|---------|-------------|
| `json_file`   | positional | –     | Path to the `*_elements_decomposition.json` |
| `metric`      | positional | –     | Metric to analyze (e.g. `Z_DIT`) |
| `component`   | choice   | –       | `a_k`, `b_k`, `ρ_k` or `θ_k` |
| `percentage`  | float    | –       | Pareto threshold (0–100) |
| `--bins`      | integer  | `25`    | Number of buckets for the Block-Weight analysis |

**Example:**

```bash
python pareto_block_analysis_phaseI.py output/MyOnto_elements_decomposition.json \
    Z_DIT a_k 80 --bins 25
```

---

### 4. `element_drilldown.py` (static mode) – Top-N elements of a metric

**Purpose:** Starting from a single `*_elements_decomposition.json`, returns
a **Markdown table** with the top-N elements of a given metric, sorted by the
specified component. It also allows retrieving the values of a specific
element by its `element_id`.

The *baseline* shown in the header is `1 / N_elements` (uniform), which allows
comparing each element's actual contribution against a homogeneous
distribution.

**Parameters:**

| Parameter          | Type     | Default            | Description |
|--------------------|----------|--------------------|-------------|
| `json_A`           | positional | –                | Path to the `*_elements_decomposition.json` |
| `json_B`           | optional | `None`             | If omitted → static mode. If provided → dynamic mode (see script 6) |
| `--metric`, `-m`   | required | –                  | Metric to analyze |
| `--component`, `-c`| choice   | `percent_complex`  | Component to sort/filter by |
| `--limit`, `-l`    | integer  | `10`               | Number of elements to return |
| `--order`, `-o`    | choice   | `descending`       | `ascending` or `descending` |
| `--element_id`, `-eid` | optional | `None`         | Specific ID; overrides `--limit` and `--order` |

**Valid components (static):** `m`, `theta_raw`, `a_raw`, `b_raw`,
`rho_k`, `theta_k`, `a_k`, `b_k`, `percent_complex`, `percent_magnitude`,
`percent_phase`.

**Example:**

```bash
python element_drilldown.py output/MyOnto_elements_decomposition.json \
    --metric Z_DIT --component percent_complex --limit 15 --order descending
```

---

### 5. `phams_comparison.py` – Dynamic comparison (Phases III, IV & V)

**Purpose:** Starting from the two PHAMS characterization files of entities A
and B, it computes:

- **Phase III – Raw difference:** `Δz`, `Δρ`, `Δθ` per metric and Global `z_diff`.
- **Phase IV – Percentage attribution:** decomposition into `% complex`,
  `% magnitude`, `% phase` of each element relative to the total difference.
- **Phase V – Global aggregation of the difference:** normalization and
  statistical tests (Hotelling T²) when the decomposition JSONs are provided.

It also generates the complex-plane plot of the difference.

**Parameters:**

| Parameter          | Type     | Default              | Description |
|--------------------|----------|----------------------|-------------|
| `char_A`           | positional | –                  | Path to A's `*_phams_characterization.json` |
| `char_B`           | positional | –                  | Path to B's `*_phams_characterization.json` |
| `--elem_A`         | optional | `None`               | Path to A's `*_elements_decomposition.json` (enables Hotelling T² and drill-down) |
| `--elem_B`         | optional | `None`               | Same for B |
| `--output_dir`, `-o`| optional| `comparison_output`  | Output directory |

**Outputs:**

- `<output_dir>/phams_comparison_results.json` – Full results (Phases III–V).
- `<output_dir>/complex_difference.png` – Complex plane of the differences.

**Example:**

```bash
python phams_comparison.py \
    output/A_phams_characterization.json \
    output/B_phams_characterization.json \
    --elem_A output/A_elements_decomposition.json \
    --elem_B output/B_elements_decomposition.json \
    --output_dir comparison_output
```

---

### 6. `element_drilldown.py` (dynamic B−A mode) – Top-N elements of the difference

**Purpose:** Same script as in point 4, but invoked with **two** decomposition
files. It computes the dynamic difference `B − A` for each element and returns
a Markdown table sorted by the selected component.

The *baseline* shown is `1 / N_union_elements` (1 over the cardinality of the
union of elements in both entities), which helps identify new or missing
elements.

**Component mapping (static input → dynamic JSON key):**

| Component (input) | Real key in dynamic JSON |
|--------------------|-----------------------------|
| `m`                | `delta_m`                   |
| `theta_raw`        | `theta_diff`                |
| `a_raw`            | `a_diff`                    |
| `b_raw`            | `b_diff`                    |
| `rho_diff`         | `rho_diff`                  |
| `theta_diff`       | `theta_diff`                |
| `a_diff`           | `a_diff`                    |
| `b_diff`           | `b_diff`                    |
| `rho_ratio`        | `rho_ratio`                 |
| `theta_ratio`      | `theta_ratio`               |
| `rho_k`            | `delta_rho_k`               |
| `theta_k`          | `delta_theta_k`             |
| `a_k`              | `delta_a_k`                 |
| `b_k`              | `delta_b_k`                 |
| `percent_complex`  | `percent_complex`           |
| `percent_magnitude`| `percent_magnitude`         |
| `percent_phase`    | `percent_phase`             |

**Example:**

```bash
python element_drilldown.py \
    output/A_elements_decomposition.json \
    output/B_elements_decomposition.json \
    --metric Z_DIT --component percent_complex --limit 20
```

---

### 7. `pareto_block_analysis_difference.py` – Pareto & Block-Weight of the difference

**Purpose:** Starting from the two `*_elements_decomposition.json` files of A
and B, it produces for a given metric:

- **Pareto** plot of the difference (left axis: `component_1`).
- **Cumulative** curve of the secondary component (right axis: `component_2`).
- **Block-Weight** plot of the difference, grouped into `--bins` buckets.
- **Block-Weight table** with weights and counts per bucket.

**Parameters:**

| Parameter        | Type     | Default  | Description |
|------------------|----------|----------|-------------|
| `json_A`         | positional | –      | Path to A's `*_elements_decomposition.json` |
| `json_B`         | positional | –      | Same for B |
| `metric`         | positional | –      | Metric to analyze |
| `component_1`    | choice   | –        | Primary component (left axis, Pareto) |
| `component_2`    | choice   | –        | Secondary component (right axis, cumulative) |
| `percentage`     | float    | –        | Pareto threshold (0–100) |
| `--bins`         | integer  | `25`     | Number of buckets for the Block-Weight |
| `--out_dir`      | optional | `.`      | Output directory for the plot |
| `--entity_name`  | optional | `A_vs_B` | Name to display in the plot title |

**Choices for `component_1`/`component_2`:** `delta_a_k`, `delta_b_k`,
`delta_rho_k`, `delta_theta_k`, `percent_complex`, `percent_magnitude`,
`percent_phase`.

**Example:**

```bash
python pareto_block_analysis_difference.py \
    output/A_elements_decomposition.json \
    output/B_elements_decomposition.json \
    Z_DIT delta_a_k percent_complex 80 --bins 25 \
    --out_dir comparison_output --entity_name "OntoA_vs_OntoB"
```

---

## Output Structure

```
.
├── output/                                     # Static flow outputs
│   ├── metrics.json
│   ├── <entity>_phams_characterization.json
│   ├── <entity>_elements_decomposition.json
│   └── plots/
│       ├── complex_plane.png
│       ├── radar_<scaling>.png
│       └── <metric>_decomposition.png
│
└── comparison_output/                          # Dynamic flow outputs
    ├── phams_comparison_results.json
    └── complex_difference.png
```

> `<entity>` is derived from the penultimate segment of the `ontology_iri`
> found in `metrics.json`. If the field is missing, `Entity` is used as the
> default name.

---

## Notes

- All scripts use matplotlib's `Agg` backend: they do not open windows and are
  safe for headless / CI environments.
- `scipy` is optional. Its absence disables normality tests and Hotelling T²,
  but the rest of the pipeline works normally.
- The `percent_*` components (complex / magnitude / phase attribution) are the
  recommended entry point for drill-down and dynamic Pareto analysis, as they
  jointly capture both magnitude and phase of each element's contribution.
