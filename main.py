"""Shortest Path Blitz: fastest single-source shortest path solver.

Reads one case from /input/<id>.in, writes answers to /output/<id>.out.
Grouped-source Dijkstra (heapq) over a CSR adjacency, stopping each
source's search once all of its asked targets are settled. Exact
integers throughout (weights up to 1e12, path totals past 2**53).
"""

import heapq
import os

INF = 1 << 62


def solve(data):
    nums = list(map(int, data.split()))
    n, m, q = nums[0], nums[1], nums[2]

    # ---- CSR adjacency: one pass to count out-degree, one to fill ----
    deg = [0] * n
    idx = 3
    for _ in range(m):
        deg[nums[idx]] += 1
        idx += 3
    off = [0] * (n + 1)
    s = 0
    for i in range(n):
        s += deg[i]
        off[i + 1] = s
    to_arr = [0] * m
    w_arr = [0] * m
    cur = off[:-1][:]
    idx = 3
    for _ in range(m):
        u = nums[idx]
        p = cur[u]
        cur[u] = p + 1
        to_arr[p] = nums[idx + 1]
        w_arr[p] = nums[idx + 2]
        idx += 3

    # ---- group queries by source ----
    ans = [-1] * q
    by_src = {}
    qidx = 3 + 3 * m
    for qi in range(q):
        src = nums[qidx]
        tgt = nums[qidx + 1]
        qidx += 2
        lst = by_src.get(src)
        if lst is None:
            by_src[src] = [(qi, tgt)]
        else:
            lst.append((qi, tgt))

    heappush = heapq.heappush
    heappop = heapq.heappop

    # ---- one Dijkstra per distinct source, early stop ----
    for src, qlist in by_src.items():
        tgt_q = {}
        for qi, tgt in qlist:
            if tgt == src:
                ans[qi] = 0
            else:
                lst = tgt_q.get(tgt)
                if lst is None:
                    tgt_q[tgt] = [qi]
                else:
                    lst.append(qi)
        if not tgt_q:
            continue
        remaining = len(tgt_q)
        dist = [INF] * n
        dist[src] = 0
        heap = [(0, src)]
        while heap and remaining:
            d, u = heappop(heap)
            if d != dist[u]:
                continue
            ql = tgt_q.pop(u, None)
            if ql is not None:
                remaining -= 1
                for qi in ql:
                    ans[qi] = d
                if not remaining:
                    break
            ou = off[u]
            for e in range(ou, off[u + 1]):
                v = to_arr[e]
                nd = d + w_arr[e]
                if nd < dist[v]:
                    dist[v] = nd
                    heappush(heap, (nd, v))

    return "\n".join(str(a) for a in ans) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    out = solve(data)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
        f.write(out)


if __name__ == "__main__":
    main()
