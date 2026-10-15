---
source_id: gecco_2025_kenny_ray_singh_l_shaped
title: "Multi-objective L-shaped Test Functions"
conference: "GECCO '25: Proceedings of the 2025 Genetic and Evolutionary Computation Conference"
publisher_or_journal: "Association for Computing Machinery (ACM)"
publication_year: 2025
source_type: "RESEARCH_PAPER"
authors:
  - "Angus Kenny"
  - "Tapabrata Ray"
  - "Hemant K. Singh"
page_start: 22
page_end: 29
pdf_page_start: 54
pdf_page_end: 61
license: "ACM Author Rights / Educational Fair Use"
content_hash: "ba23101163ea748615daa1d6ad4ed03cb33b1adae8cfb714115ed02755efe21a"
tags:
  - "multi-objective-optimization"
  - "benchmark-functions"
  - "pareto-front"
  - "non-convex"
---

# Multi-objective L-shaped Test Functions

<!-- Page 22 (PDF 54) -->

Multi-objective L-shaped Test Functions
Angus Kenny
angus.kenny@unsw.edu.au
University of New South Wales
Canberra, ACT, Australia
Tapabrata Ray
t.ray@unsw.edu.au
University of New South Wales
Canberra, ACT, Australia
Hemant K. Singh
hemant.singh@unsw.edu.au
University of New South Wales
Canberra, ACT, Australia
Abstract
Many real-world multi-objective optimization problems exhibit
L-shaped Pareto fronts, characterized by steep trade-offs between
objectives near their extreme values. This class of problems poses
significant challenges for evolutionary algorithms in obtaining uni-
formly spread solutions across the Pareto front (PF). This paper
introduces eight new test functions with L-shaped and reflected
L-shaped PFs, intended to provide a valuable framework for bench-
marking multi-objective optimization algorithms. The functions
are based on modifications of the well-known DTLZ2 problem and
a reciprocal function formulation, each formulated in standard and
‘hard’ variants. The ‘hard’ variants introduce modifications to the
auxiliary functions, increasing problem difficulty by biasing the dis-
tribution of non-Pareto solutions away from the PF as the problem
dimensionality increases. Numerical experiments are conducted
using NSGA-II and MOEA/D algorithms, with performance evalu-
ated using hypervolume and inverted generational distance metrics.
The results demonstrate that the proposed test functions effectively
challenge the algorithms, especially in their ‘hard’ variants, and
outline the differences in algorithm performance based on the shape
of the PF. These findings highlight the need for development of
more robust multi-objective optimization techniques capable of
handling such PF geometries.
CCS Concepts
• Computing methodologies →Search methodologies.
Keywords
Multi-objective, Test functions, Benchmarking
ACM Reference Format:
Angus Kenny, Tapabrata Ray, and Hemant K. Singh. 2025. Multi-objective L-
shaped Test Functions. In Genetic and Evolutionary Computation Conference
8 pages. https://doi.org/10.1145/3712256.3726323
1
Introduction
Many real-world multi-objective optimization problems exhibit
Pareto fronts (PFs) that are highly convex or concave. In bi-objective
formulations, such PFs often display ‘L-shaped’ characteristics,
wherein the trade-offs between objectives become significantly
Permission to make digital or hard copies of all or part of this work for personal or
classroom use is granted without fee provided that copies are not made or distributed
for profit or commercial advantage and that copies bear this notice and the full citation
on the first page. Copyrights for components of this work owned by others than the
author(s) must be honored. Abstracting with credit is permitted. To copy otherwise, or
republish, to post on servers or to redistribute to lists, requires prior specific permission
and/or a fee. Request permissions from permissions@acm.org.
© 2025 Copyright held by the owner/author(s). Publication rights licensed to ACM.
steep near the extremes. These fronts pose unique challenges for
optimization algorithms due to their geometric properties. Fig-
ure 1 illustrates two examples of PFs with these characteristics:
L-shaped (left) and reflected L-shaped (right), defined by the ex-
pression (1 −f1)α+ (1 −f2)α= 1 and f1α+ f2α= 1, respectively.
Figure
1:
Pareto
front
shapes
defined
by
(1 −f1)α+ (1 −f2)α= 1
(left)
and
f1α+ f2α= 1
(right),
for different values of α≥2. The front is a quadrant at α= 2,
and becomes increasingly more L-shaped as αincreases.
Problems with L-shaped PFs are often found in practical ap-
plications, such as engineering design [6, 10], where achieving
optimal performance in one objective requires substantial sacrifice
in another. These problems can be particularly challenging [11] for
dominance-based evolutionary algorithms like NSGA-II [3] and de-
composition/reference vector-based ones, like MOEA/D [12]. The
steep trade-offs near the extreme values of each objective makes the
solutions susceptible to domination easily through small changes.
Consequently, algorithms may struggle to maintain a diverse set of
solutions along the entire Pareto front. This is described formally
in Lemma 1.
Lemma 1. In problems with an L-shaped Pareto front, solutions
near the extremes are more susceptible to domination due to steep
trade-offs between objectives, compared to circular-shaped Pareto
fronts.
Proof. Consider two bi-objective minimization problems with
objectives f1 and f2, where f1, f2 ≥0, both with an extreme point at
(f1, f2) = (0, 1), and Pareto fronts defined by (1−f1)α+(1−f2)α= 1
(see Figure 1, left), which are:
(1) Circular-shaped: when α= 2.
(2) L-shaped: when α> 2.
Let δ> 0 be a very small number, such that αδis small. Consider a
solution x near the extreme point, where f1 = δ. Substituting into
22


