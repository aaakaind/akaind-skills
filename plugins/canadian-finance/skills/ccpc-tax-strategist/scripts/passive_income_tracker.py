#!/usr/bin/env python3
"""
Passive income vs. small business deduction (SBD) tracker.

ESTIMATE ONLY - NOT TAX ADVICE. Verify rates for the year and province, and have
a CPA review before acting.

Rules modelled (federal, associated-group basis):
  * Business limit (default $500,000) is reduced by the GREATER of:
      - passive-income grind: $5 for every $1 of adjusted aggregate investment
        income (AAII) above $50,000 (nil limit at $150,000 of AAII);
      - taxable-capital grind: linear from $10M to $50M of prior-year taxable
        capital employed in Canada.
  * AAII uses the previous taxation year's figure, is aggregated across
    associated corporations, includes only the TAXABLE portion of capital gains
    on passive assets, and excludes gains on active business assets.
  * Paying dividends recovers refundable tax (RDTOH) but does NOT reduce AAII
    already earned.

Default corporate rates are for illustration (Ontario-like); pass your own.
"""

import argparse
import json


def sbd_grind(aaii, active_income, taxable_capital=0.0, business_limit=500_000,
              sbd_rate=0.122, general_rate=0.265, investment_rate=0.5017,
              refundable_rate=0.3067):
    passive_red = max(0.0, aaii - 50_000) * 5
    if taxable_capital <= 10_000_000:
        capital_red = 0.0
    else:
        capital_red = business_limit * min(1.0, (taxable_capital - 10_000_000) / 40_000_000)
    reduction = min(business_limit, max(passive_red, capital_red))
    limit = business_limit - reduction
    sbd_income = min(max(active_income, 0.0), limit)
    lost = min(max(active_income, 0.0), business_limit) - sbd_income
    return {
        'aaii': aaii,
        'active_business_income': active_income,
        'taxable_capital': taxable_capital,
        'business_limit': business_limit,
        'passive_reduction': min(passive_red, business_limit),
        'capital_reduction': capital_red,
        'binding_reduction': 'passive' if passive_red >= capital_red else 'capital',
        'adjusted_limit': limit,
        'aaii_headroom_to_50k': max(0.0, 50_000 - aaii),
        'income_at_small_business_rate': sbd_income,
        'income_pushed_to_general_rate': lost,
        'extra_corporate_tax_from_grind': lost * (general_rate - sbd_rate),
        'investment_income_tax': aaii * investment_rate,
        'refundable_portion': aaii * refundable_rate,
        'rates_used': {'sbd': sbd_rate, 'general': general_rate,
                       'investment': investment_rate, 'refundable': refundable_rate},
        'note': 'Estimate only - not tax advice. The grind uses the PRIOR year AAII '
                'and taxable capital of the associated group.',
    }


def project(aaii, active_income, monthly_investment, annual_return, months=12, **rates):
    portfolio = aaii / annual_return if annual_return > 0 else 0.0
    out = []
    for m in range(1, months + 1):
        portfolio = (portfolio + monthly_investment) * (1 + annual_return / 12)
        income = portfolio * annual_return
        g = sbd_grind(income, active_income, **rates)
        out.append({'month': m, 'portfolio': portfolio, 'annualized_aaii': income,
                    'next_year_limit': g['adjusted_limit'],
                    'headroom': g['aaii_headroom_to_50k']})
    return out


def print_report(r):
    print("\nPASSIVE INCOME / SBD ANALYSIS (not tax advice)")
    print("=" * 72)
    print(f"Prior-year AAII:          ${r['aaii']:,.0f}")
    print(f"Active business income:   ${r['active_business_income']:,.0f}")
    print(f"Taxable capital:          ${r['taxable_capital']:,.0f}")
    print(f"Passive grind:            ${r['passive_reduction']:,.0f}")
    print(f"Capital grind:            ${r['capital_reduction']:,.0f}")
    print(f"Adjusted business limit:  ${r['adjusted_limit']:,.0f}  ({r['binding_reduction']} grind binds)")
    print(f"Extra corporate tax from grind: ${r['extra_corporate_tax_from_grind']:,.0f}")
    print(f"Tax on investment income: ${r['investment_income_tax']:,.0f} "
          f"(of which ~${r['refundable_portion']:,.0f} refundable when taxable dividends are paid)")
    print("\nLevers to discuss with an adviser (none is automatic):")
    print("  - Defer or harvest capital gains (only the taxable half counts in AAII)")
    print("  - Prefer growth-oriented, low-distribution investments over interest income")
    print("  - Individual pension plan or RRSP-funding salary to move capital out")
    print("  - Corporate-owned life insurance (exempt policies) - suitability review needed")
    print("  - If the grind only hits active income above what you earn anyway, it may not matter")
    print("  - Separate corporations do NOT escape the grind if they are associated")
    print(f"\n{r['note']}\n")


def main():
    ap = argparse.ArgumentParser(description='Passive income vs SBD (not tax advice).')
    ap.add_argument('passive_income', type=float, help='Prior-year AAII (associated group)')
    ap.add_argument('active_income', type=float, help='Current-year active business income')
    ap.add_argument('--capital', type=float, default=0, help='Prior-year taxable capital (group)')
    ap.add_argument('--business-limit', type=float, default=500_000)
    ap.add_argument('--sbd-rate', type=float, default=0.122, help='Combined small business rate')
    ap.add_argument('--general-rate', type=float, default=0.265, help='Combined general rate')
    ap.add_argument('--investment-rate', type=float, default=0.5017,
                    help='Combined rate on investment income')
    ap.add_argument('--project', action='store_true', help='Show a 12-month projection')
    ap.add_argument('--monthly-investment', type=float, default=0)
    ap.add_argument('--return-rate', type=float, default=0.05)
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()

    rates = dict(business_limit=a.business_limit, sbd_rate=a.sbd_rate,
                 general_rate=a.general_rate, investment_rate=a.investment_rate)
    r = sbd_grind(a.passive_income, a.active_income, a.capital, **rates)
    proj = project(a.passive_income, a.active_income, a.monthly_investment,
                   a.return_rate, taxable_capital=a.capital, **rates) if a.project else None

    if a.json:
        print(json.dumps({'current': r, 'projection': proj}, indent=2))
        return
    print_report(r)
    if proj:
        print(f"{'Month':<6} {'Portfolio':>14} {'Annual AAII':>14} {'Next-yr limit':>15} {'Headroom':>11}")
        for p in proj:
            print(f"{p['month']:<6} {p['portfolio']:>14,.0f} {p['annualized_aaii']:>14,.0f} "
                  f"{p['next_year_limit']:>15,.0f} {p['headroom']:>11,.0f}")
        print()


if __name__ == '__main__':
    main()
