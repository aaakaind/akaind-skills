#!/usr/bin/env python3
"""
Salary vs. dividend comparison for extracting a given amount of pre-tax
corporate income from a CCPC.

ESTIMATE ONLY - NOT TAX ADVICE. This is an integration model driven by rates you
supply, so it never goes stale silently: look up the current combined marginal
rates for the shareholder's province and income band (or run personal tax
software for an exact figure) and have a CPA review before acting.

Model:
  Salary path   - the corporation pays salary + employer CPP out of pre-tax
                  income (deductible, so no corporate tax on it). The individual
                  pays personal tax at --salary-rate and employee CPP.
  Dividend path - the corporation pays corporate tax at --corp-rate, then pays
                  the remainder as a dividend taxed at --dividend-rate (rate on
                  the CASH dividend; non-eligible if paid from SBD-taxed income).

Use rates that are AVERAGE over the band the extra income falls in, not the
top marginal rate, or the comparison will be biased.
"""

import argparse
import json


def compare(pretax, corp_rate, salary_rate, dividend_rate, cpp_employee=0.0,
            cpp_employer=0.0, rrsp_limit=32_490):
    salary = max(0.0, pretax - cpp_employer)
    salary_tax = salary * salary_rate
    salary_net = salary - salary_tax - cpp_employee

    corp_tax = pretax * corp_rate
    dividend = pretax - corp_tax
    dividend_tax = dividend * dividend_rate
    dividend_net = dividend - dividend_tax

    return {
        'pretax_corporate_income': pretax,
        'salary': {
            'gross_salary': salary,
            'employer_cpp': cpp_employer,
            'employee_cpp': cpp_employee,
            'personal_tax': salary_tax,
            'net_cash': salary_net,
            'total_tax_and_cpp_rate': 1 - salary_net / pretax if pretax else 0,
            'rrsp_room_created': min(salary * 0.18, rrsp_limit),
        },
        'dividend': {
            'corporate_tax': corp_tax,
            'cash_dividend': dividend,
            'personal_tax': dividend_tax,
            'net_cash': dividend_net,
            'total_tax_rate': 1 - dividend_net / pretax if pretax else 0,
            'rrsp_room_created': 0.0,
        },
        'net_cash_advantage_of_dividend': dividend_net - salary_net,
        'non_cash_factors': [
            'Salary builds CPP pensionable earnings (CPP contributions are not pure tax).',
            'Salary creates RRSP room (18% of prior-year earned income, to the annual limit).',
            'Salary is needed for some mortgage/lending income tests and for an IPP.',
            'Dividends need no payroll account or remittances.',
            'Dividends to family members may be caught by TOSI (tax on split income).',
            'Leaving income in the corporation defers personal tax - but watch the '
            'passive-income grind on the small business deduction.',
        ],
        'note': 'Estimate only - not tax advice. Rates are user-supplied; verify them.',
    }


def main():
    ap = argparse.ArgumentParser(description='Salary vs dividend (not tax advice).')
    ap.add_argument('pretax', type=float, help='Pre-tax corporate income to extract')
    ap.add_argument('--corp-rate', type=float, required=True,
                    help='Combined corporate rate on that income (e.g. small business rate)')
    ap.add_argument('--salary-rate', type=float, required=True,
                    help='Average combined personal rate on the salary band')
    ap.add_argument('--dividend-rate', type=float, required=True,
                    help='Average combined personal rate on the cash dividend band')
    ap.add_argument('--cpp-employee', type=float, default=0.0,
                    help='Employee CPP (incl. CPP2) on the salary - look up for the year')
    ap.add_argument('--cpp-employer', type=float, default=0.0,
                    help='Employer CPP (incl. CPP2) on the salary')
    ap.add_argument('--rrsp-limit', type=float, default=32_490,
                    help='Annual RRSP dollar limit for the year (verify)')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()

    r = compare(a.pretax, a.corp_rate, a.salary_rate, a.dividend_rate,
                a.cpp_employee, a.cpp_employer, a.rrsp_limit)
    if a.json:
        print(json.dumps(r, indent=2))
        return
    s, d = r['salary'], r['dividend']
    print("\nSALARY vs DIVIDEND (not tax advice)")
    print("=" * 64)
    print(f"Pre-tax corporate income: ${r['pretax_corporate_income']:,.0f}")
    print(f"\nSalary:   gross ${s['gross_salary']:,.0f}  tax ${s['personal_tax']:,.0f}  "
          f"CPP ${s['employee_cpp'] + s['employer_cpp']:,.0f}  ->  net ${s['net_cash']:,.0f}"
          f"  (RRSP room ${s['rrsp_room_created']:,.0f})")
    print(f"Dividend: corp tax ${d['corporate_tax']:,.0f}  dividend ${d['cash_dividend']:,.0f}  "
          f"tax ${d['personal_tax']:,.0f}  ->  net ${d['net_cash']:,.0f}")
    adv = r['net_cash_advantage_of_dividend']
    print(f"\nNet cash difference: {'dividend' if adv >= 0 else 'salary'} ahead by ${abs(adv):,.0f}")
    print("\nNot captured in the cash number:")
    for f in r['non_cash_factors']:
        print(f"  - {f}")
    print(f"\n{r['note']}\n")


if __name__ == '__main__':
    main()
