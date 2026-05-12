# Transformation from OQuaRE to z-OQuaRE metrics

## Basic Metrics

![Table of basic elements and their properties](../Images/BasicMetrics.PNG)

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

The equivalence factor $a_{\mathrm{eq}} = \rho\cos(45°) = \rho/\sqrt{2}$ is applied to the direct value of $\rho$ before entering the corrected scoring thresholds:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $\geq 3.54$ | $(3.54,\,1.77]$ | $(1.77,\,1.18]$ | $(1.18,\,0.88]$ | $< 0.88$ |

These thresholds are obtained by applying $1/\sqrt{2}$ to the inverse-value
scale of ($\leq 0.2$, $(0.2, 0.4]$, $(0.4, 0.6]$, $(0.6, 0.8]$, $> 0.8$).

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
