---
title: "Multi-Objective Optimization and NSGA-II"
source_id: "multi_objective_nsga2"
source_type: "documentation"
authors:
  - "EvoAcademy Project Team"
publication_year: 2026
publisher_or_journal: "EvoAcademy Knowledge Archive"
license: "CC-BY-4.0"
tags:
  - "multi-objective"
  - "pareto-optimality"
  - "nsga-ii"
  - "crowding-distance"
---

# Multi-Objective Optimization and NSGA-II

In real-world engineering, problems rarely involve a single objective. Multi-Objective Evolutionary Algorithms (MOEAs) address trade-offs between conflicting criteria without collapsing them prematurely into an arbitrary scalar weight sum.

## Pareto Dominance Principles

For a minimization problem with $M \ge 2$ objective functions $f_1(\mathbf{x}), \dots, f_M(\mathbf{x})$:

A solution $\mathbf{u}$ is said to **dominate** solution $\mathbf{v}$ (denoted $\mathbf{u} \prec \mathbf{v}$) if and only if:
1. $\forall m \in \{1, \dots, M\}: f_m(\mathbf{u}) \le f_m(\mathbf{v})$ (solution $\mathbf{u}$ is no worse in any objective), and
2. $\exists m \in \{1, \dots, M\}: f_m(\mathbf{u}) < f_m(\mathbf{v})$ (solution $\mathbf{u}$ is strictly better in at least one objective).

The set of all non-dominated points in objective space is the **Pareto Front**, representing the set of optimal engineering compromises.

## The NSGA-II Framework

The Non-dominated Sorting Genetic Algorithm II (NSGA-II), designed by Kalyanmoy Deb et al., addresses computational complexity, elitism, and parameter-free diversity preservation through two algorithmic mechanics:

### 1. Fast Non-Dominated Sorting

NSGA-II organizes combined population $R_t = P_t \cup Q_t$ of size $2N$ into non-dominated hierarchical fronts $\mathcal{F}_1, \mathcal{F}_2, \dots$:
- $\mathcal{F}_1$ contains solutions not dominated by any other in $R_t$.
- $\mathcal{F}_2$ contains solutions dominated only by individuals in $\mathcal{F}_1$.
- In general, $\mathcal{F}_k$ consists of solutions dominated exclusively by elements of preceding fronts.

The time complexity is $O(M N^2)$, a substantial improvement over the $O(M N^3)$ complexity of early non-dominated sorting algorithms.

### 2. Crowding Distance Assignment

To maintain uniform distribution across the Pareto front without requiring a manual sharing parameter $\sigma_{\text{share}}$, NSGA-II computes a **crowding distance** $d_i$ for each individual within front $\mathcal{F}_k$:

$$d_i = \sum_{m=1}^{M} \frac{f_m(i+1) - f_m(i-1)}{f_m^{\max} - f_m^{\min}}$$

Boundary solutions with minimum and maximum values along each objective dimension are assigned an infinite distance ($d_{\text{boundary}} = \infty$).

### Crowded Comparison Operator

When comparing two candidates $i$ and $j$:
$$i \prec_n j \iff (r_i < r_j) \lor ((r_i = r_j) \land (d_i > d_j))$$
An individual is preferred if it resides in a lower non-dominated rank $r_i$, or if within the same rank, it is located in a less crowded region (higher $d_i$).

```python
def select_nsga2_generation(combined_pop, pop_size):
    fronts = fast_non_dominated_sort(combined_pop)
    next_population = []
    
    for front in fronts:
        calculate_crowding_distance(front)
        if len(next_population) + len(front) <= pop_size:
            next_population.extend(front)
        else:
            remaining_slots = pop_size - len(next_population)
            front.sort(key=lambda ind: ind.crowding_distance, reverse=True)
            next_population.extend(front[:remaining_slots])
            break
            
    return next_population
```