<!-- Page 23 (PDF 55) -->

Kenny et al.
the Pareto front equation and solving for f2:
(1 −δ)α+ (1 −f2)α= 1
=⇒(1 −f2)α= 1 −(1 −δ)α
=⇒1 −f2 =

1 −(1 −δ)α 1
α
=⇒f2 = 1 −

1 −(1 −δ)α 1
α.
Since δis small, (1 −δ)α≈1 −αδ. Substituting this approximation:
f2 ≈1 −[1 −(1 −αδ)]
1
α= 1 −(αδ)
1
α.
As αincreases, 1 −(αδ)
1
α→0 rapidly, implying that for large α, a
small increase in f1 results in a large decrease in f2. This approx-
imation holds under the condition that δand αδare sufficiently
small.
(Case 1) Circular-shaped Pareto Front:
With f1 = δand α= 2:
f2 ≈1 −(2δ)
1
2 = 1 −
√
2δ.
Therefore, f2 decreases slowly with δ. For example, with δ= 0.001:
f2 ≈1 −
√
0.002 ≈0.955.
(Case 2) L-shaped Pareto Front:
Using the same approximation for f1 = δ, with δ= 0.001 and
α= 10:
f2 ≈1 −(10 × 0.001)
1
10 = 1 −(0.01)0.1 ≈0.369.
The significant decrease in f2 for a small increase in f1 means that
any solution on the Pareto front near the extreme point (0, 1) which
slightly sacrifices f1 will achieve a much better f2. The implication
of this is that, unless it has converged exactly to the PF, a solution
near the extreme point which slightly sacrifices f1 is dominated by
a much larger region of the Pareto front when it is L-shaped — due
to the steep trade-off. This is in contrast to circular-shaped fronts,
where the trade-off between objectives is more gradual, making
solutions at the extremes less susceptible to domination by nearby
solutions.
□
Similar arguments can be made to prove a steep trade-off at
the extremes for the reflected version of the L-shaped Pareto front
(Figure 1, right). However, in this case, the solutions at the extremes
are more resistant to domination than solutions from the central
region of the front, due to this same steep trade-off. Such solutions
are referred to as dominance resistant solutions, and are discussed
in a few previous studies, e.g., [5, 9].
This uneven distribution of solution densities demonstrated by
problems with L-shaped fronts poses a unique challenge to evolu-
tionary multi-objective algorithms, and understanding the behavior
of this class of problems is crucial for designing effective techniques
to tackle them. Toward this end, we propose several test functions
in the next section to provide a useful framework to undertake this
line of research.
2
Proposed L-shaped Test Functions
This section introduces eight new multi-objective test functions
with L-shaped PFs, generalized by the mapping F: RD→RM,
where Dis the number of decision variables, and Mis the num-
ber of objectives (denoted as f1, f2, . . . , fM). These functions can be
partitioned into two groups of four in three distinct ways, using
the dichotomies: DTLZ2-based or reciprocal-based; L-shaped or
reflected L-shaped (indicated by the prefix ‘r’); standard or ‘hard’
variants (denoted by the subscript suffix H).
2.1
DTLZ2-based functions
The DTLZ2αfunction is a modified version of the well-known
DTLZ2 test function [4], commonly used in multi-objective opti-
mization. For the two-objective case, the PF of the DTLZ2 function
is a quadrant — i.e., a quarter of a circle. The variable x1 primarily
determines the shape of this front, while the remaining variables
control the distribution of non-Pareto solutions through an auxil-
iary function g(x).
2.1.1
Modified DTLZ2 function (DTLZ2α). The Pareto front of the
original DTLZ2 function corresponds tog(x) = 0, which is achieved
when x2,x3, . . . ,xD= x0 (typically set to 0.5). In this modified ver-
sion, DTLZ2α, the trigonometric terms are raised to a power α,
which increases the sharpness of the bend for 0 < α< 1. The mod-
ified objective functions (for the two-objective case1) are defined
as:
f1(x) = γ(1 + g(x))
h
cos
πx1
2
iα
−(γ−1),
(1)
f2(x) = γ(1 + g(x))
h
sin
πx1
2
iα
−(γ−1),
(2)
where the auxiliary function g(x) is given by:
g(x) = β· s(x),
(3)
and s(x) is the average squared difference between x2,x3, . . . ,xD
and x0:
s(x) =
1
D−1
D
∑︁
i=2
(xi−x0)2.
(4)
These functions, along with the original DTLZ2 function and a
variant with a modified auxiliary function, are plotted in Figure 2,
for several problem sizes (number of variables D). Here, the blue
points represent the Pareto optimal solutions, with the smaller
red dots representing the distribution of 106 randomly sampled
solutions, generated using Latin hypercube sampling [8]. The black
dashed line indicates the boundary of the feasible region.
In the proposed formulation, two additional parameters, βand
γ, are introduced to control the size of the feasible region and to
scale the entire function, respectively. The auxiliary function g(x)
is changed from its original form to compute the average squared
distance from x0 across all variables x2,x3, . . . ,xD, rather than the
sum of squared distances. This modification has also been applied to
the original DTLZ2 function to produce DTLZ2μ(Figure 2, second
row). In the proposed test functions, it accommodates the scaling
introduced by γand ensures the consistency of the feasible region
1This study focuses on the two-objective case with Dvariables. The source code
provided in the supplementary materials allows for the functions to be instantiated
with Mobjectives, however the effects of the modification have not been extensively
analyzed in cases where there are more than two objectives.
23


