---
source_id: eiben_smith_2015_ch10
title: "Introduction to Evolutionary Computing - Chapter 10: Hybridisation with Other Techniques: Memetic Algorithms"
book_title: "Introduction to Evolutionary Computing"
edition: "Second Edition"
authors:
  - "A.E. Eiben"
  - "J.E. Smith"
publisher_or_journal: "Springer Natural Computing Series"
publication_year: 2015
source_type: "TEXTBOOK"
chapter_number: 10
chapter_title: "Hybridisation with Other Techniques: Memetic Algorithms"
page_start: 177
page_end: 193
isbn: "978-3-662-44873-1"
doi: "10.1007/978-3-662-44874-8"
license: "Academic Educational Fair Use"
content_hash: "accc6cd49eb10474c7cc23900c90e0dc513c902227c0a83666c5e1140bc85895"
tags:
  - "evolutionary-computation"
  - "textbook"
  - "hybridisation_with_other_techniques_memetic_algorithms"
---

# Chapter 10: Hybridisation with Other Techniques: Memetic Algorithms

<!-- Page 177 -->

## 10.1 Motivation for Hybridising EAs

Hybridisation with Other Techniques: Memetic
Algorithms
In the preceding chapters we described the main varieties of evolutionary
algorithms and described various examples of how they might be suitably
implemented for different applications. In this chapter we turn our attention
to systems in which, rather than existing as stand-alone algorithms, EA-based
approaches are either incorporated within larger systems, or alternatively have
other methods or data structures incorporated within them. This category of
algorithms is very successful in practice and forms a rapidly growing research
area with great potential. This area and the algorithms that form its subject
of study are named memetic algorithms (MA). In this chapter we explain
the rationale behind MAs, outline a number of possibilities for combining
EAs with other techniques, and give some guidelines for designing successful
hybrid algorithms.
10.1 Motivation for Hybridising EAs
There are a number of factors that motivate the hybridization of evolutionary
algorithms with other techniques. In the following we discuss some of the most
salient of these. Many complex problems can be decomposed into a number of
parts, for some of which exact methods, or very good heuristics, may already
be available. In these cases it makes sense to use a combination of the most
appropriate methods for different subproblems.
Overall, successful and efficient general problem solvers do not exist. The
rapidly growing body of empirical evidence and some theoretical results, like
the No Free Lunch theorem (NFL),1 strongly support this view. From an EC
perspective this implies that EAs do not exhibit the performance as suggested
in the 1980s, cf. Fig. 3.8 in Sect. 3.5. An alternative view on this issue is
1 The NFL is treated in detail in Chap. 16, including a discussion about what it
really says. For the present we interpret it as stating that all stochastic algorithms
have the same performance when averaged over all discrete problems.
© Springer-Verlag Berlin Heidelberg 2015
 
,
A.E. Eiben, J.E. Smith, Introduction to Evolutionary Computing
 
 
 
 
DOI 10.1007/978-3-
-
662 44874-8_
Natural Computing Series,


<!-- Page 178 -->

given in Fig. 10.1. The figure considers the possibility that we could combine
problem-specific heuristics and an EA into a hybrid algorithm. Furthermore,
it is assumed that the amount of problem-specific knowledge is variable and
can be adjusted. Depending on the amount of problem-specific knowledge in
the hybrid algorithm, the global performance curve will gradually change from
roughly flat (pure EA) to a narrow peak (problem-specific method).
Fig. 10.1. 1990s view of EA performance after Michalewicz [295]
In practice we frequently apply an evolutionary algorithm to a problem
where there is a considerable amount of hard-won user experience and knowl-
edge available. In such cases performance benefits can often arise from utilis-
ing this information in the form of specialist operators and/or good solutions,
provided that care is taken not to bias the search too much away from the
generation of novel solutions. In these cases it is commonly experienced that
the combination of an evolutionary and a heuristic method – a hybdrid EA
– performs better than either of its ‘parent’ algorithms alone. Note, that in
this sense, Figure 10.1 is misleading as it does not indicate this effect.
There is a body of opinion that while EAs are very good at rapidly iden-
tifying good areas of the search space (exploration), they are less good at
the ‘endgame’ of fine-tuning solutions (exploitation), partly as a result of the
stochastic nature of the variation operators. To illustrate this point, as anyone
who has implemented a GA to solve the One-Max problem2 knows, the al-
gorithm is quick to reach near-optimal solutions, but the process of mutation
finding the last few bits to change can be slow, since the choice of which genes
are mutated is random. A more efficient method might be to incorporate a
more systematic search of the vicinity of good solutions by adding a local
search improvement step to the evolutionary cycle (in this case, a bit-flipping
hill-climber).
A final concept, which is often used as a motivation by researchers in this
field, is Dawkins’ idea of memes [100]. These can be viewed as units of cultural
2 A binary coded maximisation problem, where the fitness is simply the count of
the number of genes set to 1.


