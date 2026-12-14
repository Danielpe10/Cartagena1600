"""The bake-off's statistics, stdlib only: how sure a figure is, and whether two contestants really differ.

The unit is the run: one seed played once. A run's figure is the mean over the houses the model played, which
share one city and so are not independent of each other. Contestants play the same seeds, so two of them are
compared run by run (a paired comparison): the seed's own luck cancels, and far fewer runs are needed than for
two unrelated samples. Intervals are 95%, from Student's t, which is honest with few runs: with three, the
interval is wide, and that width is the answer."""
import math

# Student's t, two-sided 95% (0.975 quantile), by degrees of freedom.
T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
        11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131, 16: 2.120, 17: 2.110, 18: 2.101, 19: 2.093,
        20: 2.086, 21: 2.080, 22: 2.074, 23: 2.069, 24: 2.064, 25: 2.060, 26: 2.056, 27: 2.052, 28: 2.048,
        29: 2.045, 30: 2.042}
Z975, Z80 = 1.959964, 0.841621          # 5% two-sided, and 80% power


def t975(df):
    """The 0.975 quantile of Student's t; past 30 degrees of freedom 1.96 + 2.4/df, within 0.005 of the table."""
    return T975[df] if df in T975 else Z975 + 2.4 / df


def interval(xs):
    """{n, mean, sd, low, high} of the mean of xs, 95%; low and high are None with fewer than two values."""
    xs = [float(x) for x in xs if isinstance(x, (int, float))]
    n = len(xs)
    if not n:
        return None
    mean = sum(xs) / n
    if n < 2:
        return {"n": 1, "mean": mean, "sd": None, "low": None, "high": None}
    sd = math.sqrt(sum((x - mean) ** 2 for x in xs) / (n - 1))
    half = t975(n - 1) * sd / math.sqrt(n)
    return {"n": n, "mean": mean, "sd": sd, "low": mean - half, "high": mean + half}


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
    """{(seed, k): value} for each run of a score sheet: the mean of `field` over the houses that have it.
    k counts the repeats of one seed, so that repeat k of a seed meets repeat k of the same seed elsewhere."""
    out, seen = {}, {}
    for run in sheet.get("runs") or []:
        vals = [a[field] for a in (run.get("agents") or {}).values() if isinstance(a.get(field), (int, float))]
        seed = str(run.get("seed"))
        k = seen[seed] = seen.get(seed, -1) + 1
        if vals:
            out[(seed, k)] = sum(vals) / len(vals)
    return out


def paired(a, b):
    """The interval of a - b over the runs both have (run_values of each), with the number of pairs."""
    keys = sorted(set(a) & set(b))
    return interval([a[k] - b[k] for k in keys])


def runs_needed(sd, delta):
    """Runs (paired, one per seed) for a true difference of `delta` to be found 80% of the time at 5%, given
    the spread `sd` of the run-by-run differences: ((z.975 + z.80) sd / delta)^2, plus z.975^2 / 2 for using
    t rather than z (Guenther's correction). None when it cannot be said."""
    if not sd or not delta:
        return None
    return max(2, math.ceil(((Z975 + Z80) * sd / abs(delta)) ** 2 + Z975 ** 2 / 2))
