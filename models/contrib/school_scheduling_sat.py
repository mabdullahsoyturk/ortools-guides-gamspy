"""Weekly timetable of six classes, three subjects and four teachers (school_scheduling_sat.py).

Each class gets the hours of the curriculum from one teacher per subject, and nobody is in two places at once. There is
no objective; `solve` returns quantities that are the same in every timetable and checks the rules on the solution.
"""

import gamspy as gp

CLASSES = ["1-A", "1-B", "2-A", "2-B", "3-A", "3-B"]
CURRICULUM = {  # hours per level
    "English": {"1": 3, "2": 4, "3": 2},
    "Math": {"1": 3, "2": 2, "3": 4},
    "History": {"1": 2, "2": 2, "3": 2},
}
MAX_HOURS = {"Mario": 14, "Elvis": 12, "Harry": 12, "Ian": 14}
SPECIALTIES = {"English": ["Elvis", "Ian"], "Math": ["Mario", "Ian"], "History": ["Harry", "Ian"]}
FULL_DAY = [("08:00", 1.5), ("09:45", 1.5), ("11:30", 1), ("13:30", 2), ("15:45", 1.5)]
SLOTS = {
    f"{day}-{start}": hours
    for day in ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday")
    for start, hours in (FULL_DAY[:3] if day == "Wednesday" else FULL_DAY)
}


def solve():
    m = gp.Container()
    c = gp.Set(m, "c", records=CLASSES, description="classes")
    s = gp.Set(m, "s", records=list(CURRICULUM), description="subjects")
    t = gp.Set(m, "t", records=list(MAX_HOURS), description="teachers")
    h = gp.Set(m, "h", records=list(SLOTS), description="time slots")
    can = gp.Set(m, "can", domain=[s, t], records=[(a, b) for a, names in SPECIALTIES.items() for b in names])
    length = gp.Parameter(m, "length", domain=h, records=list(SLOTS.items()))
    max_hours = gp.Parameter(m, "max_hours", domain=t, records=list(MAX_HOURS.items()))
    hours_records = [(name, a, row[name[0]]) for name in CLASSES for a, row in CURRICULUM.items()]
    hours = gp.Parameter(m, "hours", domain=[c, s], records=hours_records)
    x = gp.Variable(m, "x", type="binary", domain=[c, s, t, h], description="teacher t has class c in slot h")
    x.fx[c, s, t, h].where[~can[s, t]] = 0
    course = gp.Variable(m, "course", type="binary", domain=[c, s, t], description="t teaches subject s in class c")

    lessons = gp.Equation(m, "lessons", domain=[c, s])
    lessons[c, s] = gp.Sum([t, h], length[h] * x[c, s, t, h]) == hours[c, s]
    class_free = gp.Equation(m, "class_free", domain=[c, h])
    class_free[c, h] = gp.Sum([s, t], x[c, s, t, h]) <= 1
    teacher_free = gp.Equation(m, "teacher_free", domain=[t, h])
    teacher_free[t, h] = gp.Sum([c, s], x[c, s, t, h]) <= 1
    working_time = gp.Equation(m, "working_time", domain=t)
    working_time[t] = gp.Sum([c, s, h], length[h] * x[c, s, t, h]) <= max_hours[t]
    teaches = gp.Equation(m, "teaches", domain=[c, s, t, h])
    teaches[c, s, t, h] = x[c, s, t, h] <= course[c, s, t]
    not_empty = gp.Equation(m, "not_empty", domain=[c, s, t])
    not_empty[c, s, t] = course[c, s, t] <= gp.Sum(h, x[c, s, t, h])
    one_teacher = gp.Equation(m, "one_teacher", domain=[c, s])
    one_teacher[c, s] = gp.Sum(t, course[c, s, t]) == 1
    model = gp.Model(m, "school", equations=m.getEquations(), problem="MIP", sense="feasibility")
    model.solve(options=gp.Options(threads=4))
    assert model.status in (gp.ModelStatus.OptimalGlobal, gp.ModelStatus.Integer)

    records = x.records[x.records["level"] > 0.5]
    table = list(zip(records["c"], records["s"], records["t"], records["h"]))
    for who in (0, 2):  # neither a class nor a teacher has two lessons in a slot
        assert len({(row[who], row[3]) for row in table}) == len(table)
    assert len({row[:3] for row in table}) == len(CLASSES) * len(CURRICULUM)
    assert all(row[2] in SPECIALTIES[row[1]] for row in table)
    assert all(sum(SLOTS[row[3]] for row in table if row[2] == name) <= limit for name, limit in MAX_HOURS.items())
    taught = {
        name: {a: sum(SLOTS[row[3]] for row in table if row[:2] == (name, a)) for a in CURRICULUM} for name in CLASSES
    }
    return {"class_hours": taught, "teacher_hours": sum(SLOTS[row[3]] for row in table)}


if __name__ == "__main__":
    print(solve())
