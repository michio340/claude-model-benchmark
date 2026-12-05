import functools


def memoize(fn):
    _store = {}

    """1引数関数の結果をメモ化するデコレータ。

    キャッシュは **デコレートされた関数ごとに独立** していなければならない。
    """

    @functools.wraps(fn)
    def wrapper(arg):
        if arg in _store:
            return _store[arg]
        result = fn(arg)
        _store[arg] = result
        return result

    wrapper.cache = _store
    return wrapper
