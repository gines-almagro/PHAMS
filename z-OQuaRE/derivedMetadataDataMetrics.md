# Transformation from OQuaRE to z-OQuaRE metrics

## Basic Metrics

![Table of basic elements and their properties](../Images/BasicMetrics.PNG)

## Derived Richness Metrics

### $Z_{PR}$ -- Properties Richness

#### Description

Measures the proportion and dispersion of subclass relationships relative to the total number of relationships and asserted properties in the ontology per named class, excluding *owl:Thing*, quantifying how taxonomically dominant the structure is with respect to its semantic enrichment through properties.

#### Original Formula

$$
\rho = \mathrm{PROnto}
 = \frac{\displaystyle\sum_{i=1}^{|C|} sub(C_i) }
        {\displaystyle\sum_{i=1}^{|C|} (sub(C_i) + prop(C_i))},
$$

where:

* $C_i$ is the $i^{th}$ named class in the ontology ($i = 1,\dots,|C|$), excluding *owl:Thing*.
* $sub(C_i)$ is the number of direct subclasses of class $C_i$.
* $prop(C_i)$ is the number of direct properties (both object and datatype) asserted by class $C_i$.

#### Natural domain of $\rho$

The number of subclass relationships ($sub(C_i)$) and property asserted ($prop(C_i)$) for any named class are non-negative integers. Therefore, the numerator is non-negative ($\sum sub(C_i) \geq 0$). Since the denominator is the sum of the numerator and another non-negative term ($\sum prop(C_i) \geq 0$), the ratio must satisfy $0 \leq \rho \leq 1$ whenever the formula is mathematically defined. The maximum $\rho = 1$ is attained when no named class asserts any properties ($\sum prop(C_i) = 0$), representing a purely taxonomic structure where all semantic enrichment comes from subclass relations. Conversely, the minimum $\rho = 0$ is attained when there are no subclass relationships between named classes ($\sum sub(C_i) = 0$, forming a completely flat taxonomy among named concepts) but properties are asserted. The natural domain is therefore $\rho \in [0, 1]$.

#### Singular and undefined cases ($0/0$ and $n/0$)

When the ontology contains no named classes ($|C| = 0$), or when the existing named classes are entirely disconnected and devoid of properties (meaning they have neither subclasses nor property asserted, making both $\sum sub(C_i) = 0$ and $\sum prop(C_i) = 0$), the denominator vanishes and the numerator is also zero. This produces the indeterminate form $0/0$. The undefined form $n/0$ with $n > 0$ cannot arise under any circumstance: a strictly positive numerator implies the existence of at least one subclass relationship, which simultaneously guarantees a strictly positive denominator. By convention, in cases where the structural footprint is completely empty and the denominator evaluates to zero, $\rho$ is assigned the sentinel value $0$ and $\theta_{\mathrm{PR}} = 0$, so that $a = b = 0$:

$$  \rho =
  \begin{cases}
    0               & \text{if } \displaystyle\sum_{i=1}^{|C|} \left(sub(C_i) + prop(C_i)\right) = 0, \\\\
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

These thresholds are obtained by multiplying the OQuaRE original percentage boundaries (0.2, 0.4, 0.6, 0.8) by $\cos(45°) = 1/\sqrt{2}$.

#### Classification

**Quality-oriented**. Higher values of $\rho$ indicate that the ontology's relational space is predominantly structured through subclass relationships, reflecting a well-developed taxonomic backbone relative to the degree of semantic enrichment through properties.

#### Phase Selection ($\theta_{\mathrm{PR}}$)

$\mathrm{PROnto}$ is a global ratio bounded in $[0,1]$ that quantifies the overall proportion of taxonomic relationships relative to the total semantic footprint. To capture the structural dispersion of this balance across the ontology, we evaluate the distribution of the local property richness ratios, defined as $pr_i = sub(C_i) / (sub(C_i) + prop(C_i))$ for each named class (assigning $pr_i = 0$ if a class has no subclasses or properties). Since the metric is based on a ratio where the distributional shape and the concentration profile of this balance across classes are diagnostically relevant, Rule 3 from Section *Selection of the Phase Component* applies. The **Gini coefficient** captures the orthogonal dimension:

$$
  \theta_{\mathrm{PR}} = \frac{\pi}{2}\,G_{\mathrm{pr}},
$$

where $G_{\mathrm{pr}}$ is the Gini coefficient of the local ratios $\{pr_i\}$ computed over all named classes. This approach correctly maps the structural inequality of the semantic-taxonomic balance directly into the $[0, \pi/2]$ phase space. It is particularly informative here, as it robustly measures whether the property richness is evenly distributed across the taxonomy or heavily concentrated in a small subset of classes, without requiring theoretical upper bounds for the variance.

#### Conditions for $\theta_{\mathrm{PR}} = 0$

The phase $\theta_{\mathrm{PR}} = \frac{\pi}{2} G_{\mathrm{pr}}$, where $G_{\mathrm{pr}}$ is the Gini coefficient of the local property richness ratios {$pr_i$} computed over all named classes, equals zero whenever $G_{\mathrm{pr}} = 0$. This implies perfect structural equality, meaning every named class exhibits the exact same local ratio. This arises structurally in two situations: (i) the ontology contains exactly one named class, for which the inequality measure is zero by definition; and (ii) all named classes share the exact same proportion of subclass relationships relative to their total semantic footprint ($pr_i = k$ for all $i$). The most practically relevant instances occur at the extremes: $\rho = 1$, where every class relies purely on taxonomic links ($pr_i = 1$ everywhere applicable), and $\rho = 0$, where every class is taxonomically isolated but holds properties ($pr_i = 0$ everywhere). For intermediate values $0 < \rho < 1$, achieving $\theta_{\mathrm{PR}} = 0$ requires all classes to perfectly balance subclasses and properties in the exact same proportion $k$, an artificially uniform configuration that is highly improbable in real-world ontologies. Additionally, $\theta_{\mathrm{PR}} = 0$ is assigned by convention in the singular indeterminate cases.

#### Interpretation

