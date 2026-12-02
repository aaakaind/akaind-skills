#!/usr/bin/env python3
"""
SR&ED investment tax credit estimator (federal + one province).

ESTIMATE ONLY - NOT TAX ADVICE. Rates, expenditure limits and phase-outs change
with federal and provincial budgets. Verify every parameter against current CRA
and provincial sources and have a CPA review any claim before filing.

Order of operations modelled:
  1. Government assistance (grants, e.g. IRAP) reduces qualified expenditures.
  2. The provincial credit is computed on the reduced base.
  3. Provincial credits are themselves government assistance for federal
     purposes, so the federal base is reduced by the provincial credit.
  4. Federal ITC: CCPCs get the enhanced 35% (refundable) rate up to the
     expenditure limit, 15% above it; other corporations get 15%.

Expenditure-limit regimes:
  current - limit (default $6M, set with --limit) phased out linearly as prior-year
            taxable capital (associated group) goes from $15M to $75M; no
            taxable-income test. Reflects federal proposals for tax years
            beginning on or after 2024-12-16 - confirm enactment and amounts.
  legacy  - min($3M, $8M - 10 x max($500K, prior-year taxable income)), phased
            out as taxable capital goes from $10M to $50M.
"""

import argparse
import json

# Last-reviewed provincial SR&ED-type credit parameters. VERIFY BEFORE RELYING.
# 'limit' = expenditure cap the rate applies to (None = no cap modelled).
PROVINCIAL = {
    'ON': {'rate': 0.08, 'limit': 3_000_000, 'refundable': True,
           'name': 'Ontario Innovation Tax Credit (OITC) - qualifying CCPCs; '
                   'the 3.5% non-refundable ORDTC is not modelled'},
    'BC': {'rate': 0.10, 'limit': None, 'refundable': True,
           'name': 'BC SR&ED tax credit (refundable for CCPCs up to the federal limit)'},
    'QC': {'rate': 0.14, 'limit': None, 'refundable': True,
           'name': 'Quebec R&D credit - base rate; Quebec computes on its own '
                   'salary-based rules, so treat this as a rough approximation'},
    'SK': {'rate': 0.10, 'limit': 1_000_000, 'refundable': True,
           'name': 'Saskatchewan R&D tax credit (refundable for CCPCs on first $1M)'},
    'MB': {'rate': 0.15, 'limit': None, 'refundable': False,
           'name': 'Manitoba R&D tax credit (refundability limited - confirm)'},
    'NB': {'rate': 0.15, 'limit': None, 'refundable': True, 'name': 'New Brunswick R&D tax credit'},
    'NS': {'rate': 0.15, 'limit': None, 'refundable': True, 'name': 'Nova Scotia R&D tax credit'},
    'NL': {'rate': 0.15, 'limit': None, 'refundable': True, 'name': 'Newfoundland and Labrador R&D tax credit'},
    'YT': {'rate': 0.15, 'limit': None, 'refundable': True, 'name': 'Yukon R&D tax credit'},
}


def clamp01(x):
    return max(0.0, min(1.0, x))


def expenditure_limit(regime, limit, taxable_income_prev, taxable_capital_prev):
    if regime == 'legacy':
        base = min(3_000_000, max(0.0, 8_000_000 - 10 * max(500_000, taxable_income_prev)))
        return base * clamp01((50_000_000 - taxable_capital_prev) / 40_000_000)
    return limit * clamp01((75_000_000 - taxable_capital_prev) / 60_000_000)


def provincial_credit(base, province, rate_override=None):
    info = PROVINCIAL.get(province)
    if info is None and rate_override is None:
        return {'province': province, 'credit': 0.0, 'rate': 0.0, 'refundable': False,
                'name': 'No provincial SR&ED credit modelled'}
    info = dict(info or {'limit': None, 'refundable': True, 'name': 'User-supplied rate'})
    if rate_override is not None:
        info['rate'] = rate_override
    eligible = min(base, info['limit']) if info['limit'] else base
    return {'province': province, 'credit': eligible * info['rate'], 'rate': info['rate'],
            'refundable': info['refundable'], 'eligible_base': eligible, 'name': info['name']}


