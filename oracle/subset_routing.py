"""Exact values of routing samples that CP-SAT does not prove in reasonable time, by dynamic programming over subsets.

A set of customers is a bit mask. An array holds for every set the cost of the best single route through it (`INF` if
there is none), and `merge` combines two such arrays to the best cost of serving a set with both fleets.
"""

from itertools import combinations_with_replacement

import numpy as np

INF = 10**9


def route_lengths(distance):
    """Shortest tour from node 0 through every subset of the other nodes (Held and Karp)."""
    d = np.array(distance, dtype=np.int64)
    n = len(d) - 1
    inner, leave, back = d[1:, 1:], d[0, 1:], d[1:, 0]
    ends = np.full((1 << n, n), INF, dtype=np.int64)  # ends[s, k]: shortest path through s that ends at k
    for k in range(n):
        ends[1 << k, k] = leave[k]
    for s in range(1, 1 << n):
        members = [k for k in range(n) if s >> k & 1]
        if len(members) > 1:
            for k in members:
                ends[s, k] = (ends[s ^ (1 << k)] + inner[:, k]).min()
    length = (ends + back).min(axis=1)
    length[0] = 0
    return length


def merge(a, b):
    """For every set s the minimum of a[t] + b[s - t] over all subsets t of s."""
    n = int(np.log2(len(a)))
    in_a, in_b = np.zeros(1, dtype=np.int32), np.zeros(1, dtype=np.int32)
    for k in reversed(range(n)):  # the digits of the position say: customer k in neither set, in t, in s - t
        in_a = (in_a[:, None] + np.array([0, 1 << k, 0], dtype=np.int32)).ravel()
        in_b = (in_b[:, None] + np.array([0, 0, 1 << k], dtype=np.int32)).ravel()
    total = (a[in_a] + b[in_b]).reshape((3,) * n)
    for axis in range(n):
        out, first, second = (total.take([digit], axis=axis) for digit in range(3))
        total = np.concatenate([out, np.minimum(first, second)], axis=axis)
    return np.minimum(total.ravel(), INF)


def subset_sums(values):
    sums = np.zeros(1, dtype=np.int64)
    for value in values:
        sums = np.concatenate([sums, sums + value])
    return sums


def subset_max(values):
    largest = np.zeros(1, dtype=np.int64)
    for value in values:
        largest = np.concatenate([largest, np.maximum(largest, value)])
    return largest


def drop_nodes(data, penalty):
    demand = subset_sums(data["demands"][1:])
    route = np.where(demand <= data["vehicle_capacities"][0], route_lengths(data["distance_matrix"]), INF)
    assert data["num_vehicles"] == 4
    pair = merge(route, route)
    served = subset_sums([penalty] * (len(data["demands"]) - 1))
    return int((merge(pair, pair) + served[-1] - served).min())


def node_max(data, limit, span_cost, value_cost):
    """The longest route is fixed to each possible length in turn; longer routes are then forbidden."""
    assert data["num_vehicles"] == 4
    length = route_lengths(data["distance_matrix"])
    cost = length + value_cost * subset_max(data["value"][1:])

    def best_split(longest):
        pair = merge(*[np.where(length <= longest, cost, INF)] * 2)
        return int((pair + pair[::-1]).min())  # the reversed array belongs to the complements

    best, cheapest = INF, best_split(limit)
    for longest in sorted(set(length[length <= limit].tolist())):
        if longest * 4 < length[-1]:  # four routes together are at least as long as one tour
            continue
        if cheapest + span_cost * longest >= best:
            break
        best = min(best, best_split(longest) + span_cost * longest)
    return best


def windows_per_vehicle(matrix, service, windows, opening, penalty):
    """Vehicle v starts all its services within windows[v] and never waits; the depot is open during `opening`."""
    n = len(matrix) - 1
    routes = [np.full(1 << n, INF, dtype=np.int64) for _ in windows]
    width = max(b - a for a, b in windows)

    def extend(first, last, visited, duration):
        way_out, way_back = matrix[0][first], service + matrix[last][0]
        for (a, b), route in zip(windows, routes):
            if max(a, opening[0] + way_out) <= min(b - duration, opening[1] - way_back - duration):
                route[visited] = min(route[visited], way_out + duration + way_back)
        for k in range(1, n + 1):
            longer = duration + service + matrix[last][k]
            if not visited >> (k - 1) & 1 and longer <= width:
                extend(first, k, visited | 1 << (k - 1), longer)

    for k in range(1, n + 1):
        extend(k, k, 1 << (k - 1), 0)
    for route in routes:
        route[0] = 0
    served = subset_sums([penalty] * n)
    return int((merge(merge(*routes[:2]), merge(*routes[2:])) + served[-1] - served).min())


def equal_distances(customers, vehicles, distance, span_cost):
    """If all distances are equal, only the numbers of customers per route matter."""
    return min(
        distance * (customers + sum(size > 0 for size in sizes)) + span_cost * distance * (max(sizes) + 1)
        for sizes in combinations_with_replacement(range(customers + 1), vehicles)
        if sum(sizes) == customers
    )


def weighted_latency(points):
    """Path from point 0 through all points (x, y, profit) with the least sum of arrival times weighted by profit."""
    distance = [[abs(a - c) + abs(b - d) for c, d, _ in points] for a, b, _ in points]
    total = sum(profit for _, _, profit in points)
    n = len(points)
    best = {(1, 0): 0}  # (visited, last): sum of travel time times profit that is still to be collected
    for _ in range(n - 1):
        following = {}
        for (visited, last), value in best.items():
            open_profit = sum(points[k][2] for k in range(n) if not visited >> k & 1)
            for k in range(n):
                if not visited >> k & 1:
                    key = (visited | 1 << k, k)
                    cost = value + distance[last][k] * open_profit
                    following[key] = min(following.get(key, cost), cost)
        best = following
    return min(best.values()) / total
