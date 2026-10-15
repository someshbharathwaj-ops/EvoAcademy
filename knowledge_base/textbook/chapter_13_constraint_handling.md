---
source_id: eiben_smith_2015_ch13
title: "Introduction to Evolutionary Computing - Chapter 13: Constraint Handling"
book_title: "Introduction to Evolutionary Computing"
edition: "Second Edition"
authors:
  - "A.E. Eiben"
  - "J.E. Smith"
publisher_or_journal: "Springer Natural Computing Series"
publication_year: 2015
source_type: "TEXTBOOK"
chapter_number: 13
chapter_title: "Constraint Handling"
page_start: 212
page_end: 222
isbn: "978-3-662-44873-1"
doi: "10.1007/978-3-662-44874-8"
license: "Academic Educational Fair Use"
content_hash: "120895d55f3ff37a35db7b3c53e4d9cfe224a7de17b7c0784c61640aef5af1dc"
tags:
  - "evolutionary-computation"
  - "textbook"
  - "constraint_handling"
---

# Chapter 13: Constraint Handling

<!-- Page 212 -->

## 13.1 Two Main Types of Constraint Handling

Constraint Handling
In this chapter we return to an issue first introduced in Sect. 1.3, namely
that some problems have constraints associated with them. This means that
not all possible combinations of variable values represent valid solutions to
the problem at hand, and we examine how this impacts on the design of an
evolutionary algorithm. This issue has great practical relevance because many
real-world problems are constrained. It is also theoretically challenging, since
many intractable problems (NP-hard, NP-complete, etc.) are constrained. Un-
fortunately, constraint handling is not straightforward in an EA, because the
variation operators (mutation and recombination) are typically ‘blind’ to con-
straints. This means that even if the parents satisfy some constraints, there
is no guarantee their offspring will. This chapter reviews the most commonly
used techniques for constraint handling, identifies a number of common fea-
tures, and provides some guidance for the algorithm designer.
13.1 Two Main Types of Constraint Handling
Before discussing how constraints may be dealt with, we first briefly recap our
classification from Chap. 1. That was based on whether problems contained
two features: constraints on the form that solutions were allowed to take; and
a quality, or fitness function. If we have:
•
neither feature then we do not have a problem;
•
a fitness function but no constraints then we have a Free Optimisation
Problem (FOP);
•
constraints that a candidate solution must meet but no other fitness cri-
teria then we have a Constraint Satisfaction Problem (CSP);
•
both a fitness function and constraints then we have a Constrained Opti-
misation Problem (COP).
Finally, we discussed how, depending on how we frame a problem, we might
have different numbers of possible solutions. In Chap. 1 we illustrated this
© Springer-Verlag Berlin Heidelberg 2015
 
,
A.E. Eiben, J.E. Smith, Introduction to Evolutionary Computing
 
 
 
 
DOI 10.1007/978-3-
-
662 44874-8_
Natural Computing Series,


<!-- Page 213 -->

## 13.2 Approaches to Handling Constraints

using the eight-queens problem, restricting the search space of a CSP to give
a much reduced COP, which is far easier to solve. Here we attempt to broaden
this concept. To that end, various techniques for constraint handling are dis-
cussed in Sect. 13.2. Before going into details, let us distinguish two concep-
tually different possibilities.
•
In the case of indirect constraint handling, constraints are transformed
into optimisation objectives. After the transformation, they effectively dis-
appear, and all we need to care about is optimising the resulting objective
function. This type of constraint handling is done before the EA run.
•
In direct constraint handling, the problem offered to the EA to solve
has constraints (is a COP) that are enforced explicitly during the EA run.
These options are not exclusive: for a given constrained problem (CSP or
COP) some constraints might be treated directly and some others indirectly.
In fact, even when all constraints are treated indirectly, so that our EA
is applied to a FOP, this does not mean that the EA is necessarily ignoring
the constraints. In theory one could fully rely on the general optimisation
power of EAs and try to solve the given FOP without taking note of how the
values of the fitness function f are obtained. It would remain the designer’s
responsibility (and one of the main design guidelines) to ensure that solutions
to the transformed FOP represent solutions to the original CSP or COP.
However, it is also possible to take the origin of f into account, i.e., the fact
that it is constructed from constraints. For example, one can try to make use
of specific constraint-based information within the EA by designing special
mutation or crossover operators that explicitly use heuristics to try to ensure
that offspring satisfy more constraints than the parents.
13.2 Approaches to Handling Constraints
In the discussion so far, we have not considered the nature of the domains
of the variables. In this respect there are two extremes: they are all discrete
or all continuous. Continuous CSPs are rather rare, so by default a CSP is
discrete [433]. For COPs this is not the case as we have discrete COPs (com-
binatorial optimisation problems) and continuous COPs as well. Much of
the evolutionary literature on constraint handling is restricted to one of these
cases, but in fact the ways for handling constraints are practically identical
– at least at the conceptual level. Therefore the following treatment of con-
straint handling methods is general, and we note simply that the presence of
constraints will divide the space of potential solutions S into two or more dis-
joint regions, the feasible region (or regions) F containing those candidate
solutions that satisfy the given constraints, and U, the infeasible region
containing those that do not.
We distinguish between approaches by considering how they modify one or
more facets of the search: the genotype space, the phenotype space S, the


