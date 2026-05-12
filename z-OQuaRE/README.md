# Transformation from OQuaRE to z-OQuaRE metrics

## Basic Metrics

![Table of basic elements and their properties](../Images/BasicMetrics.PNG)

## Derived Structural Metrics

### $Z_{LCOM}$ -- Lack of Cohesion in Methods

#### Description

Measures the mean length and dispersion of all paths from leaf classes to *owl:Thing*, weighted by the number of paths rather than by the number of leaf classes, quantifying the average depth at which the ontology's leaf concepts are positioned across all possible inheritance routes to the root.

#### Original Formula

$$
\rho = \mathrm{LCOMOnto} = \frac{\displaystyle\sum_{i=1}^{|C^{\mathrm{leaf}}|}\; \sum_{j=1}^{N_i} \mathrm{length}\left(path_j(C^{\mathrm{leaf}}_i)\right)}{\displaystyle\sum_{i=1}^{|C^{\mathrm{leaf}}|} N_i},
$$

where:

* $C^{\mathrm{leaf}}_i$ is the $i^{th}$ leaf class in the ontology, with $i = 1,\dots,|C^{\mathrm{leaf}}|$.
* $path_j(C^{\mathrm{leaf}}_i)$ is the $j^{th}$ distinct path ($j = 1,\dots,N_i$) from leaf class $C^{\mathrm{leaf}}_i$ to *owl:Thing*.
* $N_i$ is the total number of distinct paths originating from $C^{\mathrm{leaf}}_i$ and reaching *owl:Thing*.
* $\mathrm{length}(path_j(C^{\mathrm{leaf}}_i))$ is the length of that path, measured as the number of edges.

The numerator accumulates the length of every path across all leaf classes; the denominator counts the total number of paths, not the number of leaf classes. Leaf classes with multiple inheritance routes therefore exert a proportionally greater influence on the metric than single-path leaves.

#### Natural domain of $\rho$.

Since every path from a leaf class to \texttt{owl:Thing} traverses at least one edge, every term $\mathrm{length}(path_j(C^{\mathrm{leaf}}_i)) \geq 1$, and consequently $\rho \geq 1$ whenever the formula is defined. The minimum $\rho = 1$ is attained when all leaf classes are direct children of *owl:Thing* (completely flat ontology). As the hierarchy deepens, path lengths increase and $\rho$ grows without bound. The natural domain is therefore $\rho \in [1, +\infty)$.

#### Singular case ($|C^{\mathrm{leaf}}| = 0$)

When the ontology contains no leaf class, both the numerator and the denominator are zero, producing the indeterminate form $0/0$. This situation cannot yield the form $n/0$ with $n > 0$, because a positive numerator requires at least one path, which in turn requires at least one leaf class, making the denominator strictly positive. The $0/0$ singularity is therefore the only undefined case for this metric. By convention, $\rho$ is assigned the sentinel value $0$, which lies outside the natural domain $[1, +\infty)$ and must be flagged explicitly in automated pipelines:

$$
  \rho =
  \begin{cases}
    0                    & \text{if } |C^{\mathrm{leaf}}| = 0, \\\\
    \mathrm{LCOMOnto}    & \text{otherwise,}
  \end{cases}
$$

with $\theta_{\mathrm{LCOM}} = 0$ by convention in the singular case, so that $a = b = 0$. Entering $a = 0$ into the scoring function yields Score 5 ($0 \leq 1.41$),
correctly reflecting the absence of any inheritance depth to penalise. Automated pipelines should implement this guard explicitly to prevent division-by-zero propagation.

#### Complex representation

$$
  z_{\mathrm{LCOM}} = \rho \cdot e^{\,i\,\theta_{\mathrm{LCOM}}},
  \qquad
  a = \rho \cdot \cos\theta_{\mathrm{LCOM}},
  \quad
  b = \rho \cdot \sin\theta_{\mathrm{LCOM}}
$$

#### Scaling Function

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct value of $\rho$
before entering the scoring thresholds, obtained by multiplying the OQuaRE
direct-value boundaries $(8,6,4,2,1)$ by $\cos(45°) = 1/\sqrt{2}$:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
|:-:|:-:|:-:|:-:|:-:|
| $> 5.66$ | $(4.24,5.66]$ | $(2.83,4.24]$ | $(1.41,2.83]$ | $\leq 1.41$ |

Under the flattest possible ontology ($\rho = 1$), the equivalence value is
$1/\sqrt{2} \approx 0.707 \leq 1.41$, placing the structural minimum firmly
within Score 5. In the complex plane, $a$ can exceed $1.41$ even when $\rho = 2$
if $\theta < 45°$, correctly reflecting that a uniformly deep hierarchy carries
greater systemic debt than the same mean depth concentrated in a few deep branches.

#### Classification

**Defect-oriented**. Higher values of $\rho$ indicate longer mean path lengths from leaf classes to \texttt{owl:Thing}, reflecting a deeper and less cohesive hierarchical structure. In the complex representation,
$a = \rho\cos\theta$ is the *Systemic Debt* and $b = \rho\sin\theta$
is the *Localised Debt*.

#### Phase selection ($\theta_{\mathrm{LCOM}}$)

$\mathrm{LCOMOnto}$ is the arithmetic mean of the individual path lengths ($\mathrm{length}\left(path_j(C^{\mathrm{leaf}}_i)\right)$) over all paths $j$, where each path is an independent observation regardless of which leaf class it originates from.
This distribution is strictly positive (every path has length $\geq 1$), non-negative, and has no natural upper bound. Applying Rule 1 from Section *Selection of the Phase Component*, the **Coefficient of Variation** captures the orthogonal dimension:

$$
  \theta_{\mathrm{LCOM}}
    = \arctan\!\left(\frac{\sigma_{\mathrm{path(C)}}}{\mu_{\mathrm{path(C)}}}\right),
$$

where $\sigma_{\mathrm{path(C)}}$ and $\mu_{\mathrm{path(C)}}$ are the standard
deviation and mean of $\mathrm{length}\left(path_j(C^{\mathrm{leaf}}_i)\right)$ over all leaf-to-*owl:Thing* paths. The CV is scale-invariant: two ontologies whose
paths share the same relative distribution of lengths yield the same $\theta$
regardless of absolute ontology size or mean depth. Since all path lengths are
$\geq 1$, the mean is always reliably above zero and the CV is well-defined
whenever at least one path exists. Normalised variance is not used because path
lengths have no natural upper bound, which is the condition required by Rule 3.

#### Conditions for $\theta_{\mathrm{LCOM}} = 0$

$\theta_{\mathrm{LCOM}}$ is computed via the coefficient of variation of path lengths across all paths, so $\theta_{\mathrm{LCOM}} = 0$ whenever $\sigma_{\mathrm{path(C)}} = 0$, that is, when every path in the ontology has identical length. This occurs in two structurally distinct situations: (i) only one path exists in total, which arises when the ontology has a single leaf class with exactly one route to *owl:Thing* (no multiple inheritance at any ancestor), so the standard deviation is zero by definition; (ii) all paths across all leaf classes share the same length, meaning that every leaf class reaches *owl:Thing* in the same number of edges regardless of which inheritance route is followed, reflecting a perfectly uniform depth structure. In both cases the distribution of path lengths carries no dispersion, so $\theta_{\mathrm{LCOM}} = 0$, $a = \rho$, and $b = 0$. Additionally, $\theta_{\mathrm{LCOM}} = 0$ is assigned by convention in the singular case $|C^{\mathrm{leaf}}| = 0$.

#### Interpretation

The magnitude $\rho$ quantifies the raw lack of cohesion, the mean depth of all
leaf-to-root inheritance paths. A value of $\rho = 1$ (Score 5) indicates a
completely flat ontology where every leaf is a direct child of *owl:Thing*;
values growing beyond 8 (Score 1) reveal a deeply stratified hierarchy where the
average path traverses many intermediate abstraction levels. The phase $\theta_{\mathrm{LCOM}}$ captures the relative heterogeneity of path lengths across all leaf-to-root paths. A low $\theta_{\mathrm{LCOM}}$ ($\theta_{\mathrm{LCOM}} \rightarrow 0$), generating high Systemic Debt ($a \approx \rho$), reveals that all paths contribute similarly to the mean depth: the hierarchy is uniformly over-extended across all its branches, with no specific region responsible for the high mean, a pervasive architectural property that requires a global flattening of the inheritance structure to resolve. A high $\theta_{\mathrm{LCOM}}$ ($\theta_{\mathrm{LCOM}} \rightarrow \pi/2$), generating high Localised Debt ($b \approx \rho$), indicates that the mean is driven by a small set of exceptionally long paths, specific deep inheritance chains, while most leaf-to-root paths are short and the majority of leaf classes reside at shallow levels: the cohesion defect is confined to identifiable deep branches and can be resolved by targeted refactoring of those specific inheritance chains without redesigning the broader hierarchy. For automated refactoring algorithms, a positive net defect index ($Q_{\mathrm{def}} = b - a > 0$) confirms that the depth problem is localised and amenable to surgical intervention; a negative value signals systemic over-extension and triggers a global hierarchy-flattening protocol. When $\rho = 0$ (no leaf classes), the pipeline registers an optimal state and no
refactoring action is warranted.