<!-- Page 24 (PDF 56) -->

Multi-objective L-shaped Test Functions
Figure 2: DTLZ2-based functions with different dimensional-
ities. Blue indicates Pareto front, with red points denoting
the distribution of 106 randomly sampled solutions. Black
dashed line indicates the boundary of the feasible region.
across different problem dimensionalities, D. In (1) and (2), the term
−(γ−1) is included to align the extreme points of the Pareto front
with the objective axes, ensuring that the PF starts from zero in
both objective directions when the auxiliary function g(x) = 0, and
all solutions have positive objective values.
It is important to note that in some implementations of DTLZ2
(such as in Pymoo [1]), x1 is sometimes raised to an exponent
before applying the trigonometric function. In contrast, DTLZ2α
applies the exponent after the trigonometric transformation, which
produces a different effect on the shape of the Pareto front and the
distribution of feasible solutions.
2.1.2
Reflected DTLZ2αfunction (rDTLZ2α). While the DTLZ2α
function produces a reflected L-shaped Pareto front, it is also valu-
able to have a similar test with standarad orientation of the L-
shaped front. The reflected variant rDTLZ2αprovides this alterna-
tive by performing a point reflection of the DTLZ2αfunction. This
is achieved by negating and swapping the objectives, as well as by
shifting the feasible region to the opposite side of the Pareto front,
via negation of the auxiliary function g(x):
f1(x) = −γ(1 −g(x))
h
sin
πx1
2
iα
+ γ,
(5)
f2(x) = −γ(1 −g(x))
h
cos
πx1
2
iα
+ γ.
(6)
Here, g(x) is the same auxiliary function as for DTLZ2α(3), and
the γterm at the end is included to ensure that the asymptotes
of the Pareto front coincide with the axes, and all solutions have
positive objective values.
Figure 3: Reciprocal-based L-shaped functions (RLSF and
rRLSF) with different dimensionalities. Blue indicates Pareto
front, with red points denoting the distribution of 106 ran-
domly sampled solutions. Black dashed line indicates the
boundary of the feasible region.
2.2
Reciprocal-based functions
Another method for generating an L-shaped Pareto front, char-
acterized by a sharp bend and long tails, is to use the reciprocal
function, 1
x. The reciprocal-based L-shaped function (RLSF) — and
its reflected counterpart rRLSF — is based on this principle, incor-
porating several parameters — α, β,γ,η— which control various
aspects of the function: αdetermines the sharpness of the bend in
the Pareto front; βcontrols the size of the feasible region; γscales
the overall function; and ηshapes the outer boundary of the feasible
region (Figure 3).
2.2.1
Reciprocal-based L-shaped function (RLSF). The RLSF oper-
ates similarly to the DTLZ2αfunction, in that the shape of the
Pareto front is primarily governed by the variable x1, while the
remaining variables influence the distribution of points around
the front, through auxiliary functions g1(x) and g2(x). The Pareto
front is obtained when both auxiliary functions are minimized to
zero, i.e., g1(x) = 0 and g2(x) = 0.
As with DTLZ2α,g1(x) andg2(x) depend on the average squared
difference between variables x2,x3, . . . ,xDand a reference value
x0 (typically set to 0.5). The formulation of the RLSF is given by the
following equations:
f1(x) = γ