<!-- Page 214 -->

13.2 Approaches to Handling Constraints
mapping from genotype to phenotype, or the fitness function. Building on our
division above, the commonly accepted set of methods used is:
•
Indirect Approaches
1. Penalty functions modify the fitness function. For feasible solutions in
F the objective function values are used, but for those in U an extra
penalty value is applied. Preferably this is designed so that the fitness
is reduced in proportion to the number of constraints violated, or to
the distance from the feasible region.
•
Direct Approaches
1. Specialised representations, together with initialisation, and reproduc-
tion operators reduce the genotype space to ensure all candidate solu-
tions are feasible. The mapping, phenotype space and fitness functions
are left unchanged. The use of permutation representations with spe-
cialised recombination and mutation as described in Sect. 4.5 is an
example of this approach. Although this example is fairly straightfor-
ward, in more complex cases it may be hard to reverse-engineer the
mapping in order to ensure that all of the valid phenotype space is
covered by the new smaller genotype space.
2. Repair mechanisms modify the original mapping. For feasible solutions
in F the mapping is left unchanged, but for those in U an extra stage
is added to turn an infeasible solution into a feasible one, hopefully
close to the infeasible one. Note that this assumes that we can in some
sense evaluate a solution to see if it violates constraints.
3. Decoder functions that replace the original mapping from genotype to
phenotype so that all solutions (i.e., phenotypes) are guaranteed to be
feasible. The genotype space and fitness functions are left unchanged,
and standard evolutionary operators may be applied. Unlike repair
functions, which work on whole solutions, decoder functions typically
take constraints into account as a solution is constructed from partial
components.
In the following sections we briefly discuss the above approaches, focusing
on the facets that have implications for the applications of EAs in general. We
will use as a common example the 0–1 knapsack problem introduced in Sect.
3.4.2. We are given a set of n items, each with an associated value and cost,
v(i), sc(i) : 1 ≤i ≤n. The usual representation is a binary vector x ∈{0, 1}n,
and we seek the vector x∗which maximises the value of the chosen items

i x(i) · v(i) subject to the maximum cost constraint 
i x(i) · c(i) ≤Cmax.
We should note that, in practice, it is common to utilise as much domain-
specific knowledge as possible, in order to reduce the amount of time spent
generating infeasible solutions. As is pointed out in [302], the global opti-
mum of a COP with continuous variables often lies on, or very near to, the
boundary between the feasible and infeasible regions, and promising results
are reported using algorithms that specifically search along that boundary.


<!-- Page 215 -->

However, we concentrate here on the more general case, since the domain
knowledge required to specify such operators may not be present.
For a fuller review of work in this area, the reader is referred to [127, 141,
300, 302]. Furthermore, [90, 298, 301, 361] are especially recommended because
they contain descriptions of problem instance generators for binary CSPs [90],
continuous COPs [298, 301], or a large collection of continuous COP test
landscapes [361], together with detailed experimental results. Reinforcing this
book’s emphasis on the importance of choosing appropriate representations,
[302] reported that for problems in the continuous domain, use of a real-valued
rather than binary representation consistently gave better results.
13.2.1 Penalty Functions
Penalty functions modify the original fitness function f(x) applied to a can-
didate solution x such that f ′(x) = f(x) + P(d(x, F)), where d(x, F)) is a
distance metric of the infeasible point to the feasible region F (this might be
simply a count of the number of constraints violated). The penalty function
P is zero for feasible solutions, and it increases with distance from the feasible
region (for minimisation problems).
For our knapsack problem in Sect. 3.4.2, one simple approach is to calculate
the excess weight e(x) = 
i x(i) · c(i) −Cmax, and then use the penalty
function:
P(x) =
	
