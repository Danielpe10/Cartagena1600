"""The bake-off's statistics, stdlib only: how sure a figure is, and whether two contestants really differ.

The unit is the seed: one world. A run's figure is the mean over the houses the model played, which share one
city and so are not independent of each other; repeats of one seed are averaged into one figure for that seed,
since they share its world and are not independent either. Contestants play the same seeds, so two of them are
compared seed by seed (a paired comparison): the seed's own luck cancels, and far fewer seeds are needed than for
two unrelated samples. Intervals are 95% unless a caller asks for more, from Student's t, which is honest with
few seeds: with three, the interval is wide, and that width is the answer."""
import math

# Student's t, two-sided 95% (0.975 quantile), by degrees of freedom.
T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
        11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131, 16: 2.120, 17: 2.110, 18: 2.101, 19: 2.093,
        20: 2.086, 21: 2.080, 22: 2.074, 23: 2.069, 24: 2.064, 25: 2.060, 26: 2.056, 27: 2.052, 28: 2.048,
        29: 2.045, 30: 2.042}
Z975 = 1.959964                        # 5% two-sided


def t975(df):
    """The 0.975 quantile of Student's t; past 30 degrees of freedom 1.96 + 2.4/df, within 0.005 of the table."""
    return T975[df] if df in T975 else Z975 + 2.4 / df


def _betacf(a, b, x):
    """The continued fraction of the incomplete beta function (modified Lentz)."""
    tiny, c, d = 1e-300, 1.0, 1.0 - (a + b) * x / (a + 1.0)
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 300):
        for num in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)), -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
            d = 1.0 + num * d
            d = 1.0 / (d if abs(d) > tiny else tiny)
            c = 1.0 + num / c
            c = c if abs(c) > tiny else tiny
            h *= d * c
        if abs(d * c - 1.0) < 1e-14:
            break
    return h


def _ibeta(a, b, x):
    """The regularized incomplete beta function I_x(a, b)."""
    if x <= 0.0 or x >= 1.0:
        return 0.0 if x <= 0.0 else 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def t_cdf(t, df):
    """P(T <= t) for Student's t with df degrees of freedom."""
    tail = 0.5 * _ibeta(df / 2.0, 0.5, df / (df + t * t))
    return 1.0 - tail if t > 0 else tail


def t_quantile(p, df):
    """The p quantile of Student's t (p above one half), by bisection on t_cdf."""
    lo, hi = 0.0, 1e7
    for _ in range(200):
        mid = (lo + hi) / 2.0
        lo, hi = (mid, hi) if t_cdf(mid, df) < p else (lo, mid)
    return (lo + hi) / 2.0


def interval(xs, level=0.95):
    """{n, mean, sd, low, high, level} of the mean of xs; low and high are None with fewer than two values."""
    xs = [float(x) for x in xs if isinstance(x, (int, float))]
    n = len(xs)
    if not n:
        return None
    mean = sum(xs) / n
    if n < 2:
        return {"n": 1, "mean": mean, "sd": None, "low": None, "high": None, "level": level}
    sd = math.sqrt(sum((x - mean) ** 2 for x in xs) / (n - 1))
    q = t975(n - 1) if level == 0.95 else t_quantile(1.0 - (1.0 - level) / 2.0, n - 1)
    half = q * sd / math.sqrt(n)
    return {"n": n, "mean": mean, "sd": sd, "low": mean - half, "high": mean + half, "level": level}


def verdict(iv):
    """'above' or 'below' zero when the interval leaves it out, 'within noise' when it holds it."""
    if not iv or iv["low"] is None:
        return "one run: no interval"
    if iv["low"] > 0:
        return "above"
    if iv["high"] < 0:
        return "below"
    return "within noise"


def run_values(sheet, field="worth_vs_rules_pct"):
    """{seed: value} for a score sheet: a run's value is the mean of `field` over the houses that have it, and the
    repeats of one seed are averaged into one value, because they share its world (the seed is the unit)."""
    per_seed = {}
    for run in sheet.get("runs") or []:
        vals = [a[field] for a in (run.get("agents") or {}).values() if isinstance(a.get(field), (int, float))]
        if vals:
            per_seed.setdefault(str(run.get("seed")), []).append(sum(vals) / len(vals))
    return {seed: sum(v) / len(v) for seed, v in per_seed.items()}


def repeats(sheet):
    """The most runs any one seed of the sheet has: above 1, repeats were averaged."""
    count = {}
    for run in sheet.get("runs") or []:
        count[str(run.get("seed"))] = count.get(str(run.get("seed")), 0) + 1
    return max(count.values(), default=0)


def paired(a, b, level=0.95):
    """The interval of a - b over the seeds both have (run_values of each), with the number of pairs."""
    keys = sorted(set(a) & set(b))
    return interval([a[k] - b[k] for k in keys], level)


def power(n, sd, delta, level=0.95):
    """The chance that n paired seeds show a true difference `delta` (spread `sd` of the differences) at `level`:
    the shifted-t approximation, P(T > t_crit - |delta| sqrt(n) / sd), with n - 1 degrees of freedom."""
    if n < 2 or not sd:
        return 0.0
    crit = t975(n - 1) if level == 0.95 else t_quantile(1.0 - (1.0 - level) / 2.0, n - 1)
    return 1.0 - t_cdf(crit - abs(delta) * math.sqrt(n) / sd, n - 1)


def runs_needed(sd, delta, level=0.95, want=0.80):
    """Seeds (paired, one run each) for a true difference of `delta` to be shown `want` of the time at `level`,
    given the spread `sd` of the seed-by-seed differences: the smallest n whose power reaches it. Counted with t
    at every n, not only past a z formula, because at two to five seeds t's heavy tails cost most of the power.
    None when it cannot be said."""
    if not sd or not delta:
        return None
    n = 2
    while power(n, sd, delta, level) < want and n < 100000:
        n += 1
    return n
