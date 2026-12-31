"""Gate file of plan P4-D772 (version 0.1.1): the last check reads one cell in step with its length.

THE FAULT, found by a reading before the fifth outside one. Four readers of a cell made what they gathered again at each word
(`closed = closed[:-1] + [","]`, `kept = kept + " " + word`): a cell twice as long took four times the reading, three seconds
for one of forty thousand words.

WHAT IT HOLDS, by counts and not by the clock:
* no loop of the module makes a growing list, set or text again, but where it can hold a few only, each named here with why
  (`test_no_quadratic_list_growth.py` reads every module for one of these forms, `x = x + [item]`);
* the readers say of every text what they said before.
WHAT IT DOES NOT: `_next_place`, which cuts the rest of a text of pairs of coordinates out at each pair, is as it was.
Every text is invented here, at run time.
"""

from __future__ import annotations

import ast
import collections
import inspect
import random
import typing

import pytest

from synthtwin import taxonomy, twin_checks

# ...the loops that grow no longer than the number beside them, whatever the cell or the table holds.
FEW = {
    "_stretches": "ELEMENT_WORDS_MOST words", "_given_first": "ELEMENT_WORDS_MOST words", "_names_from": "ELEMENT_WORDS_MOST words",
    "_old_ages_in": "the six words around a number", "_pairs_near": "WORDS_NEAR words", "_check_identifiers": "the names of columns",
    "things_said": "the names of columns", "report_lines": "the kinds of columns and the five checks",
}


def _made_again(assign: ast.Assign) -> bool:
    """Whether an assignment copies what it grows: `x = x[:-1] + [y]`, `x = x + [y]`, `x = x + " " + y`, `x = [y] + x`,
    `x = [*x, y]`, `x = x | {y}`. A text with one thing behind it, `x = x + y`, the interpreter writes in its place."""
    if len(assign.targets) != 1 or not isinstance(assign.targets[0], ast.Name):
        return False
    name = assign.targets[0].id

    def itself(node: ast.expr) -> bool:
        if isinstance(node, ast.Subscript):
            return isinstance(node.slice, ast.Slice) and itself(node.value)
        return isinstance(node, ast.Name) and node.id == name

    def parts(node: ast.expr) -> "list[ast.expr]":
        return parts(node.left) + parts(node.right) if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.BitOr)) else [node]

    def copies(node: ast.expr) -> bool:
        if isinstance(node, ast.IfExp):
            return copies(node.body) or copies(node.orelse)
        if isinstance(node, (ast.List, ast.Set, ast.Tuple)):
            return any(isinstance(each, ast.Starred) and itself(each.value) for each in node.elts)
        if isinstance(node, ast.Dict):
            return any(key is None and itself(value) for key, value in zip(node.keys, node.values))
        if not isinstance(node, ast.BinOp) or not isinstance(node.op, (ast.Add, ast.BitOr)):
            return False
        held = parts(node)
        if not any(itself(each) for each in held):
            return False
        gathers = any(isinstance(each, (ast.List, ast.Set, ast.Tuple, ast.Dict))
                      or (isinstance(each, ast.Subscript) and isinstance(each.slice, ast.Slice)) for each in held)
        writes = any(isinstance(each, ast.JoinedStr) or (isinstance(each, ast.Constant) and isinstance(each.value, str)) for each in held)
        return gathers or (writes and not itself(node.left))

    return copies(assign.value)


def _loops_that_copy(source: str) -> "collections.Counter[str]":
    """The functions of a module with such an assignment inside a loop, and how many each has."""
    found: "collections.Counter[str]" = collections.Counter()
    for function in ast.walk(ast.parse(source)):
        if isinstance(function, ast.FunctionDef):
            lines = {each.lineno for loop in ast.walk(function) if isinstance(loop, (ast.For, ast.While))
                     for each in ast.walk(loop) if isinstance(each, ast.Assign) and _made_again(each)}
            if lines:
                found[function.name] += len(lines)
    return found


def test_no_loop_makes_what_it_grows_again() -> None:
    """MUTANTS: each of the four readers as it was."""
    found = _loops_that_copy(inspect.getsource(twin_checks))
    assert set(found) <= set(FEW), sorted(set(found) - set(FEW))


