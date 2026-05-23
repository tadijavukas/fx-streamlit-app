# ---------------------------------------------------
# COMMERCIAL FX RISK MANAGEMENT PLATFORM
# ---------------------------------------------------

import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import yfinance as yf

# ---------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------

st.set_page_config(
    page_title="Commercial FX Risk Platform",
    layout="wide"
)

# ---------------------------------------------------
# TITLE
# ---------------------------------------------------

st.title("Commercial FX Risk Management Platform")
st.subheader("Multi-Currency Exposure & Hedging Analytics")

st.markdown("""
### Corporate FX Risk Dashboard

This platform models:
- live FX market exposure
- Monte Carlo simulation
- Value at Risk (VaR)
- hedging strategies
- forward contracts
- FX options
- stress testing
- treasury risk analytics

The framework is designed to demonstrate
how corporations manage foreign exchange risk.
""")

# ---------------------------------------------------
# SIDEBAR
# ---------------------------------------------------

st.sidebar.header("Model Inputs")

# ---------------------------------------------------
# CURRENCY SELECTION
# ---------------------------------------------------

base_currency = st.sidebar.selectbox(
    "Base Currency",
    ["USD", "EUR", "GBP", "JPY", "AUD", "CHF"],
    help="""
The foreign currency exposure.

Example:
A Canadian importer paying USD invoices
has USD exposure.
"""
)

quote_currency = st.sidebar.selectbox(
    "Quote Currency",
    ["CAD", "USD", "EUR", "GBP", "JPY"],
    help="""
The domestic/reporting currency used to
measure exposure value.
"""
)

currency_pair_display = f"{base_currency}/{quote_currency}"

currency_pair_yf = f"{base_currency}{quote_currency}=X"

# ---------------------------------------------------
# LIVE FX RATE
# ---------------------------------------------------

try:

    ticker = yf.Ticker(currency_pair_yf)

    live_data = ticker.history(period="1d")

    spot_rate = float(
        live_data["Close"].iloc[-1]
    )

except:

    spot_rate = 1.38

    st.warning(
        "Live FX data unavailable. "
        "Using fallback spot rate."
    )

# ---------------------------------------------------
# LIVE RATE DISPLAY
# ---------------------------------------------------

st.sidebar.metric(
    "Live FX Rate",
    f"{spot_rate:.4f}"
)

# ---------------------------------------------------
# EXPOSURE TYPE
# ---------------------------------------------------

exposure_type = st.sidebar.selectbox(
    "Exposure Type",
    [
        "Importer (Payables)",
        "Exporter (Receivables)"
    ],
    help="""
Importer:
Must PAY foreign currency.

Exporter:
Will RECEIVE foreign currency.
"""
)

# ---------------------------------------------------
# FX EXPOSURE
# ---------------------------------------------------

fx_exposure = st.sidebar.number_input(
    f"{base_currency} Exposure Amount",
    value=5000000,
    step=100000,
    help="""
Total foreign currency exposure amount.
"""
)

# ---------------------------------------------------
# HEDGING OPTIONS
# ---------------------------------------------------

options = [
    "No Hedge",
    "FX Forward",
    "50% Forward Hedge",
    "FX Option"
]

# ---------------------------------------------------
# SESSION STATE
# ---------------------------------------------------

if "hedge_selection" not in st.session_state:
    st.session_state.hedge_selection = "No Hedge"

# ---------------------------------------------------
# HEDGE SELECTION
# ---------------------------------------------------

st.sidebar.header("Hedging Strategy")

st.session_state.hedge_selection = st.sidebar.selectbox(
    "Select Hedging Strategy",
    options,
    index=options.index(
        st.session_state.hedge_selection
    ),
    help="""
No Hedge:
Remain fully exposed to FX movements.

FX Forward:
Lock in a future exchange rate.

50% Forward Hedge:
Partially hedge exposure.

FX Option:
Protect against adverse FX moves
while preserving upside potential.
"""
)

hedge_type = st.session_state.hedge_selection

# ---------------------------------------------------
# MODEL INPUTS
# ---------------------------------------------------

volatility = st.sidebar.slider(
    "Annualized Volatility (%)",
    1,
    40,
    10,
    help="""
Volatility measures uncertainty in
exchange rate movements.
"""
) / 100

risk_free_rate = st.sidebar.slider(
    "Risk-Free Rate (%)",
    0,
    10,
    3,
    help="""
The theoretical risk-free interest rate
used in the simulation process.
"""
) / 100

simulation_days = st.sidebar.slider(
    "Time Horizon (Days)",
    30,
    365,
    90,
    help="""
Future time horizon over which
FX exposure is simulated.
"""
)

