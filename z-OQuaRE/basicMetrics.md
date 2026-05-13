# Basic Metrics

Description of the elements and their measured properties that make up the basic metrics

## owl:Thing Class ($C^{thing}$)

owl:Thing class

1. $|C^{thing}|$
   1. Total number of named classes in the ontology plus owl:Thing

## Named class ($C_i$)

$i^{th}$ named class in the ontology

### Properties

1. $|C|$
   1. Total number of named classes in the ontology (no owl:Thing)
2. $sub(C_i)$
   1. Number of direct subclasses of the named class $C_i$
3. $sup(C_i)$
   1. Number of direct superclasses of the named class $C_i$
4. $pro(C_i)$
   1. Number of direct object and datatype properties asserted in the named class $C_i$
5. $att(C_i)$
   1. Number of times named class $C_i$ appears as a domain, either explicit or inferred, of an object or datatype property
6. $ind(C_i)$
   1. Number of named individuals declared for named class $C_i$
7. $ann(C_i)$
   1. Number of annotation properties assertions for named class $C_i$
8. $|C| < |C^{thing}|$
   1. The set of named classes is a proper subset of the set of thing classes

## Multi-heritance Named Class ($C^{DP}_i$)

$i^{th}$ named class with more of one superclass in the ontology

### Properties

1. $|C^{DP}|$
   1. Total number of named classes with more of one superclass in the ontology
2. $sup(C^{DP}_i)$
   1. Number of direct superclasses of the named class $C^{DP}_i$
3. $|C^{DP}| \leq |C|$
   1. The set of multi-inheritance classes is a subset of the set of named classes

## Root Named Class ($C^{root}_i$)

$i^{th}$ named class that is direct subclass of the *owl:Thing* class in the ontology

### Properties

1. $|C^{root}|$
   1. Total number of named classes that are direct subclasses of the *owl:Thing* class in the ontology
2. $sup(C^{root}_i)$
   1. Number of direct superclasses of the named class $C^{root}_i
3. $|C^{root}| \leq |C|$
   1. The set of root named classes is a subset of the set of named classes


## Leaf Named Class ({$C^{leaf}_i$)

$i^{th}$ named leaf class in the ontology

### Properties

1. $|C^{leaf}|$
   1. Total number of named leaf classes in the ontology
2. $max\_path(C^{leaf}_i)$
   1. Number of edges of the longest path from the $C^{leaf}_i$ to *owl:Thing*
3. $sup(C^{leaf}_i)$
   1. Number of direct superclasses of the named class $C^{leaf}_i$
4. $|C^{leaf}| \leq |C|$
   1. The set of leaf named classes is a subset of the set of named classes

## Path ($path_j(C^{leaf}_i)$)

$j^{th}$ path from the $i^{th}$ leaf class to *owl:Thing*

### Properties

1. $length(path_j(C^{leaf}_i))$
   1. Number of edges for the $path_j$ of the leaf $C^{leaf}_i$