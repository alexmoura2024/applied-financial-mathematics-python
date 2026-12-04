"""Chapter 1: cash flow and compound-interest equivalence.

Constant decimal effective rate per period, i > -1; term n >= 0.
No taxes, fees, calendar dates, inflation, risk or variable rates are modeled.
Floating-point approximations are not a contractual settlement engine.
"""
from dataclasses import dataclass
import math
import csv
from pathlib import Path


def _finite(value, name):
    if isinstance(value, bool):
        raise ValueError(f"{name}: expected a real number, not a boolean")
    try:
        x = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name}: expected a real number") from exc
    if not math.isfinite(x):
        raise ValueError(f"{name}: expected a finite value")
    return x


def _principal(x):
    x = _finite(x, "principal or amount")
    if x <= 0: raise ValueError("Expected a positive amount")
    return x


def _rate(i):
    i = _finite(i, "rate")
    if i <= -1: raise ValueError("Rate must exceed -100%")
    return i


def _term(n):
    n = _finite(n, "term")
    if n < 0: raise ValueError("Term must be nonnegative")
    return n


def _positive_result(x, exponent):
    try:
        y = x * math.exp(exponent)
    except OverflowError as exc:
        raise ValueError("Result exceeds numeric range") from exc
    if not math.isfinite(y) or y <= 0:
        raise ValueError("Result outside representable positive range")
    return y


def future_value(pv, i, n):
    return _positive_result(_principal(pv), _term(n)*math.log1p(_rate(i)))


def present_value(fv, i, n):
    return _positive_result(_principal(fv), -_term(n)*math.log1p(_rate(i)))


def _log_ratio(pv, fv):
    # Avoid cancellation when the two positive amounts are close.
    if abs(fv-pv) <= 0.5*pv:
        return math.log1p((fv-pv)/pv)
    return math.log(fv)-math.log(pv)


def implied_rate(pv, fv, n):
    pv, fv, n = _principal(pv), _principal(fv), _term(n)
    if n == 0: raise ValueError("Zero term cannot identify a unique rate")
    try:
        i = math.expm1(_log_ratio(pv, fv)/n)
    except OverflowError as exc:
        raise ValueError("Rate outside numeric range") from exc
    return _rate(i)


def implied_term(pv, fv, i):
    pv, fv, i = _principal(pv), _principal(fv), _rate(i)
    if i == 0:
        raise ValueError("Zero rate: every term works if FV=PV; otherwise none")
    if fv == pv:
        return 0.0
    if (fv > pv) != (i > 0):
        raise ValueError("No nonnegative term for these amounts and rate")
    n = _log_ratio(pv, fv)/math.log1p(i)
    if not math.isfinite(n) or n <= 0:
        raise ValueError("No representable positive term")
    return n


@dataclass(frozen=True)
class CashFlow:
    period: float
    amount: float
    description: str = ""

    def __post_init__(self):
        object.__setattr__(self, "period", _term(self.period))
        object.__setattr__(self, "amount", _finite(self.amount, "amount"))
        object.__setattr__(self, "description", str(self.description))


def _flows(flows):
    items = list(flows)
    if not items or any(not isinstance(x, CashFlow) for x in items):
        raise ValueError("Provide at least one CashFlow; all events must be CashFlow objects")
    return sorted(items, key=lambda f: f.period)


def net_present_value(flows, rate):
    i = _rate(rate)
    try:
        result = math.fsum(f.amount*math.exp(-f.period*math.log1p(i)) for f in _flows(flows))
    except OverflowError as exc:
        raise ValueError("NPV outside numeric range") from exc
    return _finite(result, "NPV")


def export_cash_flows(flows, destination):
    path = Path(destination)
    items = _flows(flows)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as out:
        writer = csv.writer(out)
        writer.writerow(["period", "signed_amount", "description"])
        writer.writerows((f.period, f.amount, f.description) for f in items)
    return path


def plot_cash_flows(flows, destination=None, title="Cash flow of the economic agent"):
    import matplotlib.pyplot as plt
    items = _flows(flows)
    times = sorted({f.period for f in items})
    totals = {t: math.fsum(f.amount for f in items if f.period == t) for t in times}
    scale = max(map(abs, totals.values())) or 1.0
    fig, ax = plt.subplots(figsize=(max(8, min(16, 1.15*len(times)+4)), 5.3))
    ax.axhline(0, color="black", lw=1.2)
    for t, value in totals.items():
        y = .95*value/scale
        if 0 < abs(y) < .08: y = math.copysign(.08, y)
        color = "#007f78" if value >= 0 else "#c0504a"
        ax.annotate("", xy=(t,y), xytext=(t,0), arrowprops={"arrowstyle":"-|>", "color":color,"lw":2.6})
        label = ("+" if value > 0 else "-" if value < 0 else "") + f"${abs(value):,.2f}"
        ax.annotate(label, (t,y), xytext=(0,8 if value >= 0 else -10), textcoords="offset points", ha="center", va="bottom" if value >= 0 else "top")
    ax.set_xticks(times, [f"{t:g}" for t in times]); ax.set_xlabel("Time in periods")
    ax.set_ylim(-1.55,1.55); ax.set_yticks([])
    ax.set_xlim(min(times)-.5,max(times)+.5); ax.set_title(title)
    fig.text(.5,.01,"Positive: inflow | Negative: outflow. Arrow heights are illustrative.",ha="center",fontsize=9)
    fig.tight_layout(rect=(0,.04,1,1))
    if destination is not None:
        path = Path(destination); path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path,dpi=200,bbox_inches="tight")
    return fig,ax
