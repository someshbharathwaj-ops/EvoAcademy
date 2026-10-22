---
source_id: delahaye_1998_airspace_sectoring
title: "Airspace Sectoring by Evolutionary Computation"
publisher_or_journal: "IEEE International Conference on Evolutionary Computation Proceedings (ICEC '98)"
publication_year: 1998
source_type: "RESEARCH_PAPER"
authors:
  - "Daniel Delahaye"
  - "Marc Schoenauer"
  - "Jean-Marc Alliot"
page_start: 1
page_end: 6
license: "Academic Educational Fair Use"
content_hash: "5146fddf7ab0c836151fb2871a09df2b7c3a88ccf1bbe703193f94a4ef1feadb"
tags:
  - "airspace-sectoring"
  - "graph-partitioning"
  - "combinatorial-optimization"
  - "air-traffic-management"
---

# Airspace Sectoring by Evolutionary Computation

<!-- Page 1 -->

Airspace Sectoring by Evolutionary Computation 
Daniel Delahaye 
Marc Schoenauer 
Jean-Marc Alliot 
delahaye@cmapx.polytechnique.fr 
marc@cmapx.polytechnique.fr 
alliotQrecherche.enac.fr 
CMAPX/LOG 
CMAPX 
LOG 
Abstract- 
This paper addresses the classical 
graph partitioning problem applied to the air net- 
work : 
One considers an air transportation network with 
aircraft inducing a control workload. This network 
has to be partitioned into K balanced sectors for 
which the cutting flow is minimized. 
I. INTRODUCTION 
Aircraft have to follow routes in the sky in a way 
to increase the navigation accuracy, a route being de- 
scribed by a list of beacons the plane have to follow to 
reach his destination. Because there is a small num- 
ber of beacons on the ground, they often symbolize 
crossings of airways and generate risks of collision be- 
tween aircraft. Therefore, pilots must be helped by an 
air traffic controller who has a global view of the cur- 
rent traffic distribution in the airspace and can give 
orders to the pilots to avoid collisions. As there are 
many aircraft simultaneously present in the sky, a sin- 
gle controller is not able to manage all this traffic, and 
airspace is then partitioned into several sectors, each 
of them being assigned to a controller. Nowadays, this 
sectoring is done by some airspace experts (in an em- 
pirical way) who apply rules they have learned from 
experience. This way of working is relevant because 
it takes into account several practical aspects but is 
limited to the local zone it treats. This process can be 
improved by an automatic approach in order to give 
an “optimal” sectoring for the whole airspace which 
could be refined by experts. 
Before specifying what is a good sectoring, con- 
trol workload on a sector has to be defined. Accord- 
ing to the controllers themselve, workload can be di- 
vided into three parts which correspond respectively 
to the conflict workload, the coordination workload 
and the trajectories monitoring workload of the air- 
craft present in the sector : 
o the conflict workload gathers the different actions of 
the controller to solve conflicts ; 
CMAPX : Centre de MathCmatiques appliqukes de I’X 
Laboratoire d’optimisation Globale 
o the coordination workload is the information ex- 
changes between a controller and the controllers in 
charge of the bordering sector or between a controller 
and the pilots when an aircraft crosses a sector bound- 
ary. 
o the monitoring aims at checking the different tra- 
jectories of the aircraft present in the sector. 
Then a good sectoring must have balanced sectors 
according to the control workload and must reduce 
the global coordination workload which depends of the 
traffic flow cut by the sector boundaries. Furthermore 
any sectoring must take some constraints into account 
coming from the Air Traffic Control system : 
a pilot must not encounter the same controller dur- 
ing his flight to prevent superfluous coordinations; this 
means that an aircraft crossing a sector will encounter 
two and only two sector boundaries. Then that syn- 
thesized sectors have to be convex according to the 
routes (route convexity constraints); 
e a sector boundary has to be at least at a given 
distance from each route crossing (safety constraint). 
When a controller has to solve a conflict, he needs a 
minimum amount of time to develop a solution. Each 
controller managing individually his sector, if a sector 
boundary is too close to a crossing point, he is not 
able to solve any conflicts because he has not enough 
time between the coordination step (with the previ- 
ous sector where the aircraft comes from) and the time 
the aircraft reaches the crossing point. The minimum 
delay is fixed at seven minutes and can be converted 
into a distance once the aircraft speed is known. 
e an aircraft ha.s to stay at least a given amount of 
time (a few minutes) in each sector it crosses to give 
enough time to the controller to manage the flight in 
his sector (min stay time constraint). This constraint 
can be expressed by a minimum distance between two 
boundaries cutting the same route link. 
Then the problem we have to solve can be summa- 
rized by the following : 
one consider an air transportation network with flows 
on it inducing a workload spread over the airspace. 
This workload has to be partitioned into IC balanced 
sector in order to minimize coordination and which 
0-7803-4869-9/98 $10.0001998 IEEE 
218 
Authorized licensed use limited to: AMRITA VISHWA VIDYAPEETHAM AMRITA SCHOOL OF ENGINEERING. Downloaded on October 14,2026 at 22:13:27 UTC from IEEE Xplore.  Restrictions apply


