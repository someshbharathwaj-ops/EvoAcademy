---
title: "Differential Evolution"
source_id: "differential_evolution"
source_type: "documentation"
authors:
  - "EvoAcademy Project Team"
publication_year: 2026
publisher_or_journal: "EvoAcademy Knowledge Archive"
license: "CC-BY-4.0"
tags:
  - "differential-evolution"
  - "continuous-optimization"
  - "vector-differences"
  - "metaheuristics"
---

# Differential Evolution

Differential Evolution (DE), proposed by Rainer Storn and Kenneth Price in 1997, is a simple yet potent population-based stochastic global optimizer for continuous numerical optimization problems over $\mathbb{R}^D$.

Unlike standard Genetic Algorithms that rely on predetermined mutation step distributions, DE uses vector differences between randomly sampled population members to scale its search perturbations.

## The Canonical DE/rand/1/bin Variant

The standard naming taxonomy for DE strategies is `DE/x/y/z`, where:
- `x` identifies the base vector selection method (e.g. `rand` or `best`).
- `y` specifies the number of difference vectors used (typically `1` or `2`).
- `z` denotes the crossover scheme (`bin` for binomial, `exp` for exponential).

In `DE/rand/1/bin`, for each target vector $\mathbf{x}_{i, G}$ in generation $G$, the search executes three sequential operations: mutation, crossover, and greedy selection.

### 1. Mutation

Three distinct agents $\mathbf{x}_{r1}, \mathbf{x}_{r2}, \mathbf{x}_{r3}$ are drawn uniformly from the current population such that $r_1 \neq r_2 \neq r_3 \neq i$. A donor (mutant) vector $\mathbf{v}_{i, G}$ is formed:

$$\mathbf{v}_{i, G} = \mathbf{x}_{r1, G} + F \cdot (\mathbf{x}_{r2, G} - \mathbf{x}_{r3, G})$$

where $F \in (0, 2]$ is the differential mutation scale factor, commonly chosen in the range $[0.4, 0.9]$.

### 2. Binomial Crossover

To enhance diversity, components of the target vector $\mathbf{x}_{i, G}$ and mutant vector $\mathbf{v}_{i, G}$ are blended to form a trial vector $\mathbf{u}_{i, G}$:

$$u_{j, i, G} = \begin{cases} v_{j, i, G} & \text{if } \text{rand}_j(0, 1) \le C_r \text{ or } j = j_{\text{rand}} \\ x_{j, i, G} & \text{otherwise} \end{cases}$$

Here, $C_r \in [0, 1]$ represents the crossover rate, and $j_{\text{rand}} \in \{1, \dots, D\}$ guarantees that the trial vector inherits at least one parameter from the mutant vector.

### 3. Greedy Selection

The trial vector $\mathbf{u}_{i, G}$ is evaluated against objective function $f$. A strict one-to-one deterministic replacement selects the survivor for generation $G+1$:

$$\mathbf{x}_{i, G+1} = \begin{cases} \mathbf{u}_{i, G} & \text{if } f(\mathbf{u}_{i, G}) \le f(\mathbf{x}_{i, G}) \text{ (for minimization)} \\ \mathbf{x}_{i, G} & \text{otherwise} \end{cases}$$

### Implementation Reference

```python
def de_rand_1_bin(cost_func, bounds, pop_size=50, max_iter=200, F=0.8, Cr=0.9):
    dim = len(bounds)
    pop = [np.random.uniform(b[0], b[1], dim) for _ in range(pop_size)]
    fitness = [cost_func(ind) for ind in pop]

    for it in range(max_iter):
        for i in range(pop_size):
            idxs = [idx for idx in range(pop_size) if idx != i]
            r1, r2, r3 = np.random.choice(idxs, 3, replace=False)
            
            # Mutation
            mutant = pop[r1] + F * (pop[r2] - pop[r3])
            
            # Crossover
            trial = np.copy(pop[i])
            j_rand = np.random.randint(0, dim)
            for j in range(dim):
                if np.random.rand() <= Cr or j == j_rand:
                    trial[j] = mutant[j]
                    
            # Greedy selection
            trial_fit = cost_func(trial)
            if trial_fit <= fitness[i]:
                pop[i] = trial
                fitness[i] = trial_fit

    best_idx = int(np.argmin(fitness))
    return pop[best_idx], fitness[best_idx]
```