<!-- Page 179 -->

10.1 Motivation for Hybridising EAs
transmission, in the same way that genes are the units of biological transmis-
sion. They are selected for replication according to their perceived utility or
popularity, and then copied and transmitted via interperson communication.
Examples of memes are tunes, ideas, catch-phrases, clothes fashions,
ways of making pots or of building arches. Just as genes propagate
themselves in the gene pool by leaping from body to body via sperm
or eggs, so memes propagate themselves in the meme pool by leaping
from brain to brain via a process which, in the broad sense, can be
called imitation [100, pg. 192].
Since the idea of memes was first proposed by Dawkins, it has been extended
by other authors (e.g., [57, 70]). From the point of view of the study of adaptive
systems and optimisation techniques, it is the idea of memes as agents that can
transform a candidate solution that is of direct interest. We can consider the
addition of a learning phase to the evolutionary cycle as a form of meme–gene
interaction, whereby the problem representation (genotype) is now considered
to be ‘plastic’, and the influence of the learning mechanism (meme) can be
thought of as a developmental process.
In the years since 2000 there has been an increasing amount of attention
paid to the concept that, rather than acting as fixed learning strategies, memes
themselves could be subjected to selection and adaptation according to their
perceived usefulness, giving rise to the field that has become known as Adap-
tive Memetic Algorithms [264, 326, 328]. Section 10.4 describes this progres-
sion in more detail.
Extending this perspective beyond local search-evolutionary hybrids, Ong
et al. consider Memetic Computation as a more general paradigm which uses
“the notion of meme(s) as units of information encoded in computational
representations for the purposes of problem solving”, cf. [327]. In their more
general view memes might be represented as “decision trees, artificial neu-
ral networks, fuzzy system, graphs etc.” , and are not necessarily coupled to
any evolutionary components at all, requiring simply a method for credit as-
signment. This enticing view offers the promise of memes capturing useful
structural and behavioural patterns which can be carried between instances
of the same problem, as is being explored in, for example, [431].
As this short selection of motivating considerations suggests, there are a
number of diverse reasons why the hybridisation of evolutionary algorithms
with other techniques is of interest to both the researcher and the practi-
tioner. The use of other techniques and knowledge to augment the EA has
been given various names in research papers such as: hybrid GAs, Baldwinian
EAs, Lamarckian EAs, genetic local search algorithms, and others. Moscato
[308] coined the name memetic algorithm (MA) to cover a wide range of
techniques where evolutionary search is augmented by the addition of one or
more phases of local search, or by the use of problem-specific information. The
field is now sufficiently mature and distinct to have its own journal, annual
workshop, and special issues of major journals dedicated to it.


<!-- Page 180 -->

## 10.2 A Brief Introduction to Local Search

10.2 A Brief Introduction to Local Search
In Section 3.7 we briefly described local search as an iterative process of
examining the set of points in the neighbourhood of the current solution, and
replacing it with a better neighbour if one exists. In this section we give a
brief introduction to local search in the context of memetic algorithms. For
more information there are a number of books on optimisation that cover local
search in more detail, such as [3]. A local search algorithm can be illustrated
by the pseudocode given in Fig. 10.2.
BEGIN
/* given a starting solution i and a neighbourhood function n */
set best = i;
set iterations = 0;
REPEAT UNTIL ( depth condition is satisfied ) DO
set count = 0;
REPEAT UNTIL ( pivot rule is satisfied ) DO
generate the next neighbour j ∈n(i);
set count = count + 1;
IF (f(j) is better than f(best)) THEN
set best = j;
FI
OD
set i = best;
set iterations = iterations + 1;
OD
END
Fig. 10.2. Pseudocode of a local search algorithm
There are three principal components that affect the workings of this local
search algorithm.
The first is the choice of pivot rule, which can be steepest ascent or
greedy ascent (also known as first ascent). In the former, the condition for
terminating the inner loop is that the entire neighbourhood n(i) has been
searched, i.e., count =| n(i) |; whereas in the latter the termination condition
is ((count =| n(i) |) or (best ̸= i)), i.e., it stops as soon as an improvement
is found. In practice it is sometimes necessary to only consider a randomly
drawn sample of size N <<| n(i) | if the neighbourhood is too large to search.
The second component is the depth of the local search, i.e., the termination
condition for the outer loop. This lies in the continuum between only one
improving step being applied (iterations = 1) to the search continuing to
local optimality: ((count =| n(i) |) and (best = i)). Considerable attention


<!-- Page 181 -->