### $Z_{DIT}$ -- Depth of Inheritance Tree

#### Description

Measures the length of the longest path from any leaf class to *owl:Thing*, capturing the maximum depth reached by the inheritance hierarchy and the degree to which that maximum is representative of the overall depth distribution across all leaf classes.

#### Original Formula

$$
\rho = \mathrm{DITOnto}
     = \max_{i=1,\dots,|C^{\mathrm{leaf}}|}\;
       max\_path(C^{\mathrm{leaf}}_i),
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

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct value of $\rho$
before entering the scoring thresholds, obtained by multiplying the OQuaRE
direct-value boundaries $(8,\,6,\,4,\,2,\,1)$ by $\cos(45°) = 1/\sqrt{2}$:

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

* $C^{\mathrm{leaf}}_i$ is the $i^th$ leaf class in the ontology.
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

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct value of $\rho$
before entering the scoring thresholds, obtained by multiplying the OQuaRE
direct-value boundaries $(8,\,6,\,4,\,2,\,1)$ by $\cos(45°) = 1/\sqrt{2}$:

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
 = \frac{\displaystyle\sum_{i=1}^{|C|} sub(C_i) \;+\; |C^{root}|}
        {|C^{\mathrm{thing}}| - |C^{\mathrm{leaf}}|},
$$

where:

* $C_i$ is the $i^th$ named class in the ontology (excluding *owl:Thing*), with $i = 1,\dots,|C|$.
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

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct value of $\rho$
before entering the scoring thresholds, obtained by multiplying the OQuaRE
direct-value boundaries $(12,\,8,\,6,\,3,\,1)$ by $\cos(45°) = 1/\sqrt{2}$:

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
    = \arctan\!\left(\frac{\sigma_{sub(C)}}{\mu_{sub(C)}}\right),
$$

where $\sigma_{sub(C)}$ and $\mu_{sub(C)}$ are the standard deviation and mean of
$sub(C_i) + sub(C^{\mathrm{thing}})$ computed exclusively over non-leaf classes, the same population as the denominator of $\rho$. Since every non-leaf class has at least one direct subclass, $\mu_{RC} \geq 1 > 0$ always, guaranteeing the CV is well-defined without any additional guard. The CV is scale-invariant: two ontologies whose non-leaf classes share the same relative distribution of child counts yield the
same $\theta_{\mathrm{NOC}}$ regardless of absolute ontology size, correctly reflecting that the structural heterogeneity of branching is a relative property independent of scale. Leaf classes are excluded from the phase computation consistently with their exclusion from the denominator of $\rho$: including their zero counts would conflate the branching heterogeneity of active parent nodes with the structural absence of branching in leaf nodes, producing a phase that measures
something different from the metric's intended target.

#### Conditions for $\theta_{\mathrm{NOC}} = 0$

The phase $\theta_{\mathrm{NOC}} = \arctan(\sigma_{sub(C)}/\mu_{sub(C)})$ equals zero whenever $\sigma_{sub(C)} = 0$, that is, when all non-leaf classes have the same number of direct subclasses. This occurs in two structurally distinct situations: (i) exactly one non-leaf class exists, for which the standard deviation is zero by definition; and (ii) all non-leaf classes share an identical $sub(C)$ count, regardless of their number, reflecting a perfectly regular branching structure. In both cases $\theta_{\mathrm{NOC}} = 0$, $a = \rho$, and $b = 0$. Additionally, $\theta = 0$ is assigned by convention in the boundary case $|C| = 0$ described above.

#### Interpretation

The magnitude $\rho$ quantifies the raw branching intensity among non-leaf classes: the mean number of direct children per active parent node. A value of $\rho = 1$ (Score 5) indicates a perfectly linear hierarchy with no branching, every non-leaf class has exactly one direct subclass; values growing beyond 12 (Score 1) reveal that non-leaf classes aggregate an excessive number of direct children on average, reflecting insufficient specialization and a lack of intermediate abstraction. The phase $\theta_{\mathrm{NOC}}$ captures the relative heterogeneity of child counts across all non-leaf classes. A low $\theta_{\mathrm{NOC}}$ ($\theta_{\mathrm{NOC}} \rightarrow 0$), generating high Systemic Debt ($a \approx \rho$), reveals that the high branching factor is uniformly distributed: all non-leaf classes carry a similarly excessive number of direct subclasses, indicating that insufficient specialisation is a pervasive design pattern throughout the ontology rather than the property of isolated nodes, a systemic flaw requiring global hierarchical restructuring to introduce the missing intermediate abstraction levels. A high $\theta_{\mathrm{NOC}}$ ($\theta_{\mathrm{NOC}} \rightarrow \pi/2$), generating high Localised Debt ($b \approx \rho$), indicates that the high mean is driven by a small set of hub classes with exceptionally many direct children while most non-leaf classes maintain a moderate and acceptable branching factor: the insufficient specialisation is confined to specific over-broad aggregator nodes that can be resolved by targeted class-splitting without redesigning the broader hierarchy. For automated refactoring algorithms, a positive net defect index ($Q_{\mathrm{def}} = b - a > 0$) confirms that the branching problem is localized and amenable to surgical class-splitting heuristics on the identified hub nodes; a negative value signals that the defect is systemic and triggers a global specialization protocol to introduce intermediate abstraction levels across the non-leaf population. When $\rho = 0$ (the ontology contains no named classes), the pipeline registers an optimal state and no refactoring action is warranted.

### $Z_{TM}$ -- Tangledness

#### Description

Measures the proportion and dispersion of non-*owl:Thing* classes that exhibit multiple inheritance, classes with more than one direct superclass, relative to the total non-*owl:Thing* class population, quantifying the overall prevalence of tangledness in the ontology.

#### Original Formula

$$
\rho = \mathrm{TMOnto}
 = \frac{|C^{DP}|}{|C|},
$$

where:

* $|C^{DP}|$ is the total number of named classes with more than one direct superclass (i.e., the cardinality of the set of $C^{DP}_i$ elements).
* $|C|$ is the total number of named classes in the ontology, excluding *owl:Thing*.

Since **owl:Thing* has no superclass, it can never exhibit multiple inheritance. The denominator therefore counts only those classes that are capable of having more than one direct superclass. This yields a proportion in the range $[0, 1]$: $\rho = 0$ when no class has multiple inheritance, and $\rho = 1$ in the theoretical extreme where every named class has more than one direct superclass. Both bounds are structurally exact.

#### Natural domain of $\rho$.

Since $|C^{DP}|$ counts a subset of the named classes, $0 \leq |C^{DP}| \leq |C|$ always, and the ratio is therefore bounded $\rho \in [0, 1]$. Both bounds are structurally exact. $\rho = 0$ is attained when no named class exhibits multiple inheritance (pure single-inheritance taxonomy); $\rho = 1$ is attained in the theoretical extreme where every named class has more than one direct superclass.

#### Singular case ($|C| = 0$)

When the ontology contains no named class beyond *owl:Thing*, both the numerator and the denominator vanish simultaneously, since $|C^{DP}| \leq |C| = 0$ forces $|C^{DP}| = 0$. The formula produces the indeterminate form $0/0$. The form $n/0$ with $n > 0$ cannot arise because tangled classes are a strict subset of named classes, so a positive numerator implies a positive denominator. By convention, $\rho$ is assigned the sentinel value $0$ and $\theta_{\mathrm{TM}} = 0$, so that $a = b = 0$. Entering $a = 0$ into the scoring function yields Score 5 ($0 \leq 0.07$), correctly
reflecting the absence of any tangledness to penalise.

#### Undefined case

As shown above, $|C| = 0$ is the only configuration that can produce an undefined result, and it always takes the form $0/0$, never $n/0$. For any ontology with at least one named class, $|C| \geq 1$ and the formula is well-defined. Automated pipelines should implement this guard explicitly to prevent division-by-zero propagation.

#### Complex representation

$$
  z_{\mathrm{TM}} = \rho \cdot e^{\,i\,\theta_{\mathrm{TM}}},
  \qquad
  a = \rho \cdot \cos\theta_{\mathrm{TM}},
  \quad
  b = \rho \cdot \sin\theta_{\mathrm{TM}}
$$

#### Scaling Function

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct value of $\rho$ before entering the scoring thresholds, obtained by multiplying the OQuaRE percentage boundaries $(0\%,\,10\%,\,20\%,\,30\%,\,40\%)$, expressed as decimals, by $\cos(45°) = 1/\sqrt{2}$:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $> 0.28$ | $(0.21,\,0.28]$ | $(0.14,\,0.21]$ | $(0.07,\,0.14]$ | $\leq 0.07$ |

