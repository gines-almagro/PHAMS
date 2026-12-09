# PHAMS — Phasorial Assessment and Measurement Space

## i) Overview of the PHAMS measurement system

**PHAMS** (*Phasorial Assessment and Measurement Space*) is a formal framework for metric evaluation and fusion that proposes to rigorously define a composite fusion system as a structured mathematical object. Specifically, PHAMS is conceived as a **hierarchical complex vector space** in which each metric is represented as a **complex number**:

- The **magnitude** (modulus) encodes the *volume* or *intensity* of the fused property.
- The **phase** (argument) encodes the *structural dispersion* of that property.

In this way, PHAMS integrates, within a single mathematical object, the quantification of both "how much" a property is manifested and "how" it is distributed across the elements of the system under evaluation. On this space, aggregation, composition and contribution operations are defined, yielding a coherent and traceable multilevel analysis (element $\to$ metric $\to$ *feature* $\to$ global) that is applicable to domains such as ontology evaluation.

---

## ii) Z-OQuaRE

The [`Z-OQuaRE`](./z-OQuaRE/) folder implements the **transformation of the scalar metrics of the OQuaRE framework** (*Ontology Quality Evaluation Framework*) **into the PHAMS space**. In other words, it takes the scalar metrics that OQuaRE defines for ontology evaluation and projects them onto the phasorial framework, enabling the use of the fusion, contribution and structural analysis operations provided by PHAMS.

### Elements and basic observations

The analysis is built upon the **basic observations** made on each **element** of the system (in the case of ontologies, the **classes**). For each element, the values it takes in each of the OQuaRE metrics in which it participates are recorded, thus producing an individual characterization that is subsequently aggregated.

### The 4 types of *features*

The metrics derived from the observations are grouped into **four types of *features***, inherited from the OQuaRE framework:

| *Feature*     | Description                                                                 |
|---------------|-----------------------------------------------------------------------------|
| **Hierarchy**    | Metrics related to the hierarchical structure of the ontology (depth, breadth, inheritance). |
| **Modularity**   | Metrics related to the modularity and cohesion across sets of classes.      |
| **Semantics**    | Metrics related to the semantic richness and coherence (relations, properties, annotations). |
| **Metadata**     | Metrics related to the metadata and documentation associated with the ontology. |

Each *feature* aggregates the metrics it contains and, in turn, contributes to the computation of the global value of the evaluated ontology.

---

## iii) Datasets

The [`Data`](./Data/) folder stores the information used for the **validation** of the ontology analysis framework based on the PHAMS space (Z-OQuaRE). **Two ontologies** are used:

- **Gene Ontology (GO)**
- **EDAM**

### General structure

```
Datasets/
├── Input/
└── Output/
    ├── GO/      (GO branch)
    │   ├── GO/
    │   ├── GOmf/
    │   └── GO-GOmf/
    └── EDAM/    (EDAM branch)
        ├── v126/
        ├── v120/
        └── v126-v120/
```

#### `Input/`

Holds the ontology in **`.owl`** format for each case:

- **Gene Ontology (GO)**: the full ontology and its **Molecular Function (`GOmf`)** partition.
- **EDAM**: versions **`v120`** and **`v126`**.

#### `Output/`

Holds the **results of applying PHAMS** to the input ontologies. The information is organized into **two branches** (`GO` and `EDAM`), each with **three subfolders**:

- **EDAM**: `v126`, `v120`, `v126-v120`
- **GO**: `GO`, `GOmf`, `GO-GOmf`

The `v126`, `v120`, `GO` and `GOmf` folders (individual analyses) share the following internal structure:

##### `raw_metrics/`

Contains the **raw data** of the observations on each element of the system (classes):

- A **JSON** with the raw data of the observations (basic metrics) on each element (class).
- A **characterization JSON** of each element (class) for each of the metrics in which it participates.
- A **file with tables** for each metric, grouping the characterized elements into **weighted blocks** for the *block-weight* analysis, together with the **plots** of the **Pareto** and **block-weight** analyses.
- A **Markdown (`.md`) file** with the characterization and contribution tables in the **three dimensions** of an individual element used as an example.

##### `max_cumulative/`

Results in **JSON files** from applying, to the magnitude of each metric the **`max` scaling function** and the ***cumulative* weight factor** of the *features* (all *features* weigh equally).

Contents:

- **Characterization and contributions JSON** of metrics, *features* and global.
- A **`plots/` folder** with a:
  - **complex vector** of metrics, features and global system represented within the complex plane.
  - **radar plot** in which, for each metric, its **normalized magnitude (`rho_k`)**, and **homogeneity component (`a_k`)** are represented.
    - Distinguishing metrics between **qualities** and **defects**
    - And computing the **surface percentage** occupied by the magnitudes and the homogeneous contributions in each group.

##### `oquare_cumulative/`

Contains the **same information** as `max_cumulative`, but where the raw magnitudes of the metrics have been scaled using the **scaling function of the OQuaRE framework** (instead of the `max` function).

#### `v126-v120` folder (EDAM branch) and `GO-GOmf` folder (GO branch) 

These folders correspond to the comparative analyses between the two versions/partitions of each ontology applying the 'max' scaling function and 'cumulative' weight factor.

Contents:

- **Characterization and contributions JSON** of metrics, *features* and global to the difference.
- A **`plots/` folder** with a:
  - **difference complex vector** of metrics and global system represented within the complex plane.
  - **bar chart** showing the effect size for the difference in each metric, along with its 95% confidence interval, and indicating statistical significance with an asterisk.

### `src/`

The [`src/`](./src/) folder hosts **all the scripts** used for processing, computation and generation of results. A detailed description of each script can be found in its corresponding [README](./src/README.md).
