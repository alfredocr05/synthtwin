"""Which measuring programs make a twin, read off their source (plan P4-D621).

The ledger's key `twin` says which twin an entry judges: the one a person
gets, drawn from the private record, or the twin of the description alone.
For as long as nothing asked, every entry judged the second and no line of
the project said so. `kpi_rules.integrity_problems` therefore requires the
key of every entry whose program makes a twin, and this module says which
programs do.

WHAT COUNTS AS MAKING ONE: a call of the library's generator
(`generation.generate`, `generate_held`, `generate_inside`), or a command
whose first word is `generate` or `twin` (`["generate", ...]` handed to
`cli.main`); the word `generate` handed first to a helper counts too.

WHAT A PROGRAM REACHES. Nearly every driver imports, somewhere down the line,
a module that CAN make a twin, so an import says nothing. What is followed is
each name the driver's own code uses: a function, class or constant of its own
file or of a helper module (`tests/`, `tools/measurements/`), then the names
THAT one uses, and so on. A module handed back by a function of the driver
(`M = _battery()`, then `M.measure(...)`) and one loaded from its path
(`importlib.util.spec_from_file_location`) are followed too.

WHAT IT DOES NOT SEE: a function looked up by a name made at run time
(`getattr(module, name)`; `kpi_moved_cases.py` takes its cases so). The run
itself sees those: a driver counts the twins it makes, and an entry without
the key whose run made one is red there (`kpi_rules.twin_problem`).

A TWIN MADE BY THE LIBRARY reads no private record, so it is never the twin a
person gets. `library_twins` names each one a driver reaches, save those that
stand in a block of `kpi_rules.set_apart`, where the driver says what the
comparison is for (plan P4-D620).

Reads source files, imports none of them; standard library only.
"""

from __future__ import annotations

import ast
import collections
import functools
import pathlib
from collections.abc import Iterable, Iterator

MAKERS = ("generate", "generate_held", "generate_inside")
COMMANDS = ("generate", "twin")
# A call that takes the word for something else than a command to run.
_NOT_A_RUN = ("get", "pop", "index", "count", "startswith", "endswith", "append", "add", "add_argument", "add_parser",
              "getattr", "setattr", "print", "replace", "split", "join")


class _Module:
    """One source file: what its names stand for, and the statement that defines each of its own top-level names."""

    def __init__(self, path: pathlib.Path) -> None:
        self.path = path
        self.tree = ast.parse(path.read_text(encoding="utf-8"))
        self.modules: "dict[str, str]" = {}
        self.taken: "dict[str, tuple[str, str]]" = {}
        self.generators: "set[str]" = set()
        self.makers: "set[str]" = set()
        self.defined: "dict[str, list[ast.AST]]" = collections.defaultdict(list)
        self.loaded = [node.value[:-3] for node in ast.walk(self.tree)
                       if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.endswith(".py")
                       and "/" not in node.value]
        for node in ast.walk(self.tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.modules[alias.asname or alias.name.split(".")[0]] = alias.name
            elif isinstance(node, ast.ImportFrom) and node.module:
                for alias in node.names:
                    here = alias.asname or alias.name
                    if node.module == "synthtwin" and alias.name == "generation":
                        self.generators.add(here)
                    elif node.module == "synthtwin.generation" and alias.name in MAKERS:
                        self.makers.add(here)
                    else:
                        self.taken[here] = (node.module, alias.name)
        for node in self.tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                self.defined[node.name].append(node)
            elif isinstance(node, (ast.Assign, ast.AnnAssign)):
                for target in node.targets if isinstance(node, ast.Assign) else [node.target]:
                    for named in ast.walk(target):
                        if isinstance(named, ast.Name):
                            self.defined[named.id].append(node)

        # `M = _battery()`: the names that stand for a module a function of this file handed back.
        self.received = {target.id: handed for node in ast.walk(self.tree) if isinstance(node, ast.Assign)
                         for target in node.targets if isinstance(target, ast.Name)
                         for handed in [self.handed_back(node.value)] if handed}

    def handed_back(self, called: object) -> "list[str]":
        """The helper modules the function of this file that ``called`` calls imports and hands back."""
        found: "list[str]" = []
        if not (isinstance(called, ast.Call) and isinstance(called.func, ast.Name)):
            return found
        for body in self.defined.get(called.func.id, []):
            given = {node.value.id for node in ast.walk(body) if isinstance(node, ast.Return) and isinstance(node.value, ast.Name)}
            found += [alias.name for node in ast.walk(body) if isinstance(node, ast.Import) for alias in node.names
                      if (alias.asname or alias.name) in given]
        return found


def _said_first(word: object) -> bool:
    return isinstance(word, ast.Constant) and word.value in COMMANDS


def _by_the_library(module: _Module, node: ast.AST) -> str:
    """The library's function that makes a twin, where ``node`` names one of them; '' where it does not."""
    if isinstance(node, ast.Attribute) and node.attr in MAKERS:
        owner = node.value
        if isinstance(owner, ast.Name) and (owner.id in module.generators or module.modules.get(owner.id) == "synthtwin.generation"):
            return f"generation.{node.attr}"
        if isinstance(owner, ast.Attribute) and owner.attr == "generation":
            return f"generation.{node.attr}"
    elif isinstance(node, ast.Name) and node.id in module.makers:
        return f"generation.{node.id}"
    return ""


def _makes(module: _Module, body: ast.AST) -> str:
    """The first thing in ``body`` that makes a twin, '' where nothing does."""
    for node in ast.walk(body):
        made = _by_the_library(module, node)
        if made:
            return made
        if isinstance(node, ast.List) and node.elts and _said_first(node.elts[0]):
            return f"the command {node.elts[0].value!r}"  # type: ignore[attr-defined]
        elif isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant) and node.args[0].value == "generate":
            called = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")
            if called not in _NOT_A_RUN:
                return f"the command 'generate' through {called}"
    return ""