The percentage scale is appropriate because $\rho \in [0,\,1]$ exactly, making the full Score range $[1,\,5]$ structurally reachable. The singular value $\rho = 0$ maps to $a = 0$, yielding Score 5, and the theoretical maximum $\rho = 1$ maps to $a_{\mathrm{eq}} = 1/\sqrt{2} \approx 0.707 > 0.28$, yielding Score 1. In the complex plane, $a$ can fall below $0.07$ even when $\rho > 0.1$ if $\theta > 45°$, which in this metric signals that the tangledness follows a stereotyped, uniform pattern that is less harmful than the same proportion spread heterogeneously across varied parent-count configurations.

#### Classification

**Defect-oriented**. A higher proportion of multiply-inherited classes reduces schema maintainability, increases reasoning complexity, and elevates error-proneness in ontology evolution. In the complex representation, $a = \rho\cos\theta$ is the *Systemic Debt* and $b = \rho\sin\theta$ is the *Localised Debt*.

#### Phase selection ($\theta_{\mathrm{TM}}$)

Since $\mathrm{TMOnto}$ is a binary proportion, each non-*owl:Thing* class either exhibits multiple inheritance or it does not, the normalized entropy reduces to a two-category Bernoulli entropy that is a strict function of the magnitude itself, violating the semantic orthogonality requirement. The genuinely orthogonal dimension is the \emph{concentration profile} of multiple inheritance: two ontologies with identical $\mathrm{TMOnto}$ values may differ substantially in whether tangled classes each carry just one extra superclass or whether a few nodes accumulate many, a distinction that is diagnostically relevant for maintenance risk. This distributional shape is precisely the  setting of Rule 3 in the selection criterion from Section *Selection of the Phase Component*, making the **Gini coefficient** the  appropriate phase measure. Computed over the vector of direct superclass counts across all non-*owl:Thing* classes, it assigns a low phase to ontologies where multiple inheritance is evenly spread and a high phase to those where complexity is concentrated in few nodes, independently of how many classes are tangled in aggregate.

#### Conditions for $\theta = 0$

The phase $\theta_{\mathrm{TM}} = \frac{\pi}{2}G$, where $G$ is the Gini coefficient of the distribution of direct superclass counts across all named classes. $\theta_{\mathrm{TM}} = 0$ if and only if $G = 0$, that is, when all named classes have an identical number of direct superclasses. The practically relevant case is $\rho = 0$: the absence of multiple inheritance forces every named class to have exactly one direct superclass, making the distribution perfectly uniform and $G = 0$ unconditionally. When $\rho \in (0, 1]$, some classes have one superclass and others have more than one, so the distribution is necessarily unequal and $G > 0$, except in the degenerate boundary $\rho = 1$ where all classes are tangled and happen to share an identical superclass count. Additionally, $\theta_{\mathrm{TM}} = 0$ is assigned by convention in the singular case $|C| = 0$.

#### Interpretation

The magnitude $\rho$ quantifies the raw prevalence of tangledness: the fraction of non-*owl:Thing* classes that participate in multiple inheritance. A value of $\rho = 0$ (Score 5) indicates a pure single-inheritance ontology; values approaching 1 (Score 1) reveal that nearly every class is tangled, severely degrading maintainability and reasoning performance. The phase $\theta_{\mathrm{TM}}$ captures
the heterogeneity of the superclass-count distribution across all non-*owl:Thing*
classes. A low $\theta_{\mathrm{TM}}$ ($\theta_{\mathrm{TM}} \rightarrow 0$), generating high Systemic Debt ($a \approx \rho$), reveals that the tangledness is
*heterogeneously* distributed: non-*owl:Thing* classes exhibit a wide
variety of parent counts, some with two parents, others with three, four, or
more, indicating that multiple inheritance has been adopted inconsistently
across the ontology without a uniform design pattern. This heterogeneous
entanglement is a systemic architectural disorder that permeates the ontology
without a predictable structure, making it the most costly form of tangledness
to diagnose and resolve. A high $\theta_{\mathrm{TM}}$ ($\theta_{\mathrm{TM}} \rightarrow \pi/2$), generating high Localised Debt ($b \approx \rho$), indicates that the parent-count distribution is concentrated at one or two discrete values,
for instance, nearly all non-*owl:Thing* classes have either one or exactly two parents, reflecting a *stereotyped and uniform* inheritance pattern. Although tangledness may still be widespread in terms of $\rho$, its uniformity makes it structurally predictable and easier to address through systematic transformation rules rather than case-by-case refactoring. For automated refactoring algorithms, a positive net defect index ($Q_{\mathrm{def}} = b - a > 0$) confirms that the tangledness follows a uniform pattern amenable to systematic transformation; a negative value signals heterogeneous tangledness requiring a global inheritance-restructuring protocol to impose consistent design conventions across the multiply-inherited subpopulation.

#### $Z_{TM2}$ -- Tangledness 2

#### Description

Measures the mean and dispersion of the number of direct superclasses among classes that already participate in multiple inheritance, quantifying the *depth* of tangledness within the multiply-inherited subpopulation of the ontology.

#### Original Formula

$$
\rho = \mathrm{TMOnto2}
 = \frac{\displaystyle\sum_{i=1}^{|C^{DP}|} sup(C^{DP}_i)}
        {|C^{DP}|},
$$

where:

* $C^{DP}_i$ is the $i^th$ named class with more than one direct superclass (a multiply‑inherited class).
* $|C^{DP}|$ is the total number of named classes with more than one direct superclass.
* $sup(C^{DP}_i)$ is the number of direct superclasses of $C^{DP}_i$.

#### Natural domain of $\rho$

Every class in the $C^{DP}$ subpopulation has strictly more than one direct superclass by definition, so $sup(C^{DP}_i) \geq 2$ for all $i$, and the arithmetic mean satisfies $\rho \geq 2$ whenever the formula is defined. The minimum $\rho = 2$ is attained when every multiply-inherited class has exactly two direct superclasses. As some classes accumulate more parents, the mean grows without bound. The natural domain is therefore $\rho \in [2, +\infty)$.

#### Singular case ($|C^{DP}| = 0$)

When no class exhibits multiple inheritance, the $C^{DP}$ subpopulation is empty, both the numerator and the denominator of vanish, and the formula produces the indeterminate form $0/0$. The form $n/0$ with $n > 0$ cannot arise because a positive numerator requires at least one $C^{DP}$ class, which simultaneously renders the denominator strictly positive. By convention, $\rho$ is assigned the sentinel value $0$, which lies outside the natural domain $[2, +\infty)$, and $\theta_{\mathrm{TM2}} = 0$, so that $a = b = 0$. Entering $a = 0$ into the scoring function yields Score 5 ($0 \leq 1.41$), correctly reflecting the absence of any tangledness depth to penalise. Automated pipelines should implement this guard explicitly to prevent indeterminate-form propagation.

#### Complex representation

$$
  z_{\mathrm{TM2}} = \rho \cdot e^{\,i\,\theta_{\mathrm{TM2}}},
  \qquad
  a = \rho \cdot \cos\theta_{\mathrm{TM2}},
  \quad
  b = \rho \cdot \sin\theta_{\mathrm{TM2}}
$$

#### Scaling Function

The equivalence factor $a_{\mathrm{eq}} = \rho\cos(45°) = \rho/\sqrt{2}$ is applied to the direct value of $\rho$ before entering the corrected scoring thresholds:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $> 5.66$ | $(4.24,\,5.66]$ | $(2.83,\,4.24]$ | $(1.41,\,2.83]$ | $\leq 1.41$ |

These thresholds are obtained by applying $\rho/\sqrt{2}$ to the corrected direct-value scale of (Tibaut and Guerra de Oliveira, 2022) ($>8$, $(6,8]$, $(4,6]$, $(2,4]$, $[1,2]$): the upper boundary of Score 5 corresponds to $2/\sqrt{2} = \sqrt{2} \approx 1.41$, which is the equivalence value of the structural minimum $\rho = 2$.

#### Classification

**Defect-oriented**. Higher values of $\rho$ indicate that multiply-inherited classes carry progressively more superclasses on average, deepening the tangledness of the inheritance graph.

#### Phase selection ($\theta_{\mathrm{TM2}}$)

$\mathrm{TMOnto2}$ is the arithmetic mean of a discrete, non-negative variable, the parent count, restricted to the $C^{DP}_i$ subpopulation. Applying Rule 1 from Section *Selection of the Phase Component*, the **Coefficient of Variation**  captures the orthogonal dimension:

$$
  \theta_{\mathrm{TM2}} = \arctan\!\left(\frac{\sigma_{\mathrm{supC^{DP}}}}{\mu_{\mathrm{supC^{DP}}}}\right),
$$

where $\sigma_{\mathrm{supC^{DP}}}$ and $\mu_{\mathrm{supC^{DP}}}$ are the standard deviation and mean of $\{sup(C^{DP}_i)\}$ computed exclusively over the non-empty $C^{DP}_i$ subpopulation. The CV is scale-invariant: two ontologies whose $CDP$ classes have identical relative distributions of parent counts yield the same $\theta$ regardless of absolute size, correctly reflecting that structural balance within the tangled subgraph is a relative property. Normalised variance is not used here because $\rho$ is a mean (not a bounded count), and no natural upper bound for the parent count per $C^{DP}_i$ class exists.

