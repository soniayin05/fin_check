"""Conservative checks against explicitly named companies and fiscal years."""

import re
from .tools import COMPANY_ALIASES, normalize_company


def explicit_scope(claim):
    companies = {ticker for ticker, names in COMPANY_ALIASES.items()
                 if any(re.search(r'(?<!\w)'+re.escape(name)+r'(?!\w)', claim, re.I) for name in names)}
    years = {int(y) for y in re.findall(r'\b(?:FY\s*|fiscal\s+year\s+)(20\d{2})\b', claim, re.I)}
    return dict(company=next(iter(companies)) if len(companies) == 1 else None, years=sorted(years))


def validate_scope(claim, args):
    scope = explicit_scope(claim)
    if scope['company'] and normalize_company(args['company']) != scope['company']:
        raise ValueError('Tool company must match the company explicitly named in the original claim')
    if scope['years'] and args['year'] not in scope['years']:
        raise ValueError('Tool year must match an explicit fiscal year in the original claim; never substitute a loaded year')


def checked_scope(requests):
    """Only executed, successful lookups establish checked scope, not parsed text."""
    scopes = {(normalize_company(a['company']), a['year']) for a in requests}
    if len(scopes) != 1:
        return None
    company, year = next(iter(scopes))
    return dict(company=company, fiscal_year=year)