The magnitude $\rho$ quantifies the raw taxonomic dominance of the ontology's relational space: the fraction of all relationships that correspond to subclass links as opposed to property usages. A value of $\rho = 1$ (Score 5) indicates that the ontology is purely taxonomic, all its relational structure is expressed through subclassing with no property usages, while $\rho = 0$ (Score 1) indicates a purely property-driven ontology with no subclass hierarchy at all. The phase $\theta_{\mathrm{PR}}$ captures the absolute heterogeneity of the per-class taxonomic ratio $r_i$ across all classes. A low $\theta_{\mathrm{PR}}$ ($\theta_{\mathrm{PR}} \rightarrow 0$), generating high *Effective Quality* ($a \approx \rho$), confirms that the balance between taxonomy and property usage is consistent throughout the ontology: all classes participate in the same relational style, whether predominantly taxonomic or predominantly property-driven, reflecting a coherent and uniform modelling approach. A high $\theta$ ($\theta \rightarrow \pi/2$), generating high *Structural Noise* ($b \approx \rho$), reveals that the global taxonomic ratio conceals a polarised modelling style: some classes are entirely taxonomy-driven while others rely exclusively on property usages, exposing an inconsistent authorship or a hybrid modelling approach in which different ontology regions follow incompatible design conventions. This inconsistency is invisible to the scalar score, which reports only the aggregate ratio regardless of how uniformly it is distributed across classes. For automated generation or refactoring pipelines, a positive net quality index ($Q_{\mathrm{qual}} = a - b > 0$) confirms that the modelling style is uniform and no structural harmonisation is needed; a negative value identifies dominant modelling polarisation and triggers a targeted style-harmonisation protocol to align the relational conventions across ontology regions.

### $Z_{INR}$ -- Relationships per Class

#### Description

Measures the mean and dispersion of the number of subclass relationships per named class (including *owl:Thing*) across the entire ontology, quantifying the hierarchical connectivity density from the perspective of how richly each class participates in the inheritance graph as a parent node.

#### Original Formula

$$
\rho = \mathrm{INROnto}
 = \frac{\displaystyle\sum_{i=1}^{|C|} sub(C_i) + |C^{root}|}
        {|C^{\mathrm{thing}}|},
$$

where:

* $C_i$ is the $i^{th}$ named class in the ontology ($i = 1,\dots,|C|$), excluding *owl:Thing*.
* $sub(C_i)$ is the number of direct subclasses of class $C_i$
* $|C^{root}|$ is its total number of direct subclasses of *owl:Thing*.
* $|C^{\mathrm{thing}}| = |C| + 1$ is the total number of classes including *owl:Thing*.

#### Natural domain of $\rho$

The natural domain of $\rho$ is evaluated strictly for non-empty ontologies containing at least one named class ($|C| \geq 1$). The simplest possible valid structure consists of exactly one named class inheriting directly from *owl:Thing*. In this minimal configuration, the named class has no subclasses ($\sum sub(C_i) = 0$), *owl:Thing* has exactly one subclass ($|C^{root}| = 1$), and the total number of classes evaluated in the denominator is two ($|C^{\mathrm{thing}}| = 2$), yielding $\rho = 1/2 = 0.5$. This establishes $\rho = 0.5$ as the absolute structural lower bound for any populated ontology.

As the hierarchy grows under pure single inheritance (forming a strict tree), the total number of subclass edges is exactly $|C|$, yielding $\rho = |C| / (|C| + 1)$, which asymptotically approaches $1$ from below but never exceeds it. Values $\rho \geq 1$ are exclusively attained when multiple inheritance is introduced, increasing the total number of subclass edges beyond the number of named classes. The absolute zero ($\rho = 0$) is structurally impossible for any populated ontology and is strictly reserved for the singular empty case ($|C| = 0$). The natural domain for a non-empty ontology is therefore $\rho \in [0.5, +\infty)$.

#### Singular and undefined cases ($0/0$ and $n/0$)

Unlike most other ontology metrics where an empty taxonomy ($|C| = 0$) causes the denominator to vanish, $Z_{INR}$ avoids this mathematical singularity. When the ontology contains no named classes beyond *owl:Thing*, the numerator is exactly zero (no subclass relationships exist). However, the denominator is $|C| + 1 = 1$, representing *owl:Thing* itself.

Therefore, the equation naturally evaluates to $0 / 1 = 0$. The indeterminate form $0/0$ and the undefined form $n/0$ cannot arise mathematically because the denominator is bounded safely above zero. The natural evaluation $\rho = 0$ correctly translates into $a = 0$ (yielding Score 5, $\leq 0.71$), properly reflecting the total absence of structural coupling to penalize. By convention to maintain phase space consistency, it is assigned $\theta_{\mathrm{INR}} = 0$.

#### Complex representation
$$
  z_{\mathrm{INR}} = \rho \cdot e^{\,i\,\theta_{\mathrm{INR}}},
  \qquad
  a = \rho \cdot \cos\theta_{\mathrm{INR}},
  \quad
  b = \rho \cdot \sin\theta_{\mathrm{INR}}
$$

#### Scaling Function

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct value of $\rho$
before entering the scoring thresholds, obtained by multiplying the OQuaRE
direct-value boundaries $(1, 2, 4, 6)$ by $\cos(45°) = 1/\sqrt{2}$:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $< 0.71$ | $[0.71, 1.41)$ | $[1.41, 2.83)$ | $[2.83, 4.24]$ | $\geq 4.24$ |

#### Classification

**Quality-oriented**. Higher values of $\rho$ indicate denser and more articulated subclass connectivity across the ontology, reflecting a richer taxonomic backbone that supports more expressive semantic organisation and knowledge graph traversal.

#### Phase selection $\theta_{\mathrm{INR}}$

$\mathrm{INROnto}$ is the arithmetic mean of $sub(C_i) + |C^{root}|$, the direct subclass count per class. This distribution includes leaf classes, which contribute
$sub(C_i) + |C^{root}| = 0$, and *owl:Thing*, which contributes its total number of root subclasses ($|C^{root}|$). Their inclusion is essential: leaf classes are a structural feature of the ontology and their zero contributions reflect genuine connectivity absence rather than missing data; excluding them would systematically overestimate connectivity uniformity by discarding the least-connected nodes. Since the mean $\mu_{sub(C_i) + |C^{root}|} > 0$ for any ontology with at least one non-leaf class, and $sub(C_i) + |C^{root}|$ has no natural upper bound,
Rule 1 from Section *Selection of the Phase Component* applies. The **Coefficient of Variation** captures the orthogonal dimension:

