"""Solve SEND + MORE = MONEY with one digit per letter and no leading zeros (cryptarithm_sat.py)."""

import gamspy as gp

WORDS = {"SEND": 1, "MORE": 1, "MONEY": -1}


def solve():
    letters = sorted(set("".join(WORDS)))
    places = [(b, sign * 10**k) for word, sign in WORDS.items() for k, b in enumerate(word[::-1])]
    weight = {a: sum(value for b, value in places if a == b) for a in letters}
    m = gp.Container()
    a = gp.Set(m, "a", records=letters, description="letters")
    d = gp.Set(m, "d", records=range(10), description="digits")
    c = gp.Parameter(m, "c", domain=a, records=list(weight.items()), description="place values of the letter")
    x = gp.Variable(m, "x", type="binary", domain=[a, d], description="letter a stands for digit d")
    for word in WORDS:
        x.fx[word[0], "0"] = 0

    one_digit = gp.Equation(m, "one_digit", domain=a)
    one_digit[a] = gp.Sum(d, x[a, d]) == 1
    all_different = gp.Equation(m, "all_different", domain=d)
    all_different[d] = gp.Sum(a, x[a, d]) <= 1
    addition = gp.Equation(m, "addition")
    addition[...] = gp.Sum([a, d], c[a] * d.val * x[a, d]) == 0
    model = gp.Model(
        m, "cryptarithm", equations=[one_digit, all_different, addition], problem="MIP", sense="feasibility"
    )
    model.solve()
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)
    level = x.toDense()
    digit = {letter: int(level[k].argmax()) for k, letter in enumerate(letters)}
    return {word: int("".join(str(digit[b]) for b in word)) for word in WORDS}


if __name__ == "__main__":
    print(solve())
