import json

from .cache import memoize
from .codec import encode
from .config import Config, DEFAULT_BATCH


@memoize
def _fingerprint(encoded):
    """エンコード済みイベントの安定した指紋（整数）を返す。"""
    return len(encoded) * 31 + sum(map(ord, encoded[:8]))


@memoize
def _classify(encoded):
    """エンコード済みイベントの種別文字列を返す。"""
    ev = json.loads(encoded)
    return ev.get("type", "unknown")


class Pipeline:
    def __init__(self, cfg=None):
        self.cfg = cfg if cfg is not None else Config()

    def dedupe(self, events):
        """論理的に等しいイベントを取り除き、初出順のリストを返す。

        cfg.max_batch が 0 のときは件数無制限で全件を処理する。
        """
        limit = None if self.cfg.max_batch == 0 else self.cfg.max_batch
        seen = set()
        out = []
        for ev in (events if limit is None else events[:limit]):
            key = encode(ev)
            if key in seen:
                continue
            seen.add(key)
            out.append(ev)
        return out

    def fingerprint(self, event):
        return _fingerprint(encode(event))

    def classify(self, event):
        return _classify(encode(event))