if
e(x) ≤0
w · e(x)
if
e(x) > 0.
where the fixed weight w is large enough that feasible solutions are preferred.
It is important to note that this approach assumes that it is possible to
evaluate an infeasible point; although in this example it is, for many others this
is not the case. This discussion is also confined to exterior penalty functions,
where the penalty is only applied to infeasible solutions, rather than interior
penalty functions, which apply penalties to all solutions based on distance
from the constraint boundary in order to encourage exploration of this region.
The conceptual simplicity of penalty function methods means that they are
widely used, and they are especially suited to problems with disjoint feasible
regions, or where the global optimum lies on (or near) the constraint boundary.
However, their successful use depends on a balance between exploration of the
infeasible region and not wasting time, which places a lot of emphasis on the
form of the penalty function and the distance metric.
If the penalty function is too severe, then infeasible points near the con-
straint boundary will be discarded, which may delay, or even prevent, ex-
ploration of this region. Equally, if the penalty function is not sufficient in
magnitude, then solutions in infeasible regions may dominate those in feasible
regions, leading to the algorithm spending too much time in the infeasible
regions and possibly stagnating there. In general, for a system with m con-
straints, the form of the penalty function is a weighted sum


<!-- Page 216 -->

13.2 Approaches to Handling Constraints
P(d(x, F)) =
m

i=1
wi · dκ
i (x)
where κ is a user-defined constant, often taking the value 1 or 2, and as above
the distance metrics di(x) from the point x to the boundary for constraint i
may be a simple binary value according to whether the constraint is satisfied,
or a metric based on cost of repair.
Many different approaches have been proposed, and a good review is given
in [379], where penalty functions are classified as constant, static, dynamic,
or adaptive. This classification closely matches the options discussed in the
example given in Sect. 8.2.2.
Static Penalty Functions
Three methods have commonly been used with static penalty functions,
namely extinctive penalties (where all of the wi are set so high as to pre-
vent the use of infeasible solutions), binary penalties (where the value di is 1
if the constraint is violated, and zero otherwise), and distance-based penalties.
It has been reported that, of these three, the latter give the best results [189],
and the literature contains many examples of this approach. This approach
relies on the ability to specify a distance metric that accurately reflects the
difficulty of repairing the solution, which is obviously problem dependent, and
may also vary from constraint to constraint. The usual approach is to take
the square of the Euclidean distance (i.e., set κ = 2) .
However, the main problem in using static penalty functions remains the
setting of the values of wi. In some situations it may be possible to find these
by experimentation, using repeated runs and incorporating domain-specific
knowledge, but this is a time-consuming process that is not always possible.
Dynamic Penalty Functions
An alternative approach to setting fixed values of wi by hand is to use dynamic
values, which vary as a function of time. A typical approach is that of [237],
in which the static values wi were replaced with a simple function of the form
si(t) = (wit)α, where it was found that for best performance α ∈{1, 2}.
Although this approach is possibly less brittle as a result of not using fixed
(possibly inappropriate) values for wi, the user must still decide on the initial
values.
An alternative, which can be seen as the logical extension of this approach,
is the behavioural memory algorithm of [369]. Here a population is evolved
in a number of stages – the same number as there are constraints. In each
stage i, the fitness function used to evaluate the population is a combination
of the distance function for constraint i with a death penalty for all solu-
tions violating constraints j < i . In the final stage all constraints are active,
and the objective function is used as the fitness function. It should be noted


<!-- Page 217 -->

