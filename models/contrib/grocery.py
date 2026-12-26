"""Four prices whose sum and product are both 7.11 (grocery.py).

In cents the sum is 711 and the product 711 * 100**3. Every price divides that product, so the model chooses four
different divisors. The product is then linear: for each prime the exponents of the chosen divisors add up to its
exponent in 711 * 100**3. All solutions are enumerated.
"""

import gamspy as gp
from _d_pool import enumerate_solutions

TOTAL = 711
N_ITEMS = 4
EXPONENT = {2: 6, 3: 2, 5: 6, 79: 1}  # 711 * 100**3


def exponent(prime, number):
    count = 0
    while number % prime == 0:
        number //= prime
        count += 1
    return count


def solve():
    product = TOTAL * 100**3
    divisors = [k for k in range(1, TOTAL + 1) if product % k == 0]
    m = gp.Container()
    d = gp.Set(m, "d", records=divisors, description="possible prices in cents")
    p = gp.Set(m, "p", records=[f"p{k}" for k in EXPONENT], description="prime factors of the product")
    needed = gp.Parameter(m, "needed", domain=p, records=[(f"p{k}", e) for k, e in EXPONENT.items()])
    power = gp.Parameter(
        m,
        "power",
        domain=[p, d],
        records=[(f"p{k}", number, exponent(k, number)) for k in EXPONENT for number in divisors],
    )
    x = gp.Variable(m, "x", type="binary", domain=d, description="1 if one item has this price")
    items = gp.Equation(m, "items")
    items[...] = gp.Sum(d, x[d]) == N_ITEMS
    price_sum = gp.Equation(m, "price_sum")
    price_sum[...] = gp.Sum(d, d.val * x[d]) == TOTAL
    price_product = gp.Equation(m, "price_product", domain=p)
    price_product[p] = gp.Sum(d, power[p, d] * x[d]) == needed[p]
    model = gp.Model(m, "grocery", equations=[items, price_sum, price_product], problem="MIP", sense="feasibility")
    solutions = sorted(sorted(int(k) for k in chosen) for (chosen,) in enumerate_solutions(model, x))
    return {"n_solutions": len(solutions), "solutions": solutions}


if __name__ == "__main__":
    print(solve())
