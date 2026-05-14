from consistent_hash import ConsistentHashRing
from node import StorageNode


class DistributedStore:
    def __init__(self, virtual_nodes=3, cache_capacity=5, cache_ttl=30):
        self.ring = ConsistentHashRing(virtual_nodes=virtual_nodes)
        self.nodes = {}
        self.cache_capacity = cache_capacity
        self.cache_ttl = cache_ttl

    def add_node(self, node_id):
        if node_id in self.nodes:
            print(f"  Node '{node_id}' already exists")
            return
        node = StorageNode(node_id, self.cache_capacity, self.cache_ttl)
        self.nodes[node_id] = node
        self.ring.add_node(node_id)
        print(f"  Node '{node_id}' joined the ring")

    def remove_node(self, node_id):
        if node_id not in self.nodes:
            print(f"  Node '{node_id}' not found")
            return
        leaving_data = self.nodes[node_id].get_all_data()
        del self.nodes[node_id]
        self.ring.remove_node(node_id)
        for key, value in leaving_data.items():
            target = self.ring.get_node(key)
            if target and target != node_id and target in self.nodes:
                self.nodes[target].put(key, value)
        print(f"  Node '{node_id}' left the ring — {len(leaving_data)} keys redistributed")

    def put(self, key, value):
        node_id = self.ring.get_node(key)
        if node_id is None:
            raise RuntimeError("No nodes available in the ring")
        node = self.nodes.get(node_id)
        if node and node.alive:
            node.put(key, value)
            print(f"  Stored '{key}' on {node_id}")
        else:
            backup = self._find_alive_node(node_id)
            if backup:
                backup.put(key, value)
                print(f"  Stored '{key}' on {backup.node_id} (primary {node_id} was down)")
            else:
                raise RuntimeError("No alive nodes available")

    def get(self, key):
        node_id = self.ring.get_node(key)
        if node_id is None:
            raise RuntimeError("No nodes available in the ring")
        node = self.nodes.get(node_id)
        if node and node.alive:
            value, source = node.get(key)
            if value is not None:
                print(f"  Retrieved '{key}' from {node_id} (cache {source})")
            else:
                print(f"  Key '{key}' not found on {node_id}")
            return value
        else:
            backup = self._find_alive_node(node_id)
            if backup:
                value, source = backup.get(key)
                if value is not None:
                    print(f"  Retrieved '{key}' from {backup.node_id} (cache {source}, failover)")
                else:
                    print(f"  Key '{key}' not found")
                return value
            raise RuntimeError("No alive nodes available")

    def delete(self, key):
        node_id = self.ring.get_node(key)
        if node_id is None:
            raise RuntimeError("No nodes available in the ring")
        node = self.nodes.get(node_id)
        if node and node.alive:
            node.delete(key)
        print(f"  Deleted '{key}'")

    def fail_node(self, node_id):
        if node_id in self.nodes:
            self.nodes[node_id].fail()
            print(f"  Node '{node_id}' FAILED")

    def recover_node(self, node_id):
        if node_id in self.nodes:
            self.nodes[node_id].recover()
            print(f"  Node '{node_id}' RECOVERED")

    def get_node_keys(self, node_id):
        if node_id in self.nodes:
            return self.nodes[node_id].get_all_data()
        return {}

    def _find_alive_node(self, exclude_node_id):
        for nid in self.ring.get_nodes():
            if nid != exclude_node_id and self.nodes.get(nid, None) and self.nodes[nid].alive:
                return self.nodes[nid]
        return None

    def print_ring_status(self):
        print("\n--- Ring Status ---")
        for nid in self.ring.get_nodes():
            node = self.nodes.get(nid)
            if node:
                status = "ALIVE" if node.alive else "DOWN"
                keys = list(node.get_all_data().keys())
                print(f"  {nid} [{status}] keys={keys}")
        print("------------------\n")
