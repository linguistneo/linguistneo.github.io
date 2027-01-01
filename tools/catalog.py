"""Read product labels and panel groupings from the pinned LingSheets checkout."""

import os
import re
from pathlib import Path

root = Path(__file__).resolve().parent.parent
source = Path(os.getenv("LINGSHEETS", root.parent / "LingSheets")).resolve()


def rust(file, name):
    return re.search(r"const " + name + r":[^=]+=\s*&?\[(.*?)\];", (source / file).read_text(), re.S)[1]


def labels(file, name):
    return re.findall(r'"([^"]+)"', rust(file, name))


def groups(file, name):
    return {
        k: list(map(int, re.findall(r"\d+", v)))
        for k, v in re.findall(r'"([^"]+)",\s*&\[(.*?)\]', rust(file, name), re.S)
    }


kinds = labels("src/plot.rs", "KINDS")
helptext = labels("src/ui/graph/examples.rs", "HELP")
families = groups("src/ui/graph/options.rs", "FAMILIES")
layers = labels("src/plot/layers.rs", "LAYERS")
layer_families = {
    "Statistical layers": [0, 1, 3, 7, 9, 10, 13, 14, 15, 16, 17, 18, 19],
    "Marks & guides": [21, 20, 2, 4, 5, 6, 8, 11, 12],
}
methods = labels("src/stats.rs", "METHODS") + labels("src/stats/lab.rs", "NAMES")[:2]
tests = groups("src/ui/classical.rs", "CATALOG")
tests["Normalization"] = [99, 1, 0, 100, 101, 102]
tests["Linked models"] = [80, 81]
learners = labels("src/ml.rs", "METHODS")


methods[9] = "Poisson regression"
methods += learners + [
    "Gerstman normalization",
    "Nearey 1",
    "Nearey 2",
    "Watt and Fabricius normalization",
    "Negative binomial regression",
    "Zero-inflated Poisson regression",
    "Zero-inflated negative binomial regression",
    "Hurdle Poisson regression",
    "Hurdle negative binomial regression",
]
tests["Machine learning"] = list(range(82, 99))
tests["Regression"][5:5] = range(103, 108)


def check(items, sections):
    assert sorted(sum(sections.values(), [])) == list(range(len(items)))


check(kinds, families)
check(layers, layer_families)
check(methods, tests)
assert len(kinds) == len(helptext) == 117 and len(methods) == 108 and len(learners) == 17


def slug(s):
    return re.sub("[^a-z0-9]+", "-", s.lower().replace("²", "2")).strip("-")


def section_of(i, sections):
    return next(k for k, v in sections.items() if i in v)
