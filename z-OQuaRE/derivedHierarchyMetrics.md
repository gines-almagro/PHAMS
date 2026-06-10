# Transformation from OQuaRE to z-OQuaRE metrics

## Basic Metrics

![Table of basic elements and their properties](../Images/BasicMetrics.PNG)

## Derived Hierarchy Metrics

### $Z_{DIT}$ -- Depth of Inheritance Tree

#### Description

Measures the length of the longest path from any leaf class to *owl:Thing*, capturing the maximum depth reached by the inheritance hierarchy and the degree to which that maximum is representative of the overall depth distribution across all leaf classes.

#### Original Formula

$$
\rho = \mathrm{DITOnto}
     = \max_{i=1,\dots,|C^{\mathrm{leaf}}|} max\_path(C^{\mathrm{leaf}}_i),
$$

where:

* $C^{\mathrm{leaf}}_i$ is the $i^{th}$ leaf class in the ontology.
* $|C^{\mathrm{leaf}}|$ is the total number of named leaf classes.
* $max\_path(C^{\mathrm{leaf}}_i)$ is the number of edges of the longest path from $C^{\mathrm{leaf}}_i$ to *owl:Thing*.

#### Natural domain of $\rho$

$\mathrm{DITOnto}$ is a maximum over positive integers: every leaf class reaches *owl:Thing* via at least one edge, so $max\_path(C^{\mathrm{leaf}}_i) \geq 1$ for every $i$, and consequently $\rho \geq 1$ whenever at least one leaf class exists. The minimum $\rho = 1$ is attained when all leaf classes are direct children of *owl:Thing* (completely flat ontology). As the hierarchy deepens, the maximum path length grows without bound. The natural domain is therefore $\rho \in \{1, 2, 3, \dots\} = \mathbb{N}^{+}$.

#### Singular case ($|C^{\mathrm{leaf}}| = 0$)

$\mathrm{DITOnto}$ involves no division, so neither the form $n/0$ nor $0/0$ can arise. The only undefined case occurs when the ontology contains no leaf class, rendering the maximum in $\rho \in \{1, 2, 3, \dots\} = \mathbb{N}^{+}$ an operation over an empty set, which is undefined. By convention, $\rho$ is assigned the sentinel
value $0$, which lies outside the natural domain $\mathbb{N}^{+}$:

$$
  \rho =
  \begin{cases}
    0                 & \text{if } |C^{\mathrm{leaf}}| = 0, \\\\
    \mathrm{DITOnto}  & \text{otherwise,}
  \end{cases}
$$

with $\theta = 0$ by convention in the singular case, so that $a = b = 0$.
Entering $a = 0$ into the scoring function yields Score~5 ($0 \leq 1.41$),
correctly reflecting the absence of any inheritance depth to penalise. Automated pipelines should implement this guard explicitly to prevent division-by-zero propagation.

#### Complex representation

$$
  z_{\mathrm{DIT}} = \rho \cdot e^{\,i\,\theta_{\mathrm{DIT}}},
  \qquad
  a = \rho \cdot \cos\theta_{\mathrm{DIT}},
  \quad
  b = \rho \cdot \sin\theta_{\mathrm{DIT}}
$$

#### Scaling Function

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $\leq 2$ | $(2, 4]$ | $(4, 6]$ | $(6, 8]$ | $> 8$ |

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct value of $\rho$
before entering the scoring thresholds, obtained by multiplying the OQuaRE
direct-value boundaries $(8,6,4,2)$ by $\cos(45°) = 1/\sqrt{2}$:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $> 5.66$ | $(4.24,5.66]$ | $(2.83,4.24]$ | $(1.41,2.83]$ | $\leq 1.41$ |

Under the flattest possible ontology ($\rho = 1$), the equivalence value is $1/\sqrt{2} \approx 0.707 \leq 1.41$, placing the structural minimum firmly within Score 5. In the complex plane, $a$ can exceed $1.41$ even when $\rho = 2$ if $\theta < 45°$, correctly reflecting that a uniformly deep hierarchy carries greater systemic debt than the same maximum depth confined to a single branch.

#### Classification

**Defect-oriented**. Higher values of $\rho$ indicate a deeper maximum inheritance path, reflecting over-engineering of the hierarchy beyond what is necessary for adequate expressivity. In the complex representation, $a = \rho\cos\theta$ is the *Systemic Debt* and $b = \rho\sin\theta$ is the *Localised Debt*.

#### Phase selection ($\theta_{\mathrm{DIT}}$)

$\mathrm{DITOnto}$ is not an arithmetic mean but a maximum, so neither Rule 1 (which requires a well-defined population mean) nor Rule 2 nor 3 (which apply to categorical distributions) are appropriate. The orthogonal dimension for a maximum statistic is the **dispersion of the underlying depth distribution relative to that maximum**: how far the typical leaf depth is from the worst-case depth $\rho$. The distribution $\{D_i\}$ of maximum path lengths per leaf class is bounded above by $\rho$ itself and below by 1 (the minimum possible depth), both bounds being structurally determined. Absolute variation is semantically meaningful: the difference between a leaf at depth 1 and one at depth $\rho$ is not equivalent in relative terms across ontologies of different depth. Rule 4, from Section *Selection of the Phase Component*, therefore applies:

$$
  \theta_{\mathrm{DIT}}
    = \frac{\pi}{2} \cdot \frac{\sigma_D}{\sigma_{\max}},