1
(x1 + ε)α

+ g1(x) −δ,
(7)
f2(x) = γ

1
(1 −x1 + ε)α

+ g2(x) −δ,
(8)
g1(x) = β· s(x) ·  1 −e−ηx1 ,
(9)
g2(x) = β· s(x) ·

1 −e−η(1−x1)
,
(10)
δ=
γ
(1 + ε)α.
(11)
In this formulation: εis a small value, included to avoid divide-by-
zero errors; δshifts the function so that the asymptotes align with
the coordinate axes, ensuring all solutions have positive objective
values; and s(x) is the same as (4).
24


<!-- Page 25 (PDF 57) -->

Kenny et al.
2.2.2
Reflected reciprocal L-shaped function (rRLSF). Similar to
the reflected version of DTLZ2α(rDTLZ2α), a reflected version of
RLSF is also introduced, referred to as rRLSF. Like rDTLZ2α, rRLSF
produces a function with a PF that is visually similar to a point
reflection of its counterpart; however, instead of literally reflecting
the PF, in this case it is constructed using the negative reciprocal
function,
1
−x.
The objective functions for rRLSF are defined as:
f1(x) = γ

1 −
1
(x1 + ε)α

+ g1(x) + δ,
(12)
f2(x) = γ

1 −
1
(1 −x1 + ε)α

+ g2(x) + δ,
(13)
δ= γ

1 −1
εα

.
(14)
Because the function is constructed using the negative reciprocal,
it is not necessary to shift the feasible region to the opposite side
of the Pareto front, as with the rDTLZ2αfunction. Therefore, the
auxiliary functions g1(x) and g2(x) can remain unchanged and do
not need to be negated.
As in the original RLSF, δis a shifting term, included to shift
the function so that the extreme points of the Pareto front align
with the coordinate axes, ensuring that the front begins at the axis
when the auxiliary functions g1(x) and g2(x) are minimized, and
all solutions have positive objective values.
2.3
‘Hard’ variants
While the previously introduced DTLZ2αand RLSF test functions
are valuable for evaluating the performance of multi-objective opti-
mization algorithms, an important observation is that these func-
tions — as well as the original DTLZ2 function itself — do not
become significantly more difficult with size (D), in terms of ran-
domly sampling solutions near the Pareto front. This is illustrated
in Figures 2 and 3, where the distribution of 106 randomly sampled
solutions remains concentrated around the Pareto front, even as
the number of variables increases.
Paradoxically, increasing the number of decision variables actu-
ally makes it harder to randomly sample very poor solutions, i.e.,
those located near the outer boundary of the feasible region and far
from the Pareto front. For very high numbers of decision variables
(e.g., D= 20), the distribution of solutions suggests that it becomes
marginally more difficult to randomly sample very high-quality
solutions; however, the bulk are still distributed relatively close to
the Pareto front.
The underlying reason for this phenomenon lies in the structure
of the auxiliary function g(x). This quadratic function determines
the distribution of non-Pareto optimal solutions and is centered
around x0 (typically 0.5). When x0 = 0.5, the outer boundary of
the feasible region occurs when x2,x3, . . . ,xDare at their extreme
values of 0 or 1 — the furthest possible values from 0.5 within the
decision variable bounds.
To address this issue and allow for more fine-grained control
of the difficulty of the DTLZ2αand RLSF test problems, a comple-
mentary ‘hard’ variant of each problem is also introduced, denoted
with a subscript H. In these variants, the auxiliary function has
Figure 4: ‘Hard’ variants of the L-shaped test functions with
different dimensionalities. The auxiliary function has been
modified to move the distribution away from the Pareto front.
Blue indicates Pareto front, with red points denoting the
distribution of 106 randomly sampled solutions. Black dashed
line indicates the boundary of the feasible region.
been modified to bias the distribution of randomly sampled solu-
tions towards the central area of the feasible region, away from the
Pareto front, the effect becoming more pronounced as the number
of decision variables increases.
Specifically, s(x) in (3), (9) and (10) is replaced by:
sH(x) = 1 −
1
D−1
D
∑︁
i=2
(1 −|xi−x0|)2 .
(15)
Figure 4 illustrates the effect of this modification on the distribu-
tion of solutions. In this figure, it can be seen that this modification
serves to focus the distribution of non-Pareto optimal solutions
away from the Pareto front, while maintaining the property that
Pareto optimal solutions occur when x2,x3, . . . ,xD= x0. Further-
more, as the number of decision variables increases, the difficulty
of randomly sampling solutions near the Pareto front also increases.
This allows for greater control over the difficulty of the problem.
3
Numerical Experiments
The eight proposed L-shaped test functions were evaluated through
a series of numerical experiments using two well-established evolu-
tionary multi-objective algorithms: NSGA-II [3] and MOEA/D [12].
25


