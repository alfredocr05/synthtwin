"""No list in the product is grown by copying it.

WHAT THIS PINS, AND WHY IT IS STATIC RATHER THAN TIMED. Both commands
were quadratic in the number of rows, and the cause was one idiom:
`x = x + [item]` rebuilds the whole list on every pass, so a loop over
rows copies a triangular number of elements. It stood in 661 places
plus 8 more where the target was a container slot rather than a plain
name, and neither the suite nor any guard noticed for the life of the
project. The accepted form is `x += [item]`, which is amortised
constant and which the offline scanner permits; `list.append` is
refused by that scanner, which is why the quadratic form was what the
rules left standing.

THE FIRST VERSION OF THIS GUARD WAS TIMED, AND REVIEW REJECTED IT. A
wall-clock ratio is not a gate: measured independently, restoring the
list defect alone gave a describing ratio of 2.506 and a generating
ratio of 2.155, both of which pass a threshold of three, so the guard
accepted a quadratic tree. In the other direction a single 0.6-second
pause during one sample made repaired code fail at 3.4. A ratio over
one sample each cannot cancel load that lands on only one of them.

So this counts the DEFECT rather than its symptom. It reads the source,
finds every assignment whose target and left operand name the same
storage and whose right operand is a list, and requires there to be
none. That is deterministic, costs milliseconds, names the file and
line, and cannot flake.

WHAT IT DELIBERATELY DOES NOT COVER. It sees this one idiom. A
quadratic written another way -- a rescan repeated once per item, which
is what `_shape_sizes` used to do -- is invisible to it, and that one
is pinned instead by `_merge_down`'s equivalence to `_merge_nearest`
over 4,200 randomised cases and by the frozen twin bytes. The two
defects this landing repaired are guarded by two different mechanisms
on purpose, because no single one caught both.
"""

import ast
import pathlib
import time

from synthtwin import dialect

PRODUCT = pathlib.Path(__file__).resolve().parent.parent / "src" / "synthtwin"


def _index(node: ast.expr) -> "tuple[str, ...] | None":
    """A subscript index, only where reading it twice is free of effect."""
    if isinstance(node, ast.Name):
        return ("name", node.id)
    if isinstance(node, ast.Constant):
        return ("const", repr(node.value))
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
        return ("attr", node.value.id, node.attr)
    return None


def _same_storage(left: ast.expr, right: ast.expr) -> bool:
    """Whether the two expressions name the same list, conservatively.

    A call, or a subscript whose index is itself computed, is never
    treated as the same storage: this guard reports what it is sure of.
    """
    if type(left) is not type(right):
        return False
    if isinstance(left, ast.Name) and isinstance(right, ast.Name):
        return left.id == right.id
    if isinstance(left, ast.Attribute) and isinstance(right, ast.Attribute):
        return left.attr == right.attr and _same_storage(left.value, right.value)
    if isinstance(left, ast.Subscript) and isinstance(right, ast.Subscript):
        here = _index(left.slice)
        there = _index(right.slice)
        return (
            here is not None
            and here == there
            and _same_storage(left.value, right.value)
        )
    return False


def _grown_from(value: ast.expr) -> "tuple[ast.expr, ...]":
    """What a sum starts from: its left operand, or either answer of a conditional one.

    `kept[key] = (kept[key] if key in kept else []) + [item]` copies the
    list as `kept[key] = kept[key] + [item]` does, and stood in six
    places this guard passed (the outside review of version 0.1.1, area
    F, item 11): one remark in 64,000 spellings copied 2.05 billion
    references.
    """
    return (value.body, value.orelse) if isinstance(value, ast.IfExp) else (value,)


