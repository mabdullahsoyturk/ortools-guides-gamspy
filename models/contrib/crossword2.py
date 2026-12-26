"""Fill eight slots of a crossword with different words from a list of 15 (crossword2.py)."""

import _b_solutions
import gamspy as gp

WORDS = "hoses laser sails sheet steer heel_ hike_ keel_ knot_ line_ aft__ ale__ eel__ lee__ tie__".split()
SLOTS = 8
CROSSINGS = [  # (slot, position, slot, position), counted from 0
    (0, 2, 1, 0),
    (0, 4, 2, 0),
    (3, 1, 1, 2),
    (3, 2, 4, 0),
    (3, 3, 2, 2),
    (6, 0, 1, 3),
    (6, 1, 4, 1),
    (6, 2, 2, 3),
    (7, 0, 5, 1),
    (7, 2, 1, 4),
    (7, 3, 4, 2),
    (7, 4, 2, 4),
]


def solve():
    m = gp.Container()
    s = gp.Set(m, "s", records=[f"s{k}" for k in range(1, SLOTS + 1)], description="slots")
    w = gp.Set(m, "w", records=[f"w{k}" for k in range(1, len(WORDS) + 1)], description="words")
    a = gp.Set(m, "a", records=sorted(set("".join(WORDS))), description="letters, _ is a blank")
    x = gp.Set(m, "x", records=[f"x{k}" for k in range(1, len(CROSSINGS) + 1)], description="crossings")
    word_index = {word: k for k, word in enumerate(WORDS, 1)}
    reads = {side: [] for side in ("first", "second")}
    for k, (s1, p1, s2, p2) in enumerate(CROSSINGS, 1):
        for word, number in word_index.items():
            reads["first"].append((f"x{k}", f"s{s1 + 1}", f"w{number}", word[p1]))
            reads["second"].append((f"x{k}", f"s{s2 + 1}", f"w{number}", word[p2]))
    first = gp.Set(m, "first", domain=[x, s, w, a], records=reads["first"], description="letter of the first slot")
    second = gp.Set(m, "second", domain=[x, s, w, a], records=reads["second"], description="letter of the second slot")

    holds = gp.Variable(m, "holds", type="binary", domain=[s, w], description="slot s holds word w")
    one_word = gp.Equation(m, "one_word", domain=s)
    one_word[s] = gp.Sum(w, holds[s, w]) == 1
    different = gp.Equation(m, "different", domain=w)
    different[w] = gp.Sum(s, holds[s, w]) <= 1
    crossing = gp.Equation(m, "crossing", domain=[x, a])
    crossing[x, a] = gp.Sum(first[x, s, w, a], holds[s, w]) == gp.Sum(second[x, s, w, a], holds[s, w])

    model = gp.Model(m, "crossword", equations=[one_word, different, crossing], problem="MIP", sense="feasibility")
    out = []
    for (levels,) in _b_solutions.enumerate_solutions(model, holds):
        chosen = {_b_solutions.index(slot): _b_solutions.index(word) for slot, word in levels}
        out.append([chosen[slot] for slot in range(SLOTS)])
    out.sort()
    words = [[WORDS[number] for number in numbers] for numbers in out]
    return {"n_solutions": len(out), "word_numbers": out, "words": words}


if __name__ == "__main__":
    print(solve())