#### Conditions for Conditions for $\theta_{\mathrm{TM2}} = 0$

The phase $\theta_{\mathrm{TM2}} = \arctan(\sigma_{\mathrm{supC^{DP}}}/\mu_{\mathrm{supC^{DP}}})$ equals zero whenever $\sigma_{\mathrm{supC^{DP}}} = 0$, that is, when all multiply-inherited classes share an identical number of direct superclasses. This condition is independent of the specific value of $\rho$: it holds at $\rho = 2$ when every class in $C^{DP}$ has exactly two parents, at $\rho = 3$ when every class has exactly three, and so on for any integer value in the natural domain. Structurally, it arises in two situations: (i) the $C^{DP}$ subpopulation contains exactly one class, for which the standard deviation is zero by definition; (ii) all multiply-inherited classes have an identical parent count, reflecting a perfectly homogeneous tangledness profile. In both cases $\theta_{\mathrm{TM2}} = 0$, $a = \rho$, and $b = 0$. Additionally, $\theta_{\mathrm{TM2}} = 0$ is assigned by convention in the singular case $|C^{DP}| = 0$.

#### Interpretation

The magnitude $\rho$ quantifies the raw severity of tangledness within the multiply-inherited subpopulation: how many superclasses each tangled class carries on
average. The phase $\theta_{\mathrm{TM2}}$ captures the heterogeneity of this parent-count distribution within $C^{DP}_i$. A low $\theta_{\mathrm{TM2}}$ ($\theta_{\mathrm{TM2}} \rightarrow 0$), generating high Systemic Debt ($a \approx \rho$), reveals that all multiply-inherited classes share a similarly high number of superclasses: the tangledness is uniformly embedded in the entire multiple-inheritance subgraph, constituting a deep architectural flaw with no isolated hotspot that can be targeted, global restructuring of the inheritance hierarchy is required. A high $\theta_{\mathrm{TM2}}$ ($\theta_{\mathrm{TM2}} \rightarrow \pi/2$), generating high Localised Debt ($b \approx \rho$), indicates that the mean is driven by a small set of *extremely tangled* classes with many superclasses while most $C^{DP}_i$ classes have barely more than two parents: the defect is concentrated in specific inheritance hotspots that can be resolved by targeted decomposition without redesigning the broader hierarchy. For automated refactoring algorithms, a positive net defect index ($Q_{\mathrm{def}} = b - a > 0$) identifies the tangledness as localised and amenable to surgical intervention; a negative value signals systemic tangledness and triggers a global inheritance-restructuring protocol. When $z = 0$ (no $C^{DP}_i$ classes exist),
the pipeline registers an optimal state and no refactoring action is warranted.

### $Z_{CBO}$ -- Coupling Between Objects

#### Description

Measures the mean and dispersion of the number of direct superclass relationships per non-root class, quantifying the degree of hierarchical coupling among classes that participate in the inheritance graph beyond its first level.

#### Original Formula

$$
\rho = \mathrm{CBOOnto}
     = \frac{\displaystyle\sum_{i=1}^{|C|} sup(C_i)
             \;-\;
             \sum_{i=1}^{|C^{\mathrm{root}}|} sup(C^{\mathrm{root}}_i)}
            {|C| - |C^{\mathrm{root}}|},
$$

where:

* $C_i$ is the $i^{th}$ named class in the ontology ($i = 1,\dots,|C|$),
        excluding *owl:Thing*.
* $sup(C_i)$ is the number of direct superclasses of $C_i$.
* $C^{\mathrm{root}}_i$ is the $i^{th}$ direct subclass of *owl:Thing* ($i = 1,\dots,|C^{\mathrm{root}}|$).
* $|C^{\mathrm{root}}|$ is the number of direct subclasses of *owl:Thing*.
* $sup(C^{\mathrm{root}}_i)$ is the number of direct superclasses of $C^{\mathrm{root}}_i$; it equals $1$ when *owl:Thing* is its only parent, and is greater than $1$ if the root class also participates in multiple inheritance.

#### Natural domain of $\rho$

The numerator reduces to the sum of superclass counts exclusively over the non-root subpopulation, and every non-root class has at least one direct superclass by definition, so the arithmetic mean satisfies $\rho \geq 1$ whenever the formula is defined. The minimum $\rho = 1$ is attained under pure single inheritance among non-root classes, where each such class has exactly one direct superclass. Values $\rho > 1$ indicate the presence of multiple inheritance within the non-root
subpopulation. The natural domain is therefore $\rho \in [1, +\infty)$.

#### Singular and undefined case ($|C| = |C^{\mathrm{root}}|$)

The denominator vanishes when every named class is a direct child of *owl:Thing*, that is, when $|C| = |C^{\mathrm{root}}|$. In this configuration the two summations in the numerator are taken over the same set of classes and cancel exactly, so both the numerator and the denominator equal zero simultaneously, producing the indeterminate form $0/0$. The form $n/0$ with $n > 0$ cannot arise: a positive numerator would require at least one non-root class with a superclass link, but if no non-root class exists the subtracted sum equals the full sum and the numerator is identically zero. The degenerate case $|C| = 0$ is a special instance of this condition, since $|C^{\mathrm{root}}| = 0$ simultaneously, again yielding $0/0$. By convention, $\rho$ is assigned the sentinel value $0$ and $\theta_{\mathrm{CBO}} = 0$, so that $a = b = 0$:

$$
  \rho =
  \begin{cases}
    0                  & \text{if } |C| = |C^{\mathrm{root}}|, \\\\
    \mathrm{CBOOnto}   & \text{otherwise.}
  \end{cases}
$$

Entering $a = 0$ into the scoring function yields Score 5 ($0 \leq 1.41$),
correctly reflecting the absence of non-root coupling to penalise. Automated pipelines should implement this guard explicitly to prevent indeterminate-form propagation.


#### Complex representation

$$
  z_{\mathrm{CBO}} = \rho \cdot e^{\,i\,\theta_{\mathrm{CBO}}},
  \qquad
  a = \rho \cdot \cos\theta_{\mathrm{CBO}},
  \quad
  b = \rho \cdot \sin\theta_{\mathrm{CBO}}
$$

#### Scaling Function

The equivalence factor $\rho / \sqrt{2}$ is applied about The direct-value scale with thresholds $> 8$, $(6,8]$, $(4,6]$, $(2,4]$, $[1,2]$, to obtain the
complex scoring thresholds:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $> 5.66$ | $(4.24,\,5.66]$ | $(2.83,\,4.24]$ | $(1.41,\,2.83]$ | $\leq 1.41$ |

The upper boundary of Score 5 corresponds to $2/\sqrt{2} = \sqrt{2} \approx 1.41$. For large ontologies under pure single inheritance, $\rho/\sqrt{2} \to 1/\sqrt{2}
\approx 0.71$, which falls comfortably within Score 5.

#### Classification

**Defect-oriented**. Higher values of $\rho$ indicate that non-root classes carry progressively more superclass relationships on average, reflecting increasing hierarchical coupling that reduces modifiability and increases maintenance complexity.

#### Phase selection (\theta_{\mathrm{CBO}})

$\mathrm{CBOOnto}$ is the arithmetic mean of superclass counts restricted to non-root
classes. Applying Rule 1 from Section *Selection of the Phase Component*, the **Coefficient of Variation** captures the orthogonal dimension:

$$
  \theta_{\mathrm{CBO}} = \arctan\!\left(\frac{\sigma_{\mathrm{sup(C_i)}}}{\mu_{\mathrm{sup(C_i)}}}\right),
$$
where $\sigma_{\mathrm{sup(C_i)}}$ and $\mu_{\mathrm{sup(C_i)}}$ are the standard deviation and mean of $\{sup(C_i)\}$ computed exclusively over non-root classes, those in the denominator of $\rho$). The CV is scale-invariant: two ontologies whose non-root classes share the same relative distribution of superclass counts yield the same $\theta_{\mathrm{CBO}}$ regardless of absolute size, correctly reflecting that structural balance in the coupling distribution is a relative property. Normalised variance is not used here because no natural upper bound exists for the superclass count per non-root class, which is the condition required to apply Rule 4.

#### Conditions for $\theta_{\mathrm{CBO}} = 0$

