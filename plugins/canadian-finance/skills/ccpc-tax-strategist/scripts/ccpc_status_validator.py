#!/usr/bin/env python3
"""
CCPC status screen.

SCREENING AID ONLY - NOT TAX ADVICE. CCPC status turns on legal (de jure) and
factual (de facto) control, share rights, shareholder agreements, options and
rights to acquire shares, and anti-avoidance rules. A clean result here means
"no obvious disqualifier from the facts entered", not "is a CCPC". Have a CPA or
tax lawyer confirm, and consider an advance ruling where status is uncertain.

Inputs are percentages of VOTING shares unless stated otherwise.
"""

import argparse
import json


def validate(canadian_votes, non_resident_votes, public_corp_votes, is_listed,
             public_corp_control, non_resident_control, taxable_capital=0.0,
             has_options_or_rights=False):
    disq, warn, info = [], [], []

    if is_listed:
        disq.append('Shares are listed on a designated stock exchange - a public '
                    'corporation cannot be a CCPC.')
    if public_corp_control:
        disq.append('Controlled, directly or indirectly, by one or more public corporations.')
    if non_resident_control:
        disq.append('Controlled, directly or indirectly, by one or more non-residents '
                    '(de jure or de facto).')

    combined = non_resident_votes + public_corp_votes
    if combined > 50:
        disq.append(f'Non-residents and public corporations together hold {combined:.1f}% '
                    'of votes. If all their shares were owned by one person, that person '
                    'would control the corporation - this deemed-control test '
                    'disqualifies CCPC status.')
    elif combined >= 40:
        warn.append(f'Non-resident + public-corporation votes are {combined:.1f}% - close '
                    'to the deemed-control line. Any new round, option exercise or '
                    'share transfer could tip it.')

    if canadian_votes < 50:
        warn.append(f'Canadian-resident votes are {canadian_votes:.1f}%. Not automatically '
                    'disqualifying (e.g. widely held private shares), but review who '
                    'actually controls.')
    if non_resident_votes > 25:
        warn.append(f'Non-resident votes are {non_resident_votes:.1f}%. Check shareholder '
                    'agreements, board composition, vetoes and economic dependence for '
                    'de facto control.')
    if has_options_or_rights:
        warn.append('Options, warrants, convertibles or other rights to acquire shares '
                    'exist. For CCPC purposes they can be treated as if exercised - '
                    'test the post-exercise ownership as well.')

    if taxable_capital > 10_000_000:
        info.append(f'Taxable capital of ${taxable_capital:,.0f} (associated group) is above '
                    '$10M: the small business deduction limit is ground down linearly and '
                    'reaches nil at $50M. This affects the SBD, not CCPC status itself.')

    eligible = not disq
    return {
        'status': 'NOT A CCPC' if not eligible else
                  ('NO OBVIOUS DISQUALIFIER - review warnings' if warn else
                   'NO OBVIOUS DISQUALIFIER'),
        'ccpc_screen_passed': eligible,
        'disqualifying': disq,
        'warnings': warn,
        'info': info,
        'inputs': {
            'canadian_votes_pct': canadian_votes,
            'non_resident_votes_pct': non_resident_votes,
            'public_corp_votes_pct': public_corp_votes,
            'is_listed': is_listed,
            'taxable_capital': taxable_capital,
        },
        'note': 'Screening aid only - not tax advice. Confirm with a CPA or tax lawyer.',
    }


def print_report(r):
    print("\nCCPC STATUS SCREEN (not tax advice)")
    print("=" * 70)
    print(f"Result: {r['status']}")
    for title, items in (('Disqualifying', r['disqualifying']),
                         ('Warnings', r['warnings']), ('Info', r['info'])):
        if items:
            print(f"\n{title}:")
            for i in items:
                print(f"  - {i}")
    if r['disqualifying']:
        print("\nOptions to discuss with an adviser: restructure voting rights "
              "(e.g. non-voting preferred for foreign investors), share buybacks, "
              "convertible instruments, revised shareholder agreements, or an "
              "advance ruling. Note the 'substantive CCPC' rules: a corporation that "
              "is not a CCPC but would be one 'in substance' can still be taxed like "
              "a CCPC on investment income.")
    print(f"\n{r['note']}\n")


def main():
    ap = argparse.ArgumentParser(description='Screen for CCPC status (not tax advice).')
    ap.add_argument('--canadian-ownership', type=float, required=True,
                    help='%% of votes held by Canadian residents (excluding public corps)')
    ap.add_argument('--non-resident-ownership', type=float, default=0,
                    help='%% of votes held by non-residents')
    ap.add_argument('--public-ownership', type=float, default=0,
                    help='%% of votes held by public corporations')
    ap.add_argument('--listed', action='store_true', help='Shares listed on a designated exchange')
    ap.add_argument('--public-control', action='store_true',
                    help='Controlled by one or more public corporations')
    ap.add_argument('--non-resident-control', action='store_true',
                    help='Controlled (de jure or de facto) by non-residents')
    ap.add_argument('--options', action='store_true',
                    help='Options/warrants/convertibles or other rights to acquire shares exist')
    ap.add_argument('--taxable-capital', type=float, default=0,
                    help='Taxable capital employed in Canada (associated group)')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()

    r = validate(a.canadian_ownership, a.non_resident_ownership, a.public_ownership,
                 a.listed, a.public_control, a.non_resident_control,
                 a.taxable_capital, a.options)
    if a.json:
        print(json.dumps(r, indent=2))
    else:
        print_report(r)


if __name__ == '__main__':
    main()