$$
  \theta_{\mathrm{INR}}
    = \arctan\left(\frac{\sigma_{sub(C_i) + |C^{root}|}}{\mu_{sub(C_i) + |C^{root}|}}\right),
$$

where $\sigma_{sub(C_i) + |C^{root}|}$ and $\mu_{sub(C_i) + |C^{root}|}$ are the standard deviation and mean of $sub(C_i) + |C^{root}|$ over all classes. The CV is scale-invariant and well-defined even when many classes have $sub(C_i) + |C^{root}| = 0$, since $\arctan$ is bounded in $[0, \pi/2]$ regardless of how large the ratio $\sigma/\mu$ becomes. In practice, ontologies with a high proportion of leaf classes will exhibit large CV values and therefore large $\theta$, correctly reflecting that
connectivity is concentrated in few branching nodes, a structural property invisible to the scalar score but directly encoded in the phase.

#### Conditions for $\theta_{\mathrm{INR}} = 0$

The phase $\theta_{\mathrm{INR}}$ equals zero whenever the standard deviation of the subclass counts ($\sigma_{sub(C_i) + |C^{root}|}$), evaluated over all classes including *owl:Thing*, is exactly zero. This requires every class in the ontology to have the exact same number of direct subclasses. In a valid, finite OWL ontology structured as a Directed Acyclic Graph (DAG), there must always be terminal leaf classes that have exactly zero subclasses. For the variance to be zero ($\sigma_{sub(C_i) + |C^{root}|} = 0$), *all* classes in the ontology would also need to have zero subclasses. However, if there are any named classes present ($|C| \geq 1$), *owl:Thing* is mathematically forced to have at least one direct subclass ($|C^{root}| \geq 1$), creating an immediate and unavoidable statistical inequality between the root and the leaves. Therefore, achieving $\theta_{\mathrm{INR}} = 0$ is structurally impossible for any populated ontology. It strictly occurs only in the singular case ($|C| = 0$), where *owl:Thing* is the sole concept in the system, trivially yielding $0$ subclasses and a degenerate distribution with $\sigma_{\mathrm{sub(C_i) + |C^{root}|}} = 0$.

#### Interpretation

The magnitude $\rho$ quantifies the raw subclass connectivity density: the mean number of direct children per class across the entire ontology, explicitly including *owl:Thing*. Because $Z_{INR}$ is a *Quality-oriented* metric, higher values are rewarded as they indicate a denser, more articulated taxonomic backbone. Under pure single inheritance, $\rho$ asymptotically approaches $1$ from below, which maps to the lower end of the scale (Score 1 or 2), reflecting a basic, unarticulated tree structure. The absolute minimum $\rho = 0$ (Score 1) correctly identifies the complete absence of hierarchical organisation in an empty ontology. To attain higher quality scores (e.g., Score 5, requiring $\rho \geq 6$), the ontology must be densely connected, heavily utilizing multiple inheritance to enrich its semantic organisation.

The phase $\theta_{\mathrm{INR}}$ captures the relative heterogeneity of child counts across all classes via the coefficient of variation. A low $\theta_{\mathrm{INR}}$ (approaching the theoretical minimum), generating high *Effective Quality* ($a \approx \rho$), confirms that subclass connectivity is uniformly distributed: intermediate classes contribute evenly to the mean child count. This means no individual class acts as an over-broad hub concentrating the majority of the ontology's branching, the hierarchical richness is genuinely pervasive and consistent throughout the taxonomy. Conversely, a high $\theta_{\mathrm{INR}}$ ($\theta_{\mathrm{INR}} \rightarrow \pi/2$), generating high *Structural Noise* ($b \approx \rho$), reveals that the mean connectivity is artificially inflated by a small set of hub classes (often *owl:Thing* or a few top-level concepts) with massive numbers of direct children, while the vast majority of classes are sterile leaves. The ontology exhibits star-like local patterns in which specific nodes act as over-generalised aggregators. This concentrated richness is structurally fragile and semantically uneven, even if the scalar mean $\rho$ appears favourable.

For automated generation and refactoring algorithms, a positive net quality index ($Q_{\mathrm{qual}} = a - b > 0$) confirms that the subclass connectivity is genuinely and uniformly distributed throughout the ontology, requiring no structural intervention. A negative value ($Q_{\mathrm{qual}} < 0$) identifies an unhealthy concentration of connectivity, triggering a targeted decomposition protocol to redistribute branching from shallow hub classes towards a deeper, more organically balanced hierarchy.

### $Z_{AR}$ -- Attribute Richness

#### Description

Measures the average attribute richness of the ontology's classes, quantifying how extensively each class is characterized by being the domain of properties. A higher value indicates that classes are more densely described with properties, reflecting greater semantic detail in the modeled domain.

#### Original Formula

$$
\rho = \mathrm{AROnto}
 = \frac{\displaystyle\sum_{i=1}^{|C|} att(C_i)}
        {|C|},
$$

where:

* $C_i$ is the $i^{th}$ named class in the ontology, excluding *owl:Thing*.
* $att(C_i)$ is the number of times class $C_i$ appears as a domain (either explicitly asserted or inferred) of an object or datatype property.
* $|C|$ is the total number of named classes.

### Natural domain of $\rho$

The number of times a class acts as a property domain ($att(C_i)$) is a non-negative integer. Therefore, the numerator is non-negative ($\sum att(C_i) \geq 0$). Since the denominator evaluates the total number of named classes ($|C|$), the arithmetic mean satisfies $\rho \geq 0$ natively whenever the formula is mathematically defined. The minimum $\rho = 0$ is attained when no named class in the ontology acts as the domain for any property ($\sum att(C_i) = 0$), representing a conceptual model entirely devoid of property-based semantic characterization. Values $\rho > 0$ indicate the presence of attribute definitions, with the metric growing unbounded as classes accumulate a higher average number of properties. The natural domain is therefore $\rho \in [0, +\infty)$.