The phase $\theta_{\mathrm{CBO}} = \arctan(\sigma_{\mathrm{sup(C_i)}}/\mu_{\mathrm{sup(C_i)}})$, where $\sigma_{\mathrm{sup(C_i)}}$ and $\mu_{\mathrm{sup(C_i)}}$ are computed over the non-root subpopulation, equals zero whenever $\sigma_{\mathrm{sup(C_i)}} = 0$, that is, when all non-root classes share an identical superclass count. This condition is independent of the specific value of $\rho$ and arises in two structurally distinct situations: (i) exactly one non-root class exists, for which the standard deviation is zero by definition; and (ii) all non-root classes have the same number of direct superclasses, reflecting a perfectly homogeneous coupling profile. The most practically relevant instance is $\rho = 1$, where every non-root class has exactly one direct superclass and the distribution is degenerate
with $\sigma_{\mathrm{sup(C_i)}} = 0$. For $\rho > 1$, $\theta_{\mathrm{CBO}} = 0$ requires that all non-root classes share the same superclass count, which becomes
progressively less likely as $\rho$ increases. Additionally, $\theta_{\mathrm{CBO}} = 0$ is assigned by convention in the singular case $|C| = |C^{\mathrm{root}}|$.

#### Interpretation

The magnitude $\rho$ quantifies the raw coupling severity among non-root classes: how many superclass relationships each such class carries on average. A value near 1 (Score 5) indicates a near-pure single-inheritance structure beyond the first level; values growing towards and beyond 8 (Score 1) reveal a densely tangled inheritance subgraph where non-root classes accumulate many superclasses. The phase $\theta_{\mathrm{CBO}}$ captures the heterogeneity of this coupling distribution across the non-root subpopulation. A low $\theta_{\mathrm{CBO}}$ ($\theta_{\mathrm{CBO}} \rightarrow 0$), generating high Systemic Debt ($a \approx \rho$), reveals that all non-root classes share a similarly high coupling load: the inheritance tangling is uniformly distributed throughout the non-trivial levels of the hierarchy, constituting a pervasive architectural flaw that requires global redesign. A high $\theta_{\mathrm{CBO}}$ ($\theta_{\mathrm{CBO}} \rightarrow \pi/2$), generating high Localised Debt ($b \approx \rho$), indicates that the mean coupling is driven by a small set of heavily-coupled classes while the majority of non-root classes remain lightly connected: the defect is confined to specific coupling hotspots and can be resolved by targeted decomposition of those classes without restructuring the broader hierarchy. For automated refactoring algorithms, a positive net defect index
($Q_{\mathrm{def}} = b - a > 0$) identifies the coupling problem as localised and
amenable to surgical intervention; a negative value signals systemic coupling and
triggers a global inheritance-restructuring protocol. When $z = 0$ (flat taxonomy),
the pipeline registers an optimal state and no refactoring action is warranted.

### $Z_{CBO2}$ -- Coupling Between Objects (Alternative)

#### Description

Measures the mean and dispersion of the number of direct superclass relationships per class across the entire ontology. It quantifies the overall hierarchical coupling density as a global average, complementing $\mathrm{CBOOnto}$, which restricts the denominator to non-root classes.

#### Original Formula

$$
\rho = \mathrm{CBOOnto2}
 = \frac{\displaystyle\sum_{i=1}^{|C|} sup(C_i)}
        {|C|},
$$

where:

* $C_i$ is the $i^{th}$ named class in the ontology ($i = 1,\dots,|C|$), excluding *owl:Thing*.
* $sup(C_i)$ is the number of direct superclasses of $C_i$.
* $|C|$ is the total number of named classes, excluding *owl:Thing*.

#### Natural domain of $\rho$

Every named class has at least one direct superclass, root classes inherit from *owl:Thing* and deeper classes from at least one named parent, so $sup(C_i) \geq 1$ for all $i$, and the arithmetic mean satisfies $\rho \geq 1$ whenever the formula is defined. The minimum $\rho = 1$ is attained under pure single inheritance, where every named class has exactly one direct superclass. Values $\rho > 1$ indicate the presence of multiple inheritance in some fraction of the named classes. The natural domain is therefore $\rho \in [1, +\infty)$.

#### Singular case ($|C| = 0$)

When the ontology contains no named class beyond *owl:Thing*, the denominator vanishes and the numerator is also zero, since there are no classes to accumulate superclass links, producing the indeterminate form $0/0$. The form $n/0$ with $n > 0$ cannot arise: a positive numerator requires at least one named class, which simultaneously renders the denominator strictly positive. By convention, $\rho$ is assigned the sentinel value $0$ and $\theta_{\mathrm{CBO2}} = 0$, so that $a = b = 0$:

$$
  \rho =
  \begin{cases}
    0                   & \text{if } |C| = 0, \\\\
    \mathrm{CBOOnto2}   & \text{otherwise.}
  \end{cases}
$$

Entering $a = 0$ into the scoring function yields Score 5 ($0 \leq 1.41$), correctly reflecting the complete absence of coupling to penalise. Automated pipelines should implement this guard explicitly to prevent indeterminate-form propagation.

#### Complex representation

$$
  z_{\mathrm{CBO2}} = \rho \cdot e^{\,i\,\theta_{\mathrm{CBO2}}},
  \qquad
  a = \rho \cdot \cos\theta_{\mathrm{CBO2}},
  \quad
  b = \rho \cdot \sin\theta_{\mathrm{CBO2}}
$$

#### Scaling Function

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct value of $\rho$ before entering the OQuaRE scoring thresholds, which are inherited from $\mathrm{CBOOnto}$ given that both metrics share the same domain structure and unit of measurement:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $> 5.66$ | $(4.24,\,5.66]$ | $(2.83,\,4.24]$ | $(1.41,\,2.83]$ | $\leq 1.41$ |

These thresholds are obtained by multiplying the direct-value boundaries $(8,\,6,\,4,\,2,\,1)$ by $\cos(45°) = 1/\sqrt{2}$. Since $\rho < 1$ under pure single inheritance for any finite ontology, the equivalence value $\rho/\sqrt{2} < 1/\sqrt{2} \approx 0.707$ falls within Score 5 ($\leq 1.41$), correctly reflecting that a near-single-inheritance structure is the least harmful state for this metric.

#### Classification

**efect-oriented**. Higher values of $\rho$ indicate that classes carry more superclass relationships on average, reflecting increasing hierarchical coupling that reduces modifiability and increases structural complexity. In the complex representation, $a = \rho\cos\theta$ is the *Systemic Debt* and $b = \rho\sin\theta$ is the *Localised Debt*.

#### Phase selection ($\theta_{\mathrm{CBO2}}$)

$\mathrm{CBOOnto2}$ is the arithmetic mean of the superclass count ($sup(C_i)$) per class, that is, a non-negative integer counts over all $|C|$ named classes, its domain is $\rho \in [0, +\infty)$. Applying Rule 1 from Section *Selection of the Phase Component*, the \textbf{Coefficient of Variation} captures the orthogonal dimension:

$$
  \theta_{\mathrm{CBO2}} = \arctan\!\left(\frac{\sigma_{\mathrm{sup(C_i)}}}{\mu_{\mathrm{sup(C_i)}}}\right),
$$

where $\sigma_{\mathrm{sup(C_i)}}$ and $\mu_{\mathrm{sup(C_i)}}$ are the standard deviation and mean of $\{sup(C_i)\}$ computed over all classes, excluding *owl:Thing* (which contributes $sup(C^{thing}) = 0$). The exclusion of *owl:Thing* 
is consistent with the denominator of $\rho$ and ensures that the phase is computed over the same population as the magnitude. The CV is scale-invariant: two ontologies
whose classes share the same relative distribution of superclass counts yield the same $\theta_{\mathrm{CBO2}}$ regardless of absolute size, correctly reflecting that the structural balance of coupling is a relative property independent of scale. Normalised variance is not used because $sup(C_i)$ has no natural upper bound, which is the condition required by Rule 4.

Conditions for $\theta_{\mathrm{CBO2}} = 0$

The phase $\theta_{\mathrm{CBO2}} = \arctan(\sigma_{\mathrm{sup(C_i)}}/\mu_{\mathrm{sup(C_i)}})$, where $\sigma_{\mathrm{sup(C_i)}}$ and $\mu_{\mathrm{sup(C_i)}}$ are computed over all named classes, equals zero whenever $\sigma_{\mathrm{sup(C_i)}} = 0$, that is, when every named class has an identical superclass count. This arises in two structurally distinct situations: (i) the ontology contains exactly one named class, for which the standard deviation is zero by definition; and (ii) all named classes share the same number of direct superclasses regardless of their position in the hierarchy. The most practically relevant instance is $\rho = 1$, where every class has exactly one direct superclass and the distribution is degenerate with $\sigma_{\mathrm{sup(C_i)}} = 0$. For $\rho > 1$, $\theta_{\mathrm{CBO2}} = 0$ requires all named classes to share a common superclass count $k \geq 2$, a structurally uniform but increasingly unlikely configuration as the ontology grows. Additionally, $\theta_{\mathrm{CBO2}} = 0$ is assigned by convention in the singular case $|C| = 0$.

#### Interpretation

