# road-networks-20261218 — main.py
# Fastest multi-source shortest paths over up to 32 directed road networks.
# Reads the only /input/<id>.in, writes one "reachable sum" line per map to
# /output/<id>.out. Stdin is empty and stdout is not read (per the rules).
# Python 3.13, standard library only, deterministic: no clock, no randomness.
#
# Method, chosen per map by its largest road length:
#   M = 0        -> answer is the hub count, sum 0.
#   max w = 0    -> plain stack DFS reachability, sum 0.
#   max w <= 64  -> Dial's algorithm: circular buckets of width max_w + 1,
#                   a bitmask of non-empty buckets jumps over empty stretches.
#   otherwise    -> Dijkstra over a binary heap.
# Edges are packed into single ints (v << 20 | w; w <= 10^6 < 2^20) and heap
# entries into single ints (d << 13 | u; u < 5000 < 8192), so the hot loops
# move small ints instead of tuples. Reachable count and distance sum are
# accumulated as each node settles, so no final scan of the distance array.
# _heapq (the C module) is imported directly: importing heapq.py would cost
# its compile time on every run in the read-only sandbox.

import os
import sys

try:
    from _heapq import heappop, heappush
except ImportError:  # pragma: no cover - non-CPython fallback
    from heapq import heappop, heappush

INF = 1 << 62  # any real distance is <= 4999 * 10^6 < 2^33


def solve(nums):
    """nums: every int in the input. Returns the answer lines."""
    out = []
    append_out = out.append
    idx = 1
    for _ in range(nums[0]):
        n = nums[idx]
        m = nums[idx + 1]
        s = nums[idx + 2]
        idx += 3
        hubs = nums[idx:idx + s]
        idx += s
        if m == 0:
            append_out(f"{s} 0")
            continue
        end = idx + 3 * m
        max_w = max(nums[idx + 2:end:3])
        adj = [[] for _ in range(n)]
        it = iter(nums[idx:end])
        for u, v, w in zip(it, it, it):
            adj[u].append(v << 20 | w)
        idx = end

        dist = [INF] * n
        count = 0
        total = 0
        if max_w == 0:
            stack = []
            for h in hubs:
                if dist[h]:
                    dist[h] = 0
                    stack.append(h)
            while stack:
                u = stack.pop()
                count += 1
                for e in adj[u]:
                    v = e >> 20
                    if dist[v]:
                        dist[v] = 0
                        stack.append(v)
            append_out(f"{count} 0")
            continue

        if max_w <= 64:
            width = max_w + 1
            buckets = [[] for _ in range(width)]
            mask = 0
            pending = 0
            for h in hubs:
                if dist[h]:
                    dist[h] = 0
                    if not buckets[0]:
                        mask |= 1
                    buckets[0].append(h)
                    pending += 1
            cur = 0
            full = (1 << width) - 1
            while pending:
                i = cur % width
                bucket = buckets[i]
                if not bucket:
                    # Jump cur to the next non-empty bucket (bitmask rotate).
                    rotated = ((mask >> i) | (mask << (width - i))) & full
                    cur += (rotated & -rotated).bit_length() - 1
                    continue
                while bucket:
                    u = bucket.pop()
                    pending -= 1
                    if dist[u] != cur:
                        continue
                    count += 1
                    total += cur
                    if count == n:
                        pending = 0
                        break
                    for e in adj[u]:
                        v = e >> 20
                        nd = cur + (e & 1048575)
                        if nd < dist[v]:
                            dist[v] = nd
                            j = nd % width
                            b = buckets[j]
                            if not b:
                                mask |= 1 << j
                            b.append(v)
                            pending += 1
                mask &= ~(1 << i)
            append_out(f"{count} {total}")
            continue

        heap = []
        push = heappush
        pop = heappop
        for h in hubs:
            if dist[h]:
                dist[h] = 0
                push(heap, h)  # packed (0 << 13) | h
        while heap:
            x = pop(heap)
            u = x & 8191
            d = x >> 13
            if d != dist[u]:
                continue
            count += 1
            total += d
            if count == n:
                break
            for e in adj[u]:
                v = e >> 20
                nd = d + (e & 1048575)
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, nd << 13 | v)
        append_out(f"{count} {total}")
    return out


def main(argv):
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        name = [f for f in os.listdir("/input") if f.endswith(".in")][0]
        in_path = "/input/" + name
        out_path = "/output/" + name[:-3] + ".out"
    with open(in_path, "rb") as fh:
        # Decoding first is much faster than splitting bytes: str.split and
        # int(str) both take C fast paths (measured ~2.4x on 240k ints).
        nums = list(map(int, fh.read().decode().split()))
    answers = solve(nums)
    data = ("\n".join(answers) + "\n").encode()
    try:
        with open(out_path, "wb") as fh:
            fh.write(data)
    except FileNotFoundError:
        # Grader mode: /output already exists, so this only fires for a
        # local test path whose directory has not been created yet.
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "wb") as fh:
            fh.write(data)


if __name__ == "__main__":
    main(sys.argv)