10.2 A Brief Introduction to Local Search
has been paid to studying the effect of changing this parameter within MAs
[211], and it can be shown to have an effect on the performance of the local
search algorithm, both in terms of time taken, and in the quality of solution
found.
The third, and most important, factor that affects the behaviour of the
local search is the choice of neighbourhood generating function. In practice
n(i) is often defined in a operational way, that is, as a set of points that
can be reached by the application of some move operator to the point i. An
equivalent representation is as a graph G = (v, e), where the set of vertices
v are the points in the search space, and the edges relate to applications of
the move operator i.e., eij ∈G
⇐⇒
j ∈n(i). The provision of a scalar
fitness value f defined over the search space means that we can consider the
graphs defined by different move operators as fitness landscapes [238]. Merz
and Freisleben [293] present a number of statistical measures that can be used
to characterise fitness landscapes, and that have been proposed by various
authors as potential measures of problem difficulty. Merz and Freisleben show
that the choice of move operator can have a dramatic effect on the efficiency
and effectiveness of the local search, and hence of the resultant MA.
In some cases, domain-specific information may be used to guide the choice
of neighbourhood structure within the local search algorithms. However, it
has recently been shown that the optimal choice of operators can be not only
instance specific within a class of problems [293, pp. 254–258], but also depen-
dent on the state of the evolutionary search [264]. This result is not surprising
when we consider that points that are locally optimal with respect to one
neighbourhood structure may not be locally optimal with respect to another,
unless of course they are globally optimal. Thus if a set of points has con-
verged to the state where all are locally optimal with respect to the current
neighbourhood operator, then changing the neighbourhood operator may pro-
vide a means of progression, in addition to recombination and mutation. This
observation has also been applied in other fields of optimisation and forms the
heart of methods such as the variable neighbourhood search algorithm [208]
and Hyperheuristics [89, 246, 72, 71].
10.2.1 Lamarckianism and the Baldwin Effect
The framework of the local search algorithm outlined above works on the
assumption that the current incumbent solution is always replaced by the
fitter neighbour when found. Within a memetic algorithm, we can consider the
local search stage to occur as an improvement or developmental learning phase
within the evolutionary cycle, and (taking our cue from biology) we should
consider whether the changes made to the individual (acquired traits) should
be kept in the genotype, or whether the resulting improved fitness should be
awarded to the original (pre-local search) member of the population.
The issue of whether acquired traits could be inherited by an individual’s
offspring was a major issue in the nineteenth century, with Lamarck arguing in


<!-- Page 182 -->

## 10.3 Structure of a Memetic Algorithm

favour. By contrast, the Baldwin effect [34] suggests a mechanism whereby
evolutionary progress can be guided towards favourable adaptation without
the changes in individuals’ fitness arising from learning or development be-
ing reflected in changed genetic characteristics. Modern theories of genetics
strongly favour the latter viewpoint. Pragmatically, we saw in Sect. 2.3.2 that
the mapping from DNA to protein is highly complex and nonlinear, let alone
the complexity of the developmental process by which the mature phenotype
is created. In the light of this, it is hardly credible to believe that a process of
reverse engineering could go on, coding the effects of phenotypically acquired
traits back into the genotype.
Luckily, working within the medium of computer algorithms we are not re-
stricted by these biological constraints, and so in practice both schemes are
usually possible to implement within a memetic algorithm. In general, MAs
are referred to as Lamarckian if the result of the local search stage replaces
the individual in the population, and Baldwinian if the original member is
kept, but has as its fitness the value belonging to the outcome of the local
search process. In a classic early study, Hinton and Nowlan [215] showed that
the Baldwin effect could be used to improve the evolution of artificial neural
networks, and a number of researchers have studied the relative benefits of
Baldwinian versus Lamarckian algorithms [224, 287, 435, 458, 459]. In prac-
tice, most recent work has tended to use either a pure Lamarckian approach,
or a probabilistic combination of the two approaches, such that the improved
fitness is always used, and the improved individual replaces the original with
a given probability.
10.3 Structure of a Memetic Algorithm
There are a number of ways in which an EA can be used in conjunction with
other operators and/or domain-specific knowledge as illustrated by Fig 10.3.
A full taxonomy of possibilities can be found in [265].
10.3.1 Heuristic or Intelligent Initialisation
The most obvious way in which existing knowledge about the structure of
a problem or potential solutions can be incorporated into an EA is in the
initialisation phase. In our discussion of this issue in Sect. 3.5 we gave reasons
why this might not be worth the effort in general, cf. Fig. 3.6. However,
starting the EA by using existing solutions can offer interesting benefits:
1. It is possible to avoid reinventing the wheel by using existing solutions.
Preventing waste of computational efforts can yield increased efficiency
(speed).
2. A nonrandom initial population can direct the search into particular re-
gions of the search space that contain good solutions. Biasing the search
can result in increased effectivity (quality of end solution).


