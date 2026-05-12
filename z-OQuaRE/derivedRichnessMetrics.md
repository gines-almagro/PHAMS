# Transformation from OQuaRE to z-OQuaRE metrics

## Basic Metrics

![Table of basic elements and their properties](../Images/BasicMetrics.PNG)

## Derived Richness Metrics

### $Z_{PR}$ -- Properties Richness

#### Description

Measures the proportion and dispersion of subclass relationships relative to the total number of relationships and property usages in the ontology per named class, excluding *owl:Thing*, quantifying how taxonomically dominant the structure is with respect to its semantic enrichment through properties.

#### Original Formula

$$
\rho = \mathrm{PROnto}
 = \frac{\displaystyle\sum_{i=1}^{|C|} sub(C_i) }
        {\displaystyle\sum_{i=1}^{|C|} (sub(C_i) + uprop(C_i))},
$$

where:

* $C_i$ is the $i$-th named class in the ontology ($i = 1,\dots,|C|$), excluding *owl:Thing*.
* $sub(C_i)$ is the number of direct subclasses of class $C_i$.
* $uprop(C_i)$ is the number of direct properties (both object and datatype) used by class $C_i$.

#### Natural domain of $\rho$

The number of subclass relationships ($sub(C_i)$) and property usages ($uprop(C_i)$) for any named class are non-negative integers. Therefore, the numerator is non-negative ($\sum sub(C_i) \geq 0$). Since the denominator is the sum of the numerator and another non-negative term ($\sum uprop(C_i) \geq 0$), the ratio must satisfy $0 \leq \rho \leq 1$ whenever the formula is mathematically defined. The maximum $\rho = 1$ is attained when no named class asserts any properties ($\sum uprop(C_i) = 0$), representing a purely taxonomic structure where all semantic enrichment comes from subclass relations. Conversely, the minimum $\rho = 0$ is attained when there are no subclass relationships between named classes ($\sum sub(C_i) = 0$, forming a completely flat taxonomy among named concepts) but properties are asserted. The natural domain is therefore $\rho \in [0, 1]$.

#### Singular and undefined cases ($0/0$ and $n/0$)

When the ontology contains no named classes ($|C| = 0$), or when the existing named classes are entirely disconnected and devoid of properties (meaning they have neither subclasses nor property usages, making both $\sum sub(C_i) = 0$ and $\sum uprop(C_i) = 0$), the denominator vanishes and the numerator is also zero. This produces the indeterminate form $0/0$. The undefined form $n/0$ with $n > 0$ cannot arise under any circumstance: a strictly positive numerator implies the existence of at least one subclass relationship, which simultaneously guarantees a strictly positive denominator. By convention, in cases where the structural footprint is completely empty and the denominator evaluates to zero, $\rho$ is assigned the sentinel value $0$ and $\theta_{\mathrm{PR}} = 0$, so that $a = b = 0$:

$$  \rho =
  \begin{cases}
    0               & \text{if } \displaystyle\sum_{i=1}^{|C|} \left(sub(C_i) + uprop(C_i)\right) = 0, \\\\
    \mathrm{PROnto} & \text{otherwise.}
  \end{cases}$$

Automated pipelines must explicitly implement this guard to catch empty taxonomies or entirely sterile conceptual spaces, preventing indeterminate-form propagation.

#### Complex representation

$$
  z_{\mathrm{PR}} = \rho \cdot e^{\,i\,\theta_{\mathrm{PR}}},
  \qquad
  a = \rho \cdot \cos\theta_{\mathrm{PR}},
  \quad
  b = \rho \cdot \sin\theta_{\mathrm{PR}}
$$

#### Scaling Function

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct values of $\rho$
before entering the scoring thresholds:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $\leq 0.14$ | $(0.14,\,0.28]$ | $(0.28,\,0.42]$ | $(0.42,\,0.57]$ | $>0.57$ |

These thresholds are obtained by multiplying the OQuaRE original percentage boundaries (0, 0.2, 0.4, 0.6, 0.8) by $\cos(45°) = 1/\sqrt{2}$.

#### Classification

**Quality-oriented**. Higher values of $\rho$ indicate that the ontology's relational space is predominantly structured through subclass relationships, reflecting a well-developed taxonomic backbone relative to the degree of semantic enrichment through properties.