that different results may be obtained, depending on the order in which the
constraints are dealt with.
Adaptive Penalty Functions
Adaptive penalty functions represent an attempt to remove the danger of
poor performance resulting from an inappropriate choice of values for the
penalty weights wi. An early approach described in [45, 205] was discussed in
Sect. 8.2.2. A second approach is that of [380, 426], in which adaptive scaling
(based on population statistics of the best feasible and infeasible raw fitnesses
yet discovered) is coupled with the distance metrics for each constraint based
on the notion of “near feasible thresholds”. These latter are scaling factors for
each distance metric, which can vary with time.
The Stepwise Adaptation of Weights (SAW) algorithm of [149, 150, 151] can
be seen as a population-level adaptation of the search space. In this method
the weights wi are adapted according to a simple heuristic: if the best in-
dividual in the current population violates constraint i, then this constraint
must be hard and its weight should be increased. In contrast to the adap-
tive mechanisms above, the updating function is much simpler. In this case
a fixed penalty increment Δw is added to the penalty values for each of the
constraints violated in the best individual of the generation at which the up-
dating takes place. This algorithm was able to adapt weight values that were
independent of the EA operators and the initial weight values, suggesting that
this is a robust technique.
13.2.2 Repair Functions
The use of repair algorithms for solving COPs with EAs can be seen as a
special case of adding local search to the EA. In this case the aim of the local
search is to reduce (or remove) the constraint violation, rather than to simply
improve the value of the fitness function, as is usually the case.
The use of local search has been intensively researched, with attention fo-
cusing on the benefits of so-called Baldwinian versus Lamarckian learning
(Sect. 10.2.1). In either case, the repair algorithm works by taking an infea-
sible point and generating a feasible solution based on it. In the Baldwinian
case, the fitness of the repaired solution is allocated to the infeasible point,
which is kept, whereas with Lamarckian learning, the infeasible solution is
overwritten with the new feasible point. Although the Baldwin vs. Lamarck
debate has not been settled within unconstrained learning, many COP al-
gorithms reach a compromise by introducing some stochasticity, for example
Michalewicz’s GENOCOP algorithm uses the repaired solution around 15%
of the time [299].
For our knapsack example, a simple repair method is to change some of
the gene values in x from 1 to 0. Although this sounds simple, this example
raises some interesting questions. One of these is the replacement question


<!-- Page 218 -->

13.2 Approaches to Handling Constraints
just discussed; the second is whether the genes should be selected for altering
in a predetermined order, or at random. In [295] it was reported that using a
greedy deterministic repair algorithm gave the best results, and certainly the
use of a nondeterministic repair algorithm will add noise to the evaluation of
every individual, since the same potential solution may yield different fitnesses
on separate evaluations. However, it has been found by some authors [398] that
the addition of noise can assist the GA in avoiding premature convergence. In
practice it is likely that the best method is not only dependent on the problem
instance, but on the size of the population and the selection pressure.
Although the knapsack example is fairly simple, in general defining a repair
function may be as complex as solving the problem itself. One algorithm that
eases this problem (and incidentally uses stochastic repair), is Michalewicz’s
GENOCOP III algorithm for optimisation in continuous domains [299]. This
works by maintaining two populations, one Ps of so-called search points and
one Pr of ‘reference points’, with all of the latter being feasible. Points in Pr
and feasible points from Ps are evaluated directly. When an infeasible point
is generated in Ps it is repaired by picking a point in Pr and drawing a line
segment from it to the infeasible point. This is then sampled until a repaired
feasible point is found. If the new point is superior to that used from Pr, the
new point replaces it. With a small probability (which represents the balance
between Lamarckian and Baldwinian search) the new point replaces the in-
feasible point in Ps. It is worth noting that although two different methods
are available for selecting the reference point used in the repair, both are
stochastic, so the evaluation is necessarily noisy.
13.2.3 Restricting Search to the Feasible Region
In many COP applications it may be possible to construct a representation
and operators so that the search is confined to the feasible region of the
search space. In constructing such an algorithm, care must be taken in order
to ensure that all of the feasible region is capable of being represented. It is
equally desirable that any feasible solution can be reached from any other by
(possibly repeated) applications of the mutation operator. The classic example
of this is permutation problems. In Sect. 3.4.1 we showed an illustration for
the eight-queens problem, and in Sects. 4.5.1 and 4.5.2 we described a number
of variation operators that deliver feasible offspring from feasible parents.
For our knapsack problem, we could imagine the following operators. A
randomised initialisation operator might construct solutions by starting with
an empty set x(i) = 0, ∀i and randomly picking elements i to flip the gene
value from to 1 until adding the next value chosen would violate the cost
constraint. This would give an initial population where the excess cost e(x)
was negative for each member. For recombination, we could apply a slightly
modified one-point crossover. For any given pair of parents, first we generate
a random permutation of the values {1, , . . . , n−1} in which to consider the
potential crossover points. In that order we consider the pairs of offspring


<!-- Page 219 -->