$$

#### Conditions for $\theta_{\mathrm{DIT}} = 0$

where $\sigma_D$ is the standard deviation of $\{D_i\}$, the maximum path length per leaf class, over all leaf classes, and $\sigma_{\max}$ is the maximum attainable dispersion for a variable bounded in $[1,\,\rho]$, reached in the bimodal extreme where half the leaf classes have depth 1 and the remaining half have depth $\rho$:

$$
  \sigma_{\max} = \frac{\rho - 1}{2}.
$$

When $\rho = 1$ (flat ontology), $\sigma_{\max} = 0$ and $\sigma_D = 0$ simultaneously, all leaves are at depth 1, so the ratio is the indeterminate form $0/0$; by convention $\theta_{\mathrm{DIT}} = 0$ is assigned, reflecting the absence of any depth variation and the fully systemic (but minimal) nature of the defect. This normalisation ensures that $\theta_{\mathrm{DIT}}$ measures the relative concentration of depth across the hierarchy independently of the absolute maximum depth $\rho$: two ontologies where the deepest branch reaches depth 4 and 8 respectively, but where in both cases half the leaves are at minimum depth and half at maximum depth, receive the same $\theta = \pi/2$

#### Interpretation

The magnitude $\rho$ quantifies the worst-case depth of the inheritance hierarchy: the maximum number of edges from any leaf class to *owl:Thing*. A value of $\rho = 1$ (Score 5) indicates a completely flat ontology; values growing beyond 8 (Score 1) reveal a hierarchy with at least one branch that is excessively deep, indicating potential over-engineering. The phase $\theta_{\mathrm{DIT}}$ captures how representative this maximum depth is of the overall depth distribution across all leaf classes. A low $\theta_{\mathrm{DIT}}$ ($\theta_{\mathrm{DIT}} \rightarrow 0$), generating high Systemic Debt ($a \approx \rho$), reveals that virtually all leaf classes approach the maximum depth: the hierarchy is uniformly deep across all branches, making the over-engineering a pervasive architectural property that requires a global flattening of the inheritance structure to resolve, no single branch is the identifiable culprit. A high $\theta_{\mathrm{DIT}}$ ($\theta_{\mathrm{DIT}} \rightarrow \pi/2$), generating high Localised Debt ($b \approx \rho$), indicates that the maximum depth is produced by one or a handful of anomalously deep branches while the majority of leaf classes reside at much shallower levels: the over-engineering is confined to specific inheritance silos that can be resolved by targeted pruning of those branches without restructuring the broader hierarchy. For automated refactoring algorithms, a positive net defect index ($Q_{\mathrm{def}} = b - a > 0$) confirms that the depth problem is localised and amenable to surgical intervention; a negative value signals that the maximum depth is systemic across all branches and triggers a global hierarchy-flattening protocol. When $\rho = 0$ (no leaf classes), the pipeline registers an optimal state and no refactoring action is warranted.

### $Z_{NAC}$ -- Number of Ancestor Classes

#### Description

Measures the mean and dispersion of the number of direct superclasses per leaf class, quantifying the average degree of multiple inheritance among the terminal nodes of the ontology hierarchy.

#### Original Formula

$$
\rho = \mathrm{NACOnto}
 = \frac{\displaystyle\sum_{i=1}^{|C^{\mathrm{leaf}}|} sup(C^{\mathrm{leaf}}_i)}
        {|C^{\mathrm{leaf}}|},
$$

where:

* $C^{\mathrm{leaf}}_i$ is the $i^{th}$ leaf class in the ontology.
* $|C^{\mathrm{leaf}}|$ is the total number of named leaf classes.
* $sup(C^{\mathrm{leaf}}_i)$ is the number of direct superclasses of leaf class $C^{\mathrm{leaf}}_i$.

Note that $\mathrm{NACOnto}$ counts only *direct* superclasses of leaf classes, the immediate parents in the OWL hierarchy, not the full set of transitive ancestors.

#### Natural domain of $\rho$

Every leaf class has at least one direct superclass, so $sup(C^{\mathrm{leaf}}_i) \geq 1$ for all $i$, and the arithmetic mean satisfies $\rho \geq 1$ whenever the formula is defined. The minimum $\rho = 1$ is attained when every leaf class has exactly one direct superclass (pure single inheritance among leaves). Values $\rho > 1$ reflect the presence of multiple inheritance in some fraction of the leaf classes. The natural domain is therefore $\rho \in [1, +\infty)$.

#### Singular case ($|C^{\mathrm{leaf}}| = 0$)

When the ontology contains no leaf class, both the numerator and denominator vanish, yielding the indeterminate form $0/0$. The form $n/0$ with $n > 0$ cannot arise: a positive numerator requires at least one leaf class with $sup \geq 1$, which simultaneously renders the denominator strictly positive. By convention, $\rho$ is assigned the sentinel value $0$, which lies outside the natural domain $[1, +\infty)$:

$$
  \rho =
  \begin{cases}
    0                  & \text{if } |C^{\mathrm{leaf}}| = 0, \\\\
    \mathrm{NACOnto}   & \text{otherwise,}
  \end{cases}
$$

with $\theta = 0$ by convention in the singular case, so that $a = b = 0$.
Entering $a = 0$ into the scoring function yields Score~5 ($0\leq 1.41$),
correctly reflecting the absence of any leaf-level coupling to penalise. Automated pipelines should implement this guard explicitly to prevent division-by-zero propagation.

