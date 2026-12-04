"""Monte Carlo under explicitly specified physical probability models."""
import math
import numpy as np
from scipy.stats import t
from .chapter14 import historical_var, expected_shortfall


def _finite(x):
    a = np.asarray(x, dtype=float)
    if not np.isfinite(a).all():
        raise ValueError('Inputs and results must be finite')
    return a


def _count(n, minimum=1):
    if isinstance(n, bool) or not isinstance(n, (int, np.integer)) or n < minimum:
        raise ValueError('Invalid sample size')
    return n


def _sample_mean_se(x):
    """Scale before computing moments to avoid spurious intermediate overflow."""
    scale = float(np.max(np.abs(x)))
    if scale == 0: return 0., 0.
    y = x/scale
    mean = float(y.mean())*scale
    se = float(y.std(ddof=1)/math.sqrt(y.size))*scale
    _finite([mean,se])
    return mean,se


def summarize(samples, confidence=.95):
    """IID sample mean, standard error and approximate Student interval."""
    x = _finite(samples)
    if x.ndim != 1 or x.size < 2 or not 0 < confidence < 1:
        raise ValueError('Need at least two independent observations and valid confidence')
    mean, se = _sample_mean_se(x)
    half = float(t.ppf((1+confidence)/2, x.size-1)*se)
    _finite([mean, se, half, mean-half, mean+half])
    return dict(mean=mean, standard_error=se, lower=mean-half, upper=mean+half)


def gbm_paths(s0, mu, sigma, years, steps, paths, seed=None):
    """Exact GBM transitions at equally spaced times; physical annual parameters."""
    _finite([s0, mu, sigma, years])
    if s0 <= 0 or sigma < 0 or years <= 0:
        raise ValueError('Invalid GBM parameters')
    _count(steps); _count(paths)
    dt = years / steps
    z = np.random.default_rng(seed).standard_normal((paths, steps))
    increments = (mu-.5*sigma*sigma)*dt + sigma*math.sqrt(dt)*z
    with np.errstate(over='ignore', under='ignore', invalid='ignore'):
        values = s0*np.exp(np.cumsum(increments, axis=1))
    _finite(values)
    if np.any(values <= 0):
        raise ValueError('GBM underflow: outside numerical range')
    return np.column_stack((np.full(paths,s0), values))


def gbm_moments(s0, mu, sigma, years):
    _finite([s0,mu,sigma,years])
    if s0 <= 0 or sigma < 0 or years <= 0:
        raise ValueError('Invalid GBM parameters')
    mean = s0*math.exp(mu*years)
    variance = mean**2*math.expm1(sigma*sigma*years)
    _finite([mean,variance])
    return mean,variance


def simulate_npv(initial, means, covariance, rate, paths, seed=None):
    """Gaussian annual future cash flows with a common deterministic effective rate."""
    m, c = _finite(means), _finite(covariance)
    _finite([initial,rate])
    _count(paths)
    if initial < 0 or rate <= -1 or m.ndim != 1 or not m.size or c.shape != (m.size,m.size):
        raise ValueError('Invalid cash flow or discount parameters')
    scale = max(float(np.max(np.abs(c))), 1e-300)
    if not np.allclose(c,c.T,rtol=0,atol=1e-10*scale):
        raise ValueError('Covariance must be symmetric')
    eig, q = np.linalg.eigh((c/scale+c.T/scale)/2)
    if eig.min() < -1e-10:
        raise ValueError('Covariance must be positive semidefinite')
    z = np.random.default_rng(seed).standard_normal((paths,m.size))
    shocks = (z*np.sqrt(np.maximum(eig,0)*scale))@q.T
    discount = (1+rate)**(-np.arange(1,m.size+1,dtype=float))
    return _finite(-initial+(m+shocks)@discount)


def downside_summary(pnl, confidence=.95):
    """Profit/loss in monetary units; reuse Chapter 14 loss conventions."""
    x = _finite(pnl)
    if x.ndim != 1 or not x.size or not 0 < confidence < 1:
        raise ValueError('Invalid profit/loss sample or confidence')
    return dict(probability_of_loss=float(np.mean(x<0)),
                var=historical_var(x,confidence), es=expected_shortfall(x,confidence))


def antithetic_terminal(s0, mu, sigma, years, pairs, seed=None):
    """Independent pair averages, not individual correlated terminal prices."""
    _finite([s0,mu,sigma,years]); _count(pairs,2)
    if s0 <= 0 or sigma < 0 or years <= 0:
        raise ValueError('Invalid GBM parameters')
    z = np.random.default_rng(seed).standard_normal(pairs)
    drift=(mu-.5*sigma*sigma)*years
    a=sigma*math.sqrt(years)*z
    with np.errstate(over='ignore',under='ignore',invalid='ignore'):
        plus=s0*np.exp(drift+a); minus=s0*np.exp(drift-a)
    _finite(plus); _finite(minus)
    if np.any(plus<=0) or np.any(minus<=0):
        raise ValueError('GBM underflow')
    return _finite(plus/2+minus/2)


def wilson_interval(events, trials, confidence=.95):
    """Two-sided Wilson score interval for IID Bernoulli draws."""
    from statistics import NormalDist
    _count(trials); _count(events, 0)
    if events > trials or not 0 < confidence < 1:
        raise ValueError('Invalid events or confidence')
    z = -NormalDist().inv_cdf((1-confidence)/2)
    p = events/trials
    d = 1+z*z/trials
    c = (p+z*z/(2*trials))/d
    h = z*math.sqrt(p*(1-p)/trials+z*z/(4*trials**2))/d
    return (0.0 if events==0 else max(0.,c-h),
            1.0 if events==trials else min(1.,c+h))


def productive_benchmark(rho=.25):
    """R45 hypothetical BRL project, independent annual Gaussian pairs."""
    from statistics import NormalDist
    _finite([rho])
    if not -1 <= rho <= 1:
        raise ValueError('Invalid correlation')
    d=1.1**(-np.arange(1,4,dtype=float))
    v=15000**2+8000**2-2*rho*15000*8000
    mean=-100000+48000*d.sum()
    sd=math.sqrt(v*(d@d))
    return dict(mean=float(mean), sd=sd, annual_variance=v,
                probability_of_loss=NormalDist().cdf(-mean/sd))


def simulate_productive(paths, rho=.25, seed=None):
    """Explicit revenue/cost draws, one replication per three-year project."""
    _count(paths); productive_benchmark(rho)
    rng=np.random.default_rng(seed)
    z=rng.standard_normal((paths,3,2))
    revenue=90000+15000*z[:,:,0]
    cost=42000+8000*(rho*z[:,:,0]+math.sqrt(max(0.,1-rho*rho))*z[:,:,1])
    return _finite(-100000+(revenue-cost)@(1.1**(-np.arange(1,4,dtype=float))))


def convergence_study(samples, sizes=(500,5000,50000), confidence=.95):
    """Nested prefix study; estimates across sizes are dependent."""
    x=_finite(samples)
    if x.ndim!=1: raise ValueError('Need a one-dimensional sample')
    rows=[]
    for n in sizes:
        _count(n,2)
        if n>x.size: raise ValueError('Sample too short')
        y=x[:n]; b=int(np.count_nonzero(y<0))
        lo,hi=wilson_interval(b,n,confidence)
        mean,se = _sample_mean_se(y)
        rows.append(dict(n=n,mean=mean,standard_error=se,probability_of_loss=b/n,wilson_lower=lo,wilson_upper=hi))
    return rows
