"""
Recovered from Appendix A of the 2025 HiMCM submission,
Team #17032.

Original algorithm preserved. Machine-specific input path
omitted pending recovery of the original normalized dataset.
See the paper's Report on Use of AI.
"""

import numpy as np


def kendall_tau_from_ranks(r1, r2):
    n = len(r1)
    C = D = 0

    for i in range(n - 1):
        for j in range(i + 1, n):
            s1 = np.sign(r1[i] - r1[j])
            s2 = np.sign(r2[i] - r2[j])

            if s1 * s2 > 0:
                C += 1
            elif s1 * s2 < 0:
                D += 1

    denom = 0.5 * n * (n - 1)
    return (C - D) / denom if denom else 0.0


def rank_descending(scores):
    order = np.argsort(-scores)
    ranks = np.empty_like(order)
    ranks[order] = np.arange(1, len(scores) + 1)
    return ranks


def weighted_sum_scores(X, w):
    return X @ w


def weight_perturbation_stability(
    X,
    w_base,
    scorer=weighted_sum_scores,
    delta=0.05,
    n_iter=1000,
    random_state=42
):
    rng = np.random.default_rng(random_state)
    w_base = np.asarray(w_base, dtype=float).ravel()

    if (w_base < 0).any() or len(w_base.shape) != 1:
        raise ValueError("Invalid base weights.")

    w_base = w_base / w_base.sum()

    base_scores = scorer(X, w_base)
    base_ranks = rank_descending(base_scores)
    taus = np.empty(n_iter, dtype=float)

    for m in range(n_iter):
        noise = rng.uniform(
            1 - delta, 1 + delta,
            size=w_base.size
        )

        w_pert = w_base * noise
        w_pert = np.clip(w_pert, 0, None)
        w_pert = w_pert / w_pert.sum()

        scores_m = scorer(X, w_pert)
        ranks_m = rank_descending(scores_m)

        taus[m] = kendall_tau_from_ranks(
            base_ranks, ranks_m
        )

    mean_tau = float(taus.mean())
    std_tau = float(taus.std(ddof=1))

    ci_low = mean_tau - 1.96 * std_tau / np.sqrt(n_iter)
    ci_high = mean_tau + 1.96 * std_tau / np.sqrt(n_iter)

    return {
        "mean_tau": mean_tau,
        "std_tau": std_tau,
        "ci95": (float(ci_low), float(ci_high)),
        "taus": taus,
        "base_scores": base_scores,
        "base_ranks": base_ranks
    }