num_simulations = st.sidebar.slider(
    "Number of Simulations",
    100,
    10000,
    3000,
    help="""
Number of Monte Carlo simulation paths.
"""
)

# ---------------------------------------------------
# HEDGE ASSUMPTIONS
# ---------------------------------------------------

forward_rate = round(
    spot_rate + 0.01,
    4
)

strike_rate = round(
    spot_rate + 0.02,
    4
)

option_premium = 50000

# ---------------------------------------------------
# CORPORATE EXPOSURE
# ---------------------------------------------------

expected_payment = (
    fx_exposure * spot_rate
)

st.header("1. Corporate FX Exposure")

col1, col2, col3 = st.columns(3)

col1.metric(
    "FX Exposure",
    f"{fx_exposure:,.0f} {base_currency}"
)

col2.metric(
    "Spot Rate",
    f"{spot_rate:.4f}"
)

col3.metric(
    "Expected Value",
    f"{expected_payment:,.0f} {quote_currency}"
)

with st.expander("What is FX Exposure?"):

    st.markdown("""
Foreign exchange exposure represents the
financial risk caused by movements in
currency exchange rates.

Example:
A Canadian company owing USD invoices
faces higher costs if USD strengthens
against CAD.
""")

# ---------------------------------------------------
# MONTE CARLO SIMULATION
# ---------------------------------------------------

st.header("2. Monte Carlo FX Simulation")

with st.expander(
    "View Simulation Formula & Methodology"
):

    st.markdown("""
The simulation uses a stochastic process
known as Geometric Brownian Motion (GBM).
""")

    st.latex(
        r"dS_t = \mu S_t dt + \sigma S_t dW_t"
    )

    st.markdown("""
Discretized simulation equation:
""")

    st.latex(
        r"S_{t+1}=S_t e^{((r-\frac{1}{2}\sigma^2)\Delta t + \sigma \sqrt{\Delta t} Z)}"
    )

    st.markdown("""
Where:

- \(S_t\) = FX rate
- \(r\) = risk-free rate
- \(\sigma\) = volatility
- \(Z\) = random normal shock
""")

np.random.seed(42)

simulated_end_rates = []

paths = []

for i in range(num_simulations):

    daily_returns = np.random.normal(
        (
            risk_free_rate
            - 0.5 * volatility**2
        ) / 252,
        volatility / np.sqrt(252),
        simulation_days
    )

    price_path = [spot_rate]

    for r in daily_returns:

        next_price = (
            price_path[-1] * np.exp(r)
        )

        price_path.append(next_price)

    simulated_end_rates.append(
        price_path[-1]
    )

    paths.append(price_path)

simulated_end_rates = np.array(
    simulated_end_rates
)

# ---------------------------------------------------
# SIMULATION CHART
# ---------------------------------------------------

fig_paths = go.Figure()

for path in paths[:100]:

    fig_paths.add_trace(
        go.Scatter(
            y=path,
            mode='lines',
            opacity=0.3,
            line=dict(width=1),
            showlegend=False
        )
    )

fig_paths.update_layout(
    title=f"{currency_pair_display} Monte Carlo Simulation",
    xaxis_title="Days",
    yaxis_title=currency_pair_display
)

st.plotly_chart(
    fig_paths,
    use_container_width=True
)

# ---------------------------------------------------
# DISTRIBUTION
# ---------------------------------------------------

st.header("3. Distribution of FX Outcomes")

fig_hist = px.histogram(
    simulated_end_rates,
    nbins=50,
    title=f"Distribution of Simulated {currency_pair_display} Rates"
)

st.plotly_chart(
    fig_hist,
    use_container_width=True
)

# ---------------------------------------------------
# PAYMENT DISTRIBUTION
# ---------------------------------------------------

payments = (
    fx_exposure * simulated_end_rates
)

mean_payment = np.mean(payments)

percentile_95 = np.percentile(
    payments,
    95
)

percentile_5 = np.percentile(
    payments,
    5
)

var_95 = (
    percentile_95
    - expected_payment
)

# ---------------------------------------------------
# RISK METRICS
# ---------------------------------------------------

st.header("4. Risk Metrics")

with st.expander(
    "View Value at Risk Formula"
):

    st.latex(
        r"VaR_{95\%}=Q_{95\%}(X)-E[X]"
    )

    st.markdown("""
Where:

- \(Q_{95\%}(X)\) = 95th percentile outcome
- \(E[X]\) = expected value

Interpretation:

There is a 5% probability that
losses exceed this threshold.
""")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Expected Value",
    f"{mean_payment:,.0f} {quote_currency}"
)

col2.metric(
    "95% Worst Case",
    f"{percentile_95:,.0f} {quote_currency}"
)

