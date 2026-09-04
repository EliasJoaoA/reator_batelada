"""Núcleo de ajuste cinético — modelos de ordem zero, primeira ordem e Monod
para reator batelada (KineticModels) e CSTR em regime permanente
(CSTRKineticModels), além de geração de dados de exemplo.

Este módulo NÃO importa Streamlit: pode ser importado por testes.
"""
import numpy as np
import pandas as pd
from scipy import stats
from scipy.optimize import curve_fit, differential_evolution
from scipy.integrate import solve_ivp


class KineticModels:
    """Classe para ajuste de modelos cinéticos"""
    
    def __init__(self, t_data, C_data):
        self.t = np.array(t_data)
        self.C = np.array(C_data)
        self.results = {}
    
    def fit_all(self):
        """Ajusta todos os modelos"""
        self.fit_zero_order()
        self.fit_first_order()
        self.fit_monod()
        self._select_best()
        return self.results
    
    def fit_zero_order(self):
        """Ordem zero: C = C0 - k0*t"""
        slope, intercept, r_value, _, _ = stats.linregress(self.t, self.C)
        k0 = -slope
        C0 = intercept
        C_pred = C0 - k0 * self.t
        
        self.results['zero_order'] = {
            'params': {'k0': k0, 'C0': C0},
            'C_pred': C_pred,
            'r_squared': r_value**2,
            'rmse': np.sqrt(np.mean((self.C - C_pred)**2)),
            'aic': self._calc_aic(C_pred, 2),
            'equation': f'C(t) = {C0:.2f} - {k0:.4f}·t'
        }
    
    def fit_first_order(self):
        """Primeira ordem: C = C0 * exp(-k1*t)"""
        def model(t, C0, k1):
            return C0 * np.exp(-k1 * t)
        
        try:
            params, _ = curve_fit(
                model, self.t, self.C,
                p0=[self.C[0], 0.1],
                bounds=([0, 0], [np.inf, np.inf])
            )
            C0, k1 = params
            C_pred = model(self.t, C0, k1)
            
            self.results['first_order'] = {
                'params': {'C0': C0, 'k1': k1, 't_half': 0.693/k1},
                'C_pred': C_pred,
                'r_squared': 1 - np.sum((self.C - C_pred)**2) / np.sum((self.C - np.mean(self.C))**2),
                'rmse': np.sqrt(np.mean((self.C - C_pred)**2)),
                'aic': self._calc_aic(C_pred, 2),
                'equation': f'C(t) = {C0:.2f}·e^(-{k1:.4f}·t)'
            }
        except:
            self.results['first_order'] = {'error': 'Convergência falhou'}
    
    def fit_monod(self):
        """Modelo de Monod"""
        def monod_ode(t, C, kmax, Ks):
            return -kmax * C / (Ks + C) if C > 0 else 0
        
        def objective(params):
            kmax, Ks = params
            if kmax <= 0 or Ks <= 0:
                return 1e10
            try:
                sol = solve_ivp(
                    lambda t, C: monod_ode(t, C, kmax, Ks),
                    [self.t[0], self.t[-1]],
                    [self.C[0]],
                    t_eval=self.t,
                    method='RK45'
                )
                return np.sum((self.C - sol.y[0])**2)
            except:
                return 1e10
        
        try:
            result = differential_evolution(
                objective,
                bounds=[(1e-6, self.C[0]*2), (1e-6, self.C[0])],
                seed=42,
                maxiter=300
            )
            
            kmax, Ks = result.x
            sol = solve_ivp(
                lambda t, C: monod_ode(t, C, kmax, Ks),
                [self.t[0], self.t[-1]],
                [self.C[0]],
                t_eval=self.t,
                method='RK45'
            )
            C_pred = sol.y[0]
            
            self.results['monod'] = {
                'params': {'kmax': kmax, 'Ks': Ks, 'C0': self.C[0]},
                'C_pred': C_pred,
                'r_squared': 1 - np.sum((self.C - C_pred)**2) / np.sum((self.C - np.mean(self.C))**2),
                'rmse': np.sqrt(np.mean((self.C - C_pred)**2)),
                'aic': self._calc_aic(C_pred, 3),
                'equation': f'dC/dt = -{kmax:.4f}·C/({Ks:.2f} + C)'
            }
        except:
            self.results['monod'] = {'error': 'Convergência falhou'}
    
    def _calc_aic(self, C_pred, n_params):
        """Calcula AIC"""
        n = len(self.C)
        ss_res = np.sum((self.C - C_pred)**2)
        return n * np.log(ss_res / n) + 2 * n_params
    
    def _select_best(self):
        """Seleciona o melhor modelo por AIC"""
        valid_models = {k: v for k, v in self.results.items() if 'aic' in v}
        if valid_models:
            best = min(valid_models.keys(), key=lambda k: valid_models[k]['aic'])
            for model in self.results:
                self.results[model]['is_best'] = (model == best)