<!-- Page 183 -->

10.3 Structure of a Memetic Algorithm
'%,"&
)().&",('
 ",'$)((&
!#+)*%'$
!#+)*%'$
",'$
!#+)
!#+)
#).)'610
314418)3
"75%610
#
#
 019041.76104
104537'68),)73-46'4
#).)'68)-0-6%.-4%610
!1'%.4)%3',
$4)1*231&.)/42)'-+'
-0*13/%610-012)3%513
!1'%.4)%3',
!1'%.4)%3',
$4)1*231&.)/42)'-+'
-0*13/%610-012)3%513
"1(-+)(4).)'610
12)3%513
Fig. 10.3. Possible places to incorporate knowledge or other operators within the
evolutionary cycle
3. All in all, a given total amount of computational effort divided over heuris-
tic initialisation and evolutionary search might deliver better results than
spending it all on ‘pure’ evolutionary search, or an equivalent multistart
heuristic.
There are a number of possible ways in which the initialisation function can
be changed from simple random creation, such as:
•
Seeding the population with one or more previously known good solu-
tions arising from other techniques. These techniques span the range from
human trial and error to the use of highly specialised greedy construc-
tive heuristics using instance-specific information. Examples of the lat-
ter include nearest-neighbour heuristics for TSP-like problems, ‘schedule
hardest first’ for scheduling and planning problems, and a wealth of other
techniques for different problems, which can be found in the operations
research literature.
•
In selective initialisation a large number of random solutions are cre-
ated and then the initial population is selected from these. Bramlette [66]
suggests that this should be done as a series of N k-way tournaments rather
than by selecting the best N from k · N solutions. Other alternatives in-


<!-- Page 184 -->

clude selecting a set based not only on fitness but also on diversity so as
to maximise the coverage of the search space.
•
Performing a local search starting from each member of the initial pop-
ulation, so that the initial population consists of a set of points that are
locally optimal with respect to some move operator.
•
Using one or more of the above methods to identify one (or possibly more)
good solutions, and then cloning them and applying mutation at a high
rate (mass mutation) to produce a number of individuals in the vicinity
of the start point.
All of these methods have been tried and have exhibited performance gains
for certain problems. However, the important issue of providing the EA with
sufficient diversity for evolution to occur must also be considered. In [421]
Surry and Radcliffe examined the effect of varying the proportion of the ini-
tial population of a GA that was derived from known good solutions. They
concluded that the use of a small proportion of derived solutions in the initial
population aided genetic search, and as the proportion was increased, the av-
erage performance improved. However, the best performance came about from
a more random initial population. In other words, as the proportion of solu-
tions derived from heuristics used increased, so did the mean performance,
but the variance in performance decreased. This meant that there were fewer
really bad runs, but also fewer really good runs. For a certain type of problems
(in particular, design problems as discussed in Chap. 9) this is an undesirable
property.
10.3.2 Hybridisation Within Variation Operators: Intelligent
Crossover and Mutation
A number of authors have proposed so-called intelligent variation operators,
which incorporate problem- or instance-specific knowledge. At their most sim-
ple, these might take the form of introducing bias into the operators. To give
a simple example, if a binary-coded GA is used to select features for use in
another classification algorithm, one might attempt to bias the search towards
more compact feature sets via the use of a greater probability for mutating
from the allele value “use” to “don’t use” rather than vice versa. A related
approach can be seen in [392], where genes encode for microprocessor in-
structions, which group naturally into sets with similar effects. The mutation
operator was then biased to incorporate this expert knowledge, so that mu-
tations were more likely to occur between instructions in the same set than
between sets.
A slightly different example of the use of problem-specific (rather than
instance-specific) knowledge can be seen in the modified one-point crossover
operator used for protein structure prediction in [436]. Here the authors re-
alised that the heritable features being combined by recombination were folds,
or fragments of three-dimensional structure. A property of the problem is that


<!-- Page 185 -->