#### Complex representation

$$
  z_{\mathrm{NAC}} = \rho \cdot e^{\,i\,\theta_{\mathrm{NAC}}},
  \qquad
  a = \rho \cdot \cos\theta_{\mathrm{NAC}},
  \quad
  b = \rho \cdot \sin\theta_{\mathrm{NAC}}
$$

#### Scaling Function

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $\leq 2$ | $(2, 4]$ | $(4, 6]$ | $(6, 8]$ | $> 8$ |

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct value of $\rho$
before entering the scoring thresholds, obtained by multiplying the OQuaRE
direct-value boundaries $(8,6,4,2)$ by $\cos(45°) = 1/\sqrt{2}$:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $> 5.66$ | $(4.24,5.66]$ | $(2.83,4.24]$ | $(1.41,2.83]$ | $\leq 1.41$ |

Under pure single inheritance ($\rho = 1$), the equivalence value is $1/\sqrt{2} \approx 0.707 \leq 1.41$, placing the structural minimum firmly within Score 5. In the complex plane, $a$ can exceed $1.41$ even when $\rho = 2$ if $\theta < 45°$, correctly reflecting that uniformly distributed two-parent inheritance across all leaf classes constitutes greater systemic debt than the same mean concentrated in a subset of leaves.

####  Classification

**Defect-oriented**. Higher values of $\rho$ indicate that leaf classes carry more direct superclasses on average, reflecting heavier reliance on multiple inheritance at the terminal level of the hierarchy, which reduces maintainability and increases reasoner complexity. In the complex representation, $a = \rho\cos\theta$ is the *Systemic Debt* and $b = \rho\sin\theta$ is the *Localised Debt*.

#### Phase selection ($\theta_{\mathrm{NAC}}$)

$\mathrm{NACOnto}$ is the arithmetic mean of the direct superclass count ($sup(C^{\mathrm{leaf}}_i)$) per leaf class. This distribution is strictly positive (every leaf class has at least one direct superclass), non-negative, and has no natural upper bound. Applying Rule 1, from Section *Selection of the Phase Component*, the **Coefficient of Variation** captures the orthogonal dimension:

$$
  \theta_{\mathrm{NAC}}
    = \arctan\left(\frac{\sigma_{\mathrm{sup(C^{\mathrm{leaf}})}}}{\mu_{\mathrm{sup(C^{\mathrm{leaf}})}}}\right),
$$

where $\sigma_{\mathrm{sup(C^{\mathrm{leaf}})}}$ and $\mu_{\mathrm{sup(C^{\mathrm{leaf}}_i)}}$ are the standard deviation and mean of the direct superclass count over all leaf classes. Since every leaf class has at least one direct superclass, $\mu_{\mathrm{sup(C^leaf)}} \geq 1 > 0$ always, guaranteeing the CV is well-defined without any additional guard. The CV is scale-invariant: two ontologies whose leaf classes share the same relative distribution of parent counts yield the same $\theta_{\mathrm{NAC}}$ regardless of absolute ontology size, correctly reflecting that the structural balance of multiple inheritance at the leaf level is a relative property independent of scale. Normalised variance is not used because $sup(C^{\mathrm{leaf}}_i)$ has no natural upper bound, which is the condition required by Rule 4.

#### Conditions for $\theta_{\mathrm{NAC}} = 0$

$\theta_{\mathrm{NAC}}$ equals zero whenever $\sigma_{\mathrm{sup(C^{leaf})}} = 0$, that is, when all leaf classes share the same number of direct superclasses. This occurs in two structurally distinct situations: (i) the ontology has exactly one leaf class, for which the standard deviation is zero by definition; (ii) all leaf classes have an identical $sup(C^{leaf})$ value, regardless of their number. In both cases the distribution of superclass counts is degenerate and carries no structural dispersion, so $\theta_{\mathrm{NAC}} = 0$, $a = \rho$, and $b = 0$. Additionally, $\theta_{\mathrm{NAC}} = 0$ is assigned by convention in the singular case $|C^{\mathrm{leaf}}| = 0$ described above.

#### Interpretation

The magnitude $\rho$ quantifies the raw intensity of multiple inheritance at the leaf level: the mean number of direct superclasses per leaf class. A value of $\rho = 1$ (Score 5) indicates that every leaf class inherits from exactly one parent, the ideal single-inheritance case at the terminal level; values growing beyond 8 (Score 1) reveal that the average leaf class is embedded in a dense multiple-inheritance web, significantly increasing reasoning complexity and reducing the maintainability of the hierarchy at its most sensitive structural frontier. The phase $\theta_{\mathrm{NAC}}$ captures the relative heterogeneity of parent counts across all leaf classes. A low $\theta_{\mathrm{NAC}}$ ($\theta_{\mathrm{NAC}} \rightarrow 0$), generating high Systemic Debt ($a \approx \rho$), reveals that multiple inheritance is uniformly distributed across all leaf classes: every leaf contributes similarly to the high mean parent count, indicating a pervasive and standardised modelling pattern in which multiple inheritance has been adopted as a global design convention rather than as a targeted exception, a deeply embedded architectural flaw that requires a global redesign of the leaf-level inheritance structure. A high $\theta_{\mathrm{NAC}}$ ($\theta \rightarrow \pi/2$), generating high Localised Debt ($b \approx \rho$), indicates that the high mean is driven by a small subset of leaf classes with many direct parents while the majority of leaves retain single-parent inheritance: the multiple-inheritance overuse is confined to specific terminal nodes or isolated sub-hierarchies and can be resolved by targeted refactoring of those leaf classes without triggering a global schema redesign. For automated refactoring algorithms, a positive net defect index ($Q_{\mathrm{def}} = b - a > 0$) confirms that the multiple-inheritance problem is localised and amenable to surgical intervention; a negative value signals that the defect is systemic and triggers a global inheritance-restructuring protocol targeting the leaf population. When $\rho = 0$ (no leaf classes), the pipeline registers an optimal state and no
refactoring action is warranted.

