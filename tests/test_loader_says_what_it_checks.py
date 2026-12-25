"""What a refusal says is what the loader does (plan P4-D690).

Four small defects of 0.1.0, each found by reading the code beside the
contract:

- two rules a refusal names, ``U5`` and ``C5-K2``, stood in no list of
  rules, so a description breaking one of them ended in an internal
  error instead of a sentence. Every rule named anywhere in the loader is
  looked for in the list here, so the next one cannot be forgotten;
- the refusal of a written form listed marks the program does not know;
- the refusal of a filled entry between columns said that all eight
  entries must be empty, when two of them may hold something;
- a description of a Parquet file could name, as the table's index, any
  text at all, and the twin carried that text.
"""

import ast
import pathlib

import pytest

from synthtwin import contract, errors, native, parsing

_LOADER = pathlib.Path(contract.__file__)


def _rule_places(tree: ast.Module) -> "dict[str, int]":
    """The loader's own functions that are told a rule's name, and which argument it is."""
    places: "dict[str, int]" = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            names = [argument.arg for argument in node.args.args]
            if "rule" in names:
                places[node.name] = names.index("rule")
    return places


def _rules_named(source: str) -> "dict[str, int]":
    """Every rule's name written out in a call to one of those functions, with its line."""
    tree = ast.parse(source)
    places = _rule_places(tree)
    named: "dict[str, int]" = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Name) or node.func.id not in places:
            continue
        at = places[node.func.id]
        given = node.args[at] if len(node.args) > at else None
        for keyword in node.keywords:
            if keyword.arg == "rule":
                given = keyword.value
        if isinstance(given, ast.Constant) and isinstance(given.value, str) and given.value not in named:
            named[given.value] = node.lineno
    return named


def test_every_rule_a_refusal_names_stands_in_the_list_of_rules() -> None:
    """A rule named in a refusal and missing from the list would end in an internal error."""
    named = _rules_named(_LOADER.read_text(encoding="utf-8"))
    # The sweep reads something: the loader names some hundred rules.
    assert len(named) > 100
    missing = {rule: line for rule, line in sorted(named.items()) if rule not in contract.INVARIANTS}
    assert not missing, f"rules a refusal names and the list lacks, with their line: {missing}"


def test_the_sweep_finds_a_rule_that_is_not_in_the_list() -> None:
    """The sweep itself is red on a loader that names a rule nobody wrote down."""
    named = _rules_named('def _broken(rule, where):\n    pass\n\n\ndef load():\n    raise _broken("ZZ9", "")\n')
    assert named == {"ZZ9": 6}
    assert "ZZ9" not in contract.INVARIANTS


def test_days_out_of_order_are_refused_in_words() -> None:
    """The days a description says were declared stand in order, each once; else a sentence, never an internal error."""
    near, far = parsing.calendar_placeholders()
    assert contract._built_in_dates([near, far], "declared_missing_values", "in the settings") == (near, far)
    for days in ([far, near], [near, near]):
        with pytest.raises(errors.ProfileError) as refused:
            contract._built_in_dates(days, "declared_missing_values", "in the settings")
        assert "out of order" in f"{refused.value}" and "C5-K2" in f"{refused.value}"


def test_a_written_form_is_refused_with_the_marks_the_program_knows() -> None:
    """The refusal of a form that is none lists exactly the marks a form may hold."""
    said = contract.SHAPE_FORM_SAID
    listed = said[said.index("only the marks ") + len("only the marks ") : said.index(" -- carrying")]
    assert sorted(listed.split(" ")) == sorted(parsing.SHAPE_MARKS)


def test_a_filled_entry_between_columns_is_refused_without_a_wrong_count() -> None:
    """Two of the eight entries may hold something, so the refusal of another one does not say that all are empty."""
    said = errors.profile_relationships_carried("temporal")
    assert "'temporal'" in said and "newer synthtwin" in said
    assert "eight" not in said


def test_an_index_name_that_is_no_column_is_refused() -> None:
    """The names a Parquet table's index carries are names of its columns, or the description is refused."""
    form = native.NativeForm(
        system=native.FORMAT_PARQUET,
        version=1,
        columns=(native.NativeColumn(storage=native.STORE_INT64, written_as=native.WRITTEN_WHOLE),) * 2,
        index=native.NativeIndex(columns=("visit",), start=None, step=None),
    )
    assert native.index_problem(form, ("visit", "age")) == ""
    said = native.index_problem(form, ("age", "sbp"))
    assert "index" in said and "visit" not in said
