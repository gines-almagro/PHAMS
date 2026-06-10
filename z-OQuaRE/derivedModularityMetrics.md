# Transformation from OQuaRE to z-OQuaRE metrics

## Basic Metrics

![Table of basic elements and their properties](../Images/BasicMetrics.PNG)

## Derived Modularity Metrics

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

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $\leq 2$ | $(2, 4]$ | $(4, 6]$ | $(6, 8]$ | $> 8$ |

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct value of $\rho$
before entering the scoring thresholds, obtained by multiplying the OQuaRE
direct-value boundaries $(8,6,4,2)$ by $\cos(45°) = 1/\sqrt{2}$:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
|:-:|:-:|:-:|:-:|:-:|
| $> 5.66$ | $(4.24,5.66]$ | $(2.83,4.24]$ | $(1.41,2.83]$ | $\leq 1.41$ |

Under the flattest possible ontology ($\rho = 1$), the equivalence value is
$1/\sqrt{2} \approx 0.707 \leq 1.41$, placing the structural minimum firmly
within Score 5. In the complex plane, $a$ can exceed $1.41$ even when $\rho = 2$
if $\theta < 45°$, correctly reflecting that a uniformly deep hierarchy carries
greater systemic debt than the same mean depth concentrated in a few deep branches.

#### Classification

**Defect-oriented**. Higher values of $\rho$ indicate longer mean path lengths from leaf classes to *owl:Thing*, reflecting a deeper and less cohesive hierarchical structure. In the complex representation,
$a = \rho\cos\theta$ is the *Systemic Debt* and $b = \rho\sin\theta$
is the *Localised Debt*.

#### Phase selection ($\theta_{\mathrm{LCOM}}$)

$\mathrm{LCOMOnto}$ is the arithmetic mean of the individual path lengths ($\mathrm{length}\left(path_j(C^{\mathrm{leaf}}_i)\right)$) over all $j^{th}$ paths, where each path is an independent observation regardless of which leaf class it originates from.
This distribution is strictly positive (every path has length $\geq 1$), non-negative, and has no natural upper bound. Applying Rule 1 from Section *Selection of the Phase Component*, the **Coefficient of Variation** captures the orthogonal dimension:

$$
  \theta_{\mathrm{LCOM}}
    = \arctan\left(\frac{\sigma_{\mathrm{path(C)}}}{\mu_{\mathrm{path(C)}}}\right),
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

### $Z_{CBO}$ -- Coupling Between Objects

#### Description

Measures the mean and dispersion of the number of direct superclass relationships per non-root class, quantifying the degree of hierarchical coupling among classes that participate in the inheritance graph beyond its first level.

#### Original Formula