### Singular and undefined cases ($0/0$ and $n/0$)

When the ontology contains no named classes beyond *owl:Thing* ($|C| = 0$), the denominator vanishes. Simultaneously, the numerator is exactly zero because there are no classes available to assert property domains, producing the indeterminate form $0/0$. The undefined form $n/0$ with $n > 0$ cannot arise under any circumstance: a strictly positive numerator requires at least one named class to act as a property domain, which simultaneously guarantees a strictly positive denominator ($|C| \geq 1$). By convention, in the empty singular case where the denominator evaluates to zero, $\rho$ is assigned the sentinel value $0$ and $\theta_{\mathrm{AR}} = 0$, so that $a = b = 0$:

$$  \rho =
  \begin{cases}
    0               & \text{if } |C| = 0, \\\\
    \mathrm{AROnto} & \text{otherwise.}
  \end{cases}$$

Entering $a = 0$ into the scoring function yields Score 1 ($\leq 1.41$). Since $Z_{AR}$ rewards attribute richness, a score of 1 correctly penalizes the complete absence of semantic descriptions. Automated pipelines must explicitly implement this guard to catch empty taxonomies and prevent indeterminate-form propagation.

#### Complex representation

$$
  z_{\mathrm{AR}} = \rho \cdot e^{\,i\,\theta_{\mathrm{AR}}},
  \qquad
  a = \rho \cdot \cos\theta_{\mathrm{AR}},
  \quad
  b = \rho \cdot \sin\theta_{\mathrm{AR}}
$$

#### Scaling Function

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct value of $\rho$ before entering the scoring thresholds, obtained by multiplying the OQuaRE boundaries $(2,4,6,8)$, expressed as decimals, by $\cos(45°) = 1/\sqrt{2}$:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $\leq 1.41$ | $(1.41, 2.83]$ | $(2.83, 4.24]$ | $(4.24, 5.66]$ | $> 5.66$ |

#### Classification

*Quality-oriented*. Higher values of $\rho$ indicate greater formal precision: more OWL restriction axioms constrain class membership across the ontology, improving the expressivity and inferential power of the knowledge representation.

#### Phase selection $\theta_{\mathrm{AR}}$

$\mathrm{AROnto}$ is the arithmetic mean of $\{att(C_i)\}$, the restriction count per class, which is non-negative and has no natural upper bound. Applying Rule 1 from Section *Selection of the Phase Component*, the **Coefficient of Variation** captures the orthogonal dimension:

$$
  \theta_{\mathrm{AR}}
    = \arctan\left(\frac{\sigma_{att(C_i)}}{\mu_{att(C_i)}}\right),
$$

where $\sigma_{att(C_i)}$ and $\mu_{att(C_i)}$ are the standard deviation and mean of $\{att(C_i)\}$ over all named classes. Classes with no restrictions contribute $att(C_i) = 0$ and must be included in the computation: their absence of formal constraints is a structural property of the ontology, not missing data, and their exclusion would overestimate the uniformity of constraint coverage.

### Conditions for $\theta_{\mathrm{AR}} = 0$

The phase $\theta_{\mathrm{AR}} = \arctan(\sigma_{att(C_i)}/\mu_{att(C_i)})$, computed over all named classes, equals zero whenever the standard deviation of the attribute counts ($\sigma_{att(C_i)}$) is exactly zero. This implies perfect structural equality, meaning every named class acts as a property domain the exact same number of times. This arises structurally in two situations: (i) the ontology contains exactly one named class, for which the variance is zero by definition; (ii) all named classes share the exact same number of attributes ($att(C_i) = k$ for all $i$). The most practically relevant instance is $\rho = 0$, where no class possesses any attributes ($k = 0$), yielding a degenerate distribution. For values $\rho > 0$, achieving $\theta_{\mathrm{AR}} = 0$ requires every single class in the ontology to be characterized by the exact same number of properties ($k \geq 1$), an artificially uniform configuration that becomes highly improbable in real-world ontologies as the domain grows in size and complexity. Additionally, $\theta_{\mathrm{AR}} = 0$ is assigned by convention in the singular indeterminate case ($|C| = 0$).

#### Interpretation

The magnitude $\rho$ quantifies the raw attribute richness: the mean number of property domains asserted per named class across the ontology. Because $Z_{AR}$ is a *Quality-oriented* metric, higher values are rewarded as they indicate a more comprehensively described conceptual model. The absolute minimum $\rho = 0$ (Score 1) correctly identifies the complete absence of property-based semantic characterization, reflecting an ontology that relies entirely on taxonomic structure. To attain higher quality scores (e.g., Score 5, requiring a scaled value $> 5.66$), the ontology must feature a high density of attribute definitions, extensively utilizing object and datatype properties to enrich the semantic detail of its concepts.

The phase $\theta_{\mathrm{AR}}$ captures the relative heterogeneity of attribute counts across all named classes via the coefficient of variation. A low $\theta_{\mathrm{AR}}$ (approaching the theoretical minimum), generating high *Effective Quality* ($a \approx \rho$), confirms that attribute definitions are uniformly distributed: classes contribute evenly to the mean property count. This means no individual concept acts as an over-burdened "God Class" concentrating the majority of the ontology's properties, the semantic richness is genuinely pervasive and consistent throughout the domain model. Conversely, a high $\theta_{\mathrm{AR}}$ ($\theta_{\mathrm{AR}} \rightarrow \pi/2$), generating high *Structural Noise* ($b \approx \rho$), reveals that the mean attribute richness is artificially inflated by a small set of monolithic classes with massive numbers of properties, while the vast majority of classes remain completely sterile, acting only as structural taxonomic nodes. The ontology exhibits an imbalanced design where specific concepts act as over-centralized data containers. This concentrated richness indicates poor cohesion and uneven semantic granularity, even if the scalar mean $\rho$ appears favourable.