class CSTRKineticModels:
    """Classe para ajuste de modelos cinéticos em reator de mistura completa (CSTR)"""

    def __init__(self, TDH_data, C_data, C0):
        self.TDH = np.array(TDH_data, dtype=float)
        self.C = np.array(C_data, dtype=float)
        self.C0 = float(C0)
        self.results = {}

    def fit_all(self):
        """Ajusta todos os modelos"""
        self.fit_zero_order()
        self.fit_first_order()
        self.fit_monod()
        self._select_best()
        return self.results

    # ---- Ordem zero: r = k0  →  TDH = (C0 - C) / k0 ----
    def fit_zero_order(self):
        delta = self.C0 - self.C
        # Regressão linear TDH = (1/k0) * delta  (sem intercepto)
        try:
            slope, intercept, r_value, _, _ = stats.linregress(delta, self.TDH)
            k0 = 1.0 / slope if slope != 0 else np.nan
            TDH_pred = slope * delta + intercept

            self.results['zero_order'] = {
                'params': {'k0': k0},
                'TDH_pred': TDH_pred,
                'r_squared': r_value ** 2,
                'rmse': np.sqrt(np.mean((self.TDH - TDH_pred) ** 2)),
                'aic': self._calc_aic(TDH_pred, 2),
                'equation': f'TDH = (C₀ − C) / {k0:.4f}',
                'rate_eq': f'r = {k0:.4f}'
            }
        except Exception:
            self.results['zero_order'] = {'error': 'Convergência falhou'}

    # ---- Primeira ordem: r = k1·C  →  TDH = (C0 - C) / (k1·C) ----
    def fit_first_order(self):
        ratio = (self.C0 / self.C) - 1.0   # (C0 - C) / C
        try:
            slope, intercept, r_value, _, _ = stats.linregress(ratio, self.TDH)
            k1 = 1.0 / slope if slope != 0 else np.nan
            TDH_pred = slope * ratio + intercept

            self.results['first_order'] = {
                'params': {'k1': k1},
                'TDH_pred': TDH_pred,
                'r_squared': r_value ** 2,
                'rmse': np.sqrt(np.mean((self.TDH - TDH_pred) ** 2)),
                'aic': self._calc_aic(TDH_pred, 2),
                'equation': f'TDH = (C₀ − C) / ({k1:.4f}·C)',
                'rate_eq': f'r = {k1:.4f}·C'
            }
        except Exception:
            self.results['first_order'] = {'error': 'Convergência falhou'}

    # ---- Monod: r = kmax·C/(Ks+C)  →  TDH = (C0-C)(Ks+C)/(kmax·C) ----
    def fit_monod(self):
        def tdh_model(C, kmax, Ks):
            return (self.C0 - C) * (Ks + C) / (kmax * C)

        try:
            popt, _ = curve_fit(
                tdh_model, self.C, self.TDH,
                p0=[max(self.C) * 0.5, max(self.C) * 0.5],
                bounds=([1e-6, 1e-6], [np.inf, np.inf]),
                maxfev=10000
            )
            kmax, Ks = popt
            TDH_pred = tdh_model(self.C, kmax, Ks)

            ss_res = np.sum((self.TDH - TDH_pred) ** 2)
            ss_tot = np.sum((self.TDH - np.mean(self.TDH)) ** 2)
            r2 = 1 - ss_res / ss_tot if ss_tot != 0 else 0

            self.results['monod'] = {
                'params': {'kmax': kmax, 'Ks': Ks},
                'TDH_pred': TDH_pred,
                'r_squared': r2,
                'rmse': np.sqrt(np.mean((self.TDH - TDH_pred) ** 2)),
                'aic': self._calc_aic(TDH_pred, 2),
                'equation': f'TDH = (C₀ − C)·({Ks:.2f} + C) / ({kmax:.4f}·C)',
                'rate_eq': f'r = {kmax:.4f}·C / ({Ks:.2f} + C)'
            }
        except Exception:
            self.results['monod'] = {'error': 'Convergência falhou'}

    def _calc_aic(self, Y_pred, n_params):
        n = len(self.TDH)
        ss_res = np.sum((self.TDH - Y_pred) ** 2)
        if ss_res <= 0:
            ss_res = 1e-10
        return n * np.log(ss_res / n) + 2 * n_params

    def _select_best(self):
        valid_models = {k: v for k, v in self.results.items() if 'aic' in v}
        if valid_models:
            best = min(valid_models.keys(), key=lambda k: valid_models[k]['aic'])
            for model in self.results:
                self.results[model]['is_best'] = (model == best)


def load_sample_data(sample_type, seed=42):
    """Gera dados de exemplo.

    O ruído é gerado por um RNG com semente fixa (default 42) para que os
    conjuntos sejam reprodutíveis — mesmos valores a cada execução, garantindo
    coerência entre texto, tabela e figuras do relatório.
    """
    rng = np.random.default_rng(seed)
    t = np.array([0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12])

    if sample_type == "Primeira Ordem":
        C = 100 * np.exp(-0.3 * t) + rng.normal(0, 2, len(t))
    elif sample_type == "Ordem Zero":
        C = 100 - 10 * t + rng.normal(0, 1, len(t))
    else:
        def monod_ode(t, C):
            kmax, Ks = 30, 50
            return -kmax * C / (Ks + C) if C > 0 else 0
        sol = solve_ivp(monod_ode, [0, 12], [100], t_eval=t)
        C = sol.y[0] + rng.normal(0, 2, len(t))

    return pd.DataFrame({'Tempo': t, 'Concentração': C})