<!-- Page 2 -->

space domain 
7- 
I 
I 
I 
I 
underlying network 
Fig. 1. Voronoi diagram in a two dimensional space 
satisfies the route convexity constraint, the safety con- 
straint and the min stay time constraint. 
A first try has been developed in [l] where the three 
dimensional airspace was partitioned into polyhedral 
sectors. This approach was based on Genetic Algo- 
rithm for which the chromosome was describe by Ii' 
points in the airspace (class centers). The positions 
of these K class centers were randomly distributed 
in the airspace for which all the domain points were 
aggregated to their nearest class center. Then, each 
chromosome, synthesized a random three dimensional 
Voronoi diagram (see figure 1) 
Good results have been given by this technique but 
it remains some weak points from the operational 
point of view : 
polyhedral sectors (convex sector in a 3 dimensional 
space) are not adapted for the air traffic because air- 
craft do not stay on a stable three dimensional net- 
work (different climb rates) ; 
operational sectors must have vertical planar 
boundaries to help controllers for coordination of air- 
craft in climb or in 'descent ; 
Voronoi diagrams are well adapted for sectors de- 
sign in 2 or 3 dimensions with space convexity which 
is stronger than route convexity inducing a strong re- 
striction of the statc, 
= s p ace. 
A new approach is now presented which try to cir- 
cumvent the previous drawbacks. Instead of sectoriz- 
ing the physical airspace this new technique partitions 
an underlying network connecting the domain points 
where workload has been registered. 
11. PROBLEM MODELING 
Before creating sectors, the original network has to 
be built by applying the following steps : 
 
219 
A loaded day of traffic is chosen. 
t All the crossings between all the traject,ories are reg- 
istered 
The associated workload is computed for this net- 
work. 
An initial network is created where all the nodes 
represent a crossing (this network is supposed to be 
connected, this mean that each nodes of the network 
can be reached from all the other nodes by an undi- 
rected path). 
All the links greater than 14 minutes are removed 
and stocked in a new set of link. 
The remaining connected components (and their as- 
sociated workloads) are gathered into .a new single 
node (a connected component is a connected sub- 
A new contracted network is created from the two 
new sets of nodes and links. 
graph). 
This new network will be partitioned iinto sectors. 
The classical graph partitioning problem is usually 
defined the following way : 
Let G = (V, E ,  w) be an undirected Connected graph, 
where V = w1, 
02, ..., w, is the set of nod.es, E E V x 
V is the set of edges and w : E + AT defines the 
weight of the edges. The Graph Partitioning Problem 
is to divide the graph into K connected components 
PI ... Pk, such that the sum of the weights of edges 
between the component is minimal, and the weight of 
the components are nearly equal. 
The problem we have to solve is more complex be- 
cause when an edge joining two components is cut, a 
new weight appears on it which is shared by the two 
associated components. This new weight depends on 
the cutting flow on the edge and is summarized by the 
coordination. 
This means that the global weights of the network 
before and after partitioning are not the same (the 
later being heavier). So, the balance for the a priori 
partitioning (before cutting the edges) is not the same 
as the balance for the a posteriori partitioning (after 
cutting the edge). 
Constraint satisfaction 
Route convexity constraint Each sector being syn- 
thesized by a connected component of a network build 
from the routes actually used (supposed to be the min 
distance route in the network) this constraint is nat- 
urally satisfied. 
Safety constraint and min stay time constraint Those 
constraints are partially satisfied by construction of 
the network where all the small links have been re- 
moved. For the longer links (link in the new network), 
uthorized licensed use limited to: AMRITA VISHWA VIDYAPEETHAM AMRITA SCHOOL OF ENGINEERING. Downloaded on October 14,2026 at 22:13:27 UTC from IEEE Xplore.  Restrictions apply


