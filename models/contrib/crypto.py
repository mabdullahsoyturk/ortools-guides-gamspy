"""Give the letters A to Z the values 1 to 26 such that 20 words have given sums (crypto.py)."""

import _a_pool
import gamspy as gp

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
WORDS = {
    "BALLET": 45, "CELLO": 43, "CONCERT": 74, "FLUTE": 30, "FUGUE": 50, "GLEE": 66, "JAZZ": 58, "LYRE": 47, "OBOE": 53,
    "OPERA": 65, "POLKA": 59, "QUARTET": 50, "SAXOPHONE": 134, "SCALE": 51, "SOLO": 37, "SONG": 61, "SOPRANO": 82,
    "THEME": 72, "VIOLIN": 100, "WALTZ": 34,
}  # fmt: skip


def solve():
    m = gp.Container()
    a = gp.Set(m, "a", records=list(LETTERS), description="letters")
    v = gp.Set(m, "v", records=range(1, 27), description="values")
    w = gp.Set(m, "w", records=list(WORDS), description="words")
    count = gp.Parameter(m, "count", domain=[w, a], description="occurrences of the letter in the word")
    count.setRecords([(word, c, word.count(c)) for word in WORDS for c in sorted(set(word))])
    total = gp.Parameter(m, "total", domain=w, records=list(WORDS.items()))
    x = gp.Variable(m, "x", type="binary", domain=[a, v], description="letter a has value v")

    one_value = gp.Equation(m, "one_value", domain=a)
    one_value[a] = gp.Sum(v, x[a, v]) == 1
    different = gp.Equation(m, "different", domain=v)
    different[v] = gp.Sum(a, x[a, v]) == 1
    word_sum = gp.Equation(m, "word_sum", domain=w)
    word_sum[w] = gp.Sum([a, v], count[w, a] * v.val * x[a, v]) == total[w]
    model = gp.Model(m, "crypto", equations=[one_value, different, word_sum], problem="MIP", sense="feasibility")
    solutions = [_a_pool.chosen(levels) for (levels,) in _a_pool.enumerate_solutions(model, x, threads=4)]
    return {"n_solutions": len(solutions), "values": {c: solutions[0][c] for c in LETTERS}}


if __name__ == "__main__":
    print(solve())
