# Did the campaign cause more purchases?

A product team wants to decide whether to send an email to everyone. This exercise checks whether the email increased purchases, then asks how a team could study a rollout without random assignment.

**Expand the campaign in this simulation.** In this simulated test, about 10 additional people purchased per 1,000 assigned to email. The 95% interval runs from about 5 to 15 additional buyers. The visit and spending checks also passed. A targeting policy needs its own experiment.

![Who responds first when people are ranked by predicted uplift](reports/chart.png)

**[Read the decision and Qini curve](reports/results.md)** · [Fill in the PM readout](docs/experiment_readout_template.md) · [Campaign notebook](notebooks/campaign.ipynb) · [Rollout notebook](notebooks/rollouts.ipynb)

| Decision | Method | Main risk |
| --- | --- | --- |
| Can we trust the split? | Sample size and assignment ratio checks | A logging problem can masquerade as lift. |
| Should we expand? | Mean difference, confidence bounds, CUPED and guardrails | Adjusting for a post-send variable can bias the result. |
| Who might benefit? | One exploratory split at 150 in prior spending and a held-out T-learner | Segment noise and overfitting can reverse an apparent advantage. |
| What if rollout was selective? | Difference-in-differences, propensity matching or synthetic control | Trend breaks, unmeasured differences and poor donor fit each need separate diagnostics. |

The default run generates a randomized campaign and a separate nonrandom app rollout. The two datasets answer different questions. [Assumptions and decision criteria](docs/design.md) explain which results can support a decision.

## Optional Hillstrom analysis

The one percentage point planning assumption belongs to this synthetic example. A lower base rate such as Hillstrom’s needs a separate effect threshold and sample-size calculation.

For the [2008 MineThatData challenge by Kevin Hillstrom](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html), supply an authorized local copy with `python run.py --hillstrom data/hillstrom.csv`. The comparison retains Mens E-Mail and No E-Mail. The third arm is outside this prespecified contrast. The repository includes no Hillstrom data. Check redistribution rights before sharing outputs. The app rollout remains synthetic.

## Run it

Use Python 3.11 in a fresh virtual environment. The default run uses seeded synthetic data and needs no account.

```sh
python -m pip install -r requirements.txt
python run.py
python -m pytest -q
```

Open [the generated report](reports/results.md) or see the [latest verification run](https://github.com/YoungAldehyde/experimentation-causal-playbook/actions). The two notebooks can also be opened in a Python 3.11 Jupyter environment.

## 한국어 요약

이메일이 실제 구매를 늘렸는지 무작위 실험으로 확인하고 발송 확대 여부를 판단합니다. 무작위 배정이 어려운 경우를 위해 별도의 합성 앱 출시 사례에서 세 가지 준실험 방법도 비교합니다.