<!-- Page 26 (PDF 58) -->

Multi-objective L-shaped Test Functions
Both were implemented in Python2, using the Pymoo optimization
framework library [1], with default parameter settings.
3.1
Experimental setup
The termination criterion for both NSGA-II and MOEA/D was set
to a maximum of 100D2 function evaluations, using population size
D, where Drepresents the dimensionality of the problem (i.e., the
number of decision variables). This was considered to be “fairer”
than the (almost) equivalent scheme of evaluating a population size
of 10Dover 10Dgenerations as when multiple reference directions
are associated with the same solution, MOEA/D may not perform
the full 10Devaluations in each generation.
To provide a baseline for comparison, the original DTLZ2 test
function was evaluated alongside the proposed functions. This
allows them to be evaluated against the benchmark of a well-
understood problem, which is similar in structure.
Each test function was evaluated with dimensionalities of D= 2,
5, 10 and 20, to investigate the impact of increasing the problem
size on algorithm performance. To account for the stochastic nature
of evolutionary algorithms, each combination of test function and
decision variable dimension was run 21 times, with a different
random seed for each run.
3.2
Performance metrics and analysis
Two metrics widely used in multi-objective optimization are used to
evaluate performance: hypervolume [13] (HV) and inverted genera-
tional distance [2] (IGD). The reference point for the HV metric was
set at (1.1,1.1) in the normalized objective space, and the reference
set for the IGD calculations was generated by sparsely selecting
500 solutions from an initial set of 5000 Pareto optimal ones. The
sparse selection was performed using 500 linearly spaced, parallel
reference vectors, perpendicular to a line connecting the extremal
Pareto optimal solutions. This is to ensure maximum uniformity in
the distribution of solutions across the entire front. For each combi-
nation of test function, decision variable dimension, and algorithm,
the mean and standard deviation of these metrics were computed
over the 21 runs.
Due to the large number of experiment combinations, the results
are presented in Section 4 using heatmap matrices, with full tables
provided in Appendix A of the supplementary materials. These
heatmaps illustrate the normalized difference between two pairwise
observations, defined as:
Δnorm =
 ̄Xi− ̄Xj
max    ̄Xi,  ̄Xj
 ,
(16)
where  ̄Xirepresents the mean value of metric  ̄X(either HV or
IGD), obtained in experiment i. This normalization provides a rel-
ative performance measure, allowing the comparison of different
algorithms and problem types, and intuitive visualizations of those
comparisons.
Since all experiments were conducted using the same set of 21
random seeds, the resulting data are paired. This pairing enables
the statistical significance of the experimental observations to be
measured using the Mann-Whitney-Wilcoxon (MMW) test [7]. Here,
a p-value of less than 0.05 is considered statistically significant,
2Python implementation available at https://github.com/mdo-lab/MOLSTF_problems.
Figure 5: Heatmaps comparing the performance of NSGA-
II (blue) and MOEA/D (red) on L-shaped test functions. Il-
lustrated is the normalized difference (16) of mean HV and
IGD results obtained over 21 runs. Darker color indicates
better relative performance. color scale has been capped at a
maximum of three standard deviations from zero, with out-
lier values indicated by text. Statistically significant results
(p-value < 0.05) are colored, otherwise indicated with a cross.
indicating that the observed differences in performance are unlikely
to have occurred purely by chance.
Finally, an ablation study was conducted on the original DTLZ2
test function to demonstrate the effects of: changing the auxiliary
function g(x) from the sum of square difference to the average
square difference; and substituting the standard auxiliary function
for sH(x) (15) — the so-called ‘hard’ variants. These are labelled
DTLZ2μand DTLZ2μH, respectively.
4
Results and Discussion
Figure 5 presents heatmap matrices comparing the normalized dif-
ference (16) between the NSGA-II [3] (blue) and MOEA/D [12] (red)
algorithms for HV [13] (HV) and IGD [2]. In these heatmaps, darker
colors indicate a better average relative performance over 21 runs
for a given experiment, while white cells represent no significant dif-
ference between the two algorithms (i.e., p-value ≥0.05 according
to the MMW [7] statistical test). To emphasize smaller differences,
the color scale has been capped at a maximum of three standard
deviations from zero. Outliers exceeding this threshold are assigned
the color corresponding to the maximum value in the scale, with
their actual value indicated by text within the cell. This visualiza-
tion has been adopted to conserve space; however, full tables of
results are provided in Appendix A of the supplementary materials.
26


