---
title: "Genetic Algorithm Fundamentals"
source_id: "ga_fundamentals"
source_type: "documentation"
authors:
  - "EvoAcademy Project Team"
publication_year: 2026
publisher_or_journal: "EvoAcademy Knowledge Archive"
license: "CC-BY-4.0"
tags:
  - "genetic-algorithms"
  - "evolutionary-computation"
  - "stochastic-search"
---

# Genetic Algorithm Fundamentals

A Genetic Algorithm (GA) is a population-based metaheuristic inspired by Charles Darwin's theory of natural selection. It is widely applied to solve complex combinatorial and continuous optimization problems where analytical gradients are unavailable, noisy, or deceptive.

## The Canonical Evolutionary Cycle

A canonical Genetic Algorithm maintains a population of candidate solutions (individuals or chromosomes) that iteratively evolve across discrete generations. The lifecycle proceeds as follows:

1. **Initialization**: Generate an initial population of $N$ individuals uniformly across the solution space.
2. **Evaluation**: Compute the objective fitness function $f(x)$ for every individual $x$ in the population.
3. **Selection**: Stochastically allocate reproductive opportunities biased toward individuals with superior fitness scores.
4. **Crossover (Recombination)**: Pair selected parents to exchange genetic substrings, producing offspring candidate solutions.
5. **Mutation**: Apply stochastic perturbations with small probability $p_m$ to preserve genetic diversity and prevent premature convergence.
6. **Replacement**: Form the next generation population from parents and offspring.
7. **Termination Check**: Halt when an optimal fitness is achieved, stagnation occurs, or the maximum generation count is exhausted.

### Algorithmic Formulation

```python
def genetic_algorithm(fitness_func, pop_size=100, max_gen=1000, p_c=0.8, p_m=0.01):
    population = initialize_population(pop_size)
    best_solution = None

    for generation in range(max_gen):
        fitnesses = [fitness_func(ind) for ind in population]
        best_solution = update_best(population, fitnesses, best_solution)
        
        mating_pool = select_parents(population, fitnesses)
        offspring = []
        for p1, p2 in zip(mating_pool[0::2], mating_pool[1::2]):
            if random.random() < p_c:
                c1, c2 = crossover(p1, p2)
            else:
                c1, c2 = p1.copy(), p2.copy()
            offspring.extend([mutate(c1, p_m), mutate(c2, p_m)])
            
        population = replace_population(population, offspring)
    return best_solution
```

## Chromosome Representations

The mapping between problem phenotypes and algorithmic genotypes is the foundational design choice in evolutionary search:

- **Binary Encodings**: Fixed-length bitstrings $\{0, 1\}^L$, standard in historical canonical GAs and Boolean satisfiability problems.
- **Real-Valued Encodings**: Vectors of floating-point numbers $\mathbf{x} \in \mathbb{R}^D$, well suited for continuous engineering design and neural architecture parameter tuning.
- **Permutation Encodings**: Order-based sequences, essential for combinatorial routing problems like the Travelling Salesperson Problem (TSP) or job-shop scheduling.

## Selection Mechanisms and Fitness Pressure

Selection allocates copies of individuals according to their fitness. The selection probability under Fitness Proportionate (Roulette Wheel) Selection is defined mathematically as:

$$p_i = \frac{f(x_i)}{\sum_{j=1}^{N} f(x_j)}$$

High selection pressure accelerates convergence toward local optima, while low selection pressure promotes exploratory diversity across the fitness landscape.