For automated generation and refactoring algorithms, a positive net quality index ($Q_{\mathrm{qual}} = a - b > 0$) confirms that the property definitions are genuinely and uniformly distributed throughout the ontology, requiring no structural intervention. A negative value ($Q_{\mathrm{qual}} < 0$) identifies an unhealthy concentration of attributes, triggering a targeted decomposition protocol (such as Extract Class refactoring) to redistribute properties from monolithic hub classes into more cohesive, granularly defined concepts.

### $Z_{RR}$ -- Relationship Richness

#### Description:

Measures the proportion of non-inheritance relationships, that is, the object and datatype asserted properties, relative to the total relational space of the ontology, quantifying the semantic diversity of the knowledge representation beyond the taxonomic asserted-backbone.

#### Original Formula

$$
\rho = \mathrm{RROnto}
 = \frac{\displaystyle\sum_{i=1}^{|C|} prop(C_i)}
        {\displaystyle\sum_{i=1}^{|C|} (sub(C_i) +  prop(C_i))},
$$

where:

* $C_i$ is the $i^{th}$ named class in the ontology, excluding *owl:Thing*.
* $sub(C_i)$ is the number of direct subclasses of $C_i$.
* $prop(C_i)$ is the number of direct object and datatype properties asserted in the class $C_i$.
* $|C|$ is the total number of named classes, excluding *owl:Thing*.

### Natural domain of $\rho$

The number of asserted properties ($prop(C_i)$) and subclass relationships ($sub(C_i)$) for any named class are non-negative integers. Therefore, the numerator is non-negative ($\sum prop(C_i) \geq 0$). Since the denominator is the sum of the numerator and another non-negative term ($\sum sub(C_i) \geq 0$), the ratio must satisfy $0 \leq \rho \leq 1$ whenever the formula is mathematically defined. The maximum $\rho = 1$ is attained when there are no subclass relationships between named classes ($\sum sub(C_i) = 0$, forming a completely flat taxonomy among named concepts) but properties are asserted, representing a purely property-driven ontology. Conversely, the minimum $\rho = 0$ is attained when no named class asserts any properties ($\sum prop(C_i) = 0$), representing a purely taxonomic structure where all semantic enrichment comes strictly from subclass relations. The natural domain is therefore $\rho \in [0, 1]$.

### Singular and undefined cases ($0/0$ and $n/0$)

When the ontology contains no named classes ($|C| = 0$), or when the existing named classes are entirely disconnected and devoid of properties (meaning they have neither subclasses nor asserted properties, making both $\sum prop(C_i) = 0$ and $\sum sub(C_i) = 0$), the denominator vanishes and the numerator is also zero. This produces the indeterminate form $0/0$. The undefined form $n/0$ with $n > 0$ cannot arise under any circumstance: a strictly positive numerator implies the existence of at least one asserted property, which simultaneously guarantees a strictly positive denominator. By convention, in cases where the structural footprint is completely empty and the denominator evaluates to zero, $\rho$ is assigned the sentinel value $0$ and $\theta_{\mathrm{RR}} = 0$, so that $a = b = 0$:

$$  \rho =
  \begin{cases}
    0               & \text{if } \displaystyle\sum_{i=1}^{|C|} \left(sub(C_i) + prop(C_i)\right) = 0, \\\\
    \mathrm{RROnto} & \text{otherwise.}
  \end{cases}$$

Entering $a = 0$ into the scoring function yields Score 1 ($\leq 0.14$). Since $Z_{RR}$ is a Quality-oriented metric that rewards semantic diversity beyond the taxonomy, a score of 1 correctly penalizes the complete absence of expressive relationships. Automated pipelines must explicitly implement this guard to catch empty taxonomies or entirely sterile conceptual spaces, preventing indeterminate-form propagation.

#### Complex representation

$$
  z_{\mathrm{RR}} = \rho \cdot e^{\,i\,\theta_{\mathrm{RR}}},
  \qquad
  a = \rho \cdot \cos\theta_{\mathrm{RR}},
  \quad
  b = \rho \cdot \sin\theta_{\mathrm{RR}}
$$

#### Scaling Function

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct value of $\rho$ before entering the scoring thresholds, obtained by multiplying the OQuaRE percentage boundaries $(0.2, 0.4, 0.6, 0.8)$, expressed as decimals, by $\cos(45°) = 1/\sqrt{2}$:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $\leq 0.14$ | $(0.14,\,0.28]$ | $(0.28,\,0.42]$ | $(0.42,\,0.57]$ | $> 0.57$ |


#### Classification

**Quality-oriented**. Higher values of $\rho$ indicate that the ontology defines proportionally more non-inheritance relationships relative to its structural skeleton, reflecting a semantically richer and more expressive knowledge representation.

#### Phase selection ($\theta_{\mathrm{RR}}$)

$\mathrm{RROnto}$ is a global ratio bounded in $[0,1]$ that quantifies the overall proportion of non-inheritance relationships relative to the total relational space of the ontology. To capture the structural dispersion of this balance across the domain, we evaluate the distribution of the local relationship richness ratios, defined as $rr_i = prop(C_i) / (sub(C_i) + prop(C_i))$ for each named class (assigning $rr_i = 0$ if a class has neither subclasses nor asserted properties). Since the metric is based on a ratio where the distributional shape and the concentration profile of this balance across classes are diagnostically relevant, Rule 3 from Section*Selection of the Phase Component* applies. The Gini coefficient captures the orthogonal dimension:

$$
  \theta_{\mathrm{RR}} = \frac{\pi}{2}\,G_{\mathrm{rr}},
$$

where $G_{\mathrm{rr}}$ is the Gini coefficient of the local ratios $\{rr_i\}$ computed over all named classes. This approach correctly maps the structural inequality of the semantic-taxonomic balance directly into the $[0, \pi/2]$ phase space. It is particularly informative for this metric, as it robustly measures whether the assertion of properties is evenly distributed throughout the ontology or heavily concentrated in a small subset of classes (e.g., specific hub concepts accumulating all non-taxonomic relationships), without requiring theoretical upper bounds for the variance.

### Conditions for $\theta_{\mathrm{RR}} = 0$