<!-- Page 27 (PDF 59) -->

Kenny et al.
f2
DTLZ2μ
DTLZ2α
rDTLZ2α
RLSF
rRLSF
f2
f2
f1
f2
f1
f1
f1
f1
2 vars
5 vars
10 vars
20 vars
Pareto front
MOEA/D
NSGA-II
Figure 6: Non-dominated solutions obtained by NSGA-II (blue) and MOEA/D (red), for the median run (by HV) out of 21 runs.
Overall, the results suggest that MOEA/D slightly outperforms
NSGA-II in general. However, in cases where NSGA-II performs
better — specifically on the L-shaped functions with standard orien-
tation — it exhibits far superior performance compared to MOEA/D.
Furthermore, examination of the range of the color scales in Fig-
ure 5 indicates that the difference in performance between the two
algorithms is considerably larger for the IGD metric than HV.
These observations are further supported by Figure 6, which
displays plots of the final set of non-dominated solutions obtained
during the run that produced the median HV result, over the 21
runs. In these plots, it is evident that the set of solutions obtained
using MOEA/D covers a much narrower region of the total Pareto
front for the rDTLZ2αand RLSF problems, particularly when the
computational budget was limited (i.e., when the number of decision
variables D= 2, since the allowed budget was proportional to
problem size in these experiments). A similar behavior is observed
in the NSGA-II results for these same problems, though not to
the same extent. Specifically, for the rDTLZ2αproblem, neither
algorithm is able to produce a set of non-dominated solutions which
covers the entire Pareto front, even when larger problem sizes —
and hence larger computational budgets — are considered.
In contrast, the results for the functions with a reflected L-shape
(DTLZ2αand rRLSF) demonstrate much more similar outcomes and
behaviors between the two algorithms. In these cases, the obtained
non-dominated solution sets cover the entire range of the Pareto
front. However, the density of solutions provided by MOEA/D still
appears to be slightly higher than that of NSGA-II. This observation
is supported by Table 1, which provides the average size of the
non-dominated solution set obtained by each algorithm during
the experiments. Here, it can be seen that MOEA/D consistently
produces larger sets than NSGA-II, despite the distribution being
more concentrated for some problem instances.
The top row of Figure 2 shows that the size of the feasible region
for the original DTLZ2 test function increases significantly with
the dimensionality of the problem. This is due to the nature of its
auxiliary function g(x), which is the sum of the squared differences
between x2,x3, . . . ,xDand reference value x0 (typically 0.5). The
proposed L-shaped test problems introduce a slight modification to
this, so that their auxiliary functions instead depend on the average
squared difference. This modification ensures the feasible region
remains consistent, irrespective of problem size — an important
consideration due to the additional scaling factors βand γ.
To demonstrate that this modification does not have a significant
impact on the behavior of algorithms on these test problems, the
DTLZ2μvariant was introduced. This variant replaces the auxiliary
function in the original DTLZ2 with the average squared difference
auxiliary function used in the proposed problems, leaving every-
thing else the same. Table 2 provides the normalized difference
between the performance of the algorithms on the DTLZ2μvari-
ant, compared to DTLZ2. Although this table suggests that slightly
better performance is observed on DTLZ2μ, the difference is very
marginal, especially for HV. Therefore, it can be concluded that this
27


<!-- Page 28 (PDF 60) -->