### $Z_{NOC}$ -- Number of Children Classes

#### Description

Measures the mean and dispersion of the number of direct subclasses per non-leaf class, quantifying the branching factor of the inheritance hierarchy among the classes that actively participate in the taxonomic structure as parent nodes.

#### Original Formula

$$
\\rho = \mathrm{NOCOnto}
 = \frac{\displaystyle\sum_{i=1}^{|C|} sub(C_i) + |C^{root}|}
        {|C^{\mathrm{thing}}| - |C^{\mathrm{leaf}}|},
$$

where:

* $C_i$ is the $i^{th}$ named class in the ontology (excluding *owl:Thing*), with $i = 1,\dots,|C|$.
* $sub(C_i)$ is the number of direct subclasses of the named class $C_i$.
* $|C^{root}|$ is the total number of direct subclasses of the *owl:Thing*.
* $|C^{\mathrm{thing}}|$ is the total number of classes including *owl:Thing*, i.e., $|C| + 1$.
* $|C^{\mathrm{leaf}}|$ is the total number of leaf classes (leaves among the named classes).

Leaf classes are excluded from the denominator because their child count is identically zero by definition, and their inclusion would artificially dilute the mean branching factor of the active parent population. 

#### Natural domain of $\rho$

Every non-leaf class has at least one direct subclass by definition, so each term contributing to the numerator satisfies $sub(C_i) \geq 0$ and the total is strictly positive whenever non-leaf named classes exist, yielding $\rho \geq 1$. The minimum $\rho = 1$ is attained when every non-leaf class, including *owl:Thing*, has exactly one direct subclass (a pure chain taxonomy). Values $\rho > 1$ indicate that some parent classes branch into multiple children. The natural domain under normal operation is therefore $\rho \in [1, +\infty)$.

#### Boundary case ($|C| = 0$)

When no named class exists beyond *owl:Thing*, the numerator vanishes and the denominator equals $|C^{\mathrm{thing}}| - |C^{\mathrm{leaf}}| = 1 - 0 = 1$, since *owl:Thing* is always counted and there are no leaf classes to subtract. The formula yields the well-defined value $\rho = 0/1 = 0$, which lies outside the natural domain $[1,+\infty)$ and represents the degenerate ontology with no taxonomic structure to measure. No special guard is required; by convention $\theta = 0$ in this case, so that $a = b = 0$. Entering $a = 0$ into the scoring function yields Score5 ($0 \leq 2.12$).

#### Undefined case

The denominator equals $|C^{\mathrm{thing}}| - |C^{\mathrm{leaf}}| = (|C|+1) - |C^{\mathrm{leaf}}|$. Since leaf classes are a strict subset of named classes, $|C^{\mathrm{leaf}}| \leq |C| < |C|+1$, so the denominator satisfies $(|C|+1) - |C^{\mathrm{leaf}}| \geq 1 > 0$ for every possible ontology configuration. Neither the form $n/0$ nor $0/0$ can therefore arise, and no division-by-zero guard is required.

#### Complex representation

$$
  z_{\mathrm{NOC}} = \rho \cdot e^{\,i\,\theta_{\mathrm{NOC}}},
  \qquad
  a = \rho \cdot \cos\theta_{\mathrm{NOC}},
  \quad
  b = \rho \cdot \sin\theta_{\mathrm{NOC}}
$$

#### Scaling Function

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $\leq 3$ | $(3, 6]$ | $(6, 8]$ | $(8, 12]$ | $> 12$ |

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct value of $\rho$
before entering the scoring thresholds, obtained by multiplying the OQuaRE
direct-value boundaries $(12,8,6,3)$ by $\cos(45°) = 1/\sqrt{2}$:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $> 8.49$ | $(5.66,8.49]$ | $(4.24,5.66]$ | $(2.12,4.24]$ | $\leq 2.12$ |

$\mathrm{NOCOnto}$ uses this scale because its denominator excludes leaf classes, making the active parent population structurally denser: in typical ontologies, non-leaf classes carry a higher average child count than the global per-class average measured by metrics with denominators that include all classes. These wider thresholds accommodate this systematically higher baseline without artificially inflating the defect score. Under the structural minimum $\rho = 1$, the equivalence value is $1/\sqrt{2} \approx 0.707 \leq 2.12$, placing the minimum branching case within Score 5.

#### Classification

**Defect-oriented**. Higher values of $\rho$ indicate that non-leaf classes carry more direct subclasses on average, reflecting a high branching factor that signals insufficient specialisation. Broad parent classes aggregate too many children without adequate intermediate abstraction levels. In the complex representation, $a = \rho\cos\theta$ is the *Systemic Debt* and $b = \rho\sin\theta$ is the *Localised Debt*.

#### Phase selection ($\theta_{\mathrm{NOC}}$)

