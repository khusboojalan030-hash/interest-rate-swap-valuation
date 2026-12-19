"""
Interest Rate Swap (IRS) Valuation and Scenario Analysis
Educational single-curve model using illustrative synthetic zero rates.

Position convention:
    PAY_FIXED_RECEIVE_FLOATING: value = PV(float) - PV(fixed)
    RECEIVE_FIXED_PAY_FLOATING: value = PV(fixed) - PV(float)

Notional principal is not exchanged. Cash flows are interest-only.
Rates are decimals internally (0.07 = 7%).
"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUTS = ROOT / "outputs"

DEFAULT_NOTIONAL = 100_000_000       # INR 10 crore
DEFAULT_FIXED_RATE = 0.07            # 7%
DEFAULT_MATURITY = 5                 # years
DEFAULT_FREQUENCY = 2                # semi-annual
POSITION = "PAY_FIXED_RECEIVE_FLOATING"

# Illustrative continuously-compounded zero curve; NOT live market data.
BASE_CURVE = pd.DataFrame({
    "tenor_years": [0.5, 1.0, 2.0, 3.0, 4.0, 5.0],
    "zero_rate":   [0.060, 0.061, 0.063, 0.065, 0.067, 0.068],
})

SCENARIOS = {
    "Down_100bps": -0.0100,
    "Base":          0.0000,
    "Up_100bps":   0.0100,
    "Up_200bps":   0.0200,
}

def build_schedule(maturity_years=DEFAULT_MATURITY, payments_per_year=DEFAULT_FREQUENCY):
    """Build regular payment periods from valuation time 0."""
    periods = int(round(maturity_years * payments_per_year))
    accrual = 1.0 / payments_per_year
    rows = []
    for i in range(periods):
        start = i * accrual
        end = (i + 1) * accrual
        rows.append({
            "period": i + 1,
            "start_year": start,
            "payment_year": end,
            "accrual_fraction": accrual,
        })
    return pd.DataFrame(rows)

def zero_rate_at(t, curve):
    """Linearly interpolate continuously compounded zero rates."""
    tenors = curve["tenor_years"].to_numpy(dtype=float)
    rates = curve["zero_rate"].to_numpy(dtype=float)
    return float(np.interp(t, tenors, rates, left=rates[0], right=rates[-1]))

def discount_factor(t, curve):
    """DF(t) = exp(-z(t) * t), with continuous compounding."""
    if t <= 0:
        return 1.0
    return float(np.exp(-zero_rate_at(t, curve) * t))

def forward_rate(start, end, curve):
    """
    Simple-compounded forward rate implied by discount factors:
    F = (DF(start)/DF(end) - 1) / accrual
    """
    accrual = end - start
    df_start = discount_factor(start, curve)
    df_end = discount_factor(end, curve)
    return (df_start / df_end - 1.0) / accrual

def value_swap(curve, notional=DEFAULT_NOTIONAL, fixed_rate=DEFAULT_FIXED_RATE,
               maturity_years=DEFAULT_MATURITY, payments_per_year=DEFAULT_FREQUENCY,
               position=POSITION):
    schedule = build_schedule(maturity_years, payments_per_year)
    rows = []
    for _, p in schedule.iterrows():
        start = float(p["start_year"])
        end = float(p["payment_year"])
        accrual = float(p["accrual_fraction"])
        df = discount_factor(end, curve)
        fwd = forward_rate(start, end, curve)

        fixed_cf = notional * fixed_rate * accrual
        float_cf = notional * fwd * accrual
        pv_fixed = fixed_cf * df
        pv_float = float_cf * df

        rows.append({
            "period": int(p["period"]),
            "start_year": start,
            "payment_year": end,
            "accrual_fraction": accrual,
            "zero_rate": zero_rate_at(end, curve),
            "forward_rate": fwd,
            "discount_factor": df,
            "fixed_cashflow_inr": fixed_cf,
            "floating_cashflow_inr": float_cf,
            "pv_fixed_inr": pv_fixed,
            "pv_floating_inr": pv_float,
        })

    cf = pd.DataFrame(rows)
    pv_fixed = cf["pv_fixed_inr"].sum()
    pv_float = cf["pv_floating_inr"].sum()
    if position == "PAY_FIXED_RECEIVE_FLOATING":
        swap_value = pv_float - pv_fixed
    elif position == "RECEIVE_FIXED_PAY_FLOATING":
        swap_value = pv_fixed - pv_float
    else:
        raise ValueError("Unsupported position. Check POSITION convention.")

    annuity = notional * (cf["accrual_fraction"] * cf["discount_factor"]).sum()
    par_rate = pv_float / annuity
    summary = {
        "position": position,
        "notional_inr": notional,
        "contract_fixed_rate": fixed_rate,
        "par_swap_rate": par_rate,
        "pv_fixed_inr": pv_fixed,
        "pv_floating_inr": pv_float,
        "swap_value_inr": swap_value,
        "swap_value_lakh": swap_value / 100_000,
    }
    return cf, summary

def shifted_curve(base_curve, parallel_shift):
    shifted = base_curve.copy()
    shifted["zero_rate"] = shifted["zero_rate"] + parallel_shift
    return shifted

def run_scenarios():
    all_summaries = []
    scenario_cashflows = []
    for name, shift in SCENARIOS.items():
        curve = shifted_curve(BASE_CURVE, shift)
        cf, summary = value_swap(curve)
        summary.update({"scenario": name, "parallel_shift_bps": shift * 10_000})
        all_summaries.append(summary)
        cf.insert(0, "scenario", name)
        scenario_cashflows.append(cf)
    return pd.DataFrame(all_summaries), pd.concat(scenario_cashflows, ignore_index=True)

def make_chart(scenario_df):
    OUTPUTS.mkdir(exist_ok=True)
    ordered = scenario_df.sort_values("parallel_shift_bps")
    plt.figure(figsize=(9, 5))
    plt.plot(ordered["parallel_shift_bps"], ordered["swap_value_lakh"], marker="o")
    plt.axhline(0, linewidth=1)
    plt.title("Pay-Fixed / Receive-Floating Swap: Scenario Valuation")
    plt.xlabel("Parallel shift in zero curve (basis points)")
    plt.ylabel("Swap value (₹ lakh)")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUTPUTS / "swap_scenario_valuation.png", dpi=160)
    plt.close()

    plt.figure(figsize=(9, 5))
    plt.plot(BASE_CURVE["tenor_years"], BASE_CURVE["zero_rate"] * 100, marker="o")
    plt.title("Illustrative Base Zero Curve")
    plt.xlabel("Tenor (years)")
    plt.ylabel("Zero rate (%)")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUTPUTS / "base_zero_curve.png", dpi=160)
    plt.close()

def main():
    parser = argparse.ArgumentParser(description="Run IRS valuation and scenario analysis.")
    parser.add_argument("--notional", type=float, default=DEFAULT_NOTIONAL)
    parser.add_argument("--fixed-rate", type=float, default=DEFAULT_FIXED_RATE)
    parser.add_argument("--maturity", type=int, default=DEFAULT_MATURITY)
    parser.add_argument("--frequency", type=int, default=DEFAULT_FREQUENCY)
    args = parser.parse_args()

    OUTPUTS.mkdir(exist_ok=True)
    BASE_CURVE.to_csv(DATA / "illustrative_zero_curve.csv", index=False)

    base_cf, base_summary = value_swap(
        BASE_CURVE, args.notional, args.fixed_rate, args.maturity, args.frequency
    )
    base_cf.to_csv(OUTPUTS / "base_cashflows.csv", index=False)
    pd.DataFrame([base_summary]).to_csv(OUTPUTS / "base_valuation_summary.csv", index=False)

    scenarios, all_cf = run_scenarios()
    scenarios.to_csv(OUTPUTS / "scenario_valuation.csv", index=False)
    all_cf.to_csv(OUTPUTS / "scenario_cashflows.csv", index=False)
    make_chart(scenarios)

    print("\nBASE VALUATION")
    for key, value in base_summary.items():
        print(f"{key}: {value:,.6f}" if isinstance(value, (int, float)) else f"{key}: {value}")
    print("\nSCENARIO VALUATION (₹ lakh)")
    print(scenarios[["scenario", "parallel_shift_bps", "par_swap_rate", "swap_value_lakh"]].to_string(index=False))
    print(f"\nFiles written to: {OUTPUTS}")

if __name__ == "__main__":
    main()