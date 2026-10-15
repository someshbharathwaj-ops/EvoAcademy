---
title: "Genetic Operators: Selection, Crossover, and Mutation"
source_id: "genetic_operators"
source_type: "documentation"
authors:
  - "EvoAcademy Project Team"
publication_year: 2026
publisher_or_journal: "EvoAcademy Knowledge Archive"
license: "CC-BY-4.0"
tags:
  - "genetic-operators"
  - "selection"
  - "crossover"
  - "mutation"
---

# Genetic Operators: Selection, Crossover, and Mutation

Genetic operators govern how information is transmitted, combined, and perturbed across evolutionary generations. Balances between exploration (discovering new basins of attraction) and exploitation (refining known optima) are determined by operator selection and parameterization.

## Selection Operators

Selection focuses reproductive resources toward superior genotypes:

1. **Tournament Selection**:
   Subsets of size $k$ individuals are sampled uniformly with replacement from the population. The individual with highest fitness wins the tournament. Tournament size $k$ provides direct, scale-invariant control of selection pressure:
   - Small $k$ (e.g. $k=2$) maintains high diversity and low pressure.
   - Large $k$ (e.g. $k=7$) imposes intense selection pressure.

2. **Roulette Wheel (Fitness Proportionate) Selection**:
   Probability is proportional to raw fitness score $p_i = f_i / \sum f_k$. Susceptible to premature convergence in the presence of dominant super-individuals and loss of pressure when fitness values differ marginally.

3. **Linear Rank Selection**:
   Individuals are sorted from worst (rank 1) to best (rank $N$). Selection probabilities are assigned linearly based on rank rather than raw objective magnitude:

$$P(\text{rank } i) = \frac{1}{N} \left( \eta^{-} + (\eta^{+} - \eta^{-}) \frac{i - 1}{N - 1} \right)$$

where $\eta^{+}$ and $\eta^{-}$ represent the maximum and minimum expected offspring counts ($1 \le \eta^{+} \le 2$).

## Crossover Operators (Recombination)

Crossover combines information from two or more parent chromosomes to generate novel offspring:

- **Single-Point Crossover**: Chooses an index $k \in \{1, \dots, L-1\}$ and exchanges tails between parents. Can suffer from positional bias against binding distant bits together.
- **Uniform Crossover**: Decides bit-by-bit independently with swap probability $p_{\text{swap}} = 0.5$ whether offspring inherits parent 1 or parent 2 allele. Eliminates positional bias at the expense of higher disruption of compact schemata.
- **Simulated Binary Crossover (SBX)**: Used for real-valued representations $\mathbf{x} \in \mathbb{R}^D$. Mimics single-point binary crossover properties on floating-point vectors using a probability distribution spread parameter $\eta_c$:

$$\beta_q = \begin{cases} (2u)^{\frac{1}{\eta_c + 1}} & \text{if } u \le 0.5 \\ \left(\frac{1}{2(1-u)}\right)^{\frac{1}{\eta_c + 1}} & \text{otherwise} \end{cases}$$

## Mutation Operators

Mutation introduces localized random variations to maintain diversity and escape local optima:

- **Bit-Flip Mutation**: For binary encodings, inverts each bit with independent probability $p_m \approx 1/L$, where $L$ is chromosome bitlength.
- **Gaussian Mutation**: For real-valued variables, adds Gaussian noise $\Delta x \sim \mathcal{N}(0, \sigma^2)$.
- **Polynomial Mutation**: For bounded real-valued variables, applies controlled polynomial perturbation distribution with index parameter $\eta_m$.