$\mathrm{NOCOnto}$ is the arithmetic mean of subclasses count ($sub(C_i) + sub(C^{\mathrm{thing}})$) restricted to non-leaf classes, where every value is $\geq 1$ and there is no natural upper bound. Applying Rule 1 from Section *Selection of the Phase Component*, the **Coefficient of Variation** captures the orthogonal dimension:

$$
  \theta_{\mathrm{NOC}}
    = \arctan\left(\frac{\sigma_{sub(C)}}{\mu_{sub(C)}}\right),
$$

where $\sigma_{sub(C)}$ and $\mu_{sub(C)}$ are the standard deviation and mean of
$sub(C_i) + sub(C^{\mathrm{thing}})$ computed exclusively over non-leaf classes, the same population as the denominator of $\rho$. Since every non-leaf class has at least one direct subclass, $\mu_{RC} \geq 1 > 0$ always, guaranteeing the CV is well-defined without any additional guard. The CV is scale-invariant: two ontologies whose non-leaf classes share the same relative distribution of child counts yield the
same $\theta_{\mathrm{NOC}}$ regardless of absolute ontology size, correctly reflecting that the structural heterogeneity of branching is a relative property independent of scale. Leaf classes are excluded from the phase computation consistently with their exclusion from the denominator of $\rho$: including their zero counts would conflate the branching heterogeneity of active parent nodes with the structural absence of branching in leaf nodes, producing a phase that measures
something different from the metric's intended target.

#### Conditions for $\theta_{\mathrm{NOC}} = 0$

The phase $\theta_{\mathrm{NOC}} = \arctan(\sigma_{sub(C)}/\mu_{sub(C)})$ equals zero whenever $\sigma_{sub(C)} = 0$, that is, when all non-leaf classes have the same number of direct subclasses. This occurs in two structurally distinct situations: (i) exactly one non-leaf class exists, for which the standard deviation is zero by definition; and (ii) all non-leaf classes share an identical $sub(C)$ count, regardless of their number, reflecting a perfectly regular branching structure. In both cases $\theta_{\mathrm{NOC}} = 0$, $a = \rho$, and $b = 0$. Additionally, $\theta = 0$ is assigned by convention in the boundary case $|C| = 0$ described above.

#### Interpretation

The magnitude $\rho$ quantifies the raw branching intensity among non-leaf classes: the mean number of direct children per active parent node. A value of $\rho = 1$ (Score 5) indicates a perfectly linear hierarchy with no branching, every non-leaf class has exactly one direct subclass; values growing beyond 12 (Score 1) reveal that non-leaf classes aggregate an excessive number of direct children on average, reflecting insufficient specialization and a lack of intermediate abstraction. The phase $\theta_{\mathrm{NOC}}$ captures the relative heterogeneity of child counts across all non-leaf classes. A low $\theta_{\mathrm{NOC}}$ ($\theta_{\mathrm{NOC}} \rightarrow 0$), generating high Systemic Debt ($a \approx \rho$), reveals that the high branching factor is uniformly distributed: all non-leaf classes carry a similarly excessive number of direct subclasses, indicating that insufficient specialisation is a pervasive design pattern throughout the ontology rather than the property of isolated nodes, a systemic flaw requiring global hierarchical restructuring to introduce the missing intermediate abstraction levels. A high $\theta_{\mathrm{NOC}}$ ($\theta_{\mathrm{NOC}} \rightarrow \pi/2$), generating high Localised Debt ($b \approx \rho$), indicates that the high mean is driven by a small set of hub classes with exceptionally many direct children while most non-leaf classes maintain a moderate and acceptable branching factor: the insufficient specialisation is confined to specific over-broad aggregator nodes that can be resolved by targeted class-splitting without redesigning the broader hierarchy. For automated refactoring algorithms, a positive net defect index ($Q_{\mathrm{def}} = b - a > 0$) confirms that the branching problem is localized and amenable to surgical class-splitting heuristics on the identified hub nodes; a negative value signals that the defect is systemic and triggers a global specialization protocol to introduce intermediate abstraction levels across the non-leaf population. When $\rho = 0$ (the ontology contains no named classes), the pipeline registers an optimal state and no refactoring action is warranted.

### $Z_{WMC}$ -- Weighted Method per Class

#### Description

Measures the mean and dispersion of the total accumulated path lengths from leaf class to *owl:Thing* per leaf class, quantifying the average depth at which the ontology's terminal concepts are positioned across the inheritance hierarchy.


#### Original Formula

$$
\rho = \mathrm{WMCOnto}
 = \frac{\displaystyle\sum_{i=1}^{|C^{\mathrm{leaf}}|} \sum_{j=1}^{N_i} \mathrm{length}\left(path_j(C^{\mathrm{leaf}}_i)\right)}
        {|C^{\mathrm{leaf}}|},
$$

where:

* $C^{\mathrm{leaf}}_i$ is the $i^{th}$ leaf class in the ontology.
* $|C^{\mathrm{leaf}}|$ is the total number of leaf classes.
* $path_j(C^{\mathrm{leaf}}_i)$ is the $j^{th}$ distinct path ($j = 1,\dots,N_i$) from leaf class $C^{\mathrm{leaf}}_i$ to *owl:Thing*.
* $\mathrm{length}(path_j(C^{\mathrm{leaf}}_i))$ is the length of that path, measured as the number of edges.

#### Natural domain of $\rho$

