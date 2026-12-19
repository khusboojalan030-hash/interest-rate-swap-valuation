# Interest Rate Swap (IRS) Valuation and Scenario Analysis

A Python-based educational project that models a five-year INR interest rate swap, calculates fixed and floating cash flows, discounts them to present value, and analyses the impact of parallel interest-rate curve shifts.

## Project objective

Model a company that has floating-rate debt and enters a **pay-fixed / receive-floating** interest rate swap to reduce its exposure to rising benchmark rates.

The swap has a notional principal of ₹10 crore, a 7% contractual fixed rate, a five-year maturity and semi-annual payments.

## Key features

- Semi-annual swap cash-flow schedule
- Fixed-leg and floating-leg cash-flow calculations
- Continuously compounded zero-rate discount factors
- Forward rates implied by discount factors
- Present value of both swap legs
- Par swap rate calculation
- Parallel curve-shift scenarios: -100, 0, +100 and +200 basis points
- CSV outputs and valuation charts

## Model assumptions and limitations

1. The zero curve is **synthetic and illustrative**, not live or historical market data.
2. Zero rates are continuously compounded and linearly interpolated by tenor.
3. Floating rates are simple-compounded forwards implied by discount factors.
4. A single curve is used for both forwarding and discounting.
5. Payments occur semi-annually with regular 0.5-year accrual periods.
6. Notional principal is not exchanged.
7. The model excludes day-count calendars, business-day adjustments, reset lags, payment lags, accrued interest, collateral, counterparty credit valuation adjustment (CVA), funding valuation adjustment (FVA), and multi-curve basis risk.
8. The example is for learning and portfolio demonstration, not for trading or production valuation.

## Core formulas

Fixed cash flow:

`Notional × Fixed Rate × Accrual Fraction`

Floating cash flow:

`Notional × Forward Rate × Accrual Fraction`

Discount factor under continuous compounding:

`DF(t) = exp(-zero_rate(t) × t)`

Forward rate for a period:

`F(start,end) = (DF(start) / DF(end) - 1) / accrual`

Pay-fixed / receive-floating swap value:

`Swap Value = PV(Floating Leg) - PV(Fixed Leg)`

Par swap rate:

`Par Rate = PV(Floating Leg) / [Notional × Σ(accrual × DF)]`

## Run the project

Python 3.10+ is recommended.

```bash
# 1. Clone the repository
git clone https://github.com/YOUR-USERNAME/interest-rate-swap-valuation.git
cd interest-rate-swap-valuation

# 2. Create and activate a virtual environment (optional but recommended)
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the model
python src/irs_valuation.py
```

To change the transaction assumptions:

```bash
python src/irs_valuation.py --notional 100000000 --fixed-rate 0.07 --maturity 5 --frequency 2
```

Rates must be entered as decimals: `0.07` means 7%.

## Excel model

`Interest_Rate_Swap_Model.xlsx` mirrors the Python model with five sheets: Assumptions, Market Data, Cash Flows, Valuation and Scenarios. It reproduces the same base swap value of about -₹5.33 lakh.

## Generated outputs

The script writes:

- `data/illustrative_zero_curve.csv`
- `outputs/base_cashflows.csv`
- `outputs/base_valuation_summary.csv`
- `outputs/scenario_valuation.csv`
- `outputs/scenario_cashflows.csv`
- `outputs/swap_scenario_valuation.png`
- `outputs/base_zero_curve.png`

## Suggested Power BI dashboard

Import `outputs/scenario_valuation.csv` and `outputs/scenario_cashflows.csv`.

Recommended visuals:
1. KPI cards: swap value (₹ lakh), par swap rate, fixed rate and notional.
2. Column chart: swap value by scenario.
3. Line chart: forward rate by payment period.
4. Line chart: discount factor by payment period.
5. Matrix: fixed cash flow, floating cash flow, PV fixed and PV floating by period.
6. Slicer: scenario.

Use `scenario` as the relationship key between scenario summary and cash-flow tables. In Power BI, format rates as percentages and INR values in lakhs or crores consistently.

## Repository structure

```text
interest-rate-swap-valuation/
├── data/
│   └── illustrative_zero_curve.csv
├── docs/
│   ├── power_bi_guide.md
│   ├── linkedin_post.md
│   └── interview_prep.md
├── outputs/
│   └── (generated CSVs and charts)
├── src/
│   └── irs_valuation.py
├── Interest_Rate_Swap_Model.xlsx
├── requirements.txt
└── README.md
```

## Future improvements

- Use actual market curve data with documented source and observation date.
- Add separate projection and discount curves (multi-curve valuation).
- Add DV01/PV01 and key-rate DV01.
- Add non-parallel steepener and flattener scenarios.
- Add historical backtesting and curve shock analysis.
- Add a QuantLib implementation and compare results.
- Add calendars, day-count conventions and business-day adjustments.

## Disclaimer

This is an educational model using synthetic market inputs. It is not investment advice, a dealing tool, or a production-grade valuation system.
