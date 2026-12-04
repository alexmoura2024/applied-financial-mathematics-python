"""Single-period arithmetic returns; loss = negative return; long-only portfolios."""
import math
import numpy as np
from scipy.optimize import minimize


def _vector(x):
    a = np.asarray(x, dtype=float)
    if a.ndim != 1 or not a.size or not np.all(np.isfinite(a)):
        raise ValueError('Expected a nonempty finite vector')
    return a


def _weights(w):
    w = _vector(w)
    if np.min(w) < -1e-9 or abs(w.sum()-1) > 1e-8:
        raise ValueError('Weights must be long-only and sum to one')
    return w


def _cov(c):
    c = np.asarray(c, dtype=float)
    if c.ndim != 2 or c.shape[0] != c.shape[1] or not c.size or not np.isfinite(c).all():
        raise ValueError('Expected a finite square covariance matrix')
    scale = max(np.max(np.abs(c)), 1e-300)
    if not np.allclose(c, c.T, rtol=0, atol=1e-10*scale):
        raise ValueError('Covariance must be symmetric')
    c = c+(c.T-c)/2
    if np.linalg.eigvalsh(c/scale)[0] < -1e-10:
        raise ValueError('Covariance must be positive semidefinite')
    return c


def expected_return(w, mu):
    return float(_weights(w) @ _vector(mu))


def portfolio_variance(w, covariance):
    w, c = _weights(w), _cov(covariance)
    variance = float(w @ c @ w)
    if not math.isfinite(variance): raise ValueError('Variance outside numerical range')
    return max(0., variance)


def portfolio_volatility(w, covariance):
    return math.sqrt(portfolio_variance(w, covariance))


def covariance_matrix(returns):
    x = np.asarray(returns, dtype=float)
    if x.ndim != 2 or x.shape[0] < 2 or x.shape[1] < 1 or not np.isfinite(x).all():
        raise ValueError('Need two or more aligned observations')
    return np.atleast_2d(np.cov(x, rowvar=False, ddof=1))


def minimum_variance(covariance, mu=None, target=None):
    c = _cov(covariance)
    n = len(c)
    q = c / max(np.max(np.abs(c)), 1e-300)
    initial = np.full(n, 1/n)
    constraints = [{'type':'eq','fun':lambda w:w.sum()-1,'jac':lambda w:np.ones(n)}]
    if target is not None:
        mu = _vector(mu)
        if len(mu)!=n or not np.isfinite(target) or not mu.min() <= target <= mu.max():
            raise ValueError('Infeasible target return')
        if mu.max() != mu.min():
            lo, hi = np.argmin(mu), np.argmax(mu)
            fraction = (target-mu[lo])/(mu[hi]-mu[lo])
            initial = np.zeros(n); initial[lo]=1-fraction; initial[hi]=fraction
            spread=mu.max()-mu.min()
            constraints.append({'type':'eq','fun':lambda w:(w@mu-target)/spread,'jac':lambda w:mu/spread})
    if n == 1:
        return initial
    result = minimize(lambda w:w@q@w, initial, jac=lambda w:2*q@w,
                      bounds=[(0,1)]*n, constraints=constraints,
                      method='SLSQP', options={'ftol':1e-12,'maxiter':1000})
    if not result.success or any(abs(con['fun'](result.x))>1e-8 for con in constraints):
        raise RuntimeError('Optimization did not converge to a feasible point: '+result.message)
    return _weights(result.x)


def efficient_frontier(mu, covariance, points=30):
    mu = _vector(mu)
    if not isinstance(points,int) or points < 2:
        raise ValueError('At least two points required')
    w0 = minimum_variance(covariance)
    return [(float(t), portfolio_volatility(w, covariance), w)
            for t in np.linspace(expected_return(w0,mu),mu.max(),points)
            for w in [minimum_variance(covariance,mu,t)]]


def maximum_sharpe(mu, covariance, rf):
    mu, c = _vector(mu), _cov(covariance)
    if not np.isfinite(rf) or len(mu)!=len(c):
        raise ValueError('Invalid expected returns or risk-free rate')
    excess=mu-rf
    if excess.max()<=0 or np.linalg.eigvalsh(c)[0]<=0:
        raise ValueError('Requires positive attainable excess return and positive definite covariance')
    # Scale excess returns so the equality has order-one coefficients.
    a=excess/excess.max(); q=c/np.max(np.abs(c))
    z0=np.zeros(len(mu)); z0[np.argmax(a)]=1
    result=minimize(lambda z:z@q@z,z0,jac=lambda z:2*q@z,
                    bounds=[(0,None)]*len(mu),method='SLSQP',
                    constraints=[{'type':'eq','fun':lambda z:a@z-1,'jac':lambda z:a}],
                    options={'ftol':1e-12,'maxiter':1000})
    if not result.success or abs(a@result.x-1)>1e-8:
        raise RuntimeError('Sharpe optimization failed')
    return _weights(result.x/result.x.sum())