Every leaf class has at least one direct path to *owl:Thing* with a length of at least 1. Therefore, the sum of path lengths for any leaf class $i$, $\sum_{j=1}^{N_i} \mathrm{length}(path_j(C^{\mathrm{leaf}}_i))$, is at least 1. Consequently, the arithmetic mean satisfies $\rho \geq 1$ whenever the formula is defined. The minimum $\rho = 1$ is attained in a perfectly flat ontology where pure single inheritance is used and every leaf class is a direct subclass of *owl:Thing* (each leaf having exactly one path of length 1). Values $\rho > 1$ indicate deeper hierarchies, the presence of multiple inheritance generating additional paths for leaf classes, or a combination of both. The natural domain is therefore $\rho \in [1, +\infty)$.

#### Singular case ($|C^{\mathrm{leaf}}| = 0$)

When the ontology contains no leaf classes (which implies the ontology has no named classes beyond *owl:Thing*), the denominator vanishes and the numerator is also zero, since there are no leaf classes to accumulate path lengths, producing the indeterminate form $0/0$. The undefined form $n/0$ with $n > 0$ cannot arise: a positive numerator requires at least one leaf class with a valid path to *owl:Thing*, which simultaneously renders the denominator strictly positive. By convention, $\rho$ is assigned the sentinel value $0$ and $\theta_{\mathrm{WMC}} = 0$, so that $a = b = 0$:

$$  \rho =
  \begin{cases}
    0                   & \text{if } |C^{\mathrm{leaf}}| = 0, \\\\
    \mathrm{WMCOnto}    & \text{otherwise.}
  \end{cases}$$

Entering $a = 0$ into the scoring function yields Score 5 ($0 \leq 3.54$), correctly reflecting the complete absence of hierarchical depth and structural complexity to penalise. Automated pipelines should implement this guard explicitly to prevent indeterminate-form propagation.

#### Complex representation

$$
  z_{\mathrm{WMC}} = \rho \cdot e^{\,i\,\theta_{\mathrm{WMC}}},
  \qquad
  a = \rho \cdot \cos\theta_{\mathrm{WMC}},
  \quad
  b = \rho \cdot \sin\theta_{\mathrm{WMC}}
$$

#### Scaling Function

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $\leq 5$ | $(5, 8]$ | $(8, 11]$ | $(11, 15]$ | $> 15$ |

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct value of $\rho$
before entering the scoring thresholds, obtained by multiplying the OQuaRE
direct-value boundaries $(15,11,8,5)$ by $\cos(45°) = 1/\sqrt{2}$:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $> 10.61$ | $(7.78,\,10.61]$ | $(5.66,\,7.78]$ | $(3.54,\,5.66]$ | $\leq 3.54$ |

#### Classification

**Defect-oriented**. Higher values of $\rho$ indicate that leaf classes are positioned on average further from *owl:Thing*, reflecting a deeper and more stratified hierarchy that reduces human understandability and increases the computational cost of inheritance-based reasoning. In the complex representation, $a = \rho\cos\theta$ is the *Systemic Debt* and $b = \rho\sin\theta$ is the *Localised Debt*.

#### Phase selection ($\theta_{\mathrm{WMC}}$)

Unlike metrics that consider only the deepest hierarchical branch, $\mathrm{WMCOnto}$ is defined as the arithmetic mean of the total accumulated path lengths per leaf class. Specifically, the structural contribution of the $i^{th}$ leaf class is the sum of the lengths of all its distinct paths to *owl:Thing*: $S_i = \sum_{j=1}^{N_i} \mathrm{length}\left(path_j(C^{\mathrm{leaf}}_i)\right)$.

Since every leaf class has at least one path of length $\geq 1$, it follows that $S_i \geq 1$ for all leaves, ensuring that the mean is reliably strictly positive ($\mu_S \geq 1$). Because this variable accumulates non-negative values and lacks a natural upper bound (growing as multiple inheritance and depth increase), Rule 1, from Section *Selection of the Phase Component*, applies. The **Coefficient of Variation** captures the orthogonal dimension:

$$
  \theta_{\mathrm{WMC}} = \arctan\left(\frac{\sigma_S}{\mu_S}\right),
$$

where $\sigma_S$ and $\mu_S$ are the standard deviation and arithmetic mean of the path-length sums $\{S_i\}$ computed over all leaf classes. This phase accurately reflects the structural dispersion of the ontology, heavily penalizing designs where hierarchical depth and multiple-inheritance complexity are highly unequal across terminal concepts.

### Conditions for $\theta_{\mathrm{WMC}} = 0$

The phase $\theta_{\mathrm{WMC}} = \arctan(\sigma_S/\mu_S)$, where $\sigma_S$ and $\mu_S$ are the standard deviation and arithmetic mean of the path-length sums ($\{S_i\}$) computed over all leaf classes, equals zero whenever $\sigma_S = 0$, that is, when every leaf class has an identical total accumulated path length. This arises in two structurally distinct situations: (i) the ontology contains exactly one leaf class, for which the standard deviation is zero by definition; (ii) all leaf classes share the exact same total sum of path lengths ($S_i = k$ for all $i$). The most practically relevant instance is $\rho = 1$, where every leaf class is a direct child of *owl:Thing* under pure single inheritance (each leaf having exactly one path of length 1, so $S_i = 1$), yielding a degenerate distribution with $\sigma_S = 0$. For $\rho > 1$, $\theta_{\mathrm{WMC}} = 0$ requires all leaf classes to accumulate the exact same total path length $k \geq 2$ across the taxonomy. This can occur either by all leaves residing at an identical depth in a perfectly balanced strict tree, or by accumulating equivalent length sums through symmetrical multiple-inheritance routes, a structurally uniform but increasingly unlikely configuration as the ontology grows deeper and more complex. Additionally, $\theta_{\mathrm{WMC}} = 0$ is assigned by convention in the singular case $|C^{\mathrm{leaf}}| = 0$.

