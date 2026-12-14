import argparse
from pathlib import Path
import matplotlib.pyplot as plt
from analysis import campaign, hillstrom, qini, decision, rollout, geo, difference, size


def interval(values):
    effect, lower, upper = values
    return f"{effect:+.3f} [{lower:+.3f}, {upper:+.3f}]"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--hillstrom")
    path = parser.parse_args().hillstrom
    d = hillstrom(path) if path else campaign()
    label = "Hillstrom" if path else "Synthetic data"
    a = decision(d)
    out = Path("reports")
    out.mkdir(exist_ok=True)
    lines = [
        f"# {label} · {'Expand' if a['ship'] else 'Hold'}",
        "",
        f"{len(d):,} people. Minimum {size(0.04, 0.01):,} per arm. Allocation test p = {a['srm']:.3f}.",
        "",
        "Effects are treatment minus control. Conversion and visit are proportions. Spend is per assigned customer.",
        "",
        "| Outcome | Estimate and interval |",
        "| --- | --- |",
    ]
    for key in ("raw", "adjusted", "visit", "spend"):
        lines.append(f"| {key} | {interval(a[key])} |")
    lines += [
        "",
        f"CUPED outcome variance reduction {a['reduction']:.2%}. Primary intervals are 95%. Guardrail intervals are 97.5%.",
        "",
        "## Exploratory conversion lift by prior spend",
        "",
    ]
    for group, x in d.groupby(d.history.ge(150)):
        lines.append(
            f"- {'150 and up' if group else 'Under 150'} ({len(x):,} people) {interval(difference(x.conversion, x.t))}"
        )
    x, lift, base = qini(d)
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.plot(x, lift, label="T-learner", color="#126456")
    ax.plot(x, base, "--", label="Random order", color="grey")
    ax.set(xlabel="Fraction contacted", ylabel="Estimated additional purchases")
    ax.set_title(label + " | Cumulative incremental purchases")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / "chart.png")
    did, pre, matched, balance, coverage = rollout()
    rms, gap, weights = geo()
    lines += [
        "",
        "![Propensity-weighted Qini curve](chart.png)",
        "",
        "## Separate synthetic rollouts",
        "",
        f"- App change, true effect +0.80. Difference in differences {interval(did)}.",
        f"- Prior differential change {interval(pre)}. One quiet pre-period cannot prove parallel trends.",
        f"- Matching estimate {matched:.3f} with {coverage:.1%} treated coverage.",
        f"- Geo intervention, true effect +1.50. Pre-period RMSE {rms:.3f}, average post-period gap {gap:.3f}.",
        "",
        "| Standardized difference | Before | Matched |",
        "| --- | ---: | ---: |",
    ]
    for feature, (before, after) in zip(["Activity", "Tenure"], balance):
        lines.append(f"| {feature} | {before:.3f} | {after:.3f} |")
    (out / "results.md").write_text("\n".join(lines) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
