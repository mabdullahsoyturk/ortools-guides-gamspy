"""Three linked additions of numbers written with the letters A to J (crypta.py).

Upstream splits one long addition into three blocks of digits; Sr1 and Sr2 are the carries between the blocks.
"""

import _a_pool
import gamspy as gp

LETTERS = "ABCDEFGHIJ"
# Two terms and their sum for each block, from the last digits to the first ones.
BLOCKS = {
    "b1": ("FEBBJEA", "FAGFEJE", "BFIHEEF"),
    "b2": ("JIIAHFC", "CDIDBIF", "DDHFAFJ"),
    "b3": ("BAIJJA", "DHFGAB", "GJEGAC"),
}


def solve():
    weight = {}
    for b, (*terms, total) in BLOCKS.items():
        for word, sign in [*((term, 1) for term in terms), (total, -1)]:
            for power, letter in enumerate(reversed(word)):
                weight[b, letter] = weight.get((b, letter), 0) + sign * 10**power

    m = gp.Container()
    a = gp.Set(m, "a", records=list(LETTERS), description="letters")
    d = gp.Set(m, "d", records=range(10), description="digits")
    b = gp.Set(m, "b", records=list(BLOCKS), description="blocks of digits")
    w = gp.Parameter(m, "w", domain=[b, a], records=[(*k, v) for k, v in weight.items()], description="place values")
    x = gp.Variable(m, "x", type="binary", domain=[a, d], description="letter a stands for digit d")
    carry = gp.Variable(m, "carry", type="binary", domain=b, description="carry out of block b")
    carry.fx["b3"] = 0
    for letter in "BDG":
        x.fx[letter, "0"] = 0

    one_digit = gp.Equation(m, "one_digit", domain=a)
    one_digit[a] = gp.Sum(d, x[a, d]) == 1
    different = gp.Equation(m, "different", domain=d)
    different[d] = gp.Sum(a, x[a, d]) == 1
    addition = gp.Equation(m, "addition", domain=b)
    addition[b] = gp.Sum([a, d], w[b, a] * d.val * x[a, d]) + carry[b.lag(1)] == 10**7 * carry[b]
    model = gp.Model(m, "crypta", equations=[one_digit, different, addition], problem="MIP", sense="feasibility")
    solutions = [_a_pool.chosen(levels) for (levels,) in _a_pool.enumerate_solutions(model, x)]
    return {"n_solutions": len(solutions), "digits": {c: solutions[0][c] for c in LETTERS}}


if __name__ == "__main__":
    print(solve())
