import hashlib


class ConsistentHashRing:
    def __init__(self, virtual_nodes=3):
        self.virtual_nodes = virtual_nodes
        self.ring = {}
        self.sorted_keys = []
        self.nodes = set()

    def _hash(self, key):
        return int(hashlib.md5(key.encode('utf-8')).hexdigest(), 16)

    def _add_virtual_node(self, node_id, vindex):
        vkey = f"{node_id}:vnode:{vindex}"
        h = self._hash(vkey)
        self.ring[h] = node_id
        return h

    def add_node(self, node_id):
        self.nodes.add(node_id)
        for i in range(self.virtual_nodes):
            h = self._add_virtual_node(node_id, i)
            self.sorted_keys.append(h)
        self.sorted_keys.sort()

    def remove_node(self, node_id):
        self.nodes.discard(node_id)
        for i in range(self.virtual_nodes):
            vkey = f"{node_id}:vnode:{i}"
            h = self._hash(vkey)
            if h in self.ring:
                del self.ring[h]
        self.sorted_keys = sorted(self.ring.keys())

    def get_node(self, key):
        if not self.ring:
            return None
        h = self._hash(key)
        for sk in self.sorted_keys:
            if h <= sk:
                return self.ring[sk]
        return self.ring[self.sorted_keys[0]]

    def get_nodes(self):
        return list(self.nodes)