#### Interpretation

The magnitude $\rho$ quantifies the raw depth complexity of the ontology at the leaf level: the mean length path from each leaf class to *owl:Thing*. A value of $\rho = 1$ (Score 5) indicates a completely flat ontology where every leaf is a direct child of *owl:Thing*; values growing beyond 15 (Score 1) reveal that the average leaf class is embedded deep in a multi-level hierarchy, significantly increasing the cost of understanding and maintaining the ontology.
The phase $\theta_{\mathrm{WMC}}$ captures the relative heterogeneity of sum depths across all leaf classes. A low $\theta_{\mathrm{WMC}}$ ($\theta_{\mathrm{WMC}} \rightarrow 0$), generating high Systemic Debt ($a \approx \rho$), reveals that all leaf classes are positioned at similar depths: the hierarchy is uniformly deep across all its branches, making the complexity a pervasive architectural property that requires a global flattening of the inheritance structure to resolve, no individual branch is the identifiable culprit. A high $\theta_{\mathrm{WMC}}$ ($\theta_{\mathrm{WMC}} \rightarrow \pi/2$), generating high Localised Debt ($b \approx \rho$), indicates that the high mean is driven by a small set of leaf classes positioned at exceptional depths while the majority of leaves reside at shallow levels: the depth complexity is confined to specific deep inheritance chains that can be resolved by targeted pruning of those branches without restructuring the broader hierarchy. For automated refactoring algorithms, a positive net defect index ($Q_{\mathrm{def}} = b - a > 0$) confirms that the depth problem is localised and amenable to surgical intervention on the identified deep branches; a negative value signals systemic over-stratification and triggers a global hierarchy-flattening protocol targeting the entire leaf population. When $z = 0$ (no leaf classes), the pipeline registers an optimal state and no refactoring action is warranted.

### $Z_{WMC2}$ -- Weighted Method per Class 2

#### Description

Measures the mean and dispersion of the number of distinct paths from each leaf class to *owl:Thing*, quantifying the degree to which the ontology departs from a pure single-inheritance tree at the leaf level through the accumulation of multiple-inheritance routes.

#### Original Formula

$$
\rho = \mathrm{WMCOnto2}
 = \frac{\displaystyle\sum_{i=1}^{|C^{\mathrm{leaf}}|} N_i}
        {|C^{\mathrm{leaf}}|},
$$

where:

* $C^{\mathrm{leaf}}_i$ is the $i^{th}$ leaf class in the ontology.
* $|C^{\mathrm{leaf}}|$ is the total number of leaf classes.
* $N_i = |path_j(C^{\mathrm{leaf}}_i)|$ is the number of distinct paths from leaf class $C^{\mathrm{leaf}}_i$ to *owl:Thing* (i.e., the count of $j$ indices for that leaf).

#### Natural domain of $\rho$

Every leaf class has at least one distinct path to *owl:Thing* traversing the inheritance hierarchy. Therefore, the number of distinct paths for any leaf class $i$ satisfies $N_i \geq 1$. Consequently, the arithmetic mean satisfies $\rho \geq 1$ whenever the formula is defined. The minimum $\rho = 1$ is attained under pure single inheritance, where the taxonomy forms a strict tree and every leaf class has exactly one unique path to the root. Values $\rho > 1$ indicate the presence of multiple inheritance within the ontology, creating multiple alternative routes from some fraction of the leaf classes to *owl:Thing*. The natural domain is therefore $\rho \in [1, +\infty)$.

#### Singular case ($|C^{\mathrm{leaf}}| = 0$)

When the ontology contains no leaf classes (which occurs when there are no named classes beyond *owl:Thing*), the denominator vanishes and the numerator is also zero, since there are no leaf classes to accumulate path counts, producing the indeterminate form $0/0$. The undefined form $n/0$ with $n > 0$ cannot arise: a positive numerator requires at least one leaf class with a valid path to *owl:Thing*, which simultaneously renders the denominator strictly positive. By convention, $\rho$ is assigned the sentinel value $0$ and $\theta_{\mathrm{WMC2}} = 0$, so that $a = b = 0$:

$$  \rho =
  \begin{cases}
    0                   & \text{if } |C^{\mathrm{leaf}}| = 0, \\\\
    \mathrm{WMCOnto2}   & \text{otherwise.}
  \end{cases}$$

Entering $a = 0$ into the scoring function yields Score 5 ($0 \leq 1.41$), correctly reflecting the complete absence of hierarchical paths and structural complexity to penalise. Automated pipelines should implement this guard explicitly to prevent indeterminate-form propagation.

#### Complex representation
$$
  z_{\mathrm{WMC2}} = \rho \cdot e^{\,i\,\theta_{\mathrm{WMC2}}},
  \qquad
  a = \rho \cdot \cos\theta_{\mathrm{WMC2}},
  \quad
  b = \rho \cdot \sin\theta_{\mathrm{WMC2}}