class _Sources:
    """The modules of the folders followed, each read once."""

    def __init__(self, folders: "tuple[pathlib.Path, ...]") -> None:
        self.folders = folders
        self.read: "dict[str, _Module | None]" = {}

    def module(self, name: str) -> "_Module | None":
        name = name.split(".")[-1]
        if name not in self.read:
            places = [folder / f"{name}.py" for folder in self.folders]
            found = next((place for place in places if place.is_file()), None)
            self.read[name] = _Module(found) if found is not None and name != "conftest" else None
        return self.read[name]

    def used(self, module: _Module, nodes: "Iterable[ast.AST]") -> "list[tuple[_Module, str]]":
        """The top-level names of this file and of the helper modules that ``nodes`` name."""
        found: "list[tuple[_Module, str]]" = []
        for node in nodes:
            owners: "list[str]" = []
            if isinstance(node, ast.Name):
                if node.id in module.defined:
                    found.append((module, node.id))
                elif node.id in module.taken:
                    other = self.module(module.taken[node.id][0])
                    if other is not None:
                        found.append((other, module.taken[node.id][1]))
                continue
            if not isinstance(node, ast.Attribute):
                continue
            if isinstance(node.value, ast.Name):
                name = node.value.id
                owners = [module.modules[name]] if name in module.modules else module.received.get(name, [])
                if not owners and any(_loads_a_module(one) for one in module.defined.get(name, [])):
                    owners = module.loaded
            else:
                owners = module.handed_back(node.value)
            for owner in owners:
                other = self.module(owner)
                if other is not None and node.attr in other.defined:
                    found.append((other, node.attr))
        return found


def _loads_a_module(node: ast.AST) -> bool:
    """Whether an assignment takes its value from `importlib.util.module_from_spec`."""
    return any(isinstance(part, ast.Attribute) and part.attr == "module_from_spec" for part in ast.walk(node))


def how_it_makes_a_twin(script: pathlib.Path, sources: _Sources) -> str:
    """How the driver ``script`` makes a twin -- the function that does, and by what -- or '' where nothing it reaches does."""
    module = sources.module(script.stem)
    if module is None:
        return ""
    todo: "collections.deque[tuple[_Module, str, ast.AST]]" = collections.deque([(module, "", module.tree)])
    seen: "set[tuple[str, str]]" = set()
    while todo:
        here, name, body = todo.popleft()
        made = _makes(here, body)
        if made:
            return f"{here.path.name}{'::' + name if name else ''}, {made}"
        for other, used in sources.used(here, ast.walk(body)):
            if (other.path.name, used) not in seen:
                seen.add((other.path.name, used))
                todo.extend((other, used, one) for one in other.defined[used])
    return ""


def _not_set_apart(body: ast.AST) -> "Iterator[ast.AST]":
    """Every part of ``body`` but the blocks `with ...set_apart(...)` holds."""
    left = [body]
    while left:
        node = left.pop()
        yield node
        parts: "Iterable[ast.AST]" = ast.iter_child_nodes(node)
        if isinstance(node, ast.With) and any(
            isinstance(part, ast.Call) and getattr(part.func, "attr", getattr(part.func, "id", "")) == "set_apart"
            for item in node.items for part in ast.walk(item.context_expr)
        ):
            parts = node.items
        left.extend(parts)


def library_twins(root: pathlib.Path, scripts: "Iterable[str]") -> "dict[str, set[str]]":
    """Each function that makes a twin by the library outside every `kpi_rules.set_apart` block, with the drivers among
    ``scripts`` (their paths from ``root``) that reach it.

    Followed as `how_it_makes_a_twin` follows a driver, but past the first
    twin and never into a block set apart: what such a block calls is set
    apart with it. Named `file.py::function`, or by the file alone for what a
    driver does outside its functions.
    """
    sources = _Sources((root / "tests", root / "tools" / "measurements"))
    found: "dict[str, set[str]]" = collections.defaultdict(set)
    for script in sorted(scripts):
        module = sources.module(pathlib.Path(script).stem)
        if module is None:
            continue
        todo: "collections.deque[tuple[_Module, str, ast.AST]]" = collections.deque(
            (module, "", part) for part in module.tree.body
            if not isinstance(part, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)))
        seen: "set[tuple[str, str]]" = set()
        while todo:
            here, name, body = todo.popleft()
            parts = list(_not_set_apart(body))
            if any(_by_the_library(here, part) for part in parts):
                found[f"{here.path.name}{'::' + name if name else ''}"].add(script)
            for other, used in sources.used(here, parts):
                if (other.path.name, used) not in seen:
                    seen.add((other.path.name, used))
                    todo.extend((other, used, one) for one in other.defined[used])
    return dict(found)


@functools.lru_cache(maxsize=4)
def twin_makers(root: pathlib.Path) -> "dict[str, str]":
    """Each driver of ``root``/tools/measurements that makes a twin, by its path from ``root``, with how it does."""
    folder = root / "tools" / "measurements"
    sources = _Sources((root / "tests", folder))
    found = {script.relative_to(root).as_posix(): how_it_makes_a_twin(script, sources) for script in sorted(folder.glob("*.py"))}
    return {script: how for script, how in found.items() if how}