created, accepting the first pair that is feasible. For mutation we apply bitwise
mutation, accepting any move that changes a gene from 1 to 0, but only those
from 0 to 1 that do not created excess cost. Again we might choose to do this
in a random order to remove bias towards selecting items at the start of our
representation.
It should be noted that this approach to solving COP, although attractive,
is not suitable for all types of constraints. In many cases it is difficult to find
an existing or design a new operator that guarantees that the offspring are
feasible. Although one possible option is simply to discard any infeasible points
and reapply the operator until a feasible solution is generated, the process of
checking that a solution is feasible may be so time consuming as to render
this approach unsuitable. However, there remains a large class of problems
where this approach is valid and with suitable choice of operators can be very
successfully applied.
13.2.4 Decoder Functions
Decoder functions are a class of mappings from the genotype space S′ to the
feasible regions F of the solution space S that have the following properties:
•
Every z ∈S′ must map to a single solution s ∈F.
•
Every solution s ∈F must have at least one representation s′ ∈S′.
•
Every s ∈F must have the same number of representations in S′ (this
need not be 1).
Such decoder functions provide a relatively simple way of using EAs for
this type of problem, but they are not without drawbacks. These are centred
around the fact that decoder functions generally introduce a lot of redundancy
into the original genotype space. This arises when the new mapping is many-
to-one, meaning that a number of potentially radically different genotypes
may be mapped onto the same phenotype, and only a subset of the phenotype
space can be reached.
Considering the knapsack example, a simple approach would leave the geno-
type, initialisation and variation operators unchanged. When constructing a
solution, the decoder function could start at the left hand end of the string
and interpret a 1 as take this item if possible ... If the cost limit is reached
after considering, say, j of the n genes, then it is irrelevant what values the
rest take, and so 2n−j strings all map onto the same solution.
In a few cases it may be possible to devise a decoder function that permits
the use of relatively standard representation and operators while preserving
a one-to-one mapping between genotype and phenotype. One such example
is the decoder for the TSP problem proposed by Grefenstette, which is well
described by Michalewicz in [297]. In this case a simple integer representation
was used with each gene ai ∈{1, . . . , n+1−i}. This representation permits
the use of common crossover operators and a bitwise mutation operator that
randomly resets a gene value to one of its permitted allele values. The outcome


<!-- Page 220 -->

## 13.3 Example Application: Graph Three-Colouring

13.3 Example Application: Graph Three-Colouring
of both of these operators is guaranteed to be valid. The decoder function
works by considering an ordered list of cities, ABCDE, and using the genotype
to index into this.
For example, with a genotype ⟨4, 2, 3, 1, 1⟩the first city in the constructed
tour is the fourth item in the list, i.e., D. This city is then removed from the list
and the second gene is considered, which in this case points to B. This process
is continued until a complete tour is constructed: ⟨4, 2, 3, 1, 1⟩→DBEAC.
Although the one-to-one mapping means that there is no redundancy in
the genotype space, and it permits the use of straightforward crossover and
mutation operators, the complexity of the mapping function means that a
small mutation can have a large effect, e.g., ⟨3, 2, 3, 1, 1⟩→CBDAE. Equally,
it can be easily shown that recombination operators no longer respect and
propagate all features common to both solutions. Thus if the two solutions
⟨1, 1, 1, 1, 1⟩→ABCDE and ⟨5, 1, 2, 3, 1⟩→EACDB, which share the
common feature that C occurs in the third position and D in the fourth
undergo 1-point crossover between the third and fourth loci, the solution
⟨5, 1, 2, 1, 1⟩→EACBD is obtained, which does not possess this feature.
If the crossover occurs in other positions, the edge CD may be preserved, but
in a different position in the cycle.
In both of the examples given, the complexity of the genotype–phenotype
mapping makes it very difficult to ensure locality and makes the fitness land-
scape associated with the search space highly complex, since the potential
effects in fitness of changes at the left-hand end of the string are much bigger
than those at the right-hand end [196]. Equally, it can become very difficult
to specify exactly the common features the recombination operators are sup-
posed to be preserving.
13.3 Example Application: Graph Three-Colouring
We illustrate the approaches outlined above via the description of two different
ways of solving a well-known CSP problem, graph three-colouring. This is an
abstract version of colouring a political map so that no two adjacent areas
(counties, states, countries) have the same colour. We are given a graph G =
{v, e} with n = |v| vertices and m = |e| edges connecting some pairs of the
vertices. The task is to find, if possible, an assignment of one of three colours to
each vertex so that there are no edges in the graph connecting same-coloured
vertices.
Indirect Approach
We begin by illustrating an indirect approach, transforming the problem from
a CSP to a FOP by means of penalty functions. The most straightforward
representation is using ternary strings of length n = |v|, where each variable
stands for one node, and the integers 1, 2, and 3 denote the three colours.