Multi-objective L-shaped Test Functions
Table 1: Comparison of the average size of the non-dominated
solution set obtained across 21 runs. Bold values indicate
larger set sizes. Underlined values denote significant differ-
ences (p< 0.05) according to the MWW statistical test.
Standard variant
‘Hard’ variant
NSGA-II
MOEA/D
NSGA-II
MOEA/D
DTLZ2μ:
2 vars
142.00
163.90
70.71
87.52
5 vars
501.38
637.52
179.33
268.62
10 vars
1443.76
1989.00
466.57
666.43
20 vars
4381.95
5987.00
1523.71
1601.71
DTLZ2α:
2 vars
91.05
94.14
29.76
56.19
5 vars
235.43
328.05
32.29
85.33
10 vars
669.29
943.48
143.05
209.10
20 vars
2369.67
3106.00
488.24
516.81
rDTLZ2α:
2 vars
128.00
143.76
67.57
95.38
5 vars
339.05
490.05
145.48
236.29
10 vars
924.81
1439.95
370.24
549.24
20 vars
2871.62
4309.95
1141.38
1448.71
RLSF:
2 vars
120.67
142.43
69.67
93.00
5 vars
334.05
456.05
142.67
205.14
10 vars
915.14
1374.43
334.00
543.90
20 vars
2921.05
4398.00
1044.86
1355.52
rRLSF:
2 vars
102.57
119.38
35.38
76.00
5 vars
277.52
422.62
60.76
147.52
10 vars
801.67
1278.86
199.76
325.57
20 vars
2721.38
3683.90
664.14
805.67
Table 2: Normalized difference of performance between
DTLZ2 and DTLZ2μ. Positive values indicate slightly better
performance on DTLZ2μthan the original DTLZ2 problem.
HV
IGD
NSGA-II
MOEA/D
NSGA-II
MOEA/D
2 vars
0.00e+00
-1.49e-04
0.00e+00
6.95e-03
5 vars
1.72e-03
8.31e-04
2.49e-01
1.58e-01
10 vars
1.02e-03
6.72e-04
3.37e-01
3.14e-01
20 vars
4.55e-04
4.00e-04
3.91e-01
4.06e-01
change to the auxiliary function does not have a significant impact
on the behavior of the test function itself.
Figure 7 presents heatmap matrices comparing the standard ver-
sion of the proposed problems (and DTLZ2μ) to their so-called ‘hard’
counterparts. It illustrates the normalized difference of the mean
HV or IGD results for either NSGA-II (blue) or MOEA/D (red) when
applied to the standard or ‘hard’ variant of each problem, across
different dimensionalities. In these heatmaps, each square cell is
divided into two triangles to represent the comparison between
problem variants, rather than algorithms. The upper triangle corre-
sponds to the NSGA-II results, while the lower triangle represents
the MOEA/D results. A darker color indicates worse performance
Figure 7: Heatmaps comparing the standard version of the
proposed problems with their ‘hard’ counterparts. Shown is
the normalized difference (16) of mean HV and IGD results
for NSGA-II (blue) and MOEA/D (red), obtained over 21 runs.
Darker color indicates a given algorithm performed worse
for a given metric on the ‘hard’ variant, than the standard
one. All results are statistically significant (p-value < 0.05).
on the ‘hard’ variant compared to the standard one for a given
algorithm — i.e., the ‘hard’ variant is harder. All results depicted are
statistically significant, with a p-value of less than 0.05 according
to the MWW statistical test.
These results confirm that replacing the term s(x) in (3), (9)
and (10) with sH(x), as defined in (15), indeed produces a variant of
the problem that is more difficult to solve. These observations are
further supported by the plots in Figure 8 which, similar to Figure 6,
show the non-dominated solution sets obtained by NSGA-II and
MOEA/D when applied to the proposed test problems — this time
for the ‘hard’ variants.
Similar patterns of behavior can be observed in these data. For
example, MOEA/D performed worse than NSGA-II on the L-shaped
functions with standard orientation, whereas both demonstrated
similar performance on the reflected L-shaped functions, with
MOEA/D achieving better solution density. However, the overall
performance of both algorithms is diminished on the ‘hard’ variants,
even for DTLZ2μH.
5
Conclusion and Future Work
This paper presents eight new multi-objective test functions de-
signed to emulate L-shaped and reflected L-shaped Pareto fronts,
which are often encountered in real-world optimization problems.
By modifying the well-known DTLZ2 function and introducing
reciprocal-based formulations, along with their ‘hard’ variants, a
suite of test problems has been proposed, that offer fine-grained con-
trol over their behavior and difficulty through control parameters,
variable dimensionality and auxiliary function design.
28


<!-- Page 29 (PDF 61) -->