The phase $\theta_{\mathrm{RR}}$, where $G_{\mathrm{rr}}$ is the Gini coefficient of the local relationship richness ratios $\{rr_i\}$ computed over all named classes, equals zero whenever $G_{\mathrm{rr}} = 0$. This implies perfect structural equality, meaning every named class exhibits the exact same local ratio. This arises structurally in two situations: (i) the ontology contains exactly one named class, for which the inequality measure is zero by definition; (ii) all named classes share the exact same proportion of asserted properties relative to their total relational footprint ($rr_i = k$ for all $i$). The most practically relevant instances occur at the extremes: $\rho = 1$, where every class relies purely on properties with no taxonomic links ($rr_i = 1$ everywhere applicable), and $\rho = 0$, where every class is purely taxonomic with no properties ($rr_i = 0$ everywhere). For intermediate values $0 < \rho < 1$, achieving $\theta_{\mathrm{RR}} = 0$ requires all classes to perfectly balance properties and subclasses in the exact same proportion $k$, an artificially uniform configuration that is highly improbable in real-world ontologies. Additionally, $\theta_{\mathrm{RR}} = 0$ is assigned by convention in the singular indeterminate cases.

### Interpretation

The magnitude $\rho$ quantifies the raw relationship richness of the ontology's relational space: the fraction of all relationships that correspond to non-inheritance property assertions as opposed to taxonomic links. Because $Z_{RR}$ is a *Quality-oriented* metric, higher values are rewarded. A value of $\rho \rightarrow 1$ (Score 5) indicates that the ontology is highly expressive and semantically diverse, utilizing a vast array of object and datatype properties rather than relying solely on a taxonomic backbone. Conversely, $\rho = 0$ (Score 1) indicates a purely taxonomic structure lacking any semantic enrichment through properties.

The phase $\theta_{\mathrm{RR}}$ captures the absolute heterogeneity of the per-class relationship ratio $rr_i$ across all classes. A low $\theta_{\mathrm{RR}}$ ($\theta_{\mathrm{RR}} \rightarrow 0$), generating high *Effective Quality* ($a \approx \rho$), confirms that the balance between property usage and taxonomy is consistent throughout the ontology: all classes participate in the semantic enrichment proportionally, reflecting a coherent, uniform modelling approach where non-taxonomic relationships are organically distributed. A high $\theta_{\mathrm{RR}}$ ($\theta_{\mathrm{RR}} \rightarrow \pi/2$), generating high *Structural Noise* ($b \approx \rho$), reveals that the global relationship ratio conceals a highly polarised or concentrated modelling style: a small subset of hub concepts accumulates the vast majority of all property assertions, while the rest of the ontology is essentially a barren taxonomy. This exposes inconsistent authorship or poor cohesion, where some regions are richly modelled while others are neglected. This concentration is invisible to the scalar score, which reports only the aggregate ratio.

For automated generation or refactoring pipelines, a positive net quality index ($Q_{\mathrm{qual}} = a - b > 0$) confirms that the semantic modelling style is uniform and well-distributed, requiring no structural harmonisation. A negative value identifies a problematic concentration of properties and triggers a targeted refactoring protocol to either align the modelling conventions across sparse ontology regions or decompose heavily bloated semantic hub classes into more cohesive, distinct concepts.

### $Z_{CR}$ -- Class Richness

#### Description:

Measures the mean and dispersion of the number of individuals per class, quantifying the degree to which the ontology is populated with concrete instances relative to its conceptual structure.

#### Oringial Formula

$$
\rho = \mathrm{CROnto}
 = \frac{\displaystyle\sum_{i=1}^{|C|} ind(C_i)}
        {|C|},
$$

where:

* $C_i$ is the $i^{th}$ named class in the ontology ($i = 1,\dots,|C|$), excluding *owl:Thing*.
* $ind(C_i)$ is the number of named individuals declared for class $C_i$.
* $|C|$ is the total number of named classes, excluding *owl:Thing*.

### Natural domain of $\rho$

The number of named individuals declared for a class ($ind(C_i)$) is a non-negative integer. Therefore, the numerator is non-negative ($\sum ind(C_i) \geq 0$). Since the denominator evaluates the total number of named classes ($|C|$), the arithmetic mean satisfies $\rho \geq 0$ natively whenever the formula is mathematically defined. The minimum $\rho = 0$ is attained when no individuals are declared for any named class in the ontology ($\sum ind(C_i) = 0$), representing a purely conceptual structure (a TBox completely lacking an ABox). Values $\rho > 0$ indicate the presence of instantiated data, with the metric growing unbounded as classes accumulate a higher average number of individuals. The natural domain is therefore $\rho \in [0, +\infty)$.

### Singular and undefined cases ($0/0$ and $n/0$)

When the ontology contains no named classes beyond *owl:Thing* ($|C| = 0$), the denominator vanishes. Simultaneously, the numerator is exactly zero because there are no classes available to hold individuals, producing the indeterminate form $0/0$. The undefined form $n/0$ with $n > 0$ cannot arise under any circumstance: a strictly positive numerator requires at least one named class to contain instances, which simultaneously guarantees a strictly positive denominator ($|C| \geq 1$). By convention, in the empty singular case where the denominator evaluates to zero, $\rho$ is assigned the sentinel value $0$ and $\theta_{\mathrm{CR}} = 0$, so that $a = b = 0$:

$$  \rho =
  \begin{cases}
    0               & \text{if } |C| = 0, \\\\
    \mathrm{CROnto} & \text{otherwise.}
  \end{cases}$$

Entering $a = 0$ into the scoring function yields Score 1 ($\leq 1.41$). Since $Z_{CR}$ is a quality-oriented metric that rewards dense instantiation, a score of 1 correctly penalizes the complete absence of a populated ABox. Automated pipelines must explicitly implement this guard to catch empty taxonomies and prevent indeterminate-form propagation.

#### Complex representation

$$
  z_{\mathrm{CR}} = \rho \cdot e^{\,i\,\theta_{\mathrm{CR}}},
  \qquad
  a = \rho \cdot \cos\theta_{\mathrm{CR}},
  \quad
  b = \rho \cdot \sin\theta_{\mathrm{CR}}
$$

