"""Firth penalised logistic regression with profile penalised-likelihood inference."""
import numpy as np
from scipy.optimize import brentq
from scipy.stats import chi2

# Some macOS BLAS builds raise spurious floating-point flags in matmul; results are checked for finiteness below.
np.seterr(divide="ignore", over="ignore", invalid="ignore")

def _pll(X, y, b):
    eta = X @ b
    p = 1 / (1 + np.exp(-eta))
    W = p * (1 - p)
    _, logdet = np.linalg.slogdet(X.T @ (X * W[:, None]))
    return float(np.sum(y * eta - np.logaddexp(0, eta)) + 0.5 * logdet)

def fit(X, y, fixed=None, start=None, tol=1e-9, max_iter=500):
    """fixed = (index, value) holds one coefficient constant."""
    n, k = X.shape
    b = np.zeros(k) if start is None else start.copy()
    free = np.arange(k)
    if fixed is not None:
        b[fixed[0]] = fixed[1]
        free = np.delete(free, fixed[0])
    ll = _pll(X, y, b)
    for _ in range(max_iter):
        p = 1 / (1 + np.exp(-(X @ b)))
        W = p * (1 - p)
        info = X.T @ (X * W[:, None])
        inv = np.linalg.inv(info)
        h = W * np.einsum("ij,jk,ik->i", X, inv, X)
        U = X.T @ (y - p + h * (0.5 - p))
        step = np.zeros(k)
        step[free] = np.linalg.solve(info[np.ix_(free, free)], U[free])
        step *= min(1, 5 / max(np.abs(step).max(), 1e-12))
        f = 1.0
        while _pll(X, y, b + f * step) < ll - 1e-12 and f > 1e-8:
            f /= 2
        b = b + f * step
        new = _pll(X, y, b)
        if not np.isfinite(new):
            raise RuntimeError("non-finite penalised likelihood")
        if np.abs(f * step).max() < tol:
            return b, new
        ll = new
    raise RuntimeError("Firth fit did not converge")

def odds_ratio(X, y, j):
    b, ll = fit(X, y)
    crit = chi2.ppf(0.95, 1)
    def g(v):
        return 2 * (ll - fit(X, y, fixed=(j, v), start=b)[1]) - crit
    lo, hi = b[j] - 0.5, b[j] + 0.5
    while g(lo) < 0: lo -= 1
    while g(hi) < 0: hi += 1
    p = chi2.sf(2 * (ll - fit(X, y, fixed=(j, 0.0), start=b)[1]), 1)
    return tuple(np.exp([b[j], brentq(g, lo, b[j]), brentq(g, b[j], hi)])) + (float(p),)
