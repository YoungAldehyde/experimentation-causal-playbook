"""Campaign decisions and three separate counterfactual designs."""

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import binomtest, norm
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.neighbors import NearestNeighbors


def campaign(seed=36, n=24000):
    r = np.random.default_rng(seed)
    t = r.binomial(1, 0.5, n)
    history = r.gamma(2, 90, n)
    recency = r.integers(1, 13, n)
    base = expit(-3.7 + 0.004 * history - 0.07 * recency)
    y = r.binomial(1, base + t * np.where(recency > 6, 0.023, -0.003))
    visit = np.maximum(y, r.binomial(1, 0.17 + 0.012 * t))
    return pd.DataFrame(
        dict(
            t=t,
            history=history,
            recency=recency,
            conversion=y,
            visit=visit,
            spend=y * r.lognormal(3.8, 0.6, n),
        )
    )


def hillstrom(path):
    d = pd.read_csv(path)
    groups = d.segment.str.lower().str.replace("[^a-z]", "", regex=True)
    keep = groups.isin(["mensemail", "noemail"])
    x = d.loc[keep, ["history", "recency", "conversion", "visit", "spend"]].copy()
    x["t"] = (groups[keep] == "mensemail").astype(int)
    if x.isna().any().any() or x.t.nunique() != 2:
        raise ValueError("Expected both randomized arms without missing values")
    return x.reset_index(drop=True)


def size(p, delta, alpha=0.05, power=0.8):
    if not 0 < p < p + delta < 1:
        raise ValueError("Use feasible rates")
    q = p + delta
    pooled = (p + q) / 2
    return int(
        np.ceil(
            (
                (
                    norm.ppf(1 - alpha / 2) * np.sqrt(2 * pooled * (1 - pooled))
                    + norm.ppf(power) * np.sqrt(p * (1 - p) + q * (1 - q))
                )
                / delta
            )
            ** 2
        )
    )


def difference(y, t, alpha=0.05):
    y, t = np.asarray(y), np.asarray(t)
    a, b = y[t == 1], y[t == 0]
    if min(len(a), len(b)) < 2:
        raise ValueError("Insufficient arm size")
    effect = a.mean() - b.mean()
    se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    return (
        effect,
        effect - norm.ppf(1 - alpha / 2) * se,
        effect + norm.ppf(1 - alpha / 2) * se,
    )


def cuped(y, x):
    x, y = np.asarray(x), np.asarray(y)
    centered = x - x.mean()
    theta = (
        centered @ (y - y.mean()) / (centered @ centered) if centered @ centered else 0
    )
    return y - theta * centered


def decision(d):
    p = binomtest(int(d.t.sum()), len(d), 0.5).pvalue
    raw = difference(d.conversion, d.t)
    adj = cuped(d.conversion, d.history)
    adjusted = difference(adj, d.t)
    visit = difference(d.visit, d.t, 0.025)
    spend = difference(d.spend, d.t, 0.025)
    ship = (
        p >= 0.01
        and min(d.t.value_counts()) >= size(0.04, 0.01)
        and raw[1] > 0
        and raw[0] >= 0.01
    )
    ship = ship and visit[1] > -0.02 and spend[1] > -0.5
    return dict(
        srm=p,
        raw=raw,
        adjusted=adjusted,
        visit=visit,
        spend=spend,
        reduction=1 - np.var(adj) / np.var(d.conversion),
        ship=ship,
    )


def qini(d):
    train, test = train_test_split(d, test_size=0.4, random_state=82, stratify=d.t)
    features = ["history", "recency"]
    preds = []
    for arm in (0, 1):
        z = train[train.t == arm]
        model = HistGradientBoostingClassifier(
            max_leaf_nodes=5, max_iter=35, random_state=72
        )
        model.fit(z[features], z.conversion)
        preds.append(model.predict_proba(test[features])[:, 1])
    ordered = test.iloc[np.argsort(preds[0] - preds[1], kind="stable")]
    assigned = ordered.t.to_numpy()
    y = ordered.conversion.to_numpy()
    # Propensity-weighted incremental gains with a 50/50 randomized design.
    cumulative = np.r_[0, np.cumsum(2 * y * (2 * assigned - 1))]
    x = np.linspace(0, 1, len(cumulative))
    random = x * cumulative[-1]
    return x, cumulative, random


def rollout(seed=87, n=4000):
    r = np.random.default_rng(seed)
    x = r.normal(size=(n, 2))
    treated = r.binomial(1, expit(0.75 * x[:, 0] - 0.4 * x[:, 1])).astype(bool)
    level = 10 + x[:, 0] * 2 - x[:, 1]
    pre2 = level + r.normal(size=n)
    pre1 = level + 0.4 + r.normal(size=n)
    after = level + 0.8 + r.normal(size=n) + 0.8 * treated
    did = difference(after - pre1, treated)
    trend = difference(pre1 - pre2, treated)
    propensity = LogisticRegression().fit(x, treated).decision_function(x)
    neighbors = NearestNeighbors(n_neighbors=1).fit(propensity[~treated, None])
    distance, idx = neighbors.kneighbors(propensity[treated, None])
    keep = distance[:, 0] < 0.2 * propensity.std()
    left = np.flatnonzero(treated)[keep]
    right = np.flatnonzero(~treated)[idx[keep, 0]]
    spread = np.sqrt((x[treated].var(axis=0) + x[~treated].var(axis=0)) / 2)
    balance = np.c_[
        (x[treated].mean(0) - x[~treated].mean(0)) / spread,
        (x[left].mean(0) - x[right].mean(0)) / spread,
    ]
    return did, trend, (after[left] - after[right]).mean(), balance, keep.mean()


def geo(seed=47):
    rng = np.random.default_rng(seed)
    donors = np.cumsum(rng.normal(size=(30, 5)), axis=0)
    target = donors @ np.array([0.1, 0.3, 0, 0.6, 0]) + rng.normal(0, 0.1, 30)
    target[20:] += 1.5
    fit = minimize(
        lambda w: np.mean((donors[:20] @ w - target[:20]) ** 2),
        np.ones(5) / 5,
        bounds=[(0, 1)] * 5,
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1},
    )
    if not fit.success:
        raise RuntimeError(fit.message)
    gap = target - donors @ fit.x
    return np.sqrt(np.mean(gap[:20] ** 2)), gap[20:].mean(), fit.x