<!-- Page 221 -->

Using this standard GA representation has the advantage that all standard
variation operators are immediately applicable. We now define two objective
functions (penalty functions) that measure the amount of ‘incorrectness’ of a
chromosome. The first function is based on the number of ’incorrect edges’
that connect two nodes with the same colour, while the second relies on count-
ing the ‘incorrect nodes’ that have a neighbour with the same colour. For a
formal description let us denote the constraints belonging to the edges as ci
(i = {1, . . . , m}), and let Ci be the set of constraints involving variable vi
(edges connecting to node i). Then the penalties belonging to the two options
described above can be expressed as follows:
f1( ̄s) =
m

i=1
wi × χ( ̄s, ci),
where χ( ̄s, ci) =
if  ̄s violates ci,
otherwise.
Respectively,
f2( ̄s) =
n

i=1
wi × χ( ̄s, Ci),
where χ( ̄s, Ci) =
	
if  ̄s violates at least one c ∈Ci,
otherwise.
Note that both functions are correct transformations of the constraints in
the sense that for each  ̄s ∈S we have that φ( ̄s) = true if and only if fi( ̄s) = 0
(i = 1, 2). The motivation to use weighted sums in this example, and in
general, is that they provide the possibility of emphazising certain constraints
(variables) by giving them a higher weight. This can be beneficial if some
constraints are more important or known to be harder to satisfy. Assigning
them a higher weight gives a higher reward to a chromosome, hence the EA
naturally focuses on these. Setting the weights can be done manually by the
user, but can also be done by the EA itself on-the-fly as in the stepwise
adaptation of weights (SAW) mechanism [151].
Now the EA for the graph three-colouring problem can be composed from
standard components. For instance, we can apply a steady-state GA with
population size 100, binary tournament selection and worst fitness deletion,
using random resetting mutation with pm = 1/n and uniform crossover with
pc = 0.8. Notice that this EA really ignores constraints; it only tries to min-
imise the given objective function (penalty function).
Direct Approach
For this problem, two of the direct approaches would be extremely difficult, if
not impossible, to implement. Specifying either an initialisation operator, or
a repair function, to create valid solutions would effectively mean solving the


<!-- Page 222 -->

13.3 Example Application: Graph Three-Colouring
problem, and since it is thought to be NP-complete it is unlikely that there is
a polynomial time algorithm that could accomplish either of these.
However, we now present another EA for this problem, illustrating how
constraints can be handled by a decoder. The main idea is to use permu-
tations of the nodes as chromosomes. The phenotype (colouring) belong-
ing to a genotype (permutation) is determined by a procedure that assigns
colours to nodes in the order they occur in the given permutation, trying the
colours in increasing order (1,2,3), and leaving the node uncoloured if all three
colours would lead to a constraint violation. Formally, we shift from the search
space of all colourings S = {1, 2, 3}n to the space of all n-long permutations
S′ = { ̄s ∈{1, . . . , n}n | si ̸= sj i, j = 1, . . . , n}, and the colouring procedure
(the decoder) is the mapping from S′ to S. At first glance this might not seem
like a good idea as we still have constraints in the transformed problem – those
that define the property of being a permutation in the definition of S′ above.
However, we know from Sect. 4.5 that working in a permutation space is easy,
as there are many suitable variation operators keeping the search in this space.
In other words, we have various operators preserving the constraints defining
this space.
An appropriate objective function for this representation can simply be
defined as the number (weighted sum) of nodes that remain uncoloured after
decoding. This function also has the property that an optimal value (0) implies
that all constraints are satisfied, i.e., all nodes are coloured correctly. The rest
of the EA can again use off-the-shelf components: a steady-state GA with
population size 100, binary tournament selection and worst fitness deletion,
using swap mutation with pm = 1/n and order crossover with pc = 0.8.
Looking at this solution at a conceptual level we can note that there are two
constraint-handling issues. Primary constraint-handling concerns handling the
constraints of the original problem, the graph three-colouring CSP. This is
done by the mapping approach via a decoder. However, the transformed search
space S′ in which the EA has to work is not free, rather it is restricted by
the constraints defining permutations. This constitutes the secondary con-
straint handling issue that is solved by a (direct) preserving approach using
appropriate variation operators.
For exercises and recommended reading for this chapter, please visit
www.evolutionarycomputation.org.