The magnitude $\rho$ quantifies the raw coupling density of the ontology: the mean number of superclass relationships per class. A value near 0 (Score 5) indicates a near-flat, single-inheritance structure where each class carries at most one superclass; values growing beyond 8 (Score 1) reveal a densely tangled inheritance graph where classes accumulate many superclasses on average. The phase $\theta_{\mathrm{CBO2}}$ captures the relative heterogeneity of the superclass-count distribution across all classes. A low $\theta_{\mathrm{CBO2}}$ ($\theta_{\mathrm{CBO2}} \rightarrow 0$), generating high Systemic Debt ($a \approx \rho$), reveals that the high coupling density is uniformly distributed: all classes carry a similarly large number of superclasses, indicating a pervasive architectural flaw that is deeply embedded in the entire hierarchy and requires global restructuring to resolve. A high $\theta_{\mathrm{CBO}}$ ($\theta_{\mathrm{CBO}} \rightarrow \pi/2$), generating high Localised Debt ($b \approx \rho$), indicates that the mean coupling is driven by a small set of heavily-coupled classes while the majority of classes remain lightly connected: the defect is confined to specific coupling hotspots that can be resolved by targeted decomposition without redesigning the broader hierarchy. For automated refactoring algorithms, a positive net defect index ($Q_{\mathrm{def}} = b - a > 0$) identifies the coupling problem as localised and amenable to surgical intervention; a negative value signals systemic coupling and triggers a global inheritance-restructuring protocol.

## Derived Complexity Metrics

### $Z_{RFC}$ -- Response for a Class

#### Description

Measures the mean and dispersion of the number of properties and superclass relationships directly accessible from each class, quantifying the average interface complexity of the ontology's classes as experienced by a reasoner or application traversing the inheritance graph.

#### Original Formula

$$
\rho = \mathrm{RFCOnto}
 = \frac{\displaystyle\sum_{i=1}^{|C|} (prop(C_i) \;+\; sup(C_i))}
        {|C|},
$$

where:

* $C_i$ is the $i^th$ named class in the ontology ($i = 1,\dots,|C|$), excluding *owl:Thing*.
* $prop(C_i)$ is the number of direct properties (object and datatype) asserted by named class $C_i$.
* $sup(C_i)$ is the number of direct superclasses of named class $C_i$.
* $|C|$ is the total number of named classes.

#### Natural domain of $\rho$

Every named class has at least one direct superclass, as root classes inherit from *owl:Thing* and deeper classes inherit from at least one named parent, ensuring $sup(C_i) \geq 1$. Additionally, the number of direct properties asserted by a class is non-negative, meaning $prop(C_i) \geq 0$. Consequently, the combined per-class accessibility footprint satisfies $prop(C_i) + sup(C_i) \geq 1$ for all $i$, and the arithmetic mean satisfies $\rho \geq 1$ whenever the formula is defined. The minimum $\rho = 1$ is attained under pure single inheritance where no named class asserts any direct properties. Values $\rho > 1$ indicate the presence of multiple inheritance, asserted properties, or a combination of both across some fraction of the named classes. The natural domain is therefore $\rho \in [1, +\infty)$.

#### Singular case ($|C| = 0$)

When the ontology contains no named class beyond *owl:Thing*, the denominator vanishes and the numerator is also zero, since there are no classes to accumulate property and superclass links, producing the indeterminate form $0/0$. The undefined form $n/0$ with $n > 0$ cannot arise: a positive numerator requires at least one named class, which simultaneously renders the denominator strictly positive. By convention, $\rho$ is assigned the sentinel value $0$ and $\theta_{\mathrm{RFC}} = 0$, so that $a = b = 0$:

$$  \rho =
  \begin{cases}
    0                   & \text{if } |C| = 0, \\\\
    \mathrm{RFCOnto}    & \text{otherwise.}
  \end{cases}$$

Entering $a = 0$ into the scoring function yields Score 5 ($0 \leq 2.12$), correctly reflecting the complete absence of interface complexity to penalise. Automated pipelines should implement this guard explicitly to prevent indeterminate-form propagation.

#### Complex representation

$$
  z_{\mathrm{RFC}} = \rho \cdot e^{\,i\,\theta_{\mathrm{RFC}}},
  \qquad
  a = \rho \cdot \cos\theta_{\mathrm{RFC}},
  \quad
  b = \rho \cdot \sin\theta_{\mathrm{RFC}}
$$

#### Scaling Function

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct value of $\rho$
before entering the scoring thresholds, obtained by multiplying the OQuaRE
direct-value boundaries $(12,\,8,\,6,\,3,\,1)$ by $\cos(45°) = 1/\sqrt{2}$:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $> 8.49$ | $(5.66,\,8.49]$ | $(4.24,\,5.66]$ | $(2.12,\,4.24]$ | $\leq 2.12$ |

$\mathrm{RFCOnto}$ uses a numerator that combines two heterogeneous components, property counts and superclass counts, producing a systematically higher value than metrics that count only one type of relationship. These thresholds accommodate this higher baseline without inflating the defect score relative to structurally comparable metrics.

#### Classification

**Defect-oriented**. Higher values of $\rho$ indicate that classes expose more directly accessible properties and inheritance links on average, inflating interface complexity and hindering testability and modular reasoning.

#### Phase selection ($\theta_{\mathrm{RFC}}$)

$\mathrm{RFCOnto}$ is the arithmetic mean of the per-class accessibility footprint ($prop(C_i) + sup(C_i)$). This combined per-class value is non-negative and has no natural upper bound. Applying Rule 1 Section *Selection of the Phase Component*, the *Coefficient of Variation* captures the orthogonal dimension:

$$
  \theta_{\mathrm{RFC}}
    = \arctan\!\left(\frac{\sigma_{\mathrm{prop(C_i) + sup(C_i)}}}{\mu_{\mathrm{prop(C_i) + sup(C_i)}}}\right),
$$

where $\sigma_{\mathrm{prop(C_i) + sup(C_i)}}$ and $\mu_{\mathrm{prop(C_i) + sup(C_i)}}$ are the standard deviation and mean of $\{prop(C_i) + sup(C_i)\}$ over all named classes, excluding *owl:Thing*, which does not contribute to it. The CV is scale-invariant: two ontologies whose classes share the same relative distribution of accessibility footprints yield the same $\theta$ regardless of absolute ontology size. Normalised variance is not used because $prop(C_i) + sup(C_i)$ has no natural upper bound, which is the condition required by Rule 4.

#### Conditions for $\theta_{\mathrm{RFC}} = 0$

The phase $\theta_{\mathrm{RFC}} = \arctan(\sigma_{\mathrm{prop(C_i) + sup(C_i)}}/\mu_{\mathrm{prop(C_i) + sup(C_i)}})$, where $\sigma$ and $\mu$ are computed over all named classes, equals zero whenever $\sigma_{\mathrm{prop(C_i) + sup(C_i)}} = 0$, that is, when every named class has an identical combined accessibility footprint. This arises in two structurally distinct situations: (i) the ontology contains exactly one named class, for which the standard deviation is zero by definition; (ii) all named classes share the exact same total sum of direct properties and superclasses ($prop(C_i) + sup(C_i) = k$ for all $i$), regardless of the specific proportion of properties versus superclasses for each individual class. The most practically relevant instance is $\rho = 1$, where every class has exactly one direct superclass and zero properties, yielding a degenerate distribution with $\sigma_{\mathrm{prop(C_i) + sup(C_i)}} = 0$. For $\rho > 1$, $\theta_{\mathrm{RFC}} = 0$ requires all named classes to share a common footprint sum $k \geq 2$, a structurally uniform but increasingly unlikely configuration as the ontology grows. Additionally, $\theta_{\mathrm{RFC}} = 0$ is assigned by convention in the singular case $|C| = 0$.

#### Interpretation

The magnitude $\rho$ quantifies the raw interface complexity of the ontology: the mean number of properties and superclass relationships directly accessible per class. Low values (Score 5) indicate lean and modular classes whose interface is easy to reason over and test; values growing beyond 12 (Score 1) reveal that the average class exposes an excessive accessibility footprint, significantly increasing reasoning and maintenance costs. The phase $\theta_{\mathrm{RFC}}$ captures the relative heterogeneity of per-class accessibility footprints across the entire class population. A low $\theta_{\mathrm{RFC}}$ ($\theta_{\mathrm{RFC}} \rightarrow 0$), generating high Systemic Debt ($a \approx \rho$), reveals that interface complexity is uniformly distributed: all classes carry a similarly large accessibility footprint, indicating that the bloat is a pervasive architectural property of the entire ontology rather than the signature of a few exceptional classes, a systemic design flaw that requires a global reduction of property and inheritance density across all classes. A high $\theta_{\mathrm{RFC}}$ ($\theta_{\mathrm{RFC}} \rightarrow \pi/2$), generating high Localised Debt ($b \approx \rho$),
indicates that the mean is driven by a small set of bottleneck classes with exceptionally large accessibility footprints while the majority of classes maintain lean and manageable interfaces: the complexity debt is confined to specific over-connected nodes that can be resolved by targeted decomposition of those classes without redesigning the broader schema. For automated refactoring algorithms, a positive net defect index ($Q_{\mathrm{def}} = b - a > 0$) confirms that the interface-complexity problem is localised and amenable to surgical decomposition of the identified bottleneck classes; a negative value signals systemic bloat and triggers a global architectural redesign protocol to reduce the accessibility footprint uniformly across the class population.

