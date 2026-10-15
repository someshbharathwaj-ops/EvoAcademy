---
title: "Evolution Strategies and Parameter Adaptation"
source_id: "evolution_strategies"
source_type: "documentation"
authors:
  - "EvoAcademy Project Team"
publication_year: 2026
publisher_or_journal: "EvoAcademy Knowledge Archive"
license: "CC-BY-4.0"
tags:
  - "evolution-strategies"
  - "continuous-optimization"
  - "self-adaptation"
  - "cma-es"
---

# Evolution Strategies and Parameter Adaptation

Evolution Strategies (ES) are a family of stochastic search algorithms designed primarily for continuous parameter optimization in $\mathbb{R}^D$. Developed initially by Ingo Rechenberg and Hans-Paul Schwefel, ES emphasizes Gaussian mutation and endogenous self-adaptation over crossover.

## Notation and Selection Paradigms

ES algorithms are classified according to population demographics denoted by $(\mu/\rho \mathbin{,} \lambda)$ or $(\mu/\rho + \lambda)$:

- $\mu$: The number of parent individuals selected to produce the next generation.
- $\rho$: The mixing number (number of parents involved in recombination, typically $\rho = 1$ or $\rho = \mu$).
- $\lambda$: The number of offspring generated per generation (typically $\lambda > \mu$, e.g., $\lambda \approx 7 \mu$).
- **Comma Selection $(\mu, \lambda)$**: Offspring exclusively compete for survival. Parents are discarded regardless of fitness. This prevents premature convergence on rugged or non-stationary objective landscapes.
- **Plus Selection $(\mu + \lambda)$**: Parents and offspring pool together into an elitist competition of size $\mu + \lambda$. The best $\mu$ individuals survive.

## Mutation and Self-Adaptation

The core search operator in Evolution Strategies is the additive zero-mean Gaussian perturbation:

$$\mathbf{x}^{(t+1)} = \mathbf{x}^{(t)} + \sigma \cdot \mathcal{N}(\mathbf{0}, \mathbf{I})$$

where $\sigma > 0$ denotes the mutation step size.

### The 1/5th Success Rule

Rechenberg formulated the theoretical 1/5th success rule for $(1 + 1)$-ES on spherical landscapes:
If the ratio of successful mutations exceeds $1/5$, the step size $\sigma$ is increased to accelerate progress; if the success ratio is below $1/5$, $\sigma$ is decreased to refine exploitation:

$$\sigma^{(t+1)} = \begin{cases} \sigma^{(t)} / c & \text{if } p_s > 1/5 \\ \sigma^{(t)} \cdot c & \text{if } p_s < 1/5 \\ \sigma^{(t)} & \text{if } p_s = 1/5 \end{cases}$$

where $c \in [0.8, 0.99]$ is a modulation factor.

## Covariance Matrix Adaptation (CMA-ES)

Modern state-of-the-art continuous optimization frequently employs Covariance Matrix Adaptation Evolution Strategy (CMA-ES). Rather than isotropic scaling, CMA-ES adapts a full covariance matrix $\mathbf{C} \in \mathbb{R}^{D \times D}$, learning problem conditioning and pairwise coordinate correlations:

$$\mathbf{x}_k^{(t+1)} \sim \mathbf{m}^{(t)} + \sigma^{(t)} \cdot \mathcal{N}\left(\mathbf{0}, \mathbf{C}^{(t)}\right), \quad k = 1, \dots, \lambda$$

Here, $\mathbf{m}^{(t)}$ is the weighted mean of the best $\mu$ offspring, and evolution paths accumulate directional momentum over multiple generations to update both $\mathbf{C}$ and scalar step-size $\sigma$.