$$
\rho = \mathrm{CBOOnto}
     = \frac{\displaystyle\sum_{i=1}^{|C|} sup(C_i)
             -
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
    0                  & \text{if } |C| = |C^{\mathrm{root}}| \\\\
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

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $\leq 2$ | $(2, 4]$ | $(4, 6]$ | $(6, 8]$ | $> 8$ |

The equivalence factor $\rho / \sqrt{2}$ is applied about the direct-value scale with thresholds (8, 6, 4, 2), to obtain the
complex scoring thresholds:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $> 5.66$ | $(4.24,\,5.66]$ | $(2.83,\,4.24]$ | $(1.41,\,2.83]$ | $\leq 1.41$ |

The upper boundary of Score 5 corresponds to $2/\sqrt{2} = \sqrt{2} \approx 1.41$. For large ontologies under pure single inheritance, $\rho/\sqrt{2} \to 1/\sqrt{2}
\approx 0.71$, which falls comfortably within Score 5.

#### Classification

**Defect-oriented**. Higher values of $\rho$ indicate that non-root classes carry progressively more superclass relationships on average, reflecting increasing hierarchical coupling that reduces modifiability and increases maintenance complexity.

#### Phase selection ($\theta_{\mathrm{CBO}}$)

$\mathrm{CBOOnto}$ is the arithmetic mean of superclass counts restricted to non-root
classes. Applying Rule 1 from Section *Selection of the Phase Component*, the **Coefficient of Variation** captures the orthogonal dimension:

$$
  \theta_{\mathrm{CBO}} = \arctan\left(\frac{\sigma_{\mathrm{sup(C_i)}}}{\mu_{\mathrm{sup(C_i)}}}\right),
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

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $\leq 1$ | $(1, 2]$ | $(2, 4]$ | $(4, 6]$ | $> 6$ |

The equivalence factor $a_{\mathrm{eq}} = \rho\cos(45°) = \rho/\sqrt{2}$ is applied to the direct value of $\rho$ before entering the corrected scoring thresholds:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $\geq 3.54$ | $(3.54,\,1.77]$ | $(1.77,\,1.18]$ | $(1.18,\,0.88]$ | $< 0.88$ |

These thresholds are obtained by applying $1/\sqrt{2}$ to the inverse-value
scale of (0.2, 0.4, 0.6, 0.8).

#### Classification

**efect-oriented**. Higher values of $\rho$ indicate that classes carry more superclass relationships on average, reflecting increasing hierarchical coupling that reduces modifiability and increases structural complexity. In the complex representation, $a = \rho\cos\theta$ is the *Systemic Debt* and $b = \rho\sin\theta$ is the *Localised Debt*.

#### Phase selection ($\theta_{\mathrm{CBO2}}$)

$\mathrm{CBOOnto2}$ is the arithmetic mean of the superclass count ($sup(C_i)$) per class, that is, a non-negative integer counts over all $|C|$ named classes, its domain is $\rho \in [0, +\infty)$. Applying Rule 1 from Section *Selection of the Phase Component*, the \textbf{Coefficient of Variation} captures the orthogonal dimension:

$$
  \theta_{\mathrm{CBO2}} = \arctan\left(\frac{\sigma_{\mathrm{sup(C_i)}}}{\mu_{\mathrm{sup(C_i)}}}\right),
$$

where $\sigma_{\mathrm{sup(C_i)}}$ and $\mu_{\mathrm{sup(C_i)}}$ are the standard deviation and mean of $\{sup(C_i)\}$ computed over all classes, excluding *owl:Thing* (which contributes $sup(C^{thing}) = 0$). The exclusion of *owl:Thing* 
is consistent with the denominator of $\rho$ and ensures that the phase is computed over the same population as the magnitude. The CV is scale-invariant: two ontologies
whose classes share the same relative distribution of superclass counts yield the same $\theta_{\mathrm{CBO2}}$ regardless of absolute size, correctly reflecting that the structural balance of coupling is a relative property independent of scale. Normalised variance is not used because $sup(C_i)$ has no natural upper bound, which is the condition required by Rule 4.

Conditions for $\theta_{\mathrm{CBO2}} = 0$

The phase $\theta_{\mathrm{CBO2}} = \arctan(\sigma_{\mathrm{sup(C_i)}}/\mu_{\mathrm{sup(C_i)}})$, where $\sigma_{\mathrm{sup(C_i)}}$ and $\mu_{\mathrm{sup(C_i)}}$ are computed over all named classes, equals zero whenever $\sigma_{\mathrm{sup(C_i)}} = 0$, that is, when every named class has an identical superclass count. This arises in two structurally distinct situations: (i) the ontology contains exactly one named class, for which the standard deviation is zero by definition; and (ii) all named classes share the same number of direct superclasses regardless of their position in the hierarchy. The most practically relevant instance is $\rho = 1$, where every class has exactly one direct superclass and the distribution is degenerate with $\sigma_{\mathrm{sup(C_i)}} = 0$. For $\rho > 1$, $\theta_{\mathrm{CBO2}} = 0$ requires all named classes to share a common superclass count $k \geq 2$, a structurally uniform but increasingly unlikely configuration as the ontology grows. Additionally, $\theta_{\mathrm{CBO2}} = 0$ is assigned by convention in the singular case $|C| = 0$.

#### Interpretation

The magnitude $\rho$ quantifies the raw coupling density of the ontology: the mean number of superclass relationships per class. A value near 0 (Score 5) indicates a near-flat, single-inheritance structure where each class carries at most one superclass; values growing beyond 8 (Score 1) reveal a densely tangled inheritance graph where classes accumulate many superclasses on average. The phase $\theta_{\mathrm{CBO2}}$ captures the relative heterogeneity of the superclass-count distribution across all classes. A low $\theta_{\mathrm{CBO2}}$ ($\theta_{\mathrm{CBO2}} \rightarrow 0$), generating high Systemic Debt ($a \approx \rho$), reveals that the high coupling density is uniformly distributed: all classes carry a similarly large number of superclasses, indicating a pervasive architectural flaw that is deeply embedded in the entire hierarchy and requires global restructuring to resolve. A high $\theta_{\mathrm{CBO}}$ ($\theta_{\mathrm{CBO}} \rightarrow \pi/2$), generating high Localised Debt ($b \approx \rho$), indicates that the mean coupling is driven by a small set of heavily-coupled classes while the majority of classes remain lightly connected: the defect is confined to specific coupling hotspots that can be resolved by targeted decomposition without redesigning the broader hierarchy. For automated refactoring algorithms, a positive net defect index ($Q_{\mathrm{def}} = b - a > 0$) identifies the coupling problem as localised and amenable to surgical intervention; a negative value signals systemic coupling and triggers a global inheritance-restructuring protocol.

### $Z_{RFC}$ -- Response for a Class

#### Description

Measures the mean and dispersion of the number of asserted properties and superclass relationships directly accessible from each class, quantifying the average interface complexity of the ontology's classes as experienced by a reasoner or application traversing the inheritance graph.

#### Original Formula

$$
\rho = \mathrm{RFCOnto}
 = \frac{\displaystyle\sum_{i=1}^{|C|} (prop(C_i) + sup(C_i))}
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

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $\leq 3$ | $(3, 6]$ | $(6, 8]$ | $(8, 12]$ | $> 12$ |

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct value of $\rho$
before entering the scoring thresholds, obtained by multiplying the OQuaRE
direct-value boundaries $(12,8,6,3)$ by $\cos(45°) = 1/\sqrt{2}$:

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
    = \arctan\left(\frac{\sigma_{\mathrm{prop(C_i) + sup(C_i)}}}{\mu_{\mathrm{prop(C_i) + sup(C_i)}}}\right),
$$

where $\sigma_{\mathrm{prop(C_i) + sup(C_i)}}$ and $\mu_{\mathrm{prop(C_i) + sup(C_i)}}$ are the standard deviation and mean of $\{prop(C_i) + sup(C_i)\}$ over all named classes, excluding *owl:Thing*, which does not contribute to it. The CV is scale-invariant: two ontologies whose classes share the same relative distribution of accessibility footprints yield the same $\theta$ regardless of absolute ontology size. Normalised variance is not used because $prop(C_i) + sup(C_i)$ has no natural upper bound, which is the condition required by Rule 4.

#### Conditions for $\theta_{\mathrm{RFC}} = 0$

The phase $\theta_{\mathrm{RFC}} = \arctan(\sigma_{\mathrm{prop(C_i) + sup(C_i)}}/\mu_{\mathrm{prop(C_i) + sup(C_i)}})$, where $\sigma$ and $\mu$ are computed over all named classes, equals zero whenever $\sigma_{\mathrm{prop(C_i) + sup(C_i)}} = 0$, that is, when every named class has an identical combined accessibility footprint. This arises in two structurally distinct situations: (i) the ontology contains exactly one named class, for which the standard deviation is zero by definition; (ii) all named classes share the exact same total sum of direct properties and superclasses ($prop(C_i) + sup(C_i) = k$ for all $i$), regardless of the specific proportion of properties versus superclasses for each individual class. The most practically relevant instance is $\rho = 1$, where every class has exactly one direct superclass and zero properties, yielding a degenerate distribution with $\sigma_{\mathrm{prop(C_i) + sup(C_i)}} = 0$. For $\rho > 1$, $\theta_{\mathrm{RFC}} = 0$ requires all named classes to share a common footprint sum $k \geq 2$, a structurally uniform but increasingly unlikely configuration as the ontology grows. Additionally, $\theta_{\mathrm{RFC}} = 0$ is assigned by convention in the singular case $|C| = 0$.

#### Interpretation

The magnitude $\rho$ quantifies the raw interface complexity of the ontology: the mean number of properties and superclass relationships directly accessible per class. Low values (Score 5) indicate lean and modular classes whose interface is easy to reason over and test; values growing beyond 12 (Score 1) reveal that the average class exposes an excessive accessibility footprint, significantly increasing reasoning and maintenance costs. The phase $\theta_{\mathrm{RFC}}$ captures the relative heterogeneity of per-class accessibility footprints across the entire class population. A low $\theta_{\mathrm{RFC}}$ ($\theta_{\mathrm{RFC}} \rightarrow 0$), generating high Systemic Debt ($a \approx \rho$), reveals that interface complexity is uniformly distributed: all classes carry a similarly large accessibility footprint, indicating that the bloat is a pervasive architectural property of the entire ontology rather than the signature of a few exceptional classes, a systemic design flaw that requires a global reduction of property and inheritance density across all classes. A high $\theta_{\mathrm{RFC}}$ ($\theta_{\mathrm{RFC}} \rightarrow \pi/2$), generating high Localised Debt ($b \approx \rho$),
indicates that the mean is driven by a small set of bottleneck classes with exceptionally large accessibility footprints while the majority of classes maintain lean and manageable interfaces: the complexity debt is confined to specific over-connected nodes that can be resolved by targeted decomposition of those classes without redesigning the broader schema. For automated refactoring algorithms, a positive net defect index ($Q_{\mathrm{def}} = b - a > 0$) confirms that the interface-complexity problem is localised and amenable to surgical decomposition of the identified bottleneck classes; a negative value signals systemic bloat and triggers a global architectural redesign protocol to reduce the accessibility footprint uniformly across the class population.

### $Z_{NOM}$ -- Number of Usage of Properties

#### Description

Measures the mean and dispersion of the number of direct property asserted per class, quantifying the average density with which classes employ object and datatype properties at the instance level, independently of the properties inherited through superclass relationships.

#### Original Formula

$$
\rho = \mathrm{NOMOnto}
 = \frac{\displaystyle\sum_{i=1}^{|C|} prop(C_i)}
        {|C|},
$$

where:

* $C_i$ is the $i^{th}$ named class in the ontology ($i = 1,\dots,|C|$), excluding *owl:Thing*.
* $prop(C_i)$ is the number of direct asserted properties (object and datatype) by named class $C_i$.
* $|C|$ is the total number of named classes, without *owl:Thing*.

#### Natural domain of $\rho$

The number of direct asserted property for any class is non-negative, meaning $prop(C_i) \geq 0$ for all $i$. Consequently, the arithmetic mean satisfies $\rho \geq 0$ whenever the formula is defined. The minimum $\rho = 0$ is attained when named class in the ontology has not any direct property usages. Values $\rho > 0$ indicate the assertion of properties across some fraction of the classes. The natural domain is therefore $\rho \in [0, +\infty)$.

#### Singular case ($|C| = 0$)

When the ontology contains no named classes, the denominator vanishes and the numerator is also zero, since there are no classes to accumulate asserted properties, producing the indeterminate form $0/0$. The undefined form $n/0$ with $n > 0$ cannot arise: a positive numerator requires at least one class to assert a property, which simultaneously renders the denominator strictly positive. By convention, $\rho$ is assigned the sentinel value $0$ and $\theta_{\mathrm{NOM}} = 0$, so that $a = b = 0$:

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

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $\leq 2$ | $(2, 4]$ | $(4, 6]$ | $(6, 8]$ | $> 8$ |

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct value of $\rho$ before entering the scoring thresholds, obtained by multiplying the OQuaRE direct-value boundaries $(8,6,4,2)$ by $\cos(45°) = 1/\sqrt{2}$:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $> 5.66$ | $(4.24,\,5.66]$ | $(2.83,\,4.24]$ | $(1.41,\,2.83]$ | $\leq 1.41$ |

#### Classification

**Defect-oriented**. Higher values of $\rho$ indicate that classes declare more direct asserted properties on average, signalling potential god-class patterns and increasing the maintenance burden of individual class definitions. In the complex representation, $a = \rho\cos\theta$ is the *Systemic Debt* and
$b = \rho\sin\theta$ is the *Localised Debt*.

#### Phase selection ($\theta_{\mathrm{NOM}}$)

$\mathrm{NOMOnto}$ is the arithmetic mean of $\{prop(C_i)\}$, the direct asserted properties count per class, which is non-negative and has no natural upper bound. Applying Rule 1 Section *Selection of the Phase Component*, the **Coefficient of
Variation** captures the orthogonal dimension:

$$
  \theta_{\mathrm{NOM}}
    = \arctan\left(\frac{\sigma_{\mathrm{prop(C)}}}{\mu_{\mathrm{prop(C)}}}\right),
$$

where $\sigma_{\mathrm{prop(C)}}$ and $\mu_{\mathrm{prop(C)}}$ are the standard deviation and mean of $\{prop(C_i)\}$ over all named classes. The CV is scale-invariant: two ontologies whose classes share the same relative distribution of property usage counts yield the same $\theta$ regardless of absolute ontology size or total property usage count. Normalised variance is not used because $\mu_{\mathrm{prop(C)}}$ has no natural upper bound, which is the condition required by Rule 4.

#### Conditions for $\theta_{\mathrm{NOM}} = 0$

The phase $\theta_{\mathrm{NOM}}, where $\sigma_{\mathrm{prop(C_i)}}$ and $\mu_{\mathrm{prop(C_i)}}$ are computed over all named classes, equals zero whenever $\sigma_{\mathrm{prop(C_i)}} = 0$, that is, when every class has an identical number of direct property usages. This arises in two structurally distinct situations: (i) the ontology contains exactly one class, for which the standard deviation is zero by definition; (ii) all classes share the exact same number of properties ($prop(C_i) = k$ for all $i$). The most practically relevant instance is $\rho = 0$, where every class has zero asserted property, yielding a degenerate distribution with $\sigma_{\mathrm{prop(C_i)}} = 0$. For $\rho > 0$, $\theta_{\mathrm{NOM}} = 0$ requires all classes to share a common property count $k \geq 1$, a structurally uniform but increasingly unlikely configuration as the ontology grows. Additionally, $\theta_{\mathrm{NOM}} = 0$ is assigned by convention in the singular case $|C| = 0$.

#### Interpretation

The magnitude $\rho$ quantifies the raw asserted property density of the ontology: the mean number of direct property declared per class. Low values (Score 5) indicate lean class definitions that rely on inheritance and shared properties rather than local accumulation; values growing beyond 8 (Score 1) reveal that the average class is burdened with an excessive number of direct property declarations, significantly increasing maintenance complexity. The phase $\theta_{\mathrm{NOM}}$ captures the relative heterogeneity of direct property usage counts across all named classes. A low $\theta_{\mathrm{NOM}}$ ($\theta_{\mathrm{NOM}} \rightarrow 0$), generating high Systemic Debt ($a \approx \rho$), reveals that property usage is uniformly distributed: all classes carry a similarly high number of direct property declarations, indicating a pervasive and systemic design pattern in which property overloading is not confined to specific classes but characterises the entire ontology, a global architectural issue requiring a systematic reduction of direct property usages through property inheritance and factoring. A high
$\theta_{\mathrm{NOM}}$ ($\theta_{\mathrm{NOM}} \rightarrow \pi/2$), generating high Localised Debt ($b \approx \rho$), indicates that the high mean is driven by a small subset of classes that accumulate an excessive number of direct property usages, the classic god-class antipattern, while the majority of classes remain lean and focused: the property overloading is confined to identifiable nodes that can be resolved by targeted class decomposition and property redistribution without redesigning the broader schema. For automated refactoring algorithms, a positive net defect index ($Q_{\mathrm{def}} = b - a > 0$) confirms that the property-overloading problem is localised and amenable to surgical class-splitting on the identified god classes; a negative value signals systemic property bloat and triggers a global property-redistribution protocol to reduce direct usage density uniformly across the class population.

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

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $\leq 0.10$ | $(0.10, 0.20]$ | $(0.20, 0.30]$ | $(0.30, 0.40]$ | $> 0.40$ |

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

* $C^{DP}_i$ is the $i^{th}$ named class with more than one direct superclass (a multiply‑inherited class).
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

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $< 2$ | $[2, 4)$ | $[4, 6)$ | $[6, 8)$ | $\geq 8$ |

The equivalence factor $a_{\mathrm{eq}} = \rho\cos(45°) = \rho/\sqrt{2}$ is applied to the direct value of $\rho$ before entering the corrected scoring thresholds:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $\geq 3.54$ | $(3.54,\,1.77]$ | $(1.77,\,1.18]$ | $(1.18,\,0.88]$ | $ < 0.88$ |

These thresholds are obtained by applying $1/\sqrt{2}$ to the inverse-value
scale of (0.2, 0.4, 0.6, 0.8).

#### Classification

**Defect-oriented**. Higher values of $\rho$ indicate that multiply-inherited classes carry progressively more superclasses on average, deepening the tangledness of the inheritance graph.

#### Phase selection ($\theta_{\mathrm{TM2}}$)

$\mathrm{TMOnto2}$ is the arithmetic mean of a discrete, non-negative variable, the parent count, restricted to the $C^{DP}_i$ subpopulation. Applying Rule 1 from Section *Selection of the Phase Component*, the **Coefficient of Variation**  captures the orthogonal dimension:

$$
  \theta_{\mathrm{TM2}} = \arctan\left(\frac{\sigma_{\mathrm{supC^{DP}}}}{\mu_{\mathrm{supC^{DP}}}}\right),
$$

where $\sigma_{\mathrm{supC^{DP}}}$ and $\mu_{\mathrm{supC^{DP}}}$ are the standard deviation and mean of $\{sup(C^{DP}_i)\}$ computed exclusively over the non-empty $C^{DP}_i$ subpopulation. The CV is scale-invariant: two ontologies whose $CDP$ classes have identical relative distributions of parent counts yield the same $\theta$ regardless of absolute size, correctly reflecting that structural balance within the tangled subgraph is a relative property. Normalised variance is not used here because $\rho$ is a mean (not a bounded count), and no natural upper bound for the parent count per $C^{DP}_i$ class exists.

#### Conditions for Conditions for $\theta_{\mathrm{TM2}} = 0$

The phase $\theta_{\mathrm{TM2}} = \arctan(\sigma_{\mathrm{supC^{DP}}}/\mu_{\mathrm{supC^{DP}}})$ equals zero whenever $\sigma_{\mathrm{supC^{DP}}} = 0$, that is, when all multiply-inherited classes share an identical number of direct superclasses. This condition is independent of the specific value of $\rho$: it holds at $\rho = 2$ when every class in $C^{DP}$ has exactly two parents, at $\rho = 3$ when every class has exactly three, and so on for any integer value in the natural domain. Structurally, it arises in two situations: (i) the $C^{DP}$ subpopulation contains exactly one class, for which the standard deviation is zero by definition; (ii) all multiply-inherited classes have an identical parent count, reflecting a perfectly homogeneous tangledness profile. In both cases $\theta_{\mathrm{TM2}} = 0$, $a = \rho$, and $b = 0$. Additionally, $\theta_{\mathrm{TM2}} = 0$ is assigned by convention in the singular case $|C^{DP}| = 0$.

#### Interpretation

The magnitude $\rho$ quantifies the raw severity of tangledness within the multiply-inherited subpopulation: how many superclasses each tangled class carries on
average. The phase $\theta_{\mathrm{TM2}}$ captures the heterogeneity of this parent-count distribution within $C^{DP}_i$. A low $\theta_{\mathrm{TM2}}$ ($\theta_{\mathrm{TM2}} \rightarrow 0$), generating high Systemic Debt ($a \approx \rho$), reveals that all multiply-inherited classes share a similarly high number of superclasses: the tangledness is uniformly embedded in the entire multiple-inheritance subgraph, constituting a deep architectural flaw with no isolated hotspot that can be targeted, global restructuring of the inheritance hierarchy is required. A high $\theta_{\mathrm{TM2}}$ ($\theta_{\mathrm{TM2}} \rightarrow \pi/2$), generating high Localised Debt ($b \approx \rho$), indicates that the mean is driven by a small set of *extremely tangled* classes with many superclasses while most $C^{DP}_i$ classes have barely more than two parents: the defect is concentrated in specific inheritance hotspots that can be resolved by targeted decomposition without redesigning the broader hierarchy. For automated refactoring algorithms, a positive net defect index ($Q_{\mathrm{def}} = b - a > 0$) identifies the tangledness as localised and amenable to surgical intervention; a negative value signals systemic tangledness and triggers a global inheritance-restructuring protocol. When $z = 0$ (no $C^{DP}_i$ classes exist),
the pipeline registers an optimal state and no refactoring action is warranted.