@pytest.mark.parametrize("line", [
    'kept = kept[:-1] + [","]', 'kept = kept[:-1] + [","] if kept else kept', "kept = kept + [word]", "kept = [word] + kept",
    'kept = kept + " " + word', 'kept = word if not kept else kept + " " + word', "kept = [*kept, word]", "kept = kept | {word}",
    "kept = {**kept, word: 1}", 'kept = " " + word + kept',
])
def test_the_look_finds_each_way_of_making_it_again(line: str) -> None:
    body = f"def reader(text, kept):\n    for word in text.split():\n        {line}\n    return kept\n"
    assert _loops_that_copy(body)["reader"] == 1
    assert not _loops_that_copy(body.replace("    for word in text.split():\n        ", "    word = text\n    ")), "once is no loop"


@pytest.mark.parametrize("line", ["kept += [word]", "kept = kept + word", "kept |= {word}", "at = at + 1", "at = at + kept[0]", "kept[-1] = word"])
def test_the_look_leaves_what_grows_in_its_place(line: str) -> None:
    assert not _loops_that_copy(f"def reader(text, kept, at):\n    for word in text.split():\n        {line}\n    return kept\n")


# -- what the four said before -----------------------------------------------------------------------------------------


def _dates_set_apart_before(text: str) -> "tuple[str, str, int] | None":
    left = apart = ""
    first: "int | None" = None
    for place, word in enumerate(text.split()):
        date = twin_checks._a_words_date(twin_checks._small_word(word))
        if date is None:
            left = left + " " + word
        else:
            first = date.day if first is None else first
            apart = apart + f" {place}:{date.day - first}:{date.second}"
    if first is None or taxonomy.identifier_words_form(left) == taxonomy.WORDS_MONTH_AND_DAY:
        return None
    return left, apart, first


def _without_name_marks_before(text: str) -> str:
    kept = ""
    for word in text.replace(",", " ").replace(".", " ").split():
        if twin_checks._small_word(word) not in taxonomy.NAME_TITLES:
            kept = word if not kept else kept + " " + word
    return kept


def _figured_words_before(text: str) -> int:
    words = [twin_checks._small_word(word) for word in text.split()]
    figured = [any("0" <= character <= "9" for character in word) for word in words]
    kept = ""
    for at in range(len(words)):
        if any(figured[max(at - 1, 0): at + 2]):
            kept = kept + " " + words[at]
    return twin_checks._digest("d" + kept)


PIECES = ("Dr.", "Mrs", "Talvo", "Brisk,", "drain", "placed", "03/14/2031", "3/4/2031,", "Mar 3", "left side.", "2", "x3", ",", ";", "|",
          "14 days", "Rd.", "D.C.", "-", "(", ")", "#4", "93171", "", "  ", "\n", "Sept", "2031-03-14", "'", "\u2014")


@pytest.mark.parametrize("seed", range(30))
def test_the_four_readers_say_what_they_said(seed: int) -> None:
    draw = random.Random(seed)
    pairs: "list[tuple[typing.Callable[[str], object], typing.Callable[[str], object]]]" = [
        (twin_checks._dates_set_apart, _dates_set_apart_before), (twin_checks._without_name_marks, _without_name_marks_before),
        (twin_checks._figured_words, _figured_words_before)]
    said = 0
    for _each in range(200):
        text = draw.choice((" ", "  ", "\t")).join(draw.choice(PIECES) for _piece in range(draw.randrange(14)))
        for now, before in pairs:
            assert now(text) == before(text), text
        said += twin_checks._dates_set_apart(text) is not None
    assert said > 20, "some of the texts hold a date"


def test_a_lone_comma_closes_the_word_before_it() -> None:
    small, closed, written = twin_checks._words_before(", Briarford , TX ; 93171 , , north")
    assert (small, closed) == (["briarford", "tx", "93171", "north"], [",", ",", ",", ""]) and written[2] == "93171"
    assert twin_checks._words_before(" , , ") == ([], [], [])
