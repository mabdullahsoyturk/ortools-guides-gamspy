"""Word square of order 4: the words in the rows can also be read in the columns (word_square.py).

Upstream lists the first solutions of a search that assigns the words row by row in the order of the word list. The
first one is the lexicographically smallest square. It is found here by minimising the word index of one row after the
other.
"""

import re

import gamspy as gp
from _b_words_file import fetch

ORDER = 4


def read_words():
    """Different words of the right length without accents or signs, in the order of the list."""
    lines = fetch("examples/contrib/words_list.txt").read_text(encoding="utf-8").splitlines()
    words = (line.strip().lower() for line in lines)
    return list(dict.fromkeys(word for word in words if re.fullmatch(f"[a-zåäö]{{{ORDER}}}", word)))


def solve():
    words = read_words()
    m = gp.Container()
    i = gp.Set(m, "i", records=[f"i{k}" for k in range(1, ORDER + 1)], description="rows of the square")
    j = gp.Alias(m, "j", i)
    w = gp.Set(m, "w", records=[f"w{k}" for k in range(1, len(words) + 1)], description="words")
    a = gp.Set(m, "a", records=sorted(set("".join(words))), description="letters")
    records = [(f"w{k}", f"i{p}", letter) for k, word in enumerate(words, 1) for p, letter in enumerate(word, 1)]
    spell = gp.Set(m, "spell", domain=[w, i, a], records=records, description="letter of word w at position i")
    now = gp.Set(m, "now", domain=i, records=["i1"], description="row that is optimised")
    holds = gp.Variable(m, "holds", type="binary", domain=[i, w], description="row i holds word w")
    one_word = gp.Equation(m, "one_word", domain=i)
    one_word[i] = gp.Sum(w, holds[i, w]) == 1
    different = gp.Equation(m, "different", domain=w)
    different[w] = gp.Sum(i, holds[i, w]) <= 1
    symmetric = gp.Equation(m, "symmetric", domain=[i, j, a])
    symmetric[i, j, a].where[gp.Ord(i) < gp.Ord(j)] = gp.Sum(spell[w, j, a], holds[i, w]) == gp.Sum(
        spell[w, i, a], holds[j, w]
    )
    model = gp.Model(
        m,
        "square",
        equations=[one_word, different, symmetric],
        problem="MIP",
        sense="min",
        objective=gp.Sum((now[i], w), gp.Ord(w) * holds[i, w]),
    )
    square = []
    for k in range(1, ORDER + 1):
        now.setRecords([f"i{k}"])
        model.solve(solver="cplex", options=gp.Options(relative_optimality_gap=0, threads=4))
        assert model.status == gp.ModelStatus.OptimalGlobal, model.status
        position = round(model.objective_value)
        holds.lo[f"i{k}", f"w{position}"] = 1
        square.append(words[position - 1])
    assert all(square[p][q] == square[q][p] for p in range(ORDER) for q in range(ORDER))
    return {"square": square}


if __name__ == "__main__":
    print(solve())