10.3 Structure of a Memetic Algorithm
during folding protein structures can be free to rotate about peptide bonds.
The modified operator made good use of this knowledge by explicitly testing
all the possible different orientations of the two fragments (accomplished by
trying all the possible allele values in the gene at the crossover point), in or-
der to find the most energetically favourable. If no feasible conformation was
found, then a different crossover point was selected and the process repeated.
This can be seen as a simple example of the incorporation of a local search
phase into the recombination operator. Note that this should be distinguished
from the simpler “crossover hill-climber” proposed in [238], in which all of the
l −1 possible offspring arising from one-point crossover are constructed and
the best chosen.
At the other end of the scale, at their most complex, the operators can be
modified to incorporate highly specific heuristics, which make use of instance-
specific knowledge. A good example of this is Merz and Freisleben’s distance-
preserving crossover (DPX) operator for the TSP [178]. This operator has two
motivating principles: making use of instance-specific knowledge, while at the
same time preserving diversity within the population to prevent premature
convergence. Diversity is maintained by ensuring that the offspring inherits
all of the edges common to both parents, but none of the edges that are present
in only one parent, and is thus at the same distance to each parent as they
are to each other. The intelligent part of the operator comes from the use of
a nearest-neighbour heuristic to join together the subtours inherited from the
parents, thus explicitly exploiting instance-specific edge length information.
It is easy to see how this type of scheme could be adapted to other problems,
via the use of suitable heuristics for completing the partial solutions after
inheritance of the common factors from both parents.
10.3.3 Local Search Acting on the Output from Variation
Operators
The most common use of hybridisation within EAs, and that which fits best
with Dawkins’ concept of the meme, is via the application of one or more
phases of improvement to individual members of the population during the
EA cycle, i.e., local search acting on whole solutions created by mutation
or recombination. As is suggested from Fig. 10.3, this can occur in different
places in cycle i.e., before or after selection or after crossover and/or mutation,
but a typical implementation might take the form given in Fig. 10.4
The natural analogies between human evolution and learning, and EAs and
artificial neural networks (ANNs) prompted a great deal of research into the
use of EAs to evolve the structure of ANNs, which were then trained using
back-propagation or similar means during the 1980s and early 1990s. This
research gave a great deal of insight into the role of learning, Lamarckianism,
and the Baldwin effect to guide evolution (e.g., [215, 224, 287, 435, 458, 459]
amongst many others), and served to reinforce messages that were proposed


<!-- Page 186 -->

BEGIN
INITIALISE population;
EVALUATE each candidate;
REPEAT UNTIL ( TERMINATION CONDITION is satisfied ) DO
SELECT parents;
RECOMBINE to produce offspring;
MUTATE offspring;
EVALUATE offspring;
[optional] CHOOSE Local Search method to apply;
IMPROVE offspring via Local Search;
[optional] Assign Credit to Local Search methods;
(according to fitness improvements they cause);
SELECT individuals for next generation;
REWARD currently successful Local Search methods;
(by increasing probability that they are used);
OD
END
Fig. 10.4. Pseudocode for a simple memetic algorithm with optional choices for
multiple memes
by “real-world” practitioners for several years as to the usefulness of incorpo-
rating local search and domain-based heuristics. Since then a number of PhD
theses [211, 259, 267, 292, 309] have provided the beginnings of a theoretical
analysis, and both theoretical and empirical results to justify an increased
interest in these algorithms.
One recent result of particular interest to the practitioner is Krasnogor’s
formal proof that, in order to reduce the worst-case run times, it is necessary
to choose a local search method whose move operator is not the same as
those of the recombination and mutation operators [259]. This formalises the
intuitive point that within an MA recombination, and particularly mutation,
have valuable roles in generating points that lie in different basins of attraction
with respect to the local search operator. This diversification is best done
either by an aggressive mutation rate, or preferably by the use of a variation
operators that have different neighbourhood structures.
10.3.4 Hybridisation During Genotype to Phenotype Mapping
A widely used hybridisation of memetic algorithms with other heuristics is
during the genotype–phenotype mapping prior to evaluation. A good example
of this is the use of instance-specific knowledge within a decoder or a repair
function, as seen in Sect. 3.4.2, where we can consider the decoder function
for the knapsack problem as being a packing algorithm that takes its inputs
in the order suggested by the EA.


<!-- Page 187 -->

## 10.4 Adaptive Memetic Algorithms

