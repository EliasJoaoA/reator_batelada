import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy import stats
from scipy.optimize import curve_fit, differential_evolution
from scipy.integrate import solve_ivp
from io import BytesIO
import base64

st.set_page_config(
    page_title="Análise Cinética - Reatores Biológicos",
    page_icon="🧪",
    layout="wide"
)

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


def load_sample_data(sample_type):
    """Gera dados de exemplo"""
    t = np.array([0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12])
    
    if sample_type == "Primeira Ordem":
        C = 100 * np.exp(-0.3 * t) + np.random.normal(0, 2, len(t))
    elif sample_type == "Ordem Zero":
        C = 100 - 10 * t + np.random.normal(0, 1, len(t))
    else:  
        def monod_ode(t, C):
            kmax, Ks = 30, 50
            return -kmax * C / (Ks + C) if C > 0 else 0
        sol = solve_ivp(monod_ode, [0, 12], [100], t_eval=t)
        C = sol.y[0] + np.random.normal(0, 2, len(t))
    
    return pd.DataFrame({'Tempo': t, 'Concentração': C})

def create_plotly_graph(results, t_data, C_data):
    """Cria gráfico interativo com Plotly"""
    fig = make_subplots(
        rows=1, cols=3,
        subplot_titles=('Ordem Zero', 'Primeira Ordem', 'Modelo de Monod')
    )
    
    models = ['zero_order', 'first_order', 'monod']
    
    for idx, model in enumerate(models, 1):
        fig.add_trace(
            go.Scatter(
                x=t_data, y=C_data,
                mode='markers',
                name='Dados Experimentais',
                marker=dict(size=12, color='white'),
                showlegend=(idx==1)
            ),
            row=1, col=idx
        )
        
        if model in results and 'C_pred' in results[model]:
            res = results[model]
            color = 'green' if res.get('is_best') else 'red'
            
            fig.add_trace(
                go.Scatter(
                    x=t_data, y=res['C_pred'],
                    mode='lines',
                    name='Ajuste',
                    line=dict(color=color, width=4),
                    showlegend=(idx==1)
                ),
                row=1, col=idx
            )
            
            annotation_text = f"<b>R² = {res['r_squared']:.4f}<br>RMSE = {res['rmse']:.2f}</b>"
            if res.get('is_best'):
                annotation_text = "<b>✓    </b><br>" + annotation_text
            
            fig.add_annotation(
                text=annotation_text,
                xref=f"x{idx}", yref=f"y{idx}",
                x=t_data[-1]*0.65, y=max(C_data)*0.85,
                showarrow=False,
                bgcolor='#1B5E1B' if res.get('is_best') else '#A9A9A9',
                bordercolor='black',
                borderwidth=2,
                font=dict(size=14, color='white'),
                align='left'
            )
    
    fig.update_xaxes(title_text="Tempo", row=1, col=1, gridcolor='#E0E0E0', showgrid=True)
    fig.update_xaxes(title_text="Tempo", row=1, col=2, gridcolor='#E0E0E0', showgrid=True)
    fig.update_xaxes(title_text="Tempo", row=1, col=3, gridcolor='#E0E0E0', showgrid=True)
    fig.update_yaxes(title_text="Concentração", row=1, col=1, gridcolor='#E0E0E0', showgrid=True)
    fig.update_yaxes(gridcolor='#E0E0E0', showgrid=True, row=1, col=2)
    fig.update_yaxes(gridcolor='#E0E0E0', showgrid=True, row=1, col=3)
    
    fig.update_layout(
        height=500, 
        showlegend=True,
        font=dict(size=12, color='#073B4C')
    )
    
    for annotation in fig['layout']['annotations']:
        annotation['font'] = dict(size=14, color='white')
    
    return fig