col3.metric(
    "95% VaR",
    f"{var_95:,.0f} {quote_currency}"
)

st.caption("""
VaR estimates potential downside FX exposure
under normal market conditions.
""")

# ---------------------------------------------------
# PROBABILITIES
# ---------------------------------------------------

st.header("5. Scenario Probabilities")

upper_threshold = spot_rate * 1.03

lower_threshold = spot_rate * 0.97

prob_up = np.mean(
    simulated_end_rates > upper_threshold
) * 100

prob_down = np.mean(
    simulated_end_rates < lower_threshold
) * 100

col1, col2 = st.columns(2)

col1.metric(
    f"Probability {currency_pair_display} +3%",
    f"{prob_up:.2f}%"
)

col2.metric(
    f"Probability {currency_pair_display} -3%",
    f"{prob_down:.2f}%"
)

# ---------------------------------------------------
# HEDGE ANALYSIS
# ---------------------------------------------------

st.header("6. Hedging Instrument Analysis")

if hedge_type == "No Hedge":

    strategy_payments = payments

    strategy_name = "No Hedge"

    strategy_description = (
        "The corporation remains fully "
        "exposed to FX fluctuations."
    )

elif hedge_type == "FX Forward":

    strategy_payments = np.full(
        num_simulations,
        fx_exposure * forward_rate
    )

    strategy_name = "FX Forward Hedge"

    strategy_description = (
        "The corporation locks in a "
        "future exchange rate."
    )

elif hedge_type == "50% Forward Hedge":

    hedged_amount = fx_exposure * 0.5

    unhedged_amount = fx_exposure * 0.5

    fixed_component = (
        hedged_amount * forward_rate
    )

    floating_component = (
        unhedged_amount
        * simulated_end_rates
    )

    strategy_payments = (
        fixed_component
        + floating_component
    )

    strategy_name = "50% Forward Hedge"

    strategy_description = (
        "Half the exposure is hedged."
    )

elif hedge_type == "FX Option":

    protected_rates = np.minimum(
        simulated_end_rates,
        strike_rate
    )

    strategy_payments = (
        fx_exposure * protected_rates
    ) + option_premium

    strategy_name = "FX Option Hedge"

    strategy_description = (
        "FX options provide downside "
        "protection while preserving upside."
    )

# ---------------------------------------------------
# STRATEGY METRICS
# ---------------------------------------------------

strategy_mean = np.mean(
    strategy_payments
)

strategy_var95 = np.percentile(
    strategy_payments,
    95
)

strategy_best = np.min(
    strategy_payments
)

strategy_worst = np.max(
    strategy_payments
)

# ---------------------------------------------------
# DISPLAY STRATEGY
# ---------------------------------------------------

st.subheader(strategy_name)

st.markdown(strategy_description)

# ---------------------------------------------------
# CONTRACT DETAILS
# ---------------------------------------------------

st.subheader("Contract Details")

if hedge_type == "No Hedge":

    st.info(
        "No hedging instrument selected."
    )

elif hedge_type == "FX Forward":

    st.write(
        f"Forward Rate: {forward_rate:.4f}"
    )

    st.write(
        f"Locked Value: "
        f"{fx_exposure * forward_rate:,.0f} "
        f"{quote_currency}"
    )

elif hedge_type == "50% Forward Hedge":

    st.write(
        f"Forward Rate: {forward_rate:.4f}"
    )

    st.write(
        f"Hedged Amount: "
        f"{fx_exposure * 0.5:,.0f} "
        f"{base_currency}"
    )

elif hedge_type == "FX Option":

    st.write(
        f"Strike Rate: {strike_rate:.4f}"
    )

    st.write(
        f"Option Premium: "
        f"{option_premium:,.0f} "
        f"{quote_currency}"
    )

# ---------------------------------------------------
# RESULTS TABLE
# ---------------------------------------------------

results_df = pd.DataFrame({

    "Metric": [
        "Expected Value",
        "95% Worst Case",
        "Best Case",
        "Worst Case"
    ],

    "Value": [
        round(strategy_mean, 0),
        round(strategy_var95, 0),
        round(strategy_best, 0),
        round(strategy_worst, 0)
    ]
})

st.dataframe(results_df)

# ---------------------------------------------------
# COMPARISON CHART
# ---------------------------------------------------

comparison_df = pd.DataFrame({

    "Scenario": [
        "Expected Value",
        "95% Worst Case"
    ],

    "Unhedged": [
        mean_payment,
        percentile_95
    ],

    strategy_name: [
        strategy_mean,
        strategy_var95
    ]
})

