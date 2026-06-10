# Transformation from OQuaRE to z-OQuaRE metrics

## Basic Metrics

![Table of basic elements and their properties](../Images/BasicMetrics.PNG)

## Derived Metadata / Data Metrics

### $Z_{AN}$ -- Annotation Richness

#### Description

Measures the mean and dispersion of the number of annotation properties per class, quantifying the
degree of human-readable documentation and metadata attached to the ontology's
conceptual structure.

#### Original Formula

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

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $\leq 2$ | $(2, 4]$ | $(4, 6]$ | $(6, 8]$ | $> 8$ |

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

### $Z_{CR}$ -- Class Richness

#### Description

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

| Score 1 | Score 2 | Score 3 | Score 4 | Score 5 |
| :-: | :-: | :-: | :-: | :-: |
| $\leq 2$ | $(2, 4]$ | $(4, 6]$ | $(6, 8]$ | $> 8$ |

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
