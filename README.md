# Distributed Key-Value Store with Consistent Hashing and Caching

A simulation of a distributed key-value storage system using consistent hashing for data distribution and LRU caching for performance.

## Features

- **Consistent Hashing** — keys are distributed across nodes using a hash ring with virtual nodes
- **Node Join/Leave** — nodes can be added or removed with minimal data movement
- **LRU Cache with TTL** — each node maintains a least-recently-used cache with time-to-live expiration
- **Failure Handling** — node failures are detected and requests are routed to alive replicas
- **Transparency** — users interact with a single `DistributedStore` interface without knowing which node stores which key

## Tech Stack

- Python 3 (no external dependencies)

## Installation

```bash
python3 main.py
```

## Usage

Run the demo which demonstrates all scenarios:

```bash
python3 main.py
```

The demo covers:
1. Starting the ring with 3 nodes
2. Storing 6 sample user records (transparency — users don't know where data goes)
3. Retrieving data showing cache hits and misses
4. Adding a new node with minimal key redistribution
5. Simulating a node failure with automatic failover
6. Recovering a failed node
7. Removing a node and observing key redistribution
8. Verifying all data remains accessible after topology changes

## Folder Structure

```
├── main.py              # Demo entry point
├── consistent_hash.py   # Consistent hash ring with virtual nodes
├── cache.py             # LRU cache with TTL support
├── node.py              # Storage node with get/put/delete
├── distributed_store.py # Transparent facade over the cluster
└── README.md
```

## How It Works

### Consistent Hashing

Keys and virtual nodes are hashed with MD5 onto a circular ring. Each physical node maps to multiple virtual nodes to improve distribution. When a key is stored, the ring is traversed clockwise to find the nearest virtual node.

### Caching

Each node has an LRU cache with configurable capacity and TTL. Frequently accessed keys stay in memory for fast reads. When the cache is full, the least recently used entry is evicted.

### Transparency

The `DistributedStore` class wraps all node management and routing logic. Users call `store.put(key, value)` and `store.get(key)` without any knowledge of which node handles the request.

## Key Concepts Demonstrated

| Concept | Implementation |
|---|---|
| Scalability | Add nodes to distribute load across more machines |
| Availability | Node failures don't crash the system — requests route to other nodes |
| Transparency | Single interface hides cluster complexity |
| Caching | LRU + TTL reduces read latency |
| Minimal data movement | Consistent hashing only moves keys that map to changed positions |
