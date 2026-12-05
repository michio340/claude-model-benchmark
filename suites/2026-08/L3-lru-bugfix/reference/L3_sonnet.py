from collections import OrderedDict


class LRUCache:
    """容量つきLRUキャッシュ。

    - capacity 件までを保持し、超過したら「最後にアクセスされてから
      最も時間が経ったキー」を追い出す。
    - get / put のどちらもアクセスとして扱う。
    - hits / misses は get の結果を数える。
    """

    def __init__(self, capacity):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self._data = OrderedDict()
        self.hits = 0
        self.misses = 0

    def get(self, key, default=None):
        if key not in self._data:
            self.misses += 1
            return default
        self.hits += 1
        self._data.move_to_end(key)
        return self._data[key]

    def put(self, key, value):
        self._data[key] = value
        self._data.move_to_end(key)
        if len(self._data) > self.capacity:
            self._data.popitem(last=False)

    def __len__(self):
        return len(self._data)