#### Phase Selection ($\theta_{\mathrm{PR}}$)

$\mathrm{PROnto}$ is a global ratio bounded in $[0,1]$ that quantifies the overall proportion of taxonomic relationships relative to the total semantic footprint. To capture the structural dispersion of this balance across the ontology, we evaluate the distribution of the local property richness ratios, defined as $pr_i = sub(C_i) / (sub(C_i) + uprop(C_i))$ for each named class (assigning $pr_i = 0$ if a class has no subclasses or properties). Since the metric is based on a ratio where the distributional shape and the concentration profile of this balance across classes are diagnostically relevant, Rule 3 from Section *Selection of the Phase Component* applies. The Gini coefficient captures the orthogonal dimension:

$$
  \theta_{\mathrm{PR}} = \frac{\pi}{2}\,G_{\mathrm{pr}},
$$

where $G_{\mathrm{pr}}$ is the Gini coefficient of the local ratios $\{pr_i\}$ computed over all named classes. This approach correctly maps the structural inequality of the semantic-taxonomic balance directly into the $[0, \pi/2]$ phase space. It is particularly informative here, as it robustly measures whether the property richness is evenly distributed across the taxonomy or heavily concentrated in a small subset of classes, without requiring theoretical upper bounds for the variance.

#### Conditions for $\theta_{\mathrm{PR}} = 0$

The phase $\theta_{\mathrm{PR}} = \frac{\pi}{2} G_{\mathrm{pr}}$, where $G_{\mathrm{pr}}$ is the Gini coefficient of the local property richness ratios {$pr_i$} computed over all named classes, equals zero whenever $G_{\mathrm{pr}} = 0$. This implies perfect structural equality, meaning every named class exhibits the exact same local ratio. This arises structurally in two situations: (i) the ontology contains exactly one named class, for which the inequality measure is zero by definition; and (ii) all named classes share the exact same proportion of subclass relationships relative to their total semantic footprint ($pr_i = k$ for all $i$). The most practically relevant instances occur at the extremes: $\rho = 1$, where every class relies purely on taxonomic links ($pr_i = 1$ everywhere applicable), and $\rho = 0$, where every class is taxonomically isolated but holds properties ($pr_i = 0$ everywhere). For intermediate values $0 < \rho < 1$, achieving $\theta_{\mathrm{PR}} = 0$ requires all classes to perfectly balance subclasses and properties in the exact same proportion $k$, an artificially uniform configuration that is highly improbable in real-world ontologies. Additionally, $\theta_{\mathrm{PR}} = 0$ is assigned by convention in the singular indeterminate cases.

#### Interpretation

The magnitude $\rho$ quantifies the raw taxonomic dominance of the ontology's relational space: the fraction of all relationships that correspond to subclass links as opposed to property usages. A value of $\rho = 1$ (Score 5) indicates that the ontology is purely taxonomic, all its relational structure is expressed through subclassing with no property usages, while $\rho = 0$ (Score 1) indicates a purely property-driven ontology with no subclass hierarchy at all. The phase $\theta_{\mathrm{PR}}$ captures the absolute heterogeneity of the per-class taxonomic ratio $r_i$ across all classes. A low $\theta_{\mathrm{PR}}$ ($\theta_{\mathrm{PR}} \rightarrow 0$), generating high *Effective Quality* ($a \approx \rho$), confirms that the balance between taxonomy and property usage is consistent throughout the ontology: all classes participate in the same relational style, whether predominantly taxonomic or predominantly property-driven, reflecting a coherent and uniform modelling approach. A high $\theta$ ($\theta \rightarrow \pi/2$), generating high Structural Noise ($b \approx \rho$), reveals that the global taxonomic ratio conceals a polarised modelling style: some classes are entirely taxonomy-driven while others rely exclusively on property usages, exposing an inconsistent authorship or a hybrid modelling approach in which different ontology regions follow incompatible design conventions. This inconsistency is invisible to the scalar score, which reports only the aggregate ratio regardless of how uniformly it is distributed across classes. For automated generation or refactoring pipelines, a positive net quality index ($Q_{\mathrm{qual}} = a - b > 0$) confirms that the modelling style is uniform and no structural harmonisation is needed; a negative value identifies dominant modelling polarisation and triggers a targeted style-harmonisation protocol to align the relational conventions across ontology regions.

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