#### Scaling Function

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct value of $\rho$ before entering the scoring thresholds, obtained by multiplying the OQuaRE boundaries $(2,4,6,8)$, expressed as decimals, by $\cos(45°) = 1/\sqrt{2}$:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $\leq 1.41$ | $(1.41, 2.83]$ | $(2.83, 4.24]$ | $(4.24, 5.66]$ | $> 5.66$ |


#### Classification:

**Quality-oriented**. Higher values of $\rho$ indicate a more densely populated ontology, reflecting greater practical utility for knowledge-based reasoning, data integration, and semantic querying.

#### Phase selection ($\theta_{\mathrm{CR}}$):

$\mathrm{CROnto}$ is the arithmetic mean of the individual count ($ind(C_i)$) per class, which is non-negative and has no natural upper bound. Applying Rule 1 from Section *Selection of the Phase Component*, the **Coefficient of Variation**  captures the orthogonal dimension:

$$
  \theta_{\mathrm{CR}}
    = \arctan\left(\frac{\sigma_{\mathrm{ind(C)}}}{\mu_{\mathrm{ind(C}}}\right),
$$

where $\sigma_{\mathrm{ind(C)}}$ and $\mu_{\mathrm{ind(C)}}$ are the standard deviation
and mean of $\{ind(C_i)\}$ over all named classes. Classes with no individuals
contribute $ind(C_i) = 0$ and must be included: their absence of instances is
a structural property reflecting the population coverage of the ontology, not
missing data.

### Conditions for $\theta_{\mathrm{CR}} = 0$

The phase $\theta_{\mathrm{CR}}$ computed over all named classes, equals zero whenever the standard deviation of the individual counts ($\sigma_{\mathrm{ind(C)}}$) is exactly zero. This implies perfect structural equality, meaning every named class is populated with the exact same number of individuals. This arises structurally in two situations: (i) the ontology contains exactly one named class, for which the variance is zero by definition; (ii) all named classes share the exact same number of instances ($ind(C_i) = k$ for all $i$). The most practically relevant instance is $\rho = 0$, where no class possesses any individuals ($k = 0$), yielding a degenerate distribution. For values $\rho > 0$, achieving $\theta_{\mathrm{CR}} = 0$ requires every single class in the ontology to be instantiated exactly $k \geq 1$ times, an artificially uniform configuration that becomes highly improbable in real-world ontologies where data is naturally uneven. Additionally, $\theta_{\mathrm{CR}} = 0$ is assigned by convention in the singular indeterminate case ($|C| = 0$).

#### Interpretation

The magnitude $\rho$ quantifies the raw class richness: the mean number of named individuals asserted per named class across the ontology. Because $Z_{CR}$ is a *Quality-oriented* metric, higher values are rewarded as they indicate a densely populated ABox, reflecting greater practical utility for knowledge-based reasoning and data retrieval. The absolute minimum $\rho = 0$ (Score 1) correctly identifies the complete absence of instantiation, reflecting an ontology that operates strictly as an unpopulated conceptual schema. To attain higher quality scores (e.g., Score 5, requiring a scaled value $> 5.66$), the ontology must feature a massive volume of concrete data extensively mapped to its conceptual backbone.

The phase $\theta_{\mathrm{CR}}$ captures the relative heterogeneity of instance distributions across all named classes via the coefficient of variation. A low $\theta_{\mathrm{CR}}$ (approaching the theoretical minimum), generating high *Effective Quality* ($a \approx \rho$), confirms that individuals are uniformly distributed: classes contribute evenly to the mean instance count. This means the ABox population organically covers the TBox structure, and the conceptual schema is consistently utilized across the domain. Conversely, a high $\theta_{\mathrm{CR}}$ ($\theta_{\mathrm{CR}} \rightarrow \pi/2$), generating high *Structural Noise* ($b \approx \rho$), reveals that the mean class richness is artificially inflated by a small set of "dumping ground" classes holding massive numbers of individuals, while the vast majority of classes remain completely empty. The ontology exhibits an imbalanced data footprint where specific concepts act as over-centralized data buckets. This concentrated instantiation indicates poor conceptual coverage and heavily skewed data ingestion, even if the scalar mean $\rho$ appears favourable.

For automated generation and refactoring algorithms, a positive net quality index ($Q_{\mathrm{qual}} = a - b > 0$) confirms that the data instances are genuinely and uniformly distributed throughout the schema, requiring no intervention. A negative value ($Q_{\mathrm{qual}} < 0$) identifies an unhealthy concentration of data, triggering a targeted review protocol to either redistribute individuals from bloated hub classes into more specific subclasses, or to prune unpopulated classes from the TBox that provide no practical utility to the active dataset.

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

* $C_i$ is the $i^{th}$ named class in the ontology ($i = 1,\dots,|C|$), excluding *owl:Thing*.
* $ann(C_i)$ is the number of annotation property assertions for the named class $C_i$ (e.g., *rdfs:label*, *rdfs:comment*, *skos:definition*, *skos:altLabel* and *oboInOwl:hasExactSynonym*).
* $|C|$ is the total number of named classes, excluding *owl:Thing*.

### Natural domain of $\rho$

The number of annotation property assertions ($ann(C_i)$) for any named class is a non-negative integer. Therefore, the numerator is non-negative ($\sum ann(C_i) \geq 0$). Since the denominator evaluates the total number of named classes ($|C|$), the arithmetic mean satisfies $\rho \geq 0$ natively whenever the formula is mathematically defined. The minimum $\rho = 0$ is attained when no named class in the ontology has any annotation properties ($\sum ann(C_i) = 0$), representing a conceptual model entirely devoid of human-readable metadata, labels, or documentation. Values $\rho > 0$ indicate the presence of annotations, with the metric growing unbounded as classes accumulate a higher average number of metadata tags. The natural domain is therefore $\rho \in [0, +\infty)$.

### Singular and undefined cases ($0/0$ and $n/0$)

When the ontology contains no named classes beyond *owl:Thing* ($|C| = 0$), the denominator vanishes. Simultaneously, the numerator is exactly zero because there are no classes available to hold annotations, producing the indeterminate form $0/0$. The undefined form $n/0$ with $n > 0$ cannot arise under any circumstance: a strictly positive numerator requires at least one named class to be annotated, which simultaneously guarantees a strictly positive denominator ($|C| \geq 1$). By convention, in the empty singular case where the denominator evaluates to zero, $\rho$ is assigned the sentinel value $0$ and $\theta_{\mathrm{AN}} = 0$, so that $a = b = 0$:

$$  \rho =
  \begin{cases}
    0               & \text{if } |C| = 0, \\\\
    \mathrm{ANOnto} & \text{otherwise.}
  \end{cases}$$

Entering $a = 0$ into the scoring function yields Score 1 ($\leq 1.41$). Since $Z_{AN}$ is a quality-oriented metric that rewards annotation richness, a score of 1 correctly penalizes the complete absence of documentation. Automated pipelines must explicitly implement this guard to catch empty taxonomies and prevent indeterminate-form propagation.

#### Complex representation:

$$
  z_{\mathrm{AN}} = \rho \cdot e^{\,i\,\theta_{\mathrm{AN}}},
  \qquad
  a = \rho \cdot \cos\theta_{\mathrm{AN}},
  \quad
  b = \rho \cdot \sin\theta_{\mathrm{AN}}
$$

#### Scaling Function

The equivalence factor $\rho/\sqrt{2}$ is applied to the direct value of $\rho$ before entering the scoring thresholds, obtained by multiplying the OQuaRE boundaries $(2,4,6,8)$, expressed as decimals, by $\cos(45°) = 1/\sqrt{2}$:

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $\leq 1.41$ | $(1.41, 2.83]$ | $(2.83, 4.24]$ | $(4.24, 5.66]$ | $> 5.66$ |

#### Classification:

**Quality-oriented**. Higher values of $\rho$ indicate richer documentation. More annotation properties per class improve human understandability, facilitate reuse across communities, and support ontology maintenance over time.

#### Phase selection ($\theta_{\mathrm{AN}}$):

$\mathrm{ANOnto}$ is the arithmetic mean of the annotation count ($ann(C_i)$) per class, which is non-negative and has no natural upper bound. Applying Rule 1 from Section *Selection of the Phase Component*, the **Coefficient of Variation** captures the orthogonal dimension:

$$
  \theta_{\mathrm{AN}}
    = \arctan\left(\frac{\sigma_{\mathrm{ann(C)}}}{\mu_{\mathrm{ann(C)}}}\right),
$$

where $\sigma_{\mathrm{ann(C)}}$ and $\mu_{\mathrm{ann(C)}}$ are the standard deviation and mean of $\{ann(C_i)\}$ over all named classes. Classes with no annotations contribute $ann(C_i) = 0$ and must be included: their absence of documentation is a structural property of the ontology that directly affects reusability, and their exclusion would overestimate annotation uniformity by discarding the least-documented classes.

### Conditions for $\theta_{\mathrm{AN}} = 0$

The phase $\theta_{\mathrm{AN}}$ computed over all named classes, equals zero whenever the standard deviation of the annotation counts ($\sigma_{\mathrm{ann(C)}}$) is exactly zero. This implies perfect structural equality, meaning every named class is documented with the exact same number of annotation properties. This arises structurally in two situations: (i) the ontology contains exactly one named class, for which the variance is zero by definition; (ii) all named classes share the exact same number of annotations ($ann(C_i) = k$ for all $i$). The most practically relevant instance is $\rho = 0$, where no class possesses any annotations ($k = 0$), yielding a degenerate distribution. For values $\rho > 0$, achieving $\theta_{\mathrm{AN}} = 0$ requires every single class in the ontology to be annotated exactly $k \geq 1$ times, an artificially uniform configuration that becomes highly improbable in real-world ontologies as different concepts naturally require varying levels of descriptive metadata. Additionally, $\theta_{\mathrm{AN}} = 0$ is assigned by convention in the singular indeterminate case ($|C| = 0$).

#### Interpretation

The magnitude $\rho$ quantifies the raw annotation richness: the mean number of annotation properties asserted per named class across the ontology. Because $Z_{AN}$ is a *Quality-oriented* metric, higher values are rewarded as they indicate a more comprehensively documented conceptual model. The absolute minimum $\rho = 0$ (Score 1) correctly identifies the complete absence of human-readable metadata, reflecting an ontology that lacks definitions, labels, or comments, making it highly opaque for human understanding and reuse. To attain higher quality scores (e.g., Score 5, requiring a scaled value $> 5.66$), the ontology must feature a high density of annotations, extensively utilizing properties like *rdfs:label*, *skos:definition*, and *rdfs:comment* to enrich the comprehensibility of its concepts.

The phase $\theta_{\mathrm{AN}}$ captures the relative heterogeneity of annotation counts across all named classes via the coefficient of variation. A low $\theta_{\mathrm{AN}}$ (approaching the theoretical minimum), generating high *Effective Quality* ($a \approx \rho$), confirms that annotations are uniformly distributed: classes contribute evenly to the mean documentation count. This means the metadata coverage is genuinely pervasive and consistent throughout the ontology, ensuring that all concepts are adequately described. Conversely, a high $\theta_{\mathrm{AN}}$ ($\theta_{\mathrm{AN}} \rightarrow \pi/2$), generating high *Structural Noise* ($b \approx \rho$), reveals that the mean annotation richness is artificially inflated by a small set of heavily documented classes (e.g., top-level concepts with extensive multi-lingual labels and historical notes), while the vast majority of classes remain completely undocumented. The ontology exhibits an imbalanced documentation footprint. This concentrated richness indicates poor maintenance standards and uneven human-readability, even if the scalar mean $\rho$ appears favourable.

For automated generation and refactoring algorithms, a positive net quality index ($Q_{\mathrm{qual}} = a - b > 0$) confirms that the documentation is genuinely and uniformly distributed throughout the ontology, requiring no structural intervention. A negative value ($Q_{\mathrm{qual}} < 0$) identifies an unhealthy concentration of annotations, triggering a targeted review protocol to identify undocumented classes and enforce minimum metadata requirements (such as mandatory *rdfs:label* and *skos:definition* assertions) across the neglected regions of the taxonomy.
