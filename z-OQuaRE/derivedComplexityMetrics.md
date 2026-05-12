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