def capm(rf, beta, market_return):
    if not all(map(math.isfinite,(rf,beta,market_return))):
        raise ValueError('Nonfinite CAPM input')
    return rf+beta*(market_return-rf)


def _losses(returns, confidence):
    if not 0 < confidence < 1:
        raise ValueError('Confidence must lie in (0,1)')
    return np.sort(-_vector(returns))


def historical_var(returns, confidence=.95):
    losses=_losses(returns,confidence)
    return float(losses[np.searchsorted(np.arange(1,len(losses)+1)/len(losses),confidence,side="left")])


def expected_shortfall(returns, confidence=.95):
    losses=_losses(returns,confidence)[::-1]
    # Integrate the empirical quantile function, including a fractional observation.
    mass=(1-confidence)*len(losses)
    weights=np.clip(mass-np.arange(len(losses)),0,1)
    result = float((weights/mass)@losses)
    if not math.isfinite(result): raise ValueError('ES outside numerical range')
    return result


def risk_contribution(w, covariance):
    w,c=_weights(w),_cov(covariance)
    sigma=portfolio_volatility(w,c)
    if sigma==0: raise ValueError('Undefined gradient at zero volatility')
    return w*(c@w)/sigma


def stress_test(w, shocks):
    return expected_return(w,shocks)


def simple_returns(prices):
    """Price-only returns; no distributions or external flows."""
    p = _vector(prices)
    if len(p)<2 or np.any(p<=0):
        raise ValueError('Need at least two positive prices')
    with np.errstate(over='ignore', invalid='ignore'):
        result = (p[1:]-p[:-1])/p[:-1]
    return _vector(result)


def normal_tail(mu, sigma, wealth, confidence=.95):
    """One-period monetary VaR and ES, loss = -wealth * return."""
    from scipy.stats import norm
    if not all(map(math.isfinite,(mu,sigma,wealth,confidence))) or sigma<0 or wealth<=0 or not 0<confidence<1:
        raise ValueError('Invalid normal risk parameters')
    z=norm.ppf(confidence)
    with np.errstate(over='ignore', invalid='ignore'):
        out = (float(wealth*(-mu+sigma*z)),
               float(wealth*(-mu+sigma*(norm.pdf(z)/(1-confidence)))))
    if not all(map(math.isfinite,out)): raise ValueError('Normal risk outside numerical range')
    return out


def backtest_exceptions(losses, forecasts):
    """Strict exceptions only; forecasts must be dated ex ante by caller."""
    l,f=_vector(losses),_vector(forecasts)
    if l.shape!=f.shape:
        raise ValueError('Align forecasts and realized losses')
    mask=l>f
    return {'exceptions':int(mask.sum()), 'observations':len(l), 'frequency':float(mask.mean())}


def scenario_summary(values, probabilities):
    """Population moments and probability of a strictly negative outcome."""
    v,p=_vector(values),_vector(probabilities)
    if v.shape!=p.shape or np.any(p<0) or not math.isclose(float(p.sum()),1,rel_tol=0,abs_tol=1e-12):
        raise ValueError('Probabilities must be nonnegative and sum to one')
    p=p/p.sum()
    # Zero-probability outcomes cannot influence moments. Scale before squaring.
    v,p = v[p>0],p[p>0]
    scale = float(np.max(np.abs(v)))
    if scale == 0: return {'mean':0., 'std':0., 'prob_negative':0.}
    scaled = v/scale
    mean_scaled = float(p@scaled)
    mean = scale*mean_scaled
    std = scale*math.sqrt(float(p@(scaled-mean_scaled)**2))
    if not all(map(math.isfinite,(mean,std))): raise ValueError('Scenario moments outside numerical range')
    return {'mean':mean,'std':std,'prob_negative':float(p[v<0].sum())}


def expected_credit_loss(pd, lgd, ead):
    """Fixed EAD and LGD pedagogical model, not a regulatory provision."""
    if not all(map(math.isfinite,(pd,lgd,ead))) or not 0<=pd<=1 or not 0<=lgd<=1 or ead<0:
        raise ValueError('Invalid credit parameters')
    return pd*lgd*ead
