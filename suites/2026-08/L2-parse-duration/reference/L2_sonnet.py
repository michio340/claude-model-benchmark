import re
from decimal import Decimal, ROUND_HALF_UP


def parse_duration(s: str) -> int:
    if not isinstance(s, str):
        raise ValueError("input must be a string")

    t = s.replace(' ', '')
    if t == '':
        raise ValueError("empty or whitespace-only string")

    negative = False
    if t[0] == '-':
        negative = True
        t = t[1:]

    if '-' in t:
        raise ValueError("'-' must appear only once, at the start")

    if t == '':
        raise ValueError("no components after '-'")

    unit_seconds = {'w': 604800, 'd': 86400, 'h': 3600, 'm': 60, 's': 1}
    unit_order = ['w', 'd', 'h', 'm', 's']

    component_re = re.compile(r'(\d+(?:\.\d+)?)([a-zA-Z])')

    pos = 0
    total = Decimal(0)
    last_rank = -1

    while pos < len(t):
        m = component_re.match(t, pos)
        if not m:
            raise ValueError(f"invalid duration string: {s!r}")
        num_str, unit = m.groups()
        if unit not in unit_seconds:
            raise ValueError(f"unknown unit: {unit!r}")
        rank = unit_order.index(unit)
        if rank <= last_rank:
            raise ValueError(f"units must be strictly descending and unique: {unit!r}")
        last_rank = rank
        total += Decimal(num_str) * unit_seconds[unit]
        pos = m.end()

    if negative:
        total = -total

    rounded = total.quantize(Decimal('1'), rounding=ROUND_HALF_UP)
    return int(rounded)
