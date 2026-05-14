from distributed_store import DistributedStore

SAMPLE_DATA = {
    "user:101": {"name": "Alice"},
    "user:102": {"name": "Bob"},
    "user:103": {"name": "Charlie"},
    "user:104": {"name": "Diana"},
    "user:105": {"name": "Eve"},
    "user:106": {"name": "Frank"},
}


def print_separator(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


def main():
    store = DistributedStore(virtual_nodes=3, cache_capacity=3, cache_ttl=10)

    # --- 1. Initial setup with 3 nodes ---
    print_separator("1. Starting with 3 nodes")
    store.add_node("Node-A")
    store.add_node("Node-B")
    store.add_node("Node-C")
    store.print_ring_status()

    # --- 2. Store data (transparency: user doesn't know where it goes) ---
    print_separator("2. Storing sample data (transparency)")
    for key, value in SAMPLE_DATA.items():
        store.put(key, value)
    store.print_ring_status()

    # --- 3. Retrieve data demonstrating caching ---
    print_separator("3. Retrieving data — first access (cache miss)")
    for key in SAMPLE_DATA:
        store.get(key)

    print_separator("4. Retrieving data — second access (cache hit)")
    for key in SAMPLE_DATA:
        store.get(key)

    # --- 4. Add a new node (minimal data movement) ---
    print_separator("5. Adding Node-D — observing minimal data movement")
    store.add_node("Node-D")
    store.print_ring_status()

    # --- 5. Node failure and failover ---
    print_separator("6. Simulating Node-B failure")
    store.fail_node("Node-B")
    store.print_ring_status()

    print_separator("7. Reading keys that were on Node-B (should still work via failover)")
    for key in ["user:101", "user:102", "user:103"]:
        store.get(key)

    # --- 6. Node recovery ---
    print_separator("8. Recovering Node-B")
    store.recover_node("Node-B")
    store.print_ring_status()

    # --- 7. Remove node and observe redistribution ---
    print_separator("9. Removing Node-C — keys redistributed")
    store.remove_node("Node-C")
    store.print_ring_status()

    # --- 8. Verify all data still accessible ---
    print_separator("10. Verifying all data still accessible after changes")
    for key in SAMPLE_DATA:
        store.get(key)

    print_separator("Demo Complete!")
    print("  Key takeaways:")
    print("  - Consistent hashing distributes keys across nodes")
    print("  - Adding/removing nodes moves minimal keys")
    print("  - Cache improves read performance (hits vs misses)")
    print("  - Node failures don't break the system (failover)")
    print("  - Users interact with a single interface (transparency)")


if __name__ == "__main__":
    main()
