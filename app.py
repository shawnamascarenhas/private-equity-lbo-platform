"""Streamlit interface for the private-equity LBO analysis platform."""

from __future__ import annotations

import tempfile
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lbo_model.debt_schedule import DebtScheduleError, build_debt_schedule
from lbo_model.inputs import InputValidationError, SCENARIOS, load_model_inputs
from lbo_model.operating_model import build_operating_forecast
from lbo_model.returns import ReturnsModelError, calculate_investment_returns
from lbo_model.sensitivity import (
    apply_underwriting_overrides,
    build_entry_exit_sensitivity,
    build_growth_exit_sensitivity,
    build_growth_margin_sensitivity,
    build_leverage_exit_sensitivity,
    build_margin_exit_sensitivity,
    run_scenarios,
)
from lbo_model.sources_uses import TransactionModelError, build_sources_and_uses


PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_WORKBOOK = PROJECT_ROOT / "outputs" / "step_02" / "lbo_input_template.xlsx"
NAVY = "#17365D"
BLUE = "#4472C4"
SKY = "#A9C4E4"
GREEN = "#548235"
RED = "#C00000"
GOLD = "#C9A227"


st.set_page_config(
    page_title="LBO Investment Analysis",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp { background-color: #F7F9FC; }
    [data-testid="stSidebar"] { background-color: #EEF3F8; }
    [data-testid="stMetric"] {
        background: white;
        border: 1px solid #D9E2F3;
        border-radius: 8px;
        padding: 14px 16px;
        box-shadow: 0 1px 2px rgba(23, 54, 93, 0.06);
    }
    h1, h2, h3 { color: #17365D; }
    h1 { font-size: 1.9rem !important; line-height: 1.15 !important; }
    .model-subtitle { color: #5B6573; margin-top: -0.75rem; margin-bottom: 1.4rem; }
    .investment-summary {
        background: white;
        border-left: 5px solid #4472C4;
        border-radius: 6px;
        padding: 1rem 1.2rem;
        margin: 0.5rem 0 1rem 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def _load_default_inputs(path: str):
    return load_model_inputs(path)


def _load_uploaded_inputs(uploaded_file):
    suffix = Path(uploaded_file.name).suffix or ".xlsx"
    with tempfile.NamedTemporaryFile(suffix=suffix) as handle:
        handle.write(uploaded_file.getvalue())
        handle.flush()
        return load_model_inputs(handle.name)


def _money(value: float) -> str:
    return f"₹{value:,.1f} cr"


def _multiple(value: float) -> str:
    return f"{value:.2f}x"


def _percent(value: float) -> str:
    return f"{value:.1%}"


def _chart_layout(title: str, y_title: str) -> dict:
    return {
        "title": {"text": title, "font": {"size": 18, "color": NAVY}},
        "paper_bgcolor": "white",
        "plot_bgcolor": "white",
        "font": {"family": "Arial", "color": "#2B2B2B"},
        "margin": {"l": 50, "r": 30, "t": 60, "b": 50},
        "legend": {"orientation": "h", "y": 1.08, "x": 0},
        "yaxis": {"title": y_title, "gridcolor": "#E8EDF4", "zeroline": False},
        "xaxis": {"title": "Fiscal year", "showgrid": False},
        "hovermode": "x unified",
    }


def _investment_summary(result, debt_schedule) -> str:
    multiple_statement = (
        "no multiple expansion"
        if abs(result.exit_multiple - result.entry_multiple) < 1e-9
        else f"a {result.exit_multiple - result.entry_multiple:+.1f}x entry-to-exit multiple change"
    )
    revolver_draw = max(period.revolver_draw for period in debt_schedule.periods)
    liquidity = (
        f"The peak revolver draw is {_money(revolver_draw)}."
        if revolver_draw > 1e-8
        else "The case does not require a revolver draw."
    )
    return (
        f"The <strong>{result.scenario.lower()} case</strong> produces a <strong>{_multiple(result.moic)} MOIC</strong> and "
        f"<strong>{_percent(result.irr)} gross IRR</strong> over {result.holding_period_years:.1f} years. "
        f"Exit net leverage falls to <strong>{debt_schedule.periods[-1].net_debt_to_ebitda:.2f}x</strong>, with "
        f"{multiple_statement}. {liquidity}"
    )


try:
    st.sidebar.header("Model inputs")
    uploaded = st.sidebar.file_uploader("Upload an LBO input workbook", type=("xlsx",))
    base_inputs = _load_uploaded_inputs(uploaded) if uploaded else _load_default_inputs(str(DEFAULT_WORKBOOK))

    scenario = st.sidebar.selectbox(
        "Scenario",
        SCENARIOS,
        index=SCENARIOS.index(base_inputs.selected_scenario),
    )
    base_exit = base_inputs.exit_by_scenario[scenario]
    st.sidebar.subheader("Underwriting overrides")
    entry_multiple = st.sidebar.number_input(
        "Entry EBITDA multiple",
        min_value=1.0,
        max_value=30.0,
        value=float(base_inputs.transaction.entry_multiple),
        step=0.5,
        format="%.1f",
    )
    exit_multiple = st.sidebar.number_input(
        "Exit EBITDA multiple",
        min_value=1.0,
        max_value=30.0,
        value=float(base_exit.exit_multiple),
        step=0.5,
        format="%.1f",
    )
    leverage = st.sidebar.number_input(
        "Initial leverage",
        min_value=0.5,
        max_value=10.0,
        value=float(base_inputs.transaction.initial_leverage),
        step=0.5,
        format="%.1f",
    )
    growth_delta_pct = st.sidebar.slider("Revenue-growth change", -5.0, 5.0, 0.0, 0.5, format="%.1f%%")
    margin_delta_pct = st.sidebar.slider("EBITDA-margin change", -5.0, 5.0, 0.0, 0.5, format="%.1f%%")
    growth_delta = growth_delta_pct / 100
    margin_delta = margin_delta_pct / 100

    inputs = apply_underwriting_overrides(
        base_inputs,
        scenario,
        entry_multiple=entry_multiple,
        exit_multiple=exit_multiple,
        leverage=leverage,
        revenue_growth_delta=growth_delta,
        ebitda_margin_delta=margin_delta,
    )
    forecast = build_operating_forecast(inputs, scenario)
    transaction = build_sources_and_uses(inputs)
    debt_schedule = build_debt_schedule(inputs, forecast, transaction, scenario)
    returns = calculate_investment_returns(inputs, forecast, transaction, debt_schedule, scenario)

    st.title("Private Equity LBO Investment Analysis")
    st.markdown(
        f'<div class="model-subtitle">{inputs.company} · {scenario} case · {inputs.currency} · '
        f'{inputs.entry_date:%d %b %Y} to {inputs.exit_date:%d %b %Y}</div>',
        unsafe_allow_html=True,
    )

    overview_tab, operating_tab, debt_tab, transaction_tab, sensitivity_tab, inputs_tab = st.tabs(
        ("Overview", "Operating case", "Debt schedule", "Transaction", "Sensitivities", "Inputs")
    )

    with overview_tab:
        metric_columns = st.columns(3)
        metric_columns[0].metric("Gross IRR", _percent(returns.irr))
        metric_columns[1].metric("MOIC", _multiple(returns.moic))
        metric_columns[2].metric("Exit net leverage", f"{debt_schedule.periods[-1].net_debt_to_ebitda:.2f}x")
        equity_columns = st.columns(2)
        equity_columns[0].metric("Sponsor equity", _money(returns.sponsor_equity))
        equity_columns[1].metric("Sponsor proceeds", _money(returns.sponsor_exit_proceeds))

        st.markdown(
            f'<div class="investment-summary">{_investment_summary(returns, debt_schedule)}</div>',
            unsafe_allow_html=True,
        )

        left, right = st.columns((1.15, 1))
        with left:
            scenario_results = run_scenarios(
                apply_underwriting_overrides(
                    base_inputs,
                    base_inputs.selected_scenario,
                    entry_multiple=entry_multiple,
                    leverage=leverage,
                )
            )
            scenario_df = pd.DataFrame(
                [
                    {
                        "Scenario": name,
                        "Exit EBITDA": result.exit_ebitda,
                        "Exit net debt": result.exit_net_debt,
                        "MOIC": result.moic,
                        "IRR": result.irr,
                    }
                    for name, result in scenario_results.items()
                ]
            )
            st.subheader("Scenario comparison")
            st.dataframe(
                scenario_df.style.format(
                    {"Exit EBITDA": "{:,.1f}", "Exit net debt": "{:,.1f}", "MOIC": "{:.2f}x", "IRR": "{:.1%}"}
                ),
                hide_index=True,
                width='stretch',
            )
        with right:
            attribution = returns.attribution
            attribution_labels = ("EBITDA growth", "Multiple change", "Net-debt reduction", "Entry fees", "Exit costs")
            attribution_values = (
                attribution.ebitda_growth,
                attribution.multiple_change,
                attribution.net_debt_reduction,
                -attribution.entry_fees,
                -attribution.exit_costs,
            )
            attribution_fig = go.Figure(
                go.Bar(
                    x=attribution_labels,
                    y=attribution_values,
                    marker_color=[GREEN, BLUE, SKY, RED, RED],
                    text=[f"{value:,.0f}" for value in attribution_values],
                    textposition="outside",
                )
            )
            attribution_fig.update_layout(**_chart_layout("Value-creation attribution", "INR crore"))
            st.plotly_chart(attribution_fig, width='stretch')

    with operating_tab:
        years = [period.year for period in forecast.periods]
        operating_fig = go.Figure()
        operating_fig.add_trace(
            go.Bar(name="Revenue", x=years, y=[period.revenue for period in forecast.periods], marker_color=SKY)
        )
        operating_fig.add_trace(
            go.Bar(name="EBITDA", x=years, y=[period.ebitda for period in forecast.periods], marker_color=BLUE)
        )
        operating_fig.update_layout(**_chart_layout("Revenue and EBITDA", "INR crore"), barmode="group")
        st.plotly_chart(operating_fig, width='stretch')

        operating_df = pd.DataFrame(forecast.to_records())
        display_operating = operating_df[
            ["year", "revenue_growth", "revenue", "ebitda_margin", "ebitda", "capex", "change_in_nwc", "pre_debt_cash_flow"]
        ].rename(
            columns={
                "year": "Year",
                "revenue_growth": "Revenue growth",
                "revenue": "Revenue",
                "ebitda_margin": "EBITDA margin",
                "ebitda": "EBITDA",
                "capex": "Capex",
                "change_in_nwc": "Change in NWC",
                "pre_debt_cash_flow": "Pre-debt cash flow",
            }
        )
        st.dataframe(
            display_operating.style.format(
                {
                    "Revenue growth": "{:.1%}",
                    "Revenue": "{:,.1f}",
                    "EBITDA margin": "{:.1%}",
                    "EBITDA": "{:,.1f}",
                    "Capex": "{:,.1f}",
                    "Change in NWC": "{:,.1f}",
                    "Pre-debt cash flow": "{:,.1f}",
                }
            ),
            hide_index=True,
            width='stretch',
        )

    with debt_tab:
        debt_years = [period.year for period in debt_schedule.periods]
        debt_fig = go.Figure()
        debt_fig.add_trace(
            go.Bar(name="Closing debt", x=debt_years, y=[period.closing_total_debt for period in debt_schedule.periods], marker_color=NAVY)
        )
        debt_fig.add_trace(
            go.Scatter(
                name="Net leverage",
                x=debt_years,
                y=[period.net_debt_to_ebitda for period in debt_schedule.periods],
                mode="lines+markers",
                line={"color": GOLD, "width": 3},
                yaxis="y2",
            )
        )
        debt_fig.update_layout(
            **_chart_layout("Debt paydown and leverage", "Closing debt (INR crore)"),
            yaxis2={"title": "Net debt / EBITDA", "overlaying": "y", "side": "right", "showgrid": False, "ticksuffix": "x"},
        )
        st.plotly_chart(debt_fig, width='stretch')

        debt_df = pd.DataFrame(debt_schedule.summary_rows()).rename(
            columns={
                "year": "Year",
                "cash_interest": "Cash interest",
                "cash_taxes": "Cash taxes",
                "mandatory_repayment": "Mandatory repayment",
                "optional_repayment": "Optional repayment",
                "revolver_draw": "Revolver draw",
                "closing_total_debt": "Closing debt",
                "closing_cash": "Closing cash",
                "net_debt_to_ebitda": "Net leverage",
            }
        )
        debt_df = debt_df[
            ["Year", "Cash interest", "Cash taxes", "Mandatory repayment", "Optional repayment", "Revolver draw", "Closing debt", "Closing cash", "Net leverage"]
        ]
        st.dataframe(
            debt_df.style.format(
                {
                    "Cash interest": "{:,.1f}",
                    "Cash taxes": "{:,.1f}",
                    "Mandatory repayment": "{:,.1f}",
                    "Optional repayment": "{:,.1f}",
                    "Revolver draw": "{:,.1f}",
                    "Closing debt": "{:,.1f}",
                    "Closing cash": "{:,.1f}",
                    "Net leverage": "{:.2f}x",
                }
            ),
            hide_index=True,
            width='stretch',
        )

    with transaction_tab:
        left, right = st.columns(2)
        uses_rows = [row for row in transaction.rows() if row["section"] == "Uses"]
        sources_rows = [row for row in transaction.rows() if row["section"] == "Sources"]
        with left:
            st.subheader("Uses")
            st.dataframe(
                pd.DataFrame(uses_rows)[["item", "amount"]].rename(columns={"item": "Use", "amount": "INR crore"}).style.format({"INR crore": "{:,.1f}"}),
                hide_index=True,
                width='stretch',
            )
        with right:
            st.subheader("Sources")
            st.dataframe(
                pd.DataFrame(sources_rows)[["item", "amount"]].rename(columns={"item": "Source", "amount": "INR crore"}).style.format({"INR crore": "{:,.1f}"}),
                hide_index=True,
                width='stretch',
            )
        st.success(f"Sources and uses reconcile to {_money(transaction.total_uses)}.")

    with sensitivity_tab:
        control_1, control_2 = st.columns(2)
        metric_labels = {
            "irr": "IRR",
            "moic": "MOIC",
            "exit_equity": "Exit equity value",
            "closing_debt": "Closing debt",
        }
        metric = control_1.selectbox(
            "Output metric",
            tuple(metric_labels),
            format_func=metric_labels.get,
        )
        table_name = control_2.selectbox(
            "Sensitivity",
            (
                "Entry multiple vs exit multiple",
                "Revenue growth vs exit multiple",
                "EBITDA margin vs exit multiple",
                "Initial leverage vs exit multiple",
                "Revenue growth vs EBITDA margin",
            ),
        )
        builders = {
            "Entry multiple vs exit multiple": build_entry_exit_sensitivity,
            "Revenue growth vs exit multiple": build_growth_exit_sensitivity,
            "EBITDA margin vs exit multiple": build_margin_exit_sensitivity,
            "Initial leverage vs exit multiple": build_leverage_exit_sensitivity,
            "Revenue growth vs EBITDA margin": build_growth_margin_sensitivity,
        }
        table = builders[table_name](inputs, scenario=scenario, metric=metric)
        z_values = [[value * 100 if metric == "irr" else value for value in row] for row in table.values]
        if metric == "irr":
            display_values = [[f"{value:.1%}" for value in row] for row in table.values]
            colorbar_title = "IRR %"
        elif metric == "moic":
            display_values = [[f"{value:.2f}x" for value in row] for row in table.values]
            colorbar_title = "MOIC"
        else:
            display_values = [[f"₹{value:,.1f} cr" for value in row] for row in table.values]
            colorbar_title = "INR crore"
        heatmap = go.Figure(
            go.Heatmap(
                z=z_values,
                x=table.column_values,
                y=table.row_values,
                colorscale=[[0, "#F4CCCC"], [0.5, "#FFF2CC"], [1, "#D9EAD3"]],
                text=display_values,
                texttemplate="%{text}",
                hovertemplate=f"{table.row_driver}: %{{y}}<br>{table.column_driver}: %{{x}}<br>%{{text}}<extra></extra>",
                colorbar={"title": colorbar_title},
            )
        )
        heatmap.update_layout(
            title={"text": f"{table.name} · {metric_labels[metric]}", "font": {"size": 18, "color": NAVY}},
            xaxis_title=table.column_driver.replace("_", " ").title(),
            yaxis_title=table.row_driver.replace("_", " ").title(),
            paper_bgcolor="white",
            font={"family": "Arial"},
            margin={"l": 70, "r": 30, "t": 70, "b": 60},
        )
        st.plotly_chart(heatmap, width='stretch')

    with inputs_tab:
        st.subheader("Active underwriting assumptions")
        assumptions_df = pd.DataFrame(
            [
                ("Scenario", scenario),
                ("Entry EBITDA multiple", f"{entry_multiple:.1f}x"),
                ("Exit EBITDA multiple", f"{exit_multiple:.1f}x"),
                ("Initial leverage", f"{leverage:.1f}x"),
                ("Revenue-growth change", f"{growth_delta:+.1%}"),
                ("EBITDA-margin change", f"{margin_delta:+.1%}"),
                ("Cash sweep", f"{inputs.debt.cash_sweep_rate:.1%}"),
                ("Cash tax rate", f"{inputs.cash_tax_rate:.1%}"),
                ("Minimum cash", _money(inputs.debt.minimum_cash)),
                ("Revolver commitment", _money(inputs.debt.revolver_commitment)),
            ],
            columns=("Assumption", "Value"),
        )
        st.dataframe(assumptions_df, hide_index=True, width='stretch')
        st.caption(
            "Yellow cells in the Excel workbook are editable inputs. Dashboard overrides apply only to the current app session."
        )

except (InputValidationError, TransactionModelError, DebtScheduleError, ReturnsModelError, ValueError) as error:
    st.error(f"The model could not be calculated: {error}")
    st.stop()