### $Z_{NOM}$ -- Number of Usage of Properties

#### Description

Measures the mean and dispersion of the number of direct property usages per class, quantifying the average density with which classes employ object and datatype properties at the instance level, independently of the properties inherited through superclass relationships.

#### Original Formula

$$
\rho = \mathrm{NOMOnto}
 = \frac{\displaystyle\sum_{i=1}^{|C|} uprop(C_i)}
        {|C|},
$$

where:

* $C_i$ is the $i^{th}$ named class in the ontology ($i = 1,\dots,|C|$), excluding *owl:Thing*.
* $uprop(C_i)$ is the number of direct properties (object and datatype) used by named class $C_i$.
* $|C|$ is the total number of named classes, without *owl:Thing*.

#### Natural domain of $\rho$

The number of direct property usages for any class is non-negative, meaning $|UPC_i| \geq 0$ for all $i$. Consequently, the arithmetic mean satisfies $\rho \geq 0$ whenever the formula is defined. The minimum $\rho = 0$ is attained when named class in the ontology has not any direct property usages. Values $\rho > 0$ indicate the assertion of properties across some fraction of the classes. The natural domain is therefore $\rho \in [0, +\infty)$.

#### Singular case ($|C| = 0$)

When the ontology contains no named classes, the denominator vanishes and the numerator is also zero, since there are no classes to accumulate property usages, producing the indeterminate form $0/0$. The undefined form $n/0$ with $n > 0$ cannot arise: a positive numerator requires at least one class to assert a property, which simultaneously renders the denominator strictly positive. By convention, $\rho$ is assigned the sentinel value $0$ and $\theta_{\mathrm{NOM}} = 0$, so that $a = b = 0$:

$$  \rho =
  \begin{cases}
    0                   & \text{if } |C| = 0, \\\\
    \mathrm{NOMOnto}    & \text{otherwise.}
  \end{cases}$$

Entering $a = 0$ into the scoring function yields Score 5 ($0 \leq 1.41$), correctly reflecting the complete absence of property-related complexity to penalise. Automated pipelines should implement this guard explicitly to prevent indeterminate-form propagation.

#### Complex representation
$$
  z_{\mathrm{NOM}} = \rho \cdot e^{\,i\,\theta_{\mathrm{NOM}}},
  \qquad
  a = \rho \cdot \cos\theta_{\mathrm{NOM}},
  \quad
  b = \rho \cdot \sin\theta_{\mathrm{NOM}}
$$

#### Scaling Function

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct value of $\rho$ before entering the scoring thresholds, obtained by multiplying the OQuaRE direct-value boundaries $(8,\,6,\,4,\,2,\,0)$ by $\cos(45°) = 1/\sqrt{2}$:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $> 5.66$ | $(4.24,\,5.66]$ | $(2.83,\,4.24]$ | $(1.41,\,2.83]$ | $\leq 1.41$ |

#### Classification

**Defect-oriented**. Higher values of $\rho$ indicate that classes declare more direct property usages on average, signalling potential god-class patterns and increasing the maintenance burden of individual class definitions. In the complex representation, $a = \rho\cos\theta$ is the \emph{Systemic Debt} and
$b = \rho\sin\theta$ is the \emph{Localised Debt}.

#### Phase selection ($\theta_{\mathrm{NOM}}$)

$\mathrm{NOMOnto}$ is the arithmetic mean of $\{uprop(C_i)\}$, the direct property usage count per class, which is non-negative and has no natural upper bound. Applying Rule 1 Section *Selection of the Phase Component*, the **Coefficient of
Variation** captures the orthogonal dimension:

$$
  \theta_{\mathrm{NOM}}
    = \arctan\!\left(\frac{\sigma_{\mathrm{uprop(C)}}}{\mu_{\mathrm{uprop(C)}}}\right),
$$

where $\sigma_{\mathrm{uprop(C)}}$ and $\mu_{\mathrm{uprop(C)}}$ are the standard deviation and mean of $\{uprop(C_i)\}$ over all named classes. The CV is scale-invariant: two ontologies whose classes share the same relative distribution of property usage counts yield the same $\theta$ regardless of absolute ontology size or total property usage count. Normalised variance is not used because $\mu_{\mathrm{uprop(C)}}$ has no natural upper bound, which is the condition required by Rule 4.

#### Conditions for $\theta_{\mathrm{NOM}} = 0$

The phase $\theta_{\mathrm{NOM}} = \arctan(\sigma_{\mathrm{uprop(C_i)}}/\mu_{\mathrm{uprop(C_i)}})$, where $\sigma_{\mathrm{uprop(C_i)}}$ and $\mu_{\mathrm{uprop(C_i)}}$ are computed over all named classes, equals zero whenever $\sigma_{\mathrm{uprop(C_i)}} = 0$, that is, when every class has an identical number of direct property usages. This arises in two structurally distinct situations: (i) the ontology contains exactly one class, for which the standard deviation is zero by definition; (ii) all classes share the exact same number of properties ($uprop(C_i) = k$ for all $i$). The most practically relevant instance is $\rho = 0$, where every class has zero property usages, yielding a degenerate distribution with $\sigma_{\mathrm{uprop(C_i)}} = 0$. For $\rho > 0$, $\theta_{\mathrm{NOM}} = 0$ requires all classes to share a common property count $k \geq 1$, a structurally uniform but increasingly unlikely configuration as the ontology grows. Additionally, $\theta_{\mathrm{NOM}} = 0$ is assigned by convention in the singular case $|C| = 0$.

#### Interpretation

The magnitude $\rho$ quantifies the raw property-usage density of the ontology: the mean number of direct property usages declared per class. Low values (Score 5) indicate lean class definitions that rely on inheritance and shared properties rather than local accumulation; values growing beyond 8 (Score 1) reveal that the average class is burdened with an excessive number of direct property declarations, significantly increasing maintenance complexity. The phase $\theta_{\mathrm{NOM}}$ captures the relative heterogeneity of direct property usage counts across all named classes. A low $\theta_{\mathrm{NOM}}$ ($\theta_{\mathrm{NOM}} \rightarrow 0$), generating high Systemic Debt ($a \approx \rho$), reveals that property usage is uniformly distributed: all classes carry a similarly high number of direct property declarations, indicating a pervasive and systemic design pattern in which property overloading is not confined to specific classes but characterises the entire ontology, a global architectural issue requiring a systematic reduction of direct property usages through property inheritance and factoring. A high
$\theta_{\mathrm{NOM}}$ ($\theta_{\mathrm{NOM}} \rightarrow \pi/2$), generating high Localised Debt ($b \approx \rho$), indicates that the high mean is driven by a small subset of classes that accumulate an excessive number of direct property usages, the classic god-class antipattern, while the majority of classes remain lean and focused: the property overloading is confined to identifiable nodes that can be resolved by targeted class decomposition and property redistribution without redesigning the broader schema. For automated refactoring algorithms, a positive net defect index ($Q_{\mathrm{def}} = b - a > 0$) confirms that the property-overloading problem is localised and amenable to surgical class-splitting on the identified god classes; a negative value signals systemic property bloat and triggers a global property-redistribution protocol to reduce direct usage density uniformly across the class population.

### $Z_{WMC}$ -- Weighted Method per Class

#### Description

Measures the mean and dispersion of the total accumulated path lengths from leaf class to *owl:Thing* per leaf class, quantifying the average depth at which the ontology's terminal concepts are positioned across the inheritance hierarchy.


#### Original Formula

$$
\rho = \mathrm{WMCOnto}
 = \frac{\displaystyle\sum_{i=1}^{|C^{\mathrm{leaf}}|}\; \sum_{j=1}^{N_i} \mathrm{length}\!\left(path_j(C^{\mathrm{leaf}}_i)\right)}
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

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct value of $\rho$
before entering the scoring thresholds, obtained by multiplying the OQuaRE
direct-value boundaries $(15,\,11,\,8,\,5,\,1)$ by $\cos(45°) = 1/\sqrt{2}$:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $> 10.61$ | $(7.78,\,10.61]$ | $(5.66,\,7.78]$ | $(3.54,\,5.66]$ | $\leq 3.54$ |

#### Classification

**Defect-oriented**. Higher values of $\rho$ indicate that leaf classes are positioned on average further from *owl:Thing*, reflecting a deeper and more stratified hierarchy that reduces human understandability and increases the computational cost of inheritance-based reasoning. In the complex representation, $a = \rho\cos\theta$ is the *Systemic Debt* and $b = \rho\sin\theta$ is the *Localised Debt*.

#### Phase selection ($\theta_{\mathrm{WMC}}$)