10.4 Adaptive Memetic Algorithms
This approach, where the EA is used to provide the inputs controlling the
application of another heuristic, is frequently used to great effect in, for exam-
ple, timetabling and scheduling problems [210], and in the “sector first–order
second” approach to the vehicle routing problem [428].
As can be seen, there is a common thread to all of these approaches, which
is to make use of existing heuristics and domain information wherever pos-
sible. The role of the EA is often that of enabling a less biased application
of the heuristics, or of problem decomposition, so as to permit the use of so-
phisticated, but badly scaling heuristics when the overall problem size would
preclude their use.
10.4 Adaptive Memetic Algorithms
Probably the most important factor in the design of a memetic algorithm
incorporating local search or heuristic improvement is the choice of improving
heuristic or local search move operator, that is to say, the way that the set of
neighbouring points — to be examined when looking for an improved solution
— is generated.
To this end, a large body of theoretical and empirical analysis of the util-
ity of various statistical measures of landscapes for predicting problem diffi-
culty is available [239]. Merz and Freisleben [293] consider a number of these
measures in the context of memetic algorithms, and show that the choice of
move operator can have a dramatic effect on the efficiency and effectiveness of
the local search, and hence of the resultant MA. We have already mentioned
Krasnogor’s PLS complexity analysis result, which suggests that to reduce the
worst-case time complexity of the algorithm it is desirable for the move oper-
ator of the LS to define a different landscape to the mutation and crossover
operators.
In general then, it is worth giving careful consideration to the choice of
move operators used when designing a MA: for example, using 2-opt for
a TSP problem might yield better improvement if not used in conjunction
with the inversion mutation operator described in Sect. 4.5.1. In some cases,
domain-specific information may be used to guide the choice of neighbourhood
structure within the local search algorithms.
One simple way to surmount these problems is the use of multiple local
search operators in tandem, in a similar fashion to the use of multiple varia-
tion operators seen in Chapter 8. Krasnogor and Smith [264] introduced the
idea of what they first called ‘multimeme’ algorithms, where the evolution-
ary algorithm was coupled with not one, but several, local search methods,
together with some mechanism for choosing between them according to their
perceived usefulness at any given stage of search. In this case they used self-
adaptation, so that each candidate solution carried a gene which indicated
which local search method to use. This was inherited from its parents and
was subject to mutation, in much the same way that Self-adaptation is widely


<!-- Page 188 -->

used to adapt the choice of mutation rates (see, for example, Sect. 4.4.2).
An example of this can be seen in [261],where a range of problem specific
move operators, such as local stretches, rotations, and reflections, each tai-
lored to different stages of the folding process, are used for a protein structure
prediction problem.
Working with continuous representations, Ong and Keane applied simi-
lar ideas, but used a different choice mechanism [326] in what they called
‘Meta-Lamarckian Learning’. The commonality between these approaches was
quickly recognised, and [328] present an excellent recent review of work in the
field of what they term “Adaptive Memetic Algorithms”. This encompasses
Multi-memetic Algorithms ( [258, 259, 263, 264, 261]), the coevolving memetic
algorithms (COMA) framework ([384, 387, 388, 389, 381]), Meta-Lamarckian
MAs ([326]), Hyperheuristics ([89, 246, 72, 71]), and Self-generating MAs (
[260, 262]).
Essentially, all of these approaches maintain a pool of local search operators
available to be used by the algorithm, and at each decision point make a choice
of which to apply. Ong’s classification uses terminology developed elsewhere to
describe adaptation of operators and parameters in evolutionary algorithms
(see Chap. 8). This taxonomy categorises algorithms according to the way
that these decisions are made. One way (‘static’) is to use a fixed strategy.
Another (‘adaptive’) uses feedback of which operators have provided the best
improvement recently, and is further subdivided into “external”, “local” (to a
deme or region of search space), and “global” (to the population) according to
the nature of the knowledge considered. Finally, they note that LS operators
may be linked to candidate solutions (‘self-adaptive’). As with the field of
parameter tuning and control, a lot of research has been focussed on good
ways of identifying currently helpful local search mechanisms (also known
as credit assignment [381, 391]), rewarding useful memes by increasing their
probability of being used, and adapting the definitions of the local search
mechanisms.
Based on these ideas, Meuth et al. [294] distinguished between:
•
First-Generation MAs — which they define as “Global search paired with
local search”,
•
Second-Generation MAs — “Global search with multiple local optimizers.
Memetic information (Choice of optimizer) passed to offspring (Lamarck-
ian evolution)”,
•
Third-Generation MAs: — “Global search with multiple local optimiz-
ers. Memetic information (choice of local optimizer) passed to offspring
(Lamarckian evolution). A mapping between evolutionary trajectory and
choice of local optimizer is learned”.
They noted that at the time of writing the Self-generating MAs, and COMA
are the only algorithms falling into the 3G class, and go on to propose (but not
implement) a fourth generation of MAs in which they suggest: “Mechanisms of
recognition, generalization, optimization, and memory are utilized”. Arguably


<!-- Page 189 -->

## 10.5 Design Issues for Memetic Algorithms

