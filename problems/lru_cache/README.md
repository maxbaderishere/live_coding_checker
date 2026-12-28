# LRU Cache

Implement a cache that evicts the item that has gone unused the longest:

- `LRUCache(capacity)` creates a cache that holds `capacity` items
- `get(key)` returns the value, or `-1` if the key is missing
- `put(key, value)` adds or updates a value; when the cache overflows, it removes the least recently used key

Both `get` and `put` count as using the key. Both operations must run in O(1).