def export_results_to_excel(results, t_data, C_data):
    """Exporta resultados para Excel"""
    output = BytesIO()
    
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df_original = pd.DataFrame({
            'Tempo': t_data,
            'Concentração': C_data
        })
        df_original.to_excel(writer, sheet_name='Dados Originais', index=False)
        
        params_data = []
        for model_name, res in results.items():
            if 'params' in res:
                model_label = model_name.replace('_', ' ').title()
                for param, value in res['params'].items():
                    params_data.append({
                        'Modelo': model_label,
                        'Parâmetro': param,
                        'Valor': value
                    })
        df_params = pd.DataFrame(params_data)
        df_params.to_excel(writer, sheet_name='Parâmetros', index=False)
        
        metrics_data = []
        for model_name, res in results.items():
            if 'r_squared' in res:
                metrics_data.append({
                    'Modelo': model_name.replace('_', ' ').title(),
                    'R²': res['r_squared'],
                    'RMSE': res['rmse'],
                    'AIC': res['aic'],
                    'Melhor': '✓' if res.get('is_best') else ''
                })
        df_metrics = pd.DataFrame(metrics_data)
        df_metrics.to_excel(writer, sheet_name='Métricas', index=False)
        
        pred_data = {'Tempo': t_data, 'Concentração_Real': C_data}
        for model_name, res in results.items():
            if 'C_pred' in res:
                pred_data[f'Pred_{model_name}'] = res['C_pred']
        df_pred = pd.DataFrame(pred_data)
        df_pred.to_excel(writer, sheet_name='Predições', index=False)
    
    return output.getvalue()


def create_cstr_plotly_graph(results, TDH_data, C_data, C0):
    """Cria gráfico interativo para resultados do CSTR"""
    fig = make_subplots(
        rows=1, cols=3,
        subplot_titles=('Ordem Zero', 'Primeira Ordem', 'Modelo de Monod')
    )

    models = ['zero_order', 'first_order', 'monod']

    # Ordenar dados para plotagem suave
    sort_idx = np.argsort(C_data)
    C_sorted = C_data[sort_idx]
    TDH_sorted = TDH_data[sort_idx]

    for idx, model in enumerate(models, 1):
        fig.add_trace(
            go.Scatter(
                x=C_data, y=TDH_data,
                mode='markers',
                name='Dados Experimentais',
                marker=dict(size=12, color='white'),
                showlegend=(idx == 1)
            ),
            row=1, col=idx
        )

        if model in results and 'TDH_pred' in results[model]:
            res = results[model]
            color = 'green' if res.get('is_best') else 'red'

            TDH_pred_sorted = res['TDH_pred'][sort_idx]

            fig.add_trace(
                go.Scatter(
                    x=C_sorted, y=TDH_pred_sorted,
                    mode='lines',
                    name='Ajuste',
                    line=dict(color=color, width=4),
                    showlegend=(idx == 1)
                ),
                row=1, col=idx
            )

            annotation_text = f"<b>R² = {res['r_squared']:.4f}<br>RMSE = {res['rmse']:.2f}</b>"
            if res.get('is_best'):
                annotation_text = "<b>✓    </b><br>" + annotation_text

            fig.add_annotation(
                text=annotation_text,
                xref=f"x{idx}", yref=f"y{idx}",
                x=C_data.min() + (C_data.max() - C_data.min()) * 0.65,
                y=max(TDH_data) * 0.85,
                showarrow=False,
                bgcolor='#1B5E1B' if res.get('is_best') else '#A9A9A9',
                bordercolor='black',
                borderwidth=2,
                font=dict(size=14, color='white'),
                align='left'
            )

    fig.update_xaxes(title_text="Concentração (C)", row=1, col=1, gridcolor='#E0E0E0', showgrid=True)
    fig.update_xaxes(title_text="Concentração (C)", row=1, col=2, gridcolor='#E0E0E0', showgrid=True)
    fig.update_xaxes(title_text="Concentração (C)", row=1, col=3, gridcolor='#E0E0E0', showgrid=True)
    fig.update_yaxes(title_text="TDH", row=1, col=1, gridcolor='#E0E0E0', showgrid=True)
    fig.update_yaxes(gridcolor='#E0E0E0', showgrid=True, row=1, col=2)
    fig.update_yaxes(gridcolor='#E0E0E0', showgrid=True, row=1, col=3)

    fig.update_layout(
        height=500,
        showlegend=True,
        font=dict(size=12, color='#073B4C')
    )

    for annotation in fig['layout']['annotations']:
        annotation['font'] = dict(size=14, color='white')

    return fig


