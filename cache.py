import time
from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity=5, ttl=30):
        self.capacity = capacity
        self.ttl = ttl
        self.cache = OrderedDict()
        self.timestamps = {}

    def get(self, key):
        if key not in self.cache:
            return None
        if time.time() - self.timestamps[key] > self.ttl:
            self._evict(key)
            return None
        self.cache.move_to_end(key)
        return self.cache[key]

    def put(self, key, value):
        if key in self.cache:
            self.cache.move_to_end(key)
        else:
            if len(self.cache) >= self.capacity:
                oldest, _ = self.cache.popitem(last=False)
                del self.timestamps[oldest]
        self.cache[key] = value
        self.timestamps[key] = time.time()

    def _evict(self, key):
        self.cache.pop(key, None)
        self.timestamps.pop(key, None)

    def invalidate(self, key):
        self._evict(key)

    def clear(self):
        self.cache.clear()
        self.timestamps.clear()

    def __len__(self):
        return len(self.cache)