$$

#### Scaling Function

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $\leq 1$ | $(1, 2]$ | $(2, 4]$ | $(4, 5]$ | $> 5$ |

The equivalence factor $a_{\mathrm{eq}} = \rho\cos(45°) = \rho/\sqrt{2}$ is applied to the direct value of $\rho$ before entering the corrected scoring thresholds:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $\geq 3.54$ | $(3.54,\,1.77]$ | $(1.77,\,1.18]$ | $(1.18,\,0.88]$ | $< 0.88$ |

These thresholds are obtained by applying $1/\sqrt{2}$ to the inverse-value
scale of (0.2, 0.4, 0.6, 0.8).

#### Classification

**Defect-oriented**. Higher values of $\rho$ indicate that leaf classes are reachable through progressively more alternative inheritance routes, reflecting increasing reliance on multiple inheritance that OQuaRE penalises as a source of
structural complexity. In the complex representation, $a = \rho\cos\theta$ is the
*Systemic Debt* and $b = \rho\sin\theta$ is the *Localised Debt*.

#### Phase selection ($\theta_{\mathrm{WMC2}}$)

$\mathrm{WMCOnto2}$ is the arithmetic mean of $|\{\mathrm{path}(C^{\mathrm{leaf}}_i)\}|$, the path count per leaf class. Since every leaf has at least one path, the mean is reliably greater than zero. Applying Rule 1 from Section *Selection of the Phase Component*, the **Coefficient of Variation** captures the orthogonal dimension:

$$
  \theta_{\mathrm{WMC2}}
    = \arctan\left(\frac{\sigma_{N_i}}{\mu_{N_i}}\right),
$$

where $\sigma_{N_i}$ and $\mu_{N_i}$ are the standard deviation and mean of $|\{\mathrm{path}(C^{\mathrm{leaf}}_i)\}|$ over all leaf classes. The CV is scale-invariant: two ontologies whose leaf classes share the same relative distribution of path counts yield the same $\theta_{\mathrm{WMC2}}$ regardless of absolute ontology size, correctly reflecting that structural balance at the leaf level is a relative property independent of scale. Normalised variance is not used because $|\{\mathrm{path}(C^{\mathrm{leaf}}_i)\}|$ has no natural upper bound, which is the condition required by Rule 4.

#### Conditions for $\theta_{\mathrm{WMC2}} = 0$

The phase $\theta_{\mathrm{WMC2}} = \arctan(\sigma_{N_i}/\mu_{N_i})$, where $\sigma_{N_i}$ and $\mu_{N_i}$ are the standard deviation and mean of the path counts ($\{N_i\}$) computed over all leaf classes, equals zero whenever $\sigma_{N_i} = 0$, that is, when every leaf class has an identical number of distinct paths to *owl:Thing*. This arises in two structurally distinct situations: (i) the ontology contains exactly one leaf class, for which the standard deviation is zero by definition; (ii) all leaf classes share the exact same total number of distinct paths ($N_i = k$ for all $i$). The most practically relevant instance is $\rho = 1$, where every leaf class has exactly one unique path to the root, yielding a degenerate distribution with $\sigma_{N_i} = 0$. For $\rho > 1$, $\theta_{\mathrm{WMC2}} = 0$ requires all leaf classes to accumulate the exact same number of multiple-inheritance routes ($k \geq 2$) across the taxonomy, a structurally uniform but increasingly unlikely configuration as the ontology grows more complex. Additionally, $\theta_{\mathrm{WMC2}} = 0$ is assigned by convention in the singular case $|C^{\mathrm{leaf}}| = 0$.

#### Interpretation

The magnitude $\rho$ quantifies the raw path-multiplicity defect at the leaf level: the mean number of distinct routes through which each leaf class inherits from *owl:Thing*. A value of $\rho = 1$ (Score 5) indicates that every leaf class reaches *owl:Thing* through exactly one path, the ideal single-inheritance case with no redundant inheritance routes; values growing beyond 8 (Score 1) reveal that the average leaf is embedded in a dense web of alternative inheritance paths reflecting heavy structural complexity. The phase $\theta_{\mathrm{WMC2}}$ captures the relative heterogeneity of path counts across the leaf population. A low $\theta_{\mathrm{WMC2}}$ ($\theta_{\mathrm{WMC2}} \rightarrow 0$), generating high *Systemic Debt* ($a \approx \rho$), reveals that path multiplicity is uniformly distributed: all leaf classes contribute similarly to the mean path count, meaning that the departure from single inheritance is a consistent and global property of the ontology, a systemic architectural choice that requires a global redesign of the inheritance hierarchy to resolve. A high $\theta_{\mathrm{WMC2}}$ ($\theta_{\mathrm{WMC2}} \rightarrow \pi/2$), generating high *Localised Debt* ($b \approx \rho$), indicates that the mean is driven by a handful of leaf classes reachable through many alternative routes while most leaves remain on simple single-inheritance chains: the path-multiplicity defect is concentrated in specific branches and can be resolved by targeted pruning of those inheritance hotspots without restructuring the broader hierarchy. For automated refactoring algorithms, a positive net defect index ($Q_{\mathrm{def}} = b - a > 0$) confirms that the path-multiplicity problem is localised and amenable to surgical intervention; a negative value signals that the defect is systemic and triggers a global restructuring protocol to reduce inheritance density uniformly across the leaf
population.