def export_cstr_results_to_excel(results, TDH_data, C_data, C0):
    """Exporta resultados CSTR para Excel"""
    output = BytesIO()

    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df_original = pd.DataFrame({
            'TDH': TDH_data,
            'Concentração': C_data
        })
        df_original.to_excel(writer, sheet_name='Dados Originais', index=False)

        info_df = pd.DataFrame({'Parâmetro': ['C0 (Concentração Inicial)'], 'Valor': [C0]})
        info_df.to_excel(writer, sheet_name='Informações', index=False)

        params_data = []
        for model_name, res in results.items():
            if 'params' in res:
                model_label = model_name.replace('_', ' ').title()
                for param, value in res['params'].items():
                    params_data.append({
                        'Modelo': model_label,
                        'Parâmetro': param,
                        'Valor': value
                    })
        df_params = pd.DataFrame(params_data)
        df_params.to_excel(writer, sheet_name='Parâmetros', index=False)

        metrics_data = []
        for model_name, res in results.items():
            if 'r_squared' in res:
                metrics_data.append({
                    'Modelo': model_name.replace('_', ' ').title(),
                    'R²': res['r_squared'],
                    'RMSE': res['rmse'],
                    'AIC': res['aic'],
                    'Melhor': '✓' if res.get('is_best') else ''
                })
        df_metrics = pd.DataFrame(metrics_data)
        df_metrics.to_excel(writer, sheet_name='Métricas', index=False)

        pred_data = {'TDH_real': TDH_data, 'Concentração': C_data}
        for model_name, res in results.items():
            if 'TDH_pred' in res:
                pred_data[f'TDH_pred_{model_name}'] = res['TDH_pred']
        df_pred = pd.DataFrame(pred_data)
        df_pred.to_excel(writer, sheet_name='Predições', index=False)

    return output.getvalue()


st.title(" Análise Cinética de Reatores Biológicos")
st.markdown("**Identificação Automática de Modelos Cinéticos em Reatores Biológicos**")
st.markdown("---")

with st.sidebar:
    st.header(" Configurações")

    st.subheader(" Tipo de Reator")
    reactor_type = st.radio(
        "Selecione o tipo de reator:",
        ["Reator Batelada", "Mistura Completa (CSTR)"]
    )

    st.markdown("---")

    if reactor_type == "Reator Batelada":
        st.subheader(" Fonte de Dados")
        data_source = st.radio(
            "Escolha a fonte:",
            ["Upload de Arquivo", "Dados de Exemplo", "Inserção Manual"]
        )

        if data_source == "Dados de Exemplo":
            sample_type = st.selectbox(
                "Tipo de cinética:",
                ["Primeira Ordem", "Ordem Zero", "Monod"]
            )
    else:
        st.subheader(" Fonte de Dados")
        data_source_cstr = st.radio(
            "Escolha a fonte:",
            ["Upload de Arquivo (CSTR)", "Inserção Manual (CSTR)"],
            key="cstr_source"
        )
    
    st.markdown("---")
    st.subheader(" Unidades")
    
    time_unit = st.selectbox(
        "Tempo:",
        ["horas", "minutos", "dias", "segundos"],
        index=0
    )
    
    conc_unit = st.selectbox(
        "Concentração:",
        ["mg/L", "g/L", "µg/L", "ppm", "mM", "mol/L"],
        index=0
    )
    
    st.markdown("---")


df = None

