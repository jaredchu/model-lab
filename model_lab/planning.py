"""All money is integer USD cents. No resource or billing operations."""

from datetime import date


def money(cents):
    return f'${cents // 100}.{cents % 100:02}'


def amount(table, key, minimum=0, maximum=100_000_000):
    value = table.get(key)
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(f'{key} must be an integer between {minimum} and {maximum}.')
    return value


def budget(table):
    limit = amount(table, 'monthly_limit', 1, 10000)
    credit = amount(table, 'credit')
    reserve = amount(table, 'credit_reserve')
    monthly_reserve = amount(table, 'monthly_reserve')
    spent = amount(table, 'spent') if 'spent' in table else None
    today = date.today()
    if 'as_of' in table and type(table['as_of']) is not date:
        raise ValueError('as_of must be a TOML date.')
    current = table.get('as_of') == today
    usable = max(0, credit - reserve)
    print(f'Manual snapshot: {table.get("as_of", "missing")} | local month: {today:%Y-%m}')
    print(f'Credit {money(credit)} less {money(reserve)} reserve: {money(usable)}')
    print(f'Monthly ceiling {money(limit)} | reserve {money(monthly_reserve)} | '
          f'spent {money(spent) if spent is not None else "unknown"}')
    if not current or spent is None:
        print('Headroom unknown: reconcile credit and month-to-date spent as of today.')
        return None
    return max(0, min(usable, limit - monthly_reserve - spent))


def validate(spec):
    if set(spec) != {'flavor', 'region', 'minutes', 'max_cost'}:
        raise ValueError('Expected only flavor, region, minutes and max_cost.')
    for key in ('flavor', 'region'):
        if not isinstance(spec[key], str) or not spec[key].strip() or not spec[key].isprintable():
            raise ValueError(f'Invalid {key}.')
    amount(spec, 'minutes', 1, 60)
    amount(spec, 'max_cost', 1, 300)


def estimate(spec, catalog):
    validate(spec)
    matches = [f for f in catalog if (f.name, f.region) == (spec['flavor'], spec['region'])]
    if len(matches) != 1 or not matches[0].available or not matches[0].hourly_cents:
        raise ValueError('Need one exact in-stock flavor and region with a live USD rate.')
    rate = matches[0].hourly_cents
    minutes = (spec['minutes'] + 4) // 5 * 5
    return minutes, (minutes * rate + 59) // 60
