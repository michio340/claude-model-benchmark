import re


def _parse_version(version: str):
    v = version.strip()
    # strip build metadata
    v = v.split('+', 1)[0]
    if '-' in v:
        core, prerelease = v.split('-', 1)
    else:
        core, prerelease = v, None
    parts = core.split('.')
    major = int(parts[0])
    minor = int(parts[1]) if len(parts) > 1 else 0
    patch = int(parts[2]) if len(parts) > 2 else 0
    prerelease_ids = prerelease.split('.') if prerelease else None
    return (major, minor, patch, prerelease_ids)


def _is_numeric(s: str) -> bool:
    return s.isdigit()


def _compare_prerelease(a, b):
    # a, b are lists of identifiers or None
    if a is None and b is None:
        return 0
    if a is None:
        return 1  # no prerelease > has prerelease
    if b is None:
        return -1
    for ai, bi in zip(a, b):
        a_num = _is_numeric(ai)
        b_num = _is_numeric(bi)
        if a_num and b_num:
            an, bn = int(ai), int(bi)
            if an != bn:
                return -1 if an < bn else 1
        elif a_num and not b_num:
            return -1
        elif not a_num and b_num:
            return 1
        else:
            if ai != bi:
                return -1 if ai < bi else 1
    if len(a) != len(b):
        return -1 if len(a) < len(b) else 1
    return 0


def _compare_version(v1, v2):
    m1, mi1, p1, pr1 = v1
    m2, mi2, p2, pr2 = v2
    if (m1, mi1, p1) != (m2, mi2, p2):
        t1 = (m1, mi1, p1)
        t2 = (m2, mi2, p2)
        return -1 if t1 < t2 else 1
    return _compare_prerelease(pr1, pr2)


class Comparator:
    def __init__(self, op: str, version_str: str):
        self.op = op
        self.version_str = version_str
        self.version = _parse_version(version_str)

    def has_prerelease(self):
        return self.version[3] is not None

    def tuple3(self):
        return self.version[:3]

    def match(self, v):
        cmp = _compare_version(v, self.version)
        if self.op == '=':
            return cmp == 0
        if self.op == '>':
            return cmp > 0
        if self.op == '>=':
            return cmp >= 0
        if self.op == '<':
            return cmp < 0
        if self.op == '<=':
            return cmp <= 0
        raise ValueError(f"unknown operator {self.op}")


_COMPARATOR_RE = re.compile(r'^(>=|<=|>|<|=)?\s*(.+)$')


def _expand_caret(version_str: str):
    v = _parse_version(version_str)
    major, minor, patch, pr = v
    lower_str = version_str
    if major > 0:
        upper = f"{major + 1}.0.0"
    elif minor > 0:
        upper = f"{major}.{minor + 1}.0"
    else:
        upper = f"{major}.{minor}.{patch + 1}"
    return [Comparator('>=', lower_str), Comparator('<', upper)]


def _expand_tilde(version_str: str):
    v = _parse_version(version_str)
    major, minor, patch, pr = v
    parts = version_str.split('-', 1)[0].split('+', 1)[0].split('.')
    lower_str = version_str
    if len(parts) >= 2:
        upper = f"{major}.{minor + 1}.0"
    else:
        upper = f"{major + 1}.0.0"
    return [Comparator('>=', lower_str), Comparator('<', upper)]


def _parse_and_group(group_str: str):
    tokens = group_str.split()
    comparators = []
    for tok in tokens:
        tok = tok.strip()
        if not tok:
            continue
        if tok.startswith('^'):
            comparators.extend(_expand_caret(tok[1:]))
        elif tok.startswith('~'):
            comparators.extend(_expand_tilde(tok[1:]))
        else:
            m = _COMPARATOR_RE.match(tok)
            op = m.group(1) or '='
            ver = m.group(2)
            comparators.append(Comparator(op, ver))
    return comparators


def satisfies(version: str, range_spec: str) -> bool:
    v = _parse_version(version)
    v_has_prerelease = v[3] is not None
    v_tuple3 = v[:3]

    or_groups = [g.strip() for g in range_spec.split('||')]
    for group_str in or_groups:
        comparators = _parse_and_group(group_str)
        if not comparators:
            continue

        if v_has_prerelease:
            allowed = any(
                c.has_prerelease() and c.tuple3() == v_tuple3
                for c in comparators
            )
            if not allowed:
                continue

        if all(c.match(v) for c in comparators):
            return True

    return False