if reactor_type == "Reator Batelada":
    # ===================== REATOR BATELADA =====================

    if data_source == "Upload de Arquivo":
        st.subheader("Upload de Arquivo")
        uploaded_file = st.file_uploader(
            "Envie um arquivo CSV ou Excel",
            type=['csv', 'xlsx', 'xls']
        )

        if uploaded_file:
            try:
                if uploaded_file.name.endswith('.csv'):
                    df = pd.read_csv(uploaded_file)
                else:
                    df = pd.read_excel(uploaded_file)
                st.success("Arquivo carregado com sucesso!")
            except Exception as e:
                st.error(f" Erro ao ler arquivo: {e}")

        else:
            st.info(" Faça upload de um arquivo com as colunas: **Tempo** e **Concentração**")

            template = pd.DataFrame({
                'Tempo': [0, 1, 2, 3, 4, 5],
                'Concentração': [100, 85, 72, 61, 52, 44]
            })
            csv = template.to_csv(index=False)
            st.download_button(
                label=" Baixar Template CSV",
                data=csv,
                file_name="template_dados.csv",
                mime="text/csv"
            )

    elif data_source == "Dados de Exemplo":
        df = load_sample_data(sample_type)
        st.success(f" Dados de exemplo carregados: **{sample_type}**")

    else:
        st.subheader(" Inserção Manual de Dados")

        num_points = st.number_input("Número de pontos:", min_value=5, max_value=50, value=8)

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Tempo**")
            t_values = []
            for i in range(num_points):
                val = st.number_input(f"t[{i}]", value=float(i), key=f"t_{i}", label_visibility="collapsed")
                t_values.append(val)

        with col2:
            st.write("**Concentração**")
            C_values = []
            for i in range(num_points):
                val = st.number_input(f"C[{i}]", value=100.0 - i*10, key=f"C_{i}", label_visibility="collapsed")
                C_values.append(val)

        df = pd.DataFrame({'Tempo': t_values, 'Concentração': C_values})

    if df is not None:
        if len(df.columns) >= 2:
            df.columns = ['Tempo', 'Concentração'] + list(df.columns[2:])

        st.markdown("---")
        st.subheader(" Preview dos Dados")

        col1, col2 = st.columns([2, 1])

        with col1:
            st.dataframe(df, use_container_width=True)

        with col2:
            st.metric("Número de pontos", len(df))
            st.metric("Concentração inicial", f"{df['Concentração'].iloc[0]:.2f}")
            st.metric("Concentração final", f"{df['Concentração'].iloc[-1]:.2f}")

        # Gráfico inicial dos dados
        fig_data = go.Figure()
        fig_data.add_trace(go.Scatter(
            x=df.iloc[:, 0],
            y=df.iloc[:, 1],
            mode='markers+lines',
            marker=dict(size=10, color='blue'),
            line=dict(dash='dash', color='lightblue')
        ))
        fig_data.update_layout(
            title="Dados Experimentais",
            xaxis_title=f"Tempo ({time_unit})",
            yaxis_title=f"Concentração ({conc_unit})",
            height=400
        )
        st.plotly_chart(fig_data, use_container_width=True)

        st.markdown("---")

        if st.button(" Executar Análise Cinética", type="primary", use_container_width=True):

            with st.spinner(" Ajustando modelos... Isso pode levar alguns segundos."):

                t_data = df.iloc[:, 0].values
                C_data = df.iloc[:, 1].values

                km = KineticModels(t_data, C_data)
                results = km.fit_all()

                st.success("Análise concluída!")

            st.markdown("---")
            st.subheader("Resultados da Análise")

            st.markdown("### Comparação dos Modelos")

            model_names_pt = {
                'zero_order': 'Ordem Zero',
                'first_order': 'Primeira Ordem',
                'monod': 'Monod'
            }

            comparison_data = []
            for model_name, res in results.items():
                if 'r_squared' in res:
                    comparison_data.append({
                        'Modelo': model_names_pt.get(model_name, model_name.replace('_', ' ').title()),
                        'R²': f"{res['r_squared']:.4f}",
                        'RMSE': f"{res['rmse']:.2f}",
                        'AIC': f"{res['aic']:.2f}",
                        'Melhor': '✓' if res.get('is_best') else ''
                    })

            df_comparison = pd.DataFrame(comparison_data)

            def highlight_best(row):
                if row['Melhor'] == '✓':
                    return ['background-color: #2D7A2D; color: white; font-weight: bold' for _ in row]
                else:
                    return ['' for _ in row]

            st.dataframe(
                df_comparison.style.apply(highlight_best, axis=1),
                use_container_width=True,
                hide_index=True
            )

            st.markdown("### Ajuste dos Modelos")
            fig = create_plotly_graph(results, t_data, C_data)
            st.plotly_chart(fig, use_container_width=True)

            st.markdown("### Detalhes dos Modelos")

            col1, col2, col3 = st.columns(3)

            with col1:
                with st.expander(" Ordem Zero"):
                    if 'zero_order' in results and 'params' in results['zero_order']:
                        res = results['zero_order']
                        st.latex(r"C(t) = C_0 - k_0 \cdot t")
                        st.write("**Parâmetros:**")
                        for param, value in res['params'].items():
                            st.write(f"- {param} = {value:.4f}")
                        st.write(f"**Equação ajustada:**")
                        st.code(res['equation'])

            with col2:
                with st.expander(" Primeira Ordem"):
                    if 'first_order' in results and 'params' in results['first_order']:
                        res = results['first_order']
                        st.latex(r"C(t) = C_0 \cdot e^{-k_1 \cdot t}")
                        st.write("**Parâmetros:**")
                        for param, value in res['params'].items():
                            st.write(f"- {param} = {value:.4f}")
                        st.write(f"**Equação ajustada:**")
                        st.code(res['equation'])

            with col3:
                with st.expander(" Modelo de Monod"):
                    if 'monod' in results and 'params' in results['monod']:
                        res = results['monod']
                        st.latex(r"\frac{dC}{dt} = -\frac{k_{max} \cdot C}{K_s + C}")
                        st.write("**Parâmetros:**")
                        for param, value in res['params'].items():
                            st.write(f"- {param} = {value:.4f}")
                        st.write(f"**Equação ajustada:**")
                        st.code(res['equation'])

            st.markdown("---")
            st.subheader(" Exportar Resultados")

            col1, col2 = st.columns(2)

            with col1:
                excel_data = export_results_to_excel(results, t_data, C_data)
                st.download_button(
                    label=" Baixar Resultados (Excel)",
                    data=excel_data,
                    file_name="resultados_cinetica.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

            with col2:
                csv_params = df_comparison.to_csv(index=False)
                st.download_button(
                    label=" Baixar Comparação (CSV)",
                    data=csv_params,
                    file_name="comparacao_modelos.csv",
                    mime="text/csv"
                )

    else:
        st.info(" Configure a fonte de dados na barra lateral para começar!")

else:
    # ===================== MISTURA COMPLETA (CSTR) =====================

    st.subheader("Reator de Mistura Completa (CSTR)")
    st.markdown(
        r"""
        **Modelo do balanço de massa em estado estacionário:**

        $$TDH = \frac{C_0 - C}{r}$$

        Onde **TDH** é o Tempo de Detenção Hidráulica, **C₀** é a concentração inicial (afluente),
        **C** é a concentração final (efluente) e **r** é a taxa de reação.
        """
    )
    st.markdown("---")

    # Entrada de C0
    C0_cstr = st.number_input(
        "Concentração inicial (C₀):",
        min_value=0.0,
        value=100.0,
        step=1.0,
        format="%.2f",
        help="Concentração do afluente (entrada do reator)"
    )

    df_cstr = None

    if data_source_cstr == "Upload de Arquivo (CSTR)":
        st.subheader("Upload de Arquivo")
        uploaded_file_cstr = st.file_uploader(
            "Envie um arquivo CSV ou Excel com colunas: **TDH** e **Concentração**",
            type=['csv', 'xlsx', 'xls'],
            key="cstr_upload"
        )

        if uploaded_file_cstr:
            try:
                if uploaded_file_cstr.name.endswith('.csv'):
                    df_cstr = pd.read_csv(uploaded_file_cstr)
                else:
                    df_cstr = pd.read_excel(uploaded_file_cstr)
                st.success("Arquivo carregado com sucesso!")
            except Exception as e:
                st.error(f" Erro ao ler arquivo: {e}")

        else:
            st.info(" Faça upload de um arquivo com as colunas: **TDH** e **Concentração**")

            template_cstr = pd.DataFrame({
                'TDH': [2, 4, 6, 8, 10, 12],
                'Concentração': [80, 60, 45, 35, 28, 22]
            })
            csv_cstr = template_cstr.to_csv(index=False)
            st.download_button(
                label=" Baixar Template CSV (CSTR)",
                data=csv_cstr,
                file_name="template_dados_cstr.csv",
                mime="text/csv"
            )

    else:
        st.subheader(" Inserção Manual de Dados (CSTR)")

        num_points_cstr = st.number_input(
            "Número de pontos:", min_value=3, max_value=50, value=6, key="cstr_npts"
        )

        col1, col2 = st.columns(2)

        with col1:
            st.write("**TDH**")
            tdh_values = []
            for i in range(num_points_cstr):
                val = st.number_input(
                    f"TDH[{i}]", value=float((i + 1) * 2),
                    key=f"tdh_{i}", label_visibility="collapsed"
                )
                tdh_values.append(val)

        with col2:
            st.write("**Concentração (C)**")
            C_values_cstr = []
            for i in range(num_points_cstr):
                default_c = max(C0_cstr - (i + 1) * 12, 5.0)
                val = st.number_input(
                    f"C[{i}]", value=default_c,
                    key=f"cstr_C_{i}", label_visibility="collapsed"
                )
                C_values_cstr.append(val)

        df_cstr = pd.DataFrame({'TDH': tdh_values, 'Concentração': C_values_cstr})

    # Processar dados CSTR
    if df_cstr is not None:
        if len(df_cstr.columns) >= 2:
            df_cstr.columns = ['TDH', 'Concentração'] + list(df_cstr.columns[2:])

        st.markdown("---")
        st.subheader(" Preview dos Dados")

        col1, col2 = st.columns([2, 1])

        with col1:
            st.dataframe(df_cstr, use_container_width=True)

        with col2:
            st.metric("Número de pontos", len(df_cstr))
            st.metric("C₀ (afluente)", f"{C0_cstr:.2f}")
            st.metric("C mínimo (efluente)", f"{df_cstr['Concentração'].min():.2f}")

        # Gráfico dos dados brutos
        fig_data_cstr = go.Figure()
        fig_data_cstr.add_trace(go.Scatter(
            x=df_cstr['TDH'],
            y=df_cstr['Concentração'],
            mode='markers+lines',
            marker=dict(size=10, color='blue'),
            line=dict(dash='dash', color='lightblue')
        ))
        fig_data_cstr.update_layout(
            title="Dados Experimentais - CSTR",
            xaxis_title=f"TDH ({time_unit})",
            yaxis_title=f"Concentração ({conc_unit})",
            height=400
        )
        st.plotly_chart(fig_data_cstr, use_container_width=True)

        st.markdown("---")

        if st.button(" Executar Análise Cinética (CSTR)", type="primary", use_container_width=True):

            TDH_data = df_cstr['TDH'].values
            C_data = df_cstr['Concentração'].values

            # Validação
            if np.any(C_data >= C0_cstr):
                st.error("Erro: Todas as concentrações (C) devem ser menores que C₀!")
            elif np.any(C_data <= 0):
                st.error("Erro: Todas as concentrações (C) devem ser maiores que zero!")
            else:
                with st.spinner(" Ajustando modelos CSTR... Isso pode levar alguns segundos."):
                    cstr = CSTRKineticModels(TDH_data, C_data, C0_cstr)
                    results = cstr.fit_all()
                    st.success("Análise concluída!")

                st.markdown("---")
                st.subheader("Resultados da Análise (CSTR)")

                st.markdown("### Comparação dos Modelos")

                model_names_pt = {
                    'zero_order': 'Ordem Zero',
                    'first_order': 'Primeira Ordem',
                    'monod': 'Monod'
                }

                comparison_data = []
                for model_name, res in results.items():
                    if 'r_squared' in res:
                        comparison_data.append({
                            'Modelo': model_names_pt.get(model_name, model_name.replace('_', ' ').title()),
                            'R²': f"{res['r_squared']:.4f}",
                            'RMSE': f"{res['rmse']:.2f}",
                            'AIC': f"{res['aic']:.2f}",
                            'Melhor': '✓' if res.get('is_best') else ''
                        })

                df_comparison = pd.DataFrame(comparison_data)

                def highlight_best_cstr(row):
                    if row['Melhor'] == '✓':
                        return ['background-color: #2D7A2D; color: white; font-weight: bold' for _ in row]
                    else:
                        return ['' for _ in row]

                st.dataframe(
                    df_comparison.style.apply(highlight_best_cstr, axis=1),
                    use_container_width=True,
                    hide_index=True
                )

                st.markdown("### Ajuste dos Modelos")
                fig = create_cstr_plotly_graph(results, TDH_data, C_data, C0_cstr)
                st.plotly_chart(fig, use_container_width=True)

                st.markdown("### Detalhes dos Modelos")

                col1, col2, col3 = st.columns(3)

                with col1:
                    with st.expander(" Ordem Zero"):
                        if 'zero_order' in results and 'params' in results['zero_order']:
                            res = results['zero_order']
                            st.latex(r"TDH = \frac{C_0 - C}{k_0}")
                            st.latex(r"r = k_0")
                            st.write("**Parâmetros:**")
                            for param, value in res['params'].items():
                                st.write(f"- {param} = {value:.4f}")
                            st.write("**Equação ajustada:**")
                            st.code(res['equation'])
                            st.write("**Taxa de reação:**")
                            st.code(res['rate_eq'])

                with col2:
                    with st.expander(" Primeira Ordem"):
                        if 'first_order' in results and 'params' in results['first_order']:
                            res = results['first_order']
                            st.latex(r"TDH = \frac{C_0 - C}{k_1 \cdot C}")
                            st.latex(r"r = k_1 \cdot C")
                            st.write("**Parâmetros:**")
                            for param, value in res['params'].items():
                                st.write(f"- {param} = {value:.4f}")
                            st.write("**Equação ajustada:**")
                            st.code(res['equation'])
                            st.write("**Taxa de reação:**")
                            st.code(res['rate_eq'])

                with col3:
                    with st.expander(" Modelo de Monod"):
                        if 'monod' in results and 'params' in results['monod']:
                            res = results['monod']
                            st.latex(r"TDH = \frac{(C_0 - C)(K_s + C)}{k_{max} \cdot C}")
                            st.latex(r"r = \frac{k_{max} \cdot C}{K_s + C}")
                            st.write("**Parâmetros:**")
                            for param, value in res['params'].items():
                                st.write(f"- {param} = {value:.4f}")
                            st.write("**Equação ajustada:**")
                            st.code(res['equation'])
                            st.write("**Taxa de reação:**")
                            st.code(res['rate_eq'])

                st.markdown("---")
                st.subheader(" Exportar Resultados")

                col1, col2 = st.columns(2)

                with col1:
                    excel_data = export_cstr_results_to_excel(results, TDH_data, C_data, C0_cstr)
                    st.download_button(
                        label=" Baixar Resultados (Excel)",
                        data=excel_data,
                        file_name="resultados_cinetica_cstr.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )

                with col2:
                    csv_params = df_comparison.to_csv(index=False)
                    st.download_button(
                        label=" Baixar Comparação (CSV)",
                        data=csv_params,
                        file_name="comparacao_modelos_cstr.csv",
                        mime="text/csv"
                    )

    else:
        st.info(" Configure a fonte de dados na barra lateral para começar!")

st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray;'>
    <p>Ferramenta desenvolvida para Iniciação Científica - UEPG 2026</p>
    <p>Desenvolvido em Python por João Elias Annes de Assis, orientado pelo Professor Guilherme Araujo Vuitik</p>
    </div>
    """,
    unsafe_allow_html=True
)