10.5 Design Issues for Memetic Algorithms
the use of pattern-based memes in COMA falls into this class, and certainly
the framework described in [82] represents an important step towards such
algorithms.
A number of subsequent papers have expanded on these themes. Barkat-
Ullah et al. [40] propose an agent-based approach for optimising constrained
problems defined over continuous spaces. Here each agent has available to
it a suite of local search algorithms, and maintains a local record for each.
This is a scalar value in the range {−1,1} according to the meme’s effect on
the feasibility of the candidate solution, and also on the fitness improvement
caused in the last generation. Nguyen et al. [319] proposed static adaption in
cellular memetic algorithms. Their approach split the population into groups
according to fitness diversity and applied global search to one member from
each group, with a blacklist of members that did not benefit from local search.
This blacklist method uses local historical evidence to bias the global / local
search tradeoff, and while highly effective, it will of course only work with
fixed memes. A more general probabilistic memetic framework was proposed
in [320] to adapt the global/local search trade-off. Using arguments based
on the likelihood of generating points within a basin of attraction on a con-
tinuous landscape, they proposed dynamically estimating the probabilities of
achieving benefits via local search and global search, and adapting the num-
ber of iterations allowed to local search accordingly. This was successfully
instantiated using local search traces plus a database of historical points.
What is notable about many of these advanced algorithms is that although
they avoid some of the issues such as robustness, which arise from a single
fixed choice of meme, their focus highlights some of the common design issues
that are faced when implementing an MA, which we now turn to.
10.5 Design Issues for Memetic Algorithms
So far we have discussed the rationale for the use of problem-specific knowlege
or heuristics within EAs, and some possible ways in which this can be done.
However, as ever, we must accept the caveat that, like any other technique,
MAs are not some ‘magic solution’ to optimisation problems, and care must
be taken in their implementation. In the sections below we briefly discuss
some of the issues that have arisen from experience and theoretical reasoning.
Preservation of Diversity
The problem of premature convergence, whereby the population converges
around some suboptimal point, is recognised within EAs but is exacerbated
in MAs by the effect of local search. If the local search phase continues until
each point has been moved to a local optimum, then this leads to an inevitable


<!-- Page 190 -->

loss of diversity within the population.3 A number of approaches have been
developed to combat this problem such as:
•
When initialising the population with known good individuals, only using
a relatively small proportion of them.
•
Using recombination operators which are designed to preserve diversity.
•
Modifying the selection operator to prevent duplicates.
•
Modifying the selection operator or local search acceptance criteria to use
a Boltzmann method so as to preserve diversity.
This last method bears natural analogies to simulated annealing [2, 250],
where worsening moves can be accepted with nonzero probability, to aid es-
cape from local optima, see also Sect. 8.4.5. A promising method that tackles
the diversity issue explicitly is proposed in [263], where during the local search
phase a less-fit neighbour may be accepted with a probability that increases
exponentially as the range of fitness values in the population decreases:
P(accept) =

if ΔE > 0,
e
k∆E
Fmax−Favg , otherwise,
where k is a normalisation constant and we assume a maximisation problem,
ΔE = Fneighbour −Foriginal.
Recently this issue has been revisited in the context of adaptive MAs, using
insights from the behaviour of different local search mechanisms. Neri and
Caponio [77] propose a ‘Fast Adaptive Memetic Algorithm’ which simultane-
ously adapts the global and local search characteristics according to a measure
of (global) fitness diversity. The former is done by adjusting the EA’s pop-
ulation size and the ‘aggressiveness’ of mutation to maintain diversity. The
probability of applying two very different local search operators is determined
using a static external rule, taking as evidence the generation count and the
ratio of the current fitness diversity to the extremal value ever observed. This
concept is explored further in [316, 317].
Use of Knowledge
A final point that might be taken into consideration when designing a new
memetic algorithm concerns the use and reuse of knowledge gained during
the optimisation process. To a certain extent this is done automatically by
recombination, but, generally speaking, explicit mechanisms are not used.
One possible hybridisation that explicitly uses knowledge about points al-
ready searched to guide optimisation is with tabu search [185]. In this al-
gorithm a “tabu” list of visited points is maintained, to which the algorithm
is forbidden to return. Such methods appear to offer promise for maintaining
3 Apart from the exceptional case where each member of the population lies within
the basin of attraction of a different local optimum.


<!-- Page 191 -->

## 10.6 Example Application: Multistage Memetic Timetabling