<!-- Page 3 -->

the possible cuts are forced to be in a central zone of 
the edges, 7 minutes flight distant from both extrem- 
ities. 
Discrete graph partitioning is a classical NPHARD 
problem [a] and then no polynomial algorithm has 
been identified to solve it. So, the K graph parti- 
tioning is usually investigated by iteratively applying 
a bi-partitioning heuristic on the successive created 
subcomponents[3], [4], which is definitively a subopti- 
mal approach. Even, for the bi-partitioning problem, 
the most powerful heuristic developed by Goemans 
and Williamson [5] ensure to be at least at $0 per- 
cents from the optimum. 
So, according to the size of our network (about 1000 
nodes), classical combinatorial optimization is not rel- 
evant and stochastic optimization seems to be more 
suitable. 
111. EVOLUTIONARY 
ALGORITHM 
A. Introduction 
Evolutionary algorithms (EAs) are heuristic com- 
puter search techniques whose mechanics are based 
upon the principles of natural selection found in the 
biological world [6], [7], [$I, [9], [lo], [ll]. They have 
be used to obtain solutions to a diverse set of known 
NP-hard problems including task scheduling, graph- 
theoretical problems, VLSI layout, automatic con- 
trol, numerical integration, etc .... Empirical evidence 
strongly suggests that EAs can outperform other opti- 
mization techniques such as simulated annealing [12]. 
Before an EA can be run, a suitable coding for the 
problem must be devised. A fitness function is also 
required, which assigns a figure of merit to each coded 
solution. During the run, parents must be selected 
and recombined to generate offspring. These aspects 
are described below. 
B. Data Coding 
This step consists of converting each point of the 
state domain into a chromosome used by the Evolu- 
tionary Algorithm. It is assumed that a potential solu- 
tion may be represented as a set of parameters. These 
parameters (known as genes) are joined together to 
form a string of values (often referred to as chromo- 
some), In genetic terms, the set of parameters rep- 
resented by a particular chromosome is referred to as 
the genotype. The genotype contains the information 
required to construct an organism which is referred to 
as the phenotype. In our problem, the state variables 
(which contain all the information needed to define 
I@* 
3 
10 
CHROMOSOME 
lg 
9 
9
8
 
10 
220 
Fig. 2 .  Coding of the chromosome 
STEP 1 
STEP 3 
B 
@ 
B 
A STEP 2 
STEP 4 
B 
Fig. 3. Random graph partitioning 
the connected components) consist of the partition of 
the set of nodes into subsets, each node belonging to 
one and only one subset (with no empty subset). Fur- 
thermore, a power factor is associated to each subset 
to define the limit between two different components 
(see figure 2). 
To create an initial population of individuals (ran- 
dom graph partitioning), the following steps are ap- 
plied (see figure 3) : 
1. K different nodes are randomly selected from the 
network ( K  represent the number of connected com- 
ponents ( 2  in the example)). Those nodes are the 
initial K connected components and are then labeled 
with different symbols ( A  and B here) ; 
2. the neighbors of a component i (i = l..K) are 
checked (a node is said to be a neighbor of a con- 
nected component if there is a link between this node 
and a node belonging to the connected component). 
If this node is free, then it is associated to the compo- 
nent i else this node is already associated to another 
uthorized licensed use limited to: AMRITA VISHWA VIDYAPEETHAM AMRITA SCHOOL OF ENGINEERING. Downloaded on October 14,2026 at 22:13:27 UTC from IEEE Xplore.  Restrictions apply


<!-- Page 4 -->

component and the link joining the current compo- 
nent to the neighbor node is randomly cut into two 
segments. 
3. step 2 is repeated till all the nodes of the network 
are labeled. 
This process enable the creation of an initial popu- 
lation of random graph partition into connected com- 
ponents which must be now evaluated with the fitness 
function. 
C. Fitness Function 
Given a particular chromosome, the fitness func- 
tion returns a single numerical “fitness”, or “figure 
of merit”, which is supposed to be proportional to 
the “utility” or “ability” of the individual which that 
chromosome represents. In our application, the two 
objective of sectors balancing (fb) and minimization 
of coordination (fc) are gathered into a single fitness 
in the following wa‘y : 
., k=K 
1 
f,(chrom) = - wc(k) 
k=l 
W 
and 
k = K  
w = 
w(k) 
k=l 
cl! E [o, 11; 
w(k) control worliload in the sector k ;  
wc(k) coordination workload in the sector k .  
D. Reproduction 
During the reproductive phase of the EA, individu- 
als are selected from the population and recombined, 
producing offspring which will comprise the next gen- 
eration. Parents are selected randomly from the pop- 
ulation using a scheme which favors the more fit in- 
dividuals (“Stochastic Remainder Without Replace- 
ment Selection”). Good individuals will probably be 
selected several times in a generation, poor ones may 
not be at all. 
E. Recombination Operators 
When a populakion has been created and the 
best individuals selected, the associated diversity de- 
creased. 
To improve this diversity and to have a 
Fig. 4. Mutation operators 
Medium Mutation 
Unainnectcd compenent 
Fig. 5. Structure of the test netvvork 
chance to explore new regions of the state domain, dif- 
ferent recombination operators are randomly applied. 
These operator are stochastic, and modified more or 
less the structure of the chromosome. In our applica- 
tion crossover and mutation operators have been de- 
veloped but only mutation has been applied because 
offsprings generated by crossover needed repairing in 
order to respect constraints. Repairing operator was 
very penalizing and then has been abandoned. 
Mutation operators can be classified into three cat- 
egories (see figure 4) : 
1. Strong mutation. This operator modified all the 
connected components by randomly choosing K new 
initial nodes and propagating the new components as 
for the initialization process; 
2. Medium mutation. This mutation consists in sta- 
tistically selecting the most unbalanced component 
in the chromosome and to (statistically) identify the 
neighboring component which will better correct the 
weight of the current component by exchanging one 
node. After applying this operator one must check 
that the component which loses one node is still con- 
nected. As a matter of fact, this operator can break 
the connectivity as it is shown in the figure 5 
Then the mutation will be accepted only if the new 
associated component is still connected. To check this 
property, a connectedness algorithm is (applied to the 
22 1 
Authorized licensed use limited to: AMRITA VISHWA VIDYAPEETHAM AMRITA SCHOOL OF ENGINEERING. Downloaded on October 14,2026 at 22:13:27 UTC from IEEE Xplore.  Restrictions apply


<!-- Page 5 -->

10000 
9000 
8000 
7000 
6000 
5000 
4000 
3000 
2000 
1000- 
- 
- 
- 
- 
- 
- 
- 
- 
01 
‘
/
“
“
x
’
 
0 
1000 
2000 
3WO 4000 
5000 
6000 
7000 8000 
9000 
Fig. 6. Symmetrical test network 
suspected component. The basic step of this algo- 
rithm is the fusion of adjacent vertices. We starts 
with some vertex in the graph and fuse all vertices 
that are adjacent to it. Then we take the fused vertex 
and again fuse with it all those vertices that are adja- 
cent to it now. This process of fusion is repeat until no 
more vertices can be fused. This indicates that a con- 
nected component has been “fused” to a single vertex. 
If this exhausts every vertex in the initial graph, the 
graph is connected. 
3. Weak mutation. This operator works the same way 
as the previous one but only the respective power fac- 
tor are modify on the two selected components (no 
repairing is needed). 
When a Medium or a Weak mutation has been de- 
cided, the stochastic balancing process induced by 
there application is applied several times in order to 
speed up the convergence on the first part of the cri- 
terium (balancing). 
IV. APPLICATION 
TO TEST NETWORKS 
This method has been successively applied to dif- 
ferent kind of networks with several hundred nodes. 
To investigate the performance of the algorithm, a se- 
rie of networks with exact solutions have been used. 
In all cases, the expected exact solution have been 
found but sometime further exact solution have been 
discover by the sharing mechanisms. Figures 6 ,  7, 
represent two test networks with exact solutions (324 
nodes and 400 nodes respectively). 
In the first one, an exact solution with 81 compo- 
nents can be be identified (this symmetrical solution is 
trivial for a human being because of our brain ability 
to investigate symmetries); in the second one an exact 
solution with 100 components has been hidden in this 
Fig. 7. Random test network 
0 
Fig. 8. Results 
random network. From the computer, both networks 
represent the same difficulty but for a human being 
the first one is much more easier. The associated EA 
parameters were the followings : 
o population size : 100 
o number of generations : 100 
o probability of mutation : 0.7 
o sharing (an adaptative clusterised sharing has been 
used) : yes 
o ellitism : yes 
The associated fitness evolution (best and average 
fitness on population for each generation) are given on 
figure 8 for the symmetrical network and on figure 9 
for the random network. 
In both cases, the fitness reaches “1.0” which is the 
optimum according to the fitness calculation. The 
large evolution steps are due to the random balanc- 
ing process during the medium and weak mutations. 
The execution time was about of 10 minutes for both 
network on a Pentium (133 Mhz). 
222 
uthorized licensed use limited to: AMRITA VISHWA VIDYAPEETHAM AMRITA SCHOOL OF ENGINEERING. Downloaded on October 14,2026 at 22:13:27 UTC from IEEE Xplore.  Restrictions apply


<!-- Page 6 -->

0.9 
Fig. 9. Results 
V. CONCLUSION 
This new approach have given very good results and 
seems to be very well adapted to the air network par- 
titioning problem. It respects the major operational 
constraints (the synthesized sectors met the route con- 
vexity constraint (not the space convexity), the safety 
constraint and the rnin stay time constraint) and can 
generate three dimensional sectors with planar ver- 
tical boundaries after applying an algorithm which 
synthesis spatial envelops from connected components 
(this aspect has not been develop for concision). Fur- 
thermore, it circumvents the weak points of the first 
approach[l] by working on the network itself instead of 
the geographical airspace. The method used to create 
the initial network depends only of the traffic itself 
and can investigate organized traffic or Free Route’ 
traffic. 
Having now a good method to sectorize airspace, 
the workload definition has to be refined in a way to 
be more realistic. 
REFERENCES 
[l] Daniel Delahaye, .Jean-Marc Alliot, Marc Schoenauer, and 
Jean-Loup Farges, 
“Genetic algorithms for partitioning 
airspace,” in Proceedings of the Tenth IEEE Conference 
on Artificial Intelligence Application. IEEE, 1994. 
[a] M.R Garey and C1.S Johnson, Computers and Intractabil- 
ity. A Guide to the Theory of NP-Completeness, Freeman, 
W.H and Compamy, 1979. 
[3] 
Chung-Kuan Cheng, 
“The optimal partitioning of net- 
works,” Networks, vol. 22, pp. 297-315, 1992. 
[4] B Hendrickson and R Leland, “An improved spectral graph 
partitioning algofiithm for algorithm for mapping pararrel 
computations,” SIAM. J; Sci. Comput, vol. 16, pp. 452- 
469, 1995. 
[5] M.X Goemans and D.P Williamson, “Improved approxi- 
mation algorithms for maximum cut and satisfiability prob- 
lems using semidefinite programming,” in Proceedings of 
the 26th Symposium on the Theory of Computing, 1994. 
D.E Goldberg, Genetic Algorithms in Search, Optimization 
and Machine Learning, Addison Wesley, 11989, ISBN: 0- 
201- 15767-5. 
[7] Back Thomas, 
Evolutionary Algorithms in Theory and 
Practice, Oxford University Press, 1996. 
[8] L.J Fogel, A.J Owens, and M.J Walsh, A.rtificia1 Intelli- 
gence Through Simulated Evolution, Wiley and sons. NY, 
1966. 
[9] D.B Fogel, Evolutionary Computation. Toward a new Phi- 
losophy of Machine Intedligenc e, IEEE press, 1994. 
[IO] Z 
Michalewicz, 
Genetic Algorithms+Data Struc- 
tures = Evoultion Programs, Pringer-Verlag, 1992. 
[ll] H.P Schwefel, Evolution and Optimum Seeking, Wiley, 
New York, 1995. 
[12] E Aarts and J Korst, Simulated annealing and Boltzmann 
machines, Wiley and sons, 1989, ISBN: 0-471-92146-7. 
[6] 
*In Free Flight environment, aircraft follow direct routes 
between origins and destinations without staying on the air 
network 
223 
Authorized licensed use limited to: AMRITA VISHWA VIDYAPEETHAM AMRITA SCHOOL OF ENGINEERING. Downloaded on October 14,2026 at 22:13:27 UTC from IEEE Xplore.  Restrictions apply