Unlike metrics that consider only the deepest hierarchical branch, $\mathrm{WMCOnto}$ is defined as the arithmetic mean of the total accumulated path lengths per leaf class. Specifically, the structural contribution of the $i^{th}$ leaf class is the sum of the lengths of all its distinct paths to *owl:Thing*: $S_i = \sum_{j=1}^{N_i} \mathrm{length}\!\left(path_j(C^{\mathrm{leaf}}_i)\right)$.

Since every leaf class has at least one path of length $\geq 1$, it follows that $S_i \geq 1$ for all leaves, ensuring that the mean is reliably strictly positive ($\mu_S \geq 1$). Because this variable accumulates non-negative values and lacks a natural upper bound (growing as multiple inheritance and depth increase), Rule 1, from Section *Selection of the Phase Component*, applies. The **Coefficient of Variation** captures the orthogonal dimension:

$$
  \theta_{\mathrm{WMC}} = \arctan\!\left(\frac{\sigma_S}{\mu_S}\right),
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
* $N_i = \bigl|\{\,path_j(C^{\mathrm{leaf}}_i)\,\}\bigr|$ is the number of distinct paths from leaf class $C^{\mathrm{leaf}}_i$ to *owl:Thing* (i.e., the count of $j$ indices for that leaf).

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

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct value of $\rho$
before entering the scoring thresholds. These thresholds are obtained by multiplying the direct-value boundaries $(8,\,6,\,4,\,2,\,1)$ by $\cos(45°) = 1/\sqrt{2}$.:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $> 5.66$ | $(4.24,\,5.66]$ | $(2.83,\,4.24]$ | $(1.41,\,2.83]$ | $\leq 1.41$ |

#### Classification

**Defect-oriented**. Higher values of $\rho$ indicate that leaf classes are reachable through progressively more alternative inheritance routes, reflecting increasing reliance on multiple inheritance that OQuaRE penalises as a source of
structural complexity. In the complex representation, $a = \rho\cos\theta$ is the
*Systemic Debt* and $b = \rho\sin\theta$ is the *Localised Debt*.

#### Phase selection ($\theta_{\mathrm{WMC2}}$)

$\mathrm{WMCOnto2}$ is the arithmetic mean of $|\{\mathrm{path}(C^{\mathrm{leaf}}_i)\}|$, the path count per leaf class. Since every leaf has at least one path, the mean is reliably greater than zero. Applying Rule 1 from Section *Selection of the Phase Component*, the **Coefficient of Variation** captures the orthogonal dimension:

$$
  \theta_{\mathrm{WMC2}}
    = \arctan\!\left(\frac{\sigma_{N_i}}{\mu_{N_i}}\right),
$$

where $\sigma_{N_i}$ and $\mu_{N_i}$ are the standard deviation and mean of $|\{\mathrm{path}(C^{\mathrm{leaf}}_i)\}|$ over all leaf classes. The CV is scale-invariant: two ontologies whose leaf classes share the same relative distribution of path counts yield the same $\theta_{\mathrm{WMC2}}$ regardless of absolute ontology size, correctly reflecting that structural balance at the leaf level is a relative property independent of scale. Normalised variance is not used because $|\{\mathrm{path}(C^{\mathrm{leaf}}_i)\}|$ has no natural upper bound, which is the condition required by Rule 4.

#### Conditions for $\theta_{\mathrm{WMC2}} = 0$

The phase $\theta_{\mathrm{WMC2}} = \arctan(\sigma_{N_i}/\mu_{N_i})$, where $\sigma_{N_i}$ and $\mu_{N_i}$ are the standard deviation and mean of the path counts ($\{N_i\}$) computed over all leaf classes, equals zero whenever $\sigma_{N_i} = 0$, that is, when every leaf class has an identical number of distinct paths to *owl:Thing*. This arises in two structurally distinct situations: (i) the ontology contains exactly one leaf class, for which the standard deviation is zero by definition; (ii) all leaf classes share the exact same total number of distinct paths ($N_i = k$ for all $i$). The most practically relevant instance is $\rho = 1$, where every leaf class has exactly one unique path to the root, yielding a degenerate distribution with $\sigma_{N_i} = 0$. For $\rho > 1$, $\theta_{\mathrm{WMC2}} = 0$ requires all leaf classes to accumulate the exact same number of multiple-inheritance routes ($k \geq 2$) across the taxonomy, a structurally uniform but increasingly unlikely configuration as the ontology grows more complex. Additionally, $\theta_{\mathrm{WMC2}} = 0$ is assigned by convention in the singular case $|C^{\mathrm{leaf}}| = 0$.

#### Interpretation

The magnitude $\rho$ quantifies the raw path-multiplicity defect at the leaf level: the mean number of distinct routes through which each leaf class inherits from *owl:Thing*. A value of $\rho = 1$ (Score 5) indicates that every leaf class reaches *owl:Thing* through exactly one path, the ideal single-inheritance case with no redundant inheritance routes; values growing beyond 8 (Score 1) reveal that the average leaf is embedded in a dense web of alternative inheritance paths reflecting heavy structural complexity. The phase $\theta_{\mathrm{WMC2}}$ captures the relative heterogeneity of path counts across the leaf population. A low $\theta_{\mathrm{WMC2}}$ ($\theta_{\mathrm{WMC2}} \rightarrow 0$), generating high *Systemic Debt* ($a \approx \rho$), reveals that path multiplicity is uniformly distributed: all leaf classes contribute similarly to the mean path count, meaning that the departure from single inheritance is a consistent and global property of the ontology, a systemic architectural choice that requires a global redesign of the inheritance hierarchy to resolve. A high $\theta_{\mathrm{WMC2}}$ ($\theta_{\mathrm{WMC2}} \rightarrow \pi/2$), generating high *Localised Debt* ($b \approx \rho$), indicates that the mean is driven by a handful of leaf classes reachable through many alternative routes while most leaves remain on simple single-inheritance chains: the path-multiplicity defect is concentrated in specific branches and can be resolved by targeted pruning of those inheritance hotspots without restructuring the broader hierarchy. For automated refactoring algorithms, a positive net defect index ($Q_{\mathrm{def}} = b - a > 0$) confirms that the path-multiplicity problem is localised and amenable to surgical intervention; a negative value signals that the defect is systemic and triggers a global restructuring protocol to reduce inheritance density uniformly across the leaf
population.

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
* $sub(C_i)$ is the number of direct subclasses of class $C_i$ (a property from the table 7).
* $C^{\mathrm{thing}}$ denotes *owl:Thing*, and $sub(C^{\mathrm{thing}})$ is its number of direct subclasses.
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

#### Phase Selection ($\theta_{\mathrm{PR}}$)

$\mathrm{PROnto}$ is a global ratio bounded in $[0,1]$ that quantifies the overall proportion of taxonomic relationships relative to the total semantic footprint. To capture the structural dispersion of this balance across the ontology, we evaluate the distribution of the local property richness ratios, defined as $pr_i = sub(C_i) / (sub(C_i) + uprop(C_i))$ for each named class (assigning $pr_i = 0$ if a class has no subclasses or properties). Since the metric is based on a ratio where the distributional shape and the concentration profile of this balance across classes are diagnostically relevant, Rule 3 from Section *Selection of the Phase Component* applies. The Gini coefficient captures the orthogonal dimension:

$$
  \theta_{\mathrm{PR}} = \frac{\pi}{2}\,G_{\mathrm{pr}},
$$

where $G_{\mathrm{pr}}$ is the Gini coefficient of the local ratios $\{pr_i\}$ computed over all named classes. This approach correctly maps the structural inequality of the semantic-taxonomic balance directly into the $[0, \pi/2]$ phase space. It is particularly informative here, as it robustly measures whether the property richness is evenly distributed across the taxonomy or heavily concentrated in a small subset of classes, without requiring theoretical upper bounds for the variance.

#### Conditions for $\theta_{\mathrm{PR}} = 0$

The phase $\theta_{\mathrm{PR}} = \frac{\pi}{2}\,G_{\mathrm{pr}}$, where $G_{\mathrm{pr}}$ is the Gini coefficient of the local property richness ratios $\{pr_i\}$ computed over all named classes, equals zero whenever $G_{\mathrm{pr}} = 0$. This implies perfect structural equality, meaning every named class exhibits the exact same local ratio. This arises structurally in two situations: (i) the ontology contains exactly one named class, for which the inequality measure is zero by definition; and (ii) all named classes share the exact same proportion of subclass relationships relative to their total semantic footprint ($pr_i = k$ for all $i$). The most practically relevant instances occur at the extremes: $\rho = 1$, where every class relies purely on taxonomic links ($pr_i = 1$ everywhere applicable), and $\rho = 0$, where every class is taxonomically isolated but holds properties ($pr_i = 0$ everywhere). For intermediate values $0 < \rho < 1$, achieving $\theta_{\mathrm{PR}} = 0$ requires all classes to perfectly balance subclasses and properties in the exact same proportion $k$, an artificially uniform configuration that is highly improbable in real-world ontologies. Additionally, $\theta_{\mathrm{PR}} = 0$ is assigned by convention in the singular indeterminate cases.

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