fig_bar = px.bar(
    comparison_df,
    x="Scenario",
    y=["Unhedged", strategy_name],
    barmode="group",
    title="Hedging Strategy Comparison"
)

st.plotly_chart(
    fig_bar,
    use_container_width=True
)

# ---------------------------------------------------
# STRESS TESTING
# ---------------------------------------------------

st.header("7. Stress Testing & Scenario Analysis")

scenario_rates = {
    "FX Shock (+5%)": spot_rate * 1.05,
    "FX Shock (-5%)": spot_rate * 0.95,
    "Risk-Off (+10%)": spot_rate * 1.10,
    "Risk-On (-7%)": spot_rate * 0.93
}

scenario_results = []

for scenario, rate in scenario_rates.items():

    value = fx_exposure * rate

    scenario_results.append({

        "Scenario": scenario,

        "FX Rate": round(rate, 4),

        "Exposure Value": round(value, 0)
    })

scenario_df = pd.DataFrame(
    scenario_results
)

st.dataframe(scenario_df)

# ---------------------------------------------------
# EXECUTIVE SUMMARY
# ---------------------------------------------------

st.header("8. Executive Summary")

st.markdown(f"""
## Key Findings

### Current FX Exposure
The corporation currently has a foreign exchange exposure of:

### {fx_exposure:,.0f} {base_currency}

This represents the amount of foreign currency that the corporation
must either pay or receive in the future.

For example:
- Importers typically face risk when the foreign currency strengthens.
- Exporters typically benefit when the foreign currency strengthens.

Foreign exchange exposure creates uncertainty because future cash flows
depend on future exchange rate movements.

---

### Current Live FX Rate

The current market exchange rate is:

### {spot_rate:.4f} {currency_pair_display}

This means that:

- 1 unit of {base_currency}
- currently exchanges for
- {spot_rate:.4f} units of {quote_currency}

The spot rate is retrieved dynamically from live market data.

---

### Expected Exposure Value

Based on the current FX rate, the expected exposure value is:

### {expected_payment:,.0f} {quote_currency}

This represents the estimated domestic currency value of the exposure
if exchange rates remain unchanged.

However, FX markets are highly volatile and future rates are uncertain,
which is why risk analysis and hedging are important.

---

### Estimated 95% Worst-Case Outcome

Monte Carlo simulations estimate that the 95% adverse scenario could reach:

### {percentile_95:,.0f} {quote_currency}

Interpretation:

Under normal market conditions, there is only a 5% probability
that the exposure value becomes worse than this level.

This helps corporations estimate potential downside risk caused by
unfavorable exchange rate movements.

---

### Estimated FX Value at Risk (VaR)

The estimated Value at Risk is:

### {var_95:,.0f} {quote_currency}

Value at Risk (VaR) measures the potential increase in exposure value
relative to the expected outcome.

The model computes:

""")

st.latex(
    r"VaR_{95\%}=Q_{95\%}(X)-E[X]"
)

st.markdown(f"""
Where:

- \(Q_{{95\%}}(X)\) = 95th percentile outcome
- \(E[X]\) = expected exposure value

Interpretation:

There is approximately a 5% probability that FX losses exceed
{var_95:,.0f} {quote_currency} over the selected time horizon.

VaR is widely used in:
- treasury risk management
- banking
- portfolio management
- institutional risk analytics

---

# Commercial Interpretation

This framework demonstrates how corporations can:

### Quantify FX Exposure
Estimate how sensitive corporate cash flows are to changes
in exchange rates.

### Evaluate Downside Risk
Measure potential adverse financial outcomes caused by
currency volatility.

### Assess Hedge Effectiveness
Compare how different hedging instruments reduce
FX uncertainty and stabilize exposure value.

### Stabilize Cash Flows
Reduce unpredictability in future payments and receivables,
which improves financial planning.

### Improve Treasury Decision-Making
Support strategic decisions related to:
- hedging ratios
- hedge timing
- contract selection
- risk tolerance
- liquidity management

---

# Institutional Relevance

This type of analysis is directly relevant to:

### Commercial FX Advisory
Helping corporate clients understand and manage
currency exposure.

### Treasury Risk Management
Monitoring and mitigating financial market risk.

### Corporate Banking
Structuring hedging solutions for importers,
exporters, and multinational corporations.

### Capital Markets Solutions
Designing derivative-based FX protection strategies,
including forwards and options.

---

# Educational Value

This platform is designed not only as a simulation tool,
but also as an educational framework for understanding:

- foreign exchange markets
- stochastic modeling
- Monte Carlo simulation
- Value at Risk (VaR)
- FX hedging strategies
- treasury risk analytics
- corporate exposure management

The objective is to provide both quantitative analysis
and intuitive financial interpretation.
""")