Kenny et al.
f2
DTLZ2μH
DTLZ2αH
rDTLZ2αH
RLSFH
rRLSFH
f2
f2
f1
f2
f1
f1
f1
f1
2 vars
5 vars
10 vars
20 vars
Pareto front
MOEA/D
NSGA-II
Figure 8: Non-dominated solutions obtained by NSGA-II (blue) and MOEA/D (red) on the ‘hard’ problem variants, for the median
run (by HV) out of 21 runs.
Numerical experiments using NSGA-II and MOEA/D demon-
strated that these test functions effectively highlight specific chal-
lenges associated with L-shaped fronts, such as steep trade-offs
at the extremes and uneven distribution of solution densities. The
‘hard’ variants, in particular, increase the difficulty by biasing the
distribution of non-Pareto optimal solutions away from the Pareto
front. The results of these experiments suggest that while MOEA/D
generally outperforms NSGA-II, the latter performed better on the
L-shaped functions with standard orientation. However, in these
cases, neither algorithm managed to find a set of non-dominated
solutions that covered the entire range of the Pareto front.
These findings demonstrate the need for further research de-
veloping methods which can identify Pareto-optimal solutions in
regions where there are steep trade-offs between the objectives,
and the problems introduced in this paper can provide a useful
framework for this research.
References
[1] Julian Blank and Kalyanmoy Deb. 2020. pymoo: Multi-Objective Optimization in
Python. IEEE Access 8 (2020), 89497–89509.
[2] Carlos A Coello Coello and Margarita Reyes Sierra. 2004. A study of the paral-
lelization of a coevolutionary multi-objective evolutionary algorithm. In MICAI
2004: Third Mexican International Conference on Artificial Intelligence, Mexico City,
Mexico, April 26-30, 2004. Proceedings 3. Springer, 688–697.
[3] Kalyanmoy Deb, Amrit Pratap, Sameer Agarwal, and TAMT Meyarivan. 2002. A
fast and elitist multiobjective genetic algorithm: NSGA-II. IEEE transactions on
evolutionary computation 6, 2 (2002), 182–197.
[4] Kalyanmoy Deb, Lothar Thiele, Marco Laumanns, and Eckart Zitzler. 2002. Scal-
able multi-objective optimization test problems. In Proceedings of the 2002 Con-
gress on Evolutionary Computation. CEC’02, Vol. 1. IEEE, 825–830.
[5] Hisao Ishibuchi, Takashi Matsumoto, Naoki Masuyama, and Yusuke Nojima. 2020.
Effects of dominance resistant solutions on the performance of evolutionary
multi-objective and many-objective algorithms. In Proceedings of the 2020 Genetic
and Evolutionary Computation Conference. 507–515.
[6] Angus Kenny, Tapabrata Ray, and Hemant Singh. 2024. A framework for design
optimization across multiple concepts. Scientific Reports 14, 1 (2024), 7858.
[7] Henry B Mann and Donald R Whitney. 1947. On a test of whether one of
two random variables is stochastically larger than the other. The Annals of
Mathematical Statistics (1947), 50–60.
[8] Michael D McKay, Richard J Beckman, and William J Conover. 2000. A comparison
of three methods for selecting values of input variables in the analysis of output
from a computer code. Technometrics 42, 1 (2000), 55–61.
[9] Lie Meng Pang, Hisao Ishibuchi, and Ke Shang. 2020. NSGA-II with simple
modification works well on a wide variety of many-objective problems. IEEE
Access 8 (2020), 190240–190250.
[10] K. M. Ragsdell and D. T. Phillips. 1976. Optimal Design of a Class of Welded
Structures Using Geometric Programming. Journal of Engineering for Industry
98, 3 (08 1976), 1021–1025.
[11] Kamrul Hasan Rahi, Hemant Kumar Singh, and Tapabrata Ray. 2022. A steady-
state algorithm for solving expensive multiobjective optimization problems with
nonparallelizable evaluations. IEEE Transactions on Evolutionary Computation 27,
5 (2022), 1544–1558.
[12] Qingfu Zhang and Hui Li. 2007. MOEA/D: A Multiobjective Evolutionary Algo-
rithm Based on Decomposition. IEEE Transactions on Evolutionary Computation
11, 6 (2007), 712–731. doi:10.1109/TEVC.2007.892759
[13] Eckart Zitzler and Lothar Thiele. 1998. Multiobjective optimization using evo-
lutionary algorithms—a comparative case study. In International conference on
parallel problem solving from nature. Springer, 292–301.
Received 8 April 2025
29