10.6 Example Application: Multistage Memetic Timetabling
diversity. Similarly, it is easy to imagine extensions to the Boltzmann accep-
tance/selection schemes that utilise information about the spread of genotypes
in the current population, or even past populations, when deciding whether
to accept new solutions.
10.6 Example Application: Multistage Memetic
Timetabling
In order to illustrate some of the ways that EAs can be combined with other
techniques, we take as our example an application to examination timetabling
described in [73]. Timetabling is, in general, an NP-complete problem, and
the examination timetabling application is particularly beloved of academic
researchers, not least because they are regularly made aware of its importance
and difficulty. The general form that the problem takes is of a set of examina-
tions, E, each of which has a number of seats required, si, to schedule over a
set of time periods P. Usually a co-occurrence matrix C is provided, where cij
gives the number of students sitting both exams i and j. If feasible solutions
exist, then this is a constraint satisfaction problem, but in general this might
not be the case, so it is more common to take an indirect approach and treat
it as a constrained optimisation problem via the use of a penalty function.4
This function considers a number of terms
•
Exams can only be scheduled in rooms with adequate capacity.
•
It is highly undesirable to timetable two exams i and j at the same time if
cij > 0, since this requires quarantining those students until they can sit
the second paper.
•
It is not desirable to have students sitting two exams on the same day.
•
It is preferable not to have students sitting exams in consecutive periods,
even if there is a night between them.
This timetabling problem has been well studied, and many heuristic ap-
proaches have been proposed, but a common problem has been that they do
not always scale well. The approach documented by Burke and Newell is par-
ticularly interesting and is relevant to this chapter because it has the following
features:
•
A decomposition approach is taken, whereby a heuristic scheduler breaks
down the problem into smaller parts that can be more easily solved by an
optimisation technique.
•
The optimisation heuristic used is an EA.
•
The EA itself incorporates other heuristics, i.e., it is an MA in its own
right.
4 See Chap. 13.


<!-- Page 192 -->

The heuristic scheduler divides the set E into a number of equal-sized
smaller sub-groups, which are scheduled in turn. Thus when scheduling the
elements of the nth subgroup, the elements of the previous n −1 subgroups
are already in place and cannot be altered. The set E is partitioned by using
a metric to estimate the difficulty of scheduling each exam, and then ranking
the exams so that the most difficult ones are scheduled first. Three different
metrics are considered, based on the number of conflicts with other events, the
number of conflicts with previously scheduled events, and the number of valid
periods for an event left in the timetable. The authors also consider the use
of look-ahead techniques in which two subsets are considered, but only one
timetabled. This strategy could, of course, be used with any one of a number
of techniques embedded within it to handle the timetabling of each subset in
turn. The heuristic chosen is itself a memetic algorithm with the parameters
listed in Table 10.1.
Representation
Set of linked lists of exams, each encoding for one period
Recombination
None
Mutation
Random choice of “light” or “heavy” mutation
Mutation probability
100%
Parent selection
Exponential ranking
Survival selection
Best 50 of 100 offspring
Population size
Initialisation
Randomly generated then local search applied to each
Termination condition Five generations with no improvement in best fitness
Special features
Local search (to local optimum) applied after mutation
Table 10.1. Table describing MA embedded with multistage timetabling algorithm
As can be seen, there are several points worth commenting on. Each member
of the initial population is created by generating a random permutation of the
exams, and then (in that order) assigning each one to the first valid period.
The local search algorithm is always applied until a locally optimal solution
is reached, but it uses a greedy ascent mechanism so there is some variability
in the output. It is applied to each initial solution, and to each offspring, thus
the EA is always working with solutions that are locally optimal, at least with
respect to this operator.
The authors reported that previous experiments motivated them against the
use of recombination for this problem, but instead each offspring is created
via the use of one of two problem-specific mutation operators. The “light”
operator is a version of the scramble mutation that checks for the feasibility
of the solutions it produces. The “heavy” mutation operator is highly instance
specific. It looks at the parent and calculates a probability of “disrupting” the
events in each period based on the amount of penalty it seems to be causing.
However, this operator also makes use of knowledge from other solutions,


<!-- Page 193 -->

10.6 Example Application: Multistage Memetic Timetabling
since these probabilities of disruption are modified by reference to the best-
performing solution in the current population.
The results obtained by this algorithm are impressive, both in terms of
speed and quality of solutions. It is worth emphasizing the following points
that have led to this success:
•
The combination of heuristic sequencing with an EA-based approach finds
better results faster than either approach does on its own.
•
The algorithm uses local search so that its initial population is already
considerably better than random.
•
Strong selection pressure is applied: both exponential ranking for parent
selection plus (50,100) survivor selection.
•
Intelligent mutation operators are used. One uses instance-specific infor-
mation to prevent it from producing solutions that violate the most impor-
tant constraints. The second is highly problem specific, aimed at disrupting
‘poor’ periods.
•
The “heavy” mutation operator makes use of information from the rest of
the population to decide how likely it is to disrupt a period.
•
The depth of local search is always maximal, i.e., the parent population
will only come from the set of local optima of the local search landscape.
•
Despite the strong selection pressure, and the point above, the fact that
mutation is always applied, and that all the search operators have different
underlying move mechanisms, means that a premature loss of diversity is
avoided.
•
As detailed in the paper, there is major use of a variety of coding and
algorithmic strategies to avoid full evaluation of solutions and to speed up
the manipulation of partial solutions.
For exercises and recommended reading for this chapter, please visit
www.evolutionarycomputation.org.