def test_naming_a_header_of_repeated_names_is_not_quadratic() -> None:
    """A header repeating one name costs about the same per column.

    THE SECOND QUADRATIC, AND WHY IT IS TIMED WHERE THE FIRST IS NOT
    (review item CODEX-16; repair of landing 2b.10). The defect this
    file was written for is one idiom, which is why it can be counted in
    the source. This one is not an idiom at all: `named_columns`
    restarted its suffix search at `.1` for every repeat, so the work
    was triangular in the number of repeats, and nothing about the text
    of that loop distinguishes it from a sound one.

    WHAT THE FILE'S OWN DOCSTRING REJECTS IS A RATIO OVER TWO SAMPLES,
    and this is not one. A ratio flakes because load lands on one sample
    and not the other; an ABSOLUTE budget with three orders of magnitude
    of headroom does not. The repaired code names 8,000 repeated columns
    in 0.0024 s on the machine this was measured on and the quadratic
    version took 2.45 s, so a budget of one second fails the defect by
    2.4x and passes the repair by 400x. A workbook header may be 16,384
    columns wide, so this path is now reachable from a file.
    """
    header = tuple("x" for _ in range(8_000))
    start = time.perf_counter()
    named = dialect.named_columns(header)
    spent = time.perf_counter() - start
    # The names themselves, which is what the remembered suffix must not
    # change: the search resumes where it stopped rather than landing
    # somewhere else.
    assert named[0] == "x"
    assert named[1] == "x.1"
    assert named[7_999] == "x.7999"
    assert len(set(named)) == 8_000
    assert spent < 1.0, f"naming 8,000 repeated columns took {spent:.3f}s"


def test_no_product_source_grows_a_list_by_copying_it() -> None:
    """`x = x + [item]` appears nowhere in the product.

    Turns red the moment the idiom comes back, in any module, with a
    plain name or a container slot as its target, and a list written
    out or built by a comprehension as what it adds; also where the
    list stands in a conditional (`_grown_from`).
    """
    found: "list[str]" = []
    for source in sorted(PRODUCT.glob("*.py")):
        tree = ast.parse(source.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Assign) or len(node.targets) != 1:
                continue
            value = node.value
            if not isinstance(value, ast.BinOp):
                continue
            if not isinstance(value.op, ast.Add):
                continue
            # A LIST WRITTEN OUT OR BUILT BY A COMPREHENSION (review of
            # landing S1, item 3): `sizes = sizes + [rows for ...]` in
            # `generation._groups_of` copied every group size once per
            # key, 1,412,996,166 references for an identifier of
            # 1,998,990 rows, and this guard read only the first form.
            if not isinstance(value.right, (ast.List, ast.ListComp)):
                continue
            if not any(_same_storage(node.targets[0], left) for left in _grown_from(value.left)):
                continue
            found += [f"{source.name}:{node.lineno}"]
    assert not found, (
        "a list is grown by copying it, which makes the loop around it "
        "quadratic in the number of rows or cells:\n  "
        + "\n  ".join(found)
        + "\n\nWrite `x += [item]` instead. It is amortised constant and "
        "the offline scanner accepts it, where it refuses `list.append`. "
        "This exact idiom in 669 places is what made describing a "
        "200,000-row table take 390 seconds and building a twin of "
        "20,000 rows take 1,113 seconds."
    )


def test_no_product_source_grows_a_tuple_by_copying_it() -> None:
    """`x = x + (item,)` and `x += (item,)` appear nowhere in the product.

    THE SAME DEFECT IN A TUPLE (review of landing 3b.1, finding 10). The
    weekday certificate grew each class of days as
    `classes[key] = classes[key] + (day,)`, which copies everything the
    class held on every day: 100 dates of June 15 spread over 6,000
    years took 316 seconds to build their classes before a refusal the
    published numbers alone decide, and 2,000 years took 19. A tuple
    cannot grow in place, so the accepted form is a list grown with
    `x += [item]` and frozen once. `x += (item,)` is refused as well:
    on a tuple it is the same copy, and on a list it is the accepted
    form written in a way this guard cannot tell from the copy.
    """
    found: "list[str]" = []
    for source in sorted(PRODUCT.glob("*.py")):
        tree = ast.parse(source.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.AugAssign):
                if isinstance(node.op, ast.Add) and isinstance(node.value, ast.Tuple):
                    found += [f"{source.name}:{node.lineno}"]
                continue
            if not isinstance(node, ast.Assign) or len(node.targets) != 1:
                continue
            value = node.value
            if not isinstance(value, ast.BinOp) or not isinstance(value.op, ast.Add):
                continue
            if not isinstance(value.right, ast.Tuple):
                continue
            if not _same_storage(node.targets[0], value.left):
                continue
            found += [f"{source.name}:{node.lineno}"]
    assert not found, (
        "a tuple is grown by copying it, which makes the loop around it "
        "quadratic in what it holds:\n  " + "\n  ".join(found)
        + "\n\nGrow a list with `x += [item]` and freeze it once with "
        "`tuple(x)`."
    )
