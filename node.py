from cache import LRUCache


class StorageNode:
    def __init__(self, node_id, cache_capacity=5, cache_ttl=30):
        self.node_id = node_id
        self.data = {}
        self.cache = LRUCache(capacity=cache_capacity, ttl=cache_ttl)
        self.alive = True

    def put(self, key, value):
        if not self.alive:
            raise RuntimeError(f"Node {self.node_id} is down")
        self.data[key] = value
        self.cache.put(key, value)

    def get(self, key):
        if not self.alive:
            raise RuntimeError(f"Node {self.node_id} is down")
        cached = self.cache.get(key)
        if cached is not None:
            return cached, "hit"
        value = self.data.get(key)
        if value is not None:
            self.cache.put(key, value)
        return value, "miss"

    def delete(self, key):
        if not self.alive:
            raise RuntimeError(f"Node {self.node_id} is down")
        self.data.pop(key, None)
        self.cache.invalidate(key)

    def fail(self):
        self.alive = False

    def recover(self):
        self.alive = True

    def get_all_data(self):
        return dict(self.data)

    def __repr__(self):
        return f"StorageNode({self.node_id}, alive={self.alive}, keys={len(self.data)})"