def calculate(expenditures, province, is_ccpc=True, regime='current', limit=6_000_000,
              taxable_income_prev=0.0, taxable_capital_prev=0.0, assistance=0.0,
              provincial_rate=None):
    base = max(0.0, expenditures - assistance)
    prov = provincial_credit(base, province, provincial_rate)
    federal_base = max(0.0, base - prov['credit'])

    if is_ccpc:
        lim = expenditure_limit(regime, limit, taxable_income_prev, taxable_capital_prev)
        enhanced_base = min(federal_base, lim)
        regular_base = federal_base - enhanced_base
        enhanced = enhanced_base * 0.35
        regular = regular_base * 0.15
    else:
        lim = 0.0
        enhanced = 0.0
        regular = federal_base * 0.15

    federal_total = enhanced + regular
    total = federal_total + prov['credit']
    refundable = enhanced + (prov['credit'] if prov['refundable'] else 0.0)
    return {
        'qualified_expenditures': expenditures,
        'government_assistance': assistance,
        'provincial': prov,
        'federal': {
            'base_after_provincial_credit': federal_base,
            'expenditure_limit': lim,
            'enhanced_35pct_refundable': enhanced,
            'regular_15pct': regular,
            'total': federal_total,
            'regime': regime if is_ccpc else 'n/a (non-CCPC)',
        },
        'total_credits': total,
        'refundable_estimate': refundable,
        'effective_rate': total / expenditures if expenditures else 0.0,
        'notes': [
            'Estimate only - not tax advice. Have a CPA review before filing.',
            'The 15% credit above the limit is generally non-refundable (a partial '
            'refund can apply to some CCPCs) - confirm for the specific corporation.',
            'Expenditure limit is shared across an associated group.',
            'Verify current rates, limits and the eligibility of capital expenditures.',
        ],
    }


def money(x):
    return f"${x:,.2f}"


def print_report(r):
    f, p = r['federal'], r['provincial']
    print("\nSR&ED CREDIT ESTIMATE (not tax advice - verify and have a CPA review)")
    print("=" * 70)
    print(f"Qualified expenditures:        {money(r['qualified_expenditures'])}")
    print(f"Less government assistance:    {money(r['government_assistance'])}")
    print(f"\nProvincial ({p['province']}): {p['name']}")
    print(f"  Rate {p['rate']*100:.1f}%  ->  {money(p['credit'])}"
          f"  ({'refundable' if p['refundable'] else 'non-/partly refundable'})")
    print(f"\nFederal base (after provincial credit): {money(f['base_after_provincial_credit'])}")
    print(f"  Regime: {f['regime']}   Expenditure limit: {money(f['expenditure_limit'])}")
    print(f"  Enhanced 35% (refundable):   {money(f['enhanced_35pct_refundable'])}")
    print(f"  Regular 15%:                 {money(f['regular_15pct'])}")
    print(f"  Federal total:               {money(f['total'])}")
    print("-" * 70)
    print(f"Total credits:                 {money(r['total_credits'])}")
    print(f"Refundable (estimate):         {money(r['refundable_estimate'])}")
    print(f"Effective rate:                {r['effective_rate']*100:.1f}%")
    for n in r['notes']:
        print(f"  * {n}")
    print()


def main():
    ap = argparse.ArgumentParser(description='Estimate SR&ED credits (not tax advice).')
    ap.add_argument('expenditures', type=float, help='Qualified SR&ED expenditures')
    ap.add_argument('province', type=str, help='Province/territory code, e.g. ON, BC, QC')
    ap.add_argument('--non-ccpc', action='store_true', help='Corporation is NOT a CCPC')
    ap.add_argument('--regime', choices=['current', 'legacy'], default='current')
    ap.add_argument('--limit', type=float, default=6_000_000,
                    help='Expenditure limit for the current regime (verify; default 6,000,000)')
    ap.add_argument('--taxable-income', type=float, default=0,
                    help='Prior-year taxable income of the associated group (legacy regime only)')
    ap.add_argument('--taxable-capital', type=float, default=0,
                    help='Prior-year taxable capital employed in Canada (associated group)')
    ap.add_argument('--assistance', type=float, default=0,
                    help='Government/non-government assistance received for the work')
    ap.add_argument('--provincial-rate', type=float, default=None,
                    help='Override the provincial rate (e.g. 0.10)')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()

    r = calculate(a.expenditures, a.province.upper(), not a.non_ccpc, a.regime, a.limit,
                  a.taxable_income, a.taxable_capital, a.assistance, a.provincial_rate)
    if a.json:
        print(json.dumps(r, indent=2))
    else:
        print_report(r)


if __name__ == '__main__':
    main()
