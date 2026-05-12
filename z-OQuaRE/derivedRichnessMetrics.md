# Transformation from OQuaRE to z-OQuaRE metrics

## Basic Metrics

![Table of basic elements and their properties](../Images/BasicMetrics.PNG)

## Derived Richness Metrics

### $Z_{RR}$ -- Relationship Richness

#### Description:

Measures the proportion of non-inheritance relationships, object and datatype properties, relative to the total relational space of the ontology, quantifying the semantic diversity of the knowledge representation beyond the taxonomic
backbone.

#### Original Formula:

$$
\mathrm{RROnto}
 = \frac{\displaystyle\sum_{i=1}^{|C|} prop(C_i)}
        {\displaystyle\sum_{i=1}^{|C|} sub(C_i) \;+\; sub(C^{\mathrm{thing}}) \;+\; \displaystyle\sum_{i=1}^{|C|} prop(C_i)},
$$

where:

* $C_i$ is the $i^{th}$ named class in the ontology, excluding *owl:Thing*.
* $sub(C_i)$ is the number of direct subclasses of $C_i$ (a property of each named class).
* $C^{\mathrm{thing}}$ denotes *owl:Thing*, and $sub(C^{\mathrm{thing}})$ is its number of direct subclasses.
* $prop(C_i)$ is the number of direct object and datatype properties asseted in the class $C_i$.
* $|C|$ is the total number of named classes.

The numerator represents the total number of direct subclass (hierarchical) relationships in the ontology. The denominator adds to that the total number of direct property asserted, yielding all schema-level relationships (inheritance + properties). Thus, $\mathrm{RROnto}$ quantifies the proportion of no-taxonomic relations within the entire set of relationships, reflecting how heavily the ontology relies on property enrichment versus subclass structure. A value of $1$ means no properties are used (pure taxonomy); a value approaching $0$ indicates that property usages vastly dominate over inheritance links.

### $Z_{CR}$ -- Class Richness

#### Description:

Measures the mean and dispersion of the number of individuals per class, quantifying the degree to which the ontology is populated with concrete instances relative to its conceptual structure.

#### Oringial Formula

$$
\mathrm{CROnto}
 = \frac{\displaystyle\sum_{i=1}^{|C|} ind(C_i)}
        {|C|},
$$

where:

* $C_i$ is the $i$-th named class in the ontology ($i = 1,\dots,|C|$), excluding *owl:Thing*.
* $ind(C_i)$ is the number of named individuals declared for class $C_i$ (a per‑class property from the table 7).
* $|C|$ is the total number of named classes.

The numerator sums, over all named classes, the count of declared individuals. The denominator is simply the number of named classes. This yields the average number of instances per class, measuring how populated the ontology is at the instance level. A value of $0$ indicates no individuals are declared; larger values reflect richer ABox instantiation.

#### Classification:

**Quality-oriented**. Higher values of $\rho$ indicate a more densely populated ontology, reflecting greater practical utility for knowledge-based reasoning, data integration, and semantic querying.

#### Phase selection ($\theta_{\mathrm{CR}}$):

$\mathrm{CROnto}$ is the arithmetic mean of the individual count ($ind(C_i)$) per class, which is non-negative and has no natural upper bound. Applying Rule~1 (Section~\ref{subsec:selectionCriterion}), the \textbf{Coefficient of Variation} (Equation~\ref{eq:cv}) captures the orthogonal dimension.

#### Complex representation:

$$
  z_{\mathrm{CR}} = \rho \cdot e^{\,i\,\theta_{\mathrm{CR}}},
  \qquad
  a = \rho \cdot \cos\theta_{\mathrm{CR}},
  \quad
  b = \rho \cdot \sin\theta_{\mathrm{CR}}
$$

### $Z_{AN}$ -- Annotation Richness

#### Description:

Measures the mean and dispersion of the number of annotation properties per class, quantifying the
degree of human-readable documentation and metadata attached to the ontology's
conceptual structure.

#### Original Formula:

$$
\rho = \mathrm{ANOnto}
 = \frac{\displaystyle\sum_{i=1}^{|C|} ann(C_i)}
        {|C|},
$$

where:

* $C_i$ is the $i$-th named class in the ontology ($i = 1,\dots,|C|$), excluding *owl:Thing*.
* $ann(C_i)$ is the number of annotation property assertions for the named class $C_i$ (e.g., *rdfs:label*, *rdfs:comment*, and other annotations).
* $|C|$ is the total number of named classes.


The numerator sums all annotation assertions across all named classes; the denominator is the number of named classes. This yields the average number of annotations per class, quantifying the richness of human-readable documentation and metadata attached to the classes. Higher values indicate more thoroughly documented classes.

#### Classification:

**Quality-oriented**. Higher values of $\rho$ indicate richer documentation. More annotation properties per class improve human understandability, facilitate reuse across communities, and support ontology maintenance over time.

#### Phase selection ($\theta_{\mathrm{AN}}$):

$\mathrm{ANOnto}$ is the arithmetic mean of the annotation count ($ann(C_i)$) per class, which is non-negative and has no natural upper bound. Applying Rule~1 (Section "Selection of the Phase Component"), the **Coefficient of Variation** captures the orthogonal dimension.

#### Complex representation:

$$
  z_{\mathrm{AN}} = \rho \cdot e^{\,i\,\theta_{\mathrm{AN}}},
  \qquad
  a = \rho \cdot \cos\theta_{\mathrm{AN}},
  \quad
  b = \rho \cdot \sin\theta_{\mathrm{AN}}
$$
