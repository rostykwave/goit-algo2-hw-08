import random
import time


class Node:
    """Node for double linked list."""
    def __init__(self, key, value):
        self.data = (key, value)
        self.next = None
        self.prev = None


class DoubleLinkedList:
    """Double linked list for LRU cache ordering."""
    def __init__(self):
        self.head = None
        self.tail = None

    def push(self, key, value):
        """Adds new node to the front of the list."""
        new_node = Node(key, value)
        new_node.next = self.head
        if self.head:
            self.head.prev = new_node
        else:
            self.tail = new_node
        self.head = new_node
        return new_node

    def remove(self, node):
        """Removes node from the list."""
        if node.prev:
            node.prev.next = node.next
        else:
            self.head = node.next
        if node.next:
            node.next.prev = node.prev
        else:
            self.tail = node.prev
        node.prev = None
        node.next = None

    def move_to_front(self, node):
        """Moves existing node to the front of the list."""
        if node != self.head:
            self.remove(node)
            node.next = self.head
            if self.head:
                self.head.prev = node
            else:
                self.tail = node
            self.head = node

    def remove_last(self):
        """Removes and returns the last (least recently used) node."""
        if self.tail:
            last = self.tail
            self.remove(last)
            return last
        return None


class LRUCache:
    """LRU Cache implementation with capacity K using double linked list."""
    
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = {}
        self.list = DoubleLinkedList()
    
    def get(self, key):
        """Returns value if key exists, otherwise returns -1."""
        if key in self.cache:
            node = self.cache[key]
            self.list.move_to_front(node)
            return node.data[1]
        return -1
    
    def put(self, key, value):
        """Adds or updates key-value pair."""
        if key in self.cache:
            node = self.cache[key]
            node.data = (key, value)
            self.list.move_to_front(node)
        else:
            if len(self.cache) >= self.capacity:
                last = self.list.remove_last()
                if last:
                    del self.cache[last.data[0]]
            new_node = self.list.push(key, value)
            self.cache[key] = new_node
    
    def remove(self, key):
        """Removes key from cache if it exists."""
        if key in self.cache:
            node = self.cache[key]
            self.list.remove(node)
            del self.cache[key]
    
    def keys(self):
        """Returns all keys in the cache."""
        return [node.data[0] for node in self.cache.values()]


def range_sum_no_cache(array, left, right):
    """Returns sum of array[left:right+1] without caching."""
    return sum(array[left:right+1])


def update_no_cache(array, index, value):
    """Updates array[index] = value without caching."""
    array[index] = value


_cache_instance = None


def range_sum_with_cache(array, left, right):
    """
    Returns sum using LRU cache.
    If cache miss (returns -1), computes sum, stores it, and returns result.
    """
    global _cache_instance
    key = (left, right)
    cached_value = _cache_instance.get(key)

    if cached_value != -1:
        return cached_value

    result = sum(array[left:right+1])
    _cache_instance.put(key, result)
    return result


def update_with_cache(array, index, value):
    """
    Updates array[index] = value and invalidates all cache entries
    that contain the changed index.
    """
    global _cache_instance
    array[index] = value

    keys_to_remove = []
    for key in _cache_instance.keys():
        left, right = key
        if left <= index <= right:
            keys_to_remove.append(key)

    for key in keys_to_remove:
        _cache_instance.remove(key)


def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    """
    Generates a list of queries for testing.
    
    Parameters:
    n -- array size
    q -- number of queries
    hot_pool -- number of hot (frequently used) ranges
    p_hot -- probability that a Range query uses a hot range
    p_update -- probability that a query is an Update
    """
    hot = [(random.randint(0, n//2), random.randint(n//2, n-1))
           for _ in range(hot_pool)]
    queries = []
    for _ in range(q):
        if random.random() < p_update:        # ~3% запитів — Update
            idx = random.randint(0, n-1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:                                 # ~97% — Range
            if random.random() < p_hot:       # 95% — «гарячі» діапазони
                left, right = random.choice(hot)
            else:                             # 5% — випадкові діапазони
                left = random.randint(0, n-1)
                right = random.randint(left, n-1)
            queries.append(("Range", left, right))
    return queries


def main():
    """Main function to test LRU cache performance."""
    # Параметри
    n = 100_000
    q = 50_000
    K = 1000

    print("Генерація масиву та запитів...")
    array = [random.randint(1, 100) for _ in range(n)]
    queries = make_queries(n, q)

    print("Тестування без кешу...")
    array_no_cache = array.copy()
    start_time = time.time()

    for query in queries:
        if query[0] == "Range":
            _, left, right = query
            range_sum_no_cache(array_no_cache, left, right)
        else:
            _, index, value = query
            update_no_cache(array_no_cache, index, value)

    time_no_cache = time.time() - start_time
    
    print("Тестування з LRU-кешем...")
    array_with_cache = array.copy()
    global _cache_instance
    _cache_instance = LRUCache(K)
    start_time = time.time()
    
    for query in queries:
        if query[0] == "Range":
            _, left, right = query
            range_sum_with_cache(array_with_cache, left, right)
        else:
            _, index, value = query
            update_with_cache(array_with_cache, index, value)

    time_with_cache = time.time() - start_time


    # Виведення результатів
    speedup = time_no_cache / time_with_cache if time_with_cache > 0 else 0
    print("\n" + "="*50)
    print("РЕЗУЛЬТАТИ ТЕСТУВАННЯ")
    print("="*50)
    print(f"Без кешу : {time_no_cache:6.2f} c")
    print(f"LRU-кеш  : {time_with_cache:6.2f} c  (прискорення ×{speedup:.1f})")
    print("="*50)


if __name__ == "__main__":
    main()
