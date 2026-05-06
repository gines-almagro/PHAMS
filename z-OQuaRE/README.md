# Transformation from OQuaRE to z-OQuaRE metrics

## Basic Metrics

![Table of basic elements and their properties](../Images/BasicMetrics.PNG)



### $Z_{PRO}$

#### Description

$$
\rho = \mathrm{PROnto}
 = \frac{\displaystyle\sum_{i=1}^{|C|} sub(C_i) \;+\; sub(C^{\mathrm{thing}})}
        {\displaystyle\sum_{i=1}^{|C|} sub(C_i) \;+\; sub(C^{\mathrm{thing}}) \;+\; \sum_{i=1}^{|C|} uprop(C_i)},
$$

where:

* $C_i$ is the $i$-th named class in the ontology ($i = 1,\dots,|C|$), excluding *owl:Thing*.
* $sub(C_i)$ is the number of direct subclasses of class $C_i$ (a property from the table 7).
* $C^{\mathrm{thing}}$ denotes *owl:Thing*, and $sub(C^{\mathrm{thing}})$ is its number of direct subclasses.
* $uprop(C_i)$ is the number of direct properties (both object and datatype) used by class $C_i$ (property from the table 7).

The numerator totals all direct subclass relationships across the ontology (including those of *owl:Thing*). The denominator adds to that total the sum of all direct property usages across all named classes. The ratio thus measures the taxonomic dominance of the ontology: the proportion of structural (inheritance) links among all schema-level links (inheritance + property usage).  

$\mathrm{PROnto}$ falls within $[0,1]$: it is $1$ when no class uses any property (pure taxonomy), and it approaches $0$ as property usage dominates over subclass relationships.

#### Phase Selection

PROnto is a globally aggregated ratio bounded in [0, 1], measuring the proportion of subclass links among all structural links in an ontology. As a ratio over discrete count data, it falls under the second case of the selection criterion, making normalized entropy the natural candidate for its phase measure.

The property orthogonal to PROnto's magnitude is the distributional uniformity of subclass relationships across parent classes. While the magnitude answers how taxonomically dominant an ontology is, the phase answers how evenly that taxonomic structure is spread: a perfectly balanced taxonomy, where every parent class carries a similar share of subclass links, yields a phase near zero, whereas a degenerate star-shaped hierarchy, where nearly all subclass links descend from a single node, drives the phase toward its maximum. This contrast is precisely what entropy captures, penalizing concentration and rewarding uniformity.

Normalized entropy is preferred over the coefficient of variation here because PROnto is not an average of per-class values but a pooled ratio, so there is no single well-defined mean to anchor a CV calculation. It is preferred over the Gini coefficient because the diagnostic interest lies in how many classes share the taxonomic load, a question of frequency distribution rather than cumulative inequality. The normalization by the logarithm of the number of parent nodes ensures scale invariance across ontologies of different sizes and keeps the phase within the required range, preserving the metrological semantics of the complex representation throughout.

### $Z_{RR}$ -- Relationship Richness

Description:
Measures the proportion of non-inheritance relationships, object and datatype properties, relative to the total relational space of the ontology, quantifying the semantic diversity of the knowledge representation beyond the taxonomic
backbone.

\paragraph{Revised Formula (using table notation):}
\begin{equation}\label{eq:zrro_revised}
\mathrm{RROnto}
 = \frac{\displaystyle\sum_{i=1}^{|C|} prop(C_i)}
        {\displaystyle\sum_{i=1}^{|C|} sub(C_i) \;+\; sub(C^{\mathrm{thing}}) \;+\; \displaystyle\sum_{i=1}^{|C|} prop(C_i)},
\end{equation}

\noindent
where:
\begin{itemize}
  \item $C_i$ is the $i$-th named class in the ontology, excluding \texttt{owl:Thing}.
  \item $sub(C_i)$ is the number of direct subclasses of $C_i$ (a property of each named class).
  \item $C^{\mathrm{thing}}$ denotes \texttt{owl:Thing}, and $sub(C^{\mathrm{thing}})$ is its number of direct subclasses.
  \item $prop(C_i)$ is the number of direct object and datatype properties asseted in the class $C_i$.
  \item $|C|$ is the total number of named classes.
\end{itemize}

The numerator represents the total number of direct subclass (hierarchical) relationships in the ontology. The denominator adds to that the total number of direct property asserted, yielding all schema-level relationships (inheritance + properties). Thus, $\mathrm{RROnto}$ quantifies the proportion of no-taxonomic relations within the entire set of relationships, reflecting how heavily the ontology relies on property enrichment versus subclass structure. A value of $1$ means no properties are used (pure taxonomy); a value approaching $0$ indicates that property usages vastly dominate over inheritance links.

### $Z_{CR}$ -- Class Richness

**Description:**
Measures the mean and dispersion of the number of individuals per class, quantifying the degree to which the ontology is populated with concrete instances relative to its conceptual structure.

Oringial Formula:

\mathrm{CROnto}
 = \frac{\displaystyle\sum_{i=1}^{|C|} ind(C_i)}
        {|C|},

where:

* $C_i$ is the $i$-th named class in the ontology ($i = 1,\dots,|C|$), excluding *owl:Thing*.
* $ind(C_i)$ is the number of named individuals declared for class $C_i$ (a per‑class property from the table 7).
* $|C|$ is the total number of named classes.

The numerator sums, over all named classes, the count of declared individuals. The denominator is simply the number of named classes. This yields the average number of instances per class, measuring how populated the ontology is at the instance level. A value of $0$ indicates no individuals are declared; larger values reflect richer ABox instantiation.

**Classification:**
Quality-oriented. Higher values of $\rho$ indicate a more densely populated ontology, reflecting greater practical utility for knowledge-based reasoning, data integration, and semantic querying.

**Phase selection ($\theta_{\mathrm{CR}}$):**
$\mathrm{CROnto}$ is the arithmetic mean of the individual count ($ind(C_i)$) per class, which is non-negative and has no natural upper bound. Applying Rule~1 (Section~\ref{subsec:selectionCriterion}), the \textbf{Coefficient of Variation} (Equation~\ref{eq:cv}) captures the orthogonal dimension.

\paragraph{Complex representation:}
$$
  z_{\mathrm{CR}} = \rho \cdot e^{\,i\,\theta_{\mathrm{CR}}},
  \qquad
  a = \rho \cdot \cos\theta_{\mathrm{CR}},
  \quad
  b = \rho \cdot \sin\theta_{\mathrm{CR}}
$$
