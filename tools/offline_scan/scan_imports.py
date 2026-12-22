"""Offline static scanner for the synthtwin source tree (plan D6.2, D6.5).

What this tool does, in plain terms: synthtwin promises to run fully
offline -- no network, no launching of other programs, no native code,
and no code loaded dynamically while the program runs. This scanner
reads every Python file under a given source tree WITHOUT running it and
checks that the source text names only the enumerated APIs the Phase 0
plan allows. Anything else is reported, one line per problem, and the
scan fails.

SCOPE OF WHAT THIS SCANNER ESTABLISHES (plan D6 Amendment A3, ratified
with conditions by the Phase 0 closure review). This is a best-effort,
mutation-tested layer. It is NOT a proof that every call target in the
scanned source resolves to exactly one built-in implementation. A
reading-only analysis could in principle reject every construct it
cannot resolve; this one accepts a few of them on purpose, so the tool
stays usable on real code. The isinstance type gate under method calls
below is the clearest such case and says exactly what it does and does
not settle.

One residual is named here and repeated wherever this boundary is
described: code supplied BY THE CALLER -- an object or a callable
handed to synthtwin's public functions -- runs in the caller's own
process under the caller's own authority. This boundary governs what
synthtwin's own code initiates, not what a caller chooses to run
against themselves. It is the same residual family as the local-actor
and network-mount residuals already accepted in SECURITY.md.

WHAT THIS SCANNER DOES NOT DECIDE. Stating this precisely is part of
the layer, because four repairs in a row closed a demonstrated example
and left the class open one construct over. The list is short on
purpose: everything else this audit cannot reason about is REFUSED
rather than admitted (the refused forms are enumerated further down --
`global`, `nonlocal`, PEP 695 type parameters, `type X = ...`, a
comprehension target that is not a plain name, a scope whose origin set
does not settle, and a sibling module's name bound more than once).

  1. A caller's object, as above. Nothing in the source text settles
     what a value handed in from outside will do.
  2. READING an attribute of a value this audit cannot trace --
     `thing.field`, and any chain built on one -- is accepted. Python
     runs the object's own property or __getattr__ on such a read, so
     for a caller-supplied object this is case 1 arriving without a
     call in sight. What IS governed is the narrower set the policy
     below enumerates: method CALLS on untraced values are refused
     outright, and attributes of the restricted libraries are reduced
     to an enumerated list. A general rule for attribute reads would
     refuse ordinary first-party code, so this one is left open and
     named here rather than claimed closed.
  3. The isinstance type gate raises confidence that a value is a
     string; it does not settle that it is a built-in str (see the
     note under method calls).
  4. What another actor in the same process does to synthtwin's own
     modules while it runs. The scanned tree may not perform such
     surgery -- writes to an imported module's attributes, sys.modules
     and sys.path are all refused -- but this is a source audit, not a
     run-time guard.

None of this is what holds the reader shut on its own. SECURITY.md
names three controls on that line, and the one that acts while the
program runs is the path-locality check every path passes immediately
before the reader is handed it -- validate_local_path, which refuses
URL forms lexically before any file is opened (plan
phase-1-profiler.md P1-D2.1). This scanner is ONE BEST-EFFORT LAYER
beside it, in the terms SECURITY.md already uses, and a clean scan
should be read as exactly that and no more.

Policy enforced (plan D6.2, a positive AST/name-binding policy;
Phase 1 additions E1-E5 in plan phase-1-profiler.md, P1-D10; Phase 2
additions E7-E9 in plan phase-2-generator.md, P2-D13; the December
libraries, their zones and their argument rules in plan
phase-4-columns.md, P4-D409 and lane DEP-1's P4-D410):

* Allowed modules for src/: argparse, csv, dataclasses, json, math,
  pathlib, typing, sys (but sys.modules and sys.path may never be read
  or written); from os only the enumerated os.path helpers, os.fspath,
  os.getcwd, os.lstat, os.isatty, os.sysconf and os.cpu_count (both in
  synthtwin.computer alone, P4-D466), and read-only os.environ;
  from
  importlib.metadata only the version() function; the runtime
  dependency pandas, reduced to read_csv and the one set_option call
  reading.read_table makes; from numpy, `import numpy.random` and the
  single name numpy.random.default_rng (extension E7) -- no other numpy
  module and no other numpy attribute is reachable, by import or by
  attribute step -- save, in the audited array helper synthtwin.arrays
  alone, `import numpy` and the ten array names plan P4-D466 enumerates
  (frombuffer, zeros, argsort, bincount, cumsum, where, flatnonzero,
  concatenate, min and max, each audited below); from pyarrow, the module pyarrow.csv and its reader
  with three option classes; from scipy, scipy.optimize's milp with
  Bounds and LinearConstraint, and scipy.linalg's cho_factor and
  cho_solve; and numba.njit in the one polish-kernel module (P4-D410,
  each audited below); and, in the chain's three modules alone (lane
  CHa, plan P4-D418), fractions.Fraction, hashlib.blake2b and
  secrets.token_bytes (the last in synthtwin.installation alone). Imports of the synthtwin package's own modules
  are allowed because those files are scanned too. Every other import
  is a violation.
* THE ZONES (plan P4-D409 parts 2 and 3, enforced by lane DEP-1, plan
  P4-D410). Every first-party module sits in one zone: G, generation
  (any byte of the twin); D, description and shared report (any
  published byte); P, private report and self-test; R, reading the
  person's file; W, writing the twin's. _MODULE_ZONES names the R, W
  and P modules and the polish kernel (G); the generation path is
  COMPUTED from the tree: every other module the generator, the
  description's loader or the twin's three writers reach by import,
  from any line, is zone G (_GENERATION_ROOTS), and so is every
  package's `__init__` above a reached module, which Python runs first;
  every other first-party module is D. The audited array helper is
  ENTERED as zone D (P4-D409 part 3 (c); P4-D466), and a per-function
  table (_ARRAY_FUNCTION_ZONES) says which of its functions a module of
  each zone may call: its whole-number functions zones D and G, its float
  functions and the draw's reader zone G alone, every other zone none;
  the module itself is no value outside the helper, so every call of it
  is written by its dotted path, where the table reads it.
  Every admitted library module carries the zones it may
  run in (_LIBRARY_ZONES; the standard library runs everywhere, and no
  library is admitted for W), a use outside them is a violation, a
  module of zone G or W may not even IMPORT a library not admitted for
  its zone (the writers are roots of the generation path: what they
  load, a generate run loads), no module of zone G or W imports a zone
  R module, and no module outside zone P imports a module inside it.
  The rule is what keeps library floats -- reductions whose
  order no build promises, solver tolerances, platform LAPACK -- away
  from every byte of the twin and of anything published.
* THE ARGUMENT RULES (P4-D409 part 3 (d); _ARGUMENT_RULES). An admitted
  call whose behaviour depends on a setting is held to the one audited
  form, read where the call is written: pandas.set_option sets
  mode.string_storage to python and nothing else; pyarrow.csv.read_csv
  takes a validated local path (it is fenced exactly as
  pandas.read_csv is), then read_options, parse_options and
  convert_options only, each a call of its option class written in
  place, read_options always, with ReadOptions(use_threads=False) by
  name; ParseOptions takes no invalid_row_handler and, as pyarrow
  26.0.0 does, no positional argument; scipy.optimize.milp
  takes options written as a dictionary holding 'disp': False,
  'mip_rel_gap': 0 and a 'node_limit' written as a whole number from 1
  to _HIGHS_NODE_LIMIT_MAX, never a 'time_limit' (a budget in seconds
  would let a slow computer decide otherwise than a fast one), and the
  result it returns is bound to a name and goes nowhere else -- no
  subscription, return, argument, container or loop -- until the
  adopting lane enters a member; numba.njit is only
  the decorator call njit(fastmath=False, parallel=False, cache=False)
  over a function written at the top level of the kernel module, and
  the compiled function it makes is CALLED and nothing else, in the
  kernel and in every module that imports it, the kernel module and
  its package are no bare values, the compiled function makes no
  function of its own (no lambda, def or class under it), and a
  dispatcher's attributes (_DISPATCHER_ATTRIBUTES) are refused on
  every object (numba's dispatcher carries its compiler settings,
  `targetoptions`, and the uncompiled body, `py_func`: one statement
  writing fast-math into the first compiled the kernel with fast-math,
  measured on numba 0.68.0); every API with an argument rule is the
  function of a call written in place and nothing else, so map(), a
  stored name or an argument never calls it with arguments no rule
  read; numpy's sort and argsort, wherever a later lane admits them, take
  kind='stable' (argsort is admitted in the audited array helper, P4-D466);
  the helper's ten numpy names are held to the forms P4-D466 audits, read
  where each call is written: frombuffer(buffer, dtype=LITERAL) and
  zeros(n, dtype=LITERAL), each dtype one of u1, <u2, <u4, <u8, <i8 and
  <f8, frombuffer never writing count or offset; argsort(a,
  kind="stable"); bincount(x) or bincount(x, minlength=n), never weights,
  as a keyword or as a second positional; cumsum, flatnonzero, min and
  max on the array alone; where with exactly three; concatenate of a
  tuple written in place; and on an array the helper made astype(LITERAL)
  by position and tolist() with nothing; os.sysconf takes one of
  SC_PHYS_PAGES and SC_PAGE_SIZE written as text, and os.cpu_count
  nothing; and n_jobs is refused on every call, as a keyword and
  as the text 'n_jobs' anywhere (a dictionary of keywords expanded
  into a call carries it as a key), because it is how a library starts
  process pools.
* THE AUDITED ARRAY HELPER AND ITS CLOSURE RULE (plan P4-D466, lane
  ARR-a; P4-D409 part 3 (c) and (e)). numpy's array names are admitted in
  synthtwin.arrays alone (_MODULE_SCOPED_ADMISSIONS), whose run-time checks
  make every operation exact or refuse it (one explicit dtype, int64 or
  float64; every whole-number bound proved in Python integers below 2 **
  63, below 2 ** 53 where a whole number meets a float; unique scatter
  indices; the plain-Python path, with the same bytes, otherwise). What
  those names make is ONE surface, _ARRAY_ORIGIN: an array, or a value
  taken out of one, answering to astype and tolist and to no attribute.
  NO NUMPY OBJECT LEAVES THE HELPER: every expression that may hold such
  an array is checked where it STANDS (_check_array_position), against an
  enumeration of the places it may stand -- bound to a local name of a
  function; an operand of + - * / & | ^, of a shift by a whole-number
  literal from 0 to 63 with the array on the left, of unary - or ~, or of
  one comparison of < <= > >= == !=; an argument of an admitted numpy
  name (a tuple of arrays written in place for concatenate); the receiver
  of astype or tolist; indexed (by a slice, an index array or a mask) or
  written through as `view[...] = value`; deleted -- and every other place
  is refused, so a return, a yield, a global, an attribute, a container
  member, a default, a closure capture, an exception's argument, an
  argument of any other call, a truth test, an f-string, `@`, `**`, `//`,
  `%`, an in-place operator, a loop or a comprehension over an array are
  each a violation whatever syntax carries them. tolist(), int(),
  float() and len() are an array's only exits. THE DRAW gets the same
  rule in every module that draws (a statement naming `integers`): the
  array the generator's integers method returns, or a word of it, may be
  bound to a local name, indexed, iterated, deleted, handed to int() or
  len(), or handed to synthtwin.arrays.hidden_sums -- the ONE first-party
  function a restricted library value may be handed, by position and
  first, whose FIRST POSITIONAL PARAMETER carries the draw's surface
  inside it whatever it is called, and which must be the helper's one
  binding of that name, a plain def at its top level, undecorated, with
  a positional parameter first (lane ARR-a's repair 2) -- and nothing
  else: no operator (so `@` and `**` on it no longer pass unseen), no
  other call, no container, no return. THE HELPER'S MODULE IS NO VALUE
  (lane ARR-a's repair 2): outside synthtwin.arrays the module, and the
  package above it, stand only at the head of a dotted path, so that the
  per-function zone table reads every call of the helper (a module
  handed on through typing.cast, a name, a container, an argument or a
  default would reach its float functions by no path the table reads).
* THE TWO WORKBOOK MODULES (plan P4-D77). Reading a spreadsheet
  workbook needs a zip reader and an XML parser, and admitting a
  workbook LIBRARY would put a third runtime dependency inside the
  offline guarantee. So `zipfile` and `xml.parsers.expat` are admitted
  for the standard library's own, reduced to the names the workbook
  reader needs and no others:

    zipfile.ZipFile      opens a package for READING and hands back
                         members as bytes, and -- since plan P4-D79 --
                         builds the twin's own package IN MEMORY. It
                         reaches no path either way: the reader never
                         extracts to one, so a member named `..`
                         reaches no filesystem, and the writer is
                         handed a bytes buffer and hands bytes back,
                         leaving the one write in `writing`. The
                         `extract`/`extractall` names -- the ones that
                         would reach a path -- are NOT admitted and
                         stay violations.
    zipfile.ZipInfo      one member's name and its fixed moment, which
                         is what makes the twin's package
                         deterministic: written without it, every
                         member would carry the clock and the same
                         description and seed would give different
                         bytes on every run. It names a member and
                         opens nothing.
    zipfile.ZIP_DEFLATED the compression constant, a plain integer.
    zipfile.BadZipFile   the two exceptions a damaged or oversized
    zipfile.LargeZipFile package raises, caught so the person gets a
                         sentence rather than a traceback.
    expat.ParserCreate   builds a parser. Its handler slots are the
                         whole reason an XML module is needed, and the
                         reader refuses a DOCTYPE in one of them, which
                         is what closes the entity-expansion and
                         external-entity families: no entity is ever
                         defined, so none can be external. expat
                         resolves no namespace and fetches nothing of
                         its own accord.
    expat.ExpatError     the exception malformed markup raises.

  Nothing else of either module is reachable. In particular
  `zipfile.Path` and `expat.ErrorString` are NOT admitted, and the
  mutation tests in `tests/test_offline_scan.py` prove that a
  neighbouring attribute of each module is still refused -- the check
  that keeps this admission an enumeration rather than a doorway.

  AND THE ADMISSION IS SCOPED TO THE MODULES IT WAS ARGUED FROM
  (_MODULE_SCOPED_ADMISSIONS). Both were admitted for one job each:
  zipfile so that `synthtwin.reading` can open the person's package
  and `synthtwin.writing` can put the twin's on disk, expat so that
  `synthtwin.workbook` can parse the markup those members hold. This
  table is package-wide, so admitting a name here admitted it for
  every module in src -- the GENERATOR could have named the zip API
  and scanned clean, which is exactly the surface the plan's own
  boundary rule exists to deny. Outside those modules each name is a
  violation with a message of its own, and a mutation test moves the
  use into another module to prove it.
* NO MODULE-LEVEL TRUST. Membership in an allowed module proves
  nothing about what an attribute can do, so every allowed module's
  usable attribute names are enumerated one by one in
  _ALLOWED_MODULE_ATTRS and any name outside its module's enumeration
  is a violation. In particular: sys is reduced to seven data
  attributes (platform, argv, exit, stdout, stderr, executable,
  version_info) -- sys.call_tracing invokes the function it is
  handed, and the trace, profile, audit-hook, and
  async-generator-hook installers register callables the interpreter
  later runs, so none of them are reachable. typing is reduced to the
  two names the src tree uses (Protocol and cast) --
  typing.get_type_hints compiles and evaluates string annotations,
  turning annotation text into running code, and ForwardRef and
  evaluate_forward_ref expose the same evaluation machinery, so every
  other typing attribute is a violation.
* Always forbidden, allowlist aside: __import__,
  importlib.import_module, exec, eval, compile, subprocess, os.system,
  os.exec*, os.spawn*, os.popen, os.fork, os.posix_spawn, ctypes, cffi,
  multiprocessing, llvmlite, joblib, and the reflection primitives
  getattr, setattr,
  delattr, hasattr, vars, globals, locals, and dir. Aliases are traced
  to their origin, so "g = getattr" followed by "g(...)" is caught.
* Every attribute chain that starts from an imported module must
  resolve, in the source text alone, to an exact enumerated API. A
  chain may take exactly ONE attribute step past a module (os.getcwd,
  os.path.join, json.loads, sys.platform,
  importlib.metadata.version); the only deeper forms accepted are the
  read-only os.environ methods (os.environ.get and friends). Anything
  deeper is rejected, and so is any step whose attribute names another
  module (os.path.os, pathlib.os, json.decoder) or starts with an
  underscore: an allowed module that re-exports another module never
  makes that other module's power allowed.
* The same one-step rule applies to the package's own modules, and
  first-party `from` imports are verified against what the named
  sibling module really defines. Every scanned synthtwin module is
  parsed and its top-level names are recorded: names bound by def,
  class, or a plain assignment are genuine and may be imported or
  referenced in one attribute step
  (synthtwin.paths.validate_local_path); names the module itself
  imported are NOT importable from it ("from synthtwin.paths import
  os" is rejected), because that would launder the sibling's own
  imports past this audit -- the object handed over is the real
  imported module, with all its power. A second attribute step
  (synthtwin.paths.name.attr), or a step whose attribute names a
  module (synthtwin.paths.os), is rejected as before. When the
  sibling's source is not part of the scanned tree, importing a name
  that matches a known module name is rejected for the same reason.
* Name binding is flow-insensitive on purpose and keeps an EXPLICIT
  unknown member. A name bound to a module (or any traced origin)
  ANYWHERE in a scope keeps that origin for the whole scope, no
  matter what else is assigned to it, even on branches that can never
  run. A name bound to anything this audit cannot trace (a function
  parameter, a computed value) carries the unknown member, and other
  origins joining the set NEVER discard it: rebinding adds
  possibilities, it never clears suspicion. The ONE sanctioned
  narrowing is the isinstance type gate described under method calls
  below: a leading "if not isinstance(name, str): raise ..." runs
  before anything else in its function and stops it cold unless the
  parameter is a str instance, so that parameter alone starts as a
  checked-string origin instead of unknown. That narrowing raises
  confidence in what the value is; it does not settle that the value
  is a built-in str (see the gate note under method calls).
* TWO QUESTIONS, TWO VIEWS OF THE SAME BINDINGS. "Must this be
  checked?" and "may this be trusted?" are not the same question and
  are no longer answered from the same set.
  - MUST THIS BE CHECKED reads the walk's own view, which fills up as
    the statements of a scope are read in the order they are written.
    Origins accumulate there and are never discarded, so a name that
    might still hold a dangerous module is still reported. This view
    never reaches ahead of the walk, because reporting a statement
    against a store written below it would call honest code a
    violation.
  - MAY THIS BE TRUSTED reads a second view that does not model
    position at all. For every name it holds the union of EVERY
    binding that name receives anywhere in the scope -- above the use,
    below it, inside a branch, inside a loop, inside a comprehension,
    inside a body that runs later -- and that union is complete before
    the first statement of the scope is checked. Trust is granted only
    when every one of those origins is independently the allowed API;
    one binding anywhere in the scope that is not the allowed API
    withdraws trust everywhere in it, and a construct that still
    cannot be reasoned about is refused.
    WHY POSITION IS NOT MODELLED HERE. Textual position does not
    decide run-time order. A loop repeats, so the last line of its
    body governs every iteration after the first. A function, a
    lambda, and a generator expression defer, so a line below them is
    in force before they run. A module can be re-entered. Three
    repairs in a row tried to say where each binding takes effect, and
    each was defeated by the construct next door -- the third by a
    rebinding written lower in the same loop body. So the trust side
    stops reasoning about position and takes the whole scope instead.
    It is deliberately stricter than Python: source that would in fact
    be safe at run time is refused. That is the chosen direction. A
    refusal is a message to a contributor; a trust granted from half a
    scope is a hole nobody sees.
    HOW THE TWO ARE KEPT APART, which is the part the fourth repair
    got wrong. It kept both stacks reachable at once and returned the
    union of their two answers, reasoning that a union can only add
    possibilities and so can only withdraw trust. It cannot: a name
    the position-blind stack does not bind AT ALL is a name the walk's
    stack then answers for by itself, and that answer is drawn from
    what the walk had reached. So the two are no longer reachable at
    once. `_open_trust_view` puts the position-blind stack in force
    and hands the walk's stack to its caller as a local value; for the
    duration of a trust question there is no attribute on the checker
    that leads back to it. Every grant -- provenance, the fenced
    reader's argument, a method-call receiver, a callback slot, which
    callback slots a callee even has, a decorator that hands the
    definition back, whether a bare call name is a built-in at all,
    whether a callee is first-party, an attribute of a restricted
    library object -- is asked through `_trust_origins`,
    `_trust_lookup`, `_trust_resolve` or `_resolve_exclusively`, and
    each of those opens that view first.
    THE SAME RULE ONE MODULE OVER. A name imported from a sibling in
    the scanned tree is trusted on the strength of that sibling's
    source, so the sibling's own bindings of it are unioned in the
    same way: a top-level name the sibling binds more than once, or
    binds through a form whose value cannot be read, or hands to a
    decorator that does not give it back, is refused on the importing
    side rather than read from its first binding
    (see _module_bindings).
* WHEN a piece of code runs still decides which bindings the CHECKING
  view shows it, so the audit follows Python's own order in the four
  places where that order matters. THE RULE IS THE CLASS, NOT THE
  LIST: every form whose body runs later than the text that carries it
  is postponed, and every form with a scope of its own is read in that
  scope. None of this is load-bearing for trust any more -- it decides
  which messages are raised and where, not what may be believed.
  - A def, an async def, a lambda, and a GENERATOR EXPRESSION BIND or
    build something where they stand; their bodies run later, after
    the surrounding scope has finished -- a generator expression's
    body not until something draws from it, which can be much later
    still. Each body is therefore read only once its whole
    surrounding scope has been walked AND that scope's bindings have
    been completed (the step below), so a store written BELOW it is
    already in the origin set when the body is read. Reading a body
    where it stands read the scope half-built, and a `Path` rebound
    three lines lower kept the trusted import origin it had above.
    A list, set, or dict comprehension carrying an `async for` runs
    later too and is postponed on the same rule; without one it is
    evaluated on the spot and read on the spot.
  - A COMPREHENSION of any of the four forms has a SCOPE OF ITS OWN,
    and its iteration variables live only inside it. So `[Path(v) for
    Path in items]` calls whatever `items` yields, not the imported
    `Path`: every target name starts as the unknown member inside the
    comprehension and shadows the surrounding name there. The binding
    does not leak out either, so the surrounding scope keeps the name
    it had. The FIRST iterable is the one part evaluated where the
    comprehension stands, so it is read in the surrounding scope. The
    one binding that deliberately escapes is a walrus: Python stores
    `:=` in the function or module around the comprehension, and so
    does this audit. A target that is not a plain name (`for
    obj.field in items`) writes into an object that outlives the
    comprehension at a moment this audit cannot place, and is
    refused.
  - A class body RUNS while the class is being built, one statement
    after another, and an unqualified name in it falls straight back
    to the module when the class-level store has not run yet (or ran
    on a branch that was not taken). A name looked up directly in a
    class body therefore carries the class-level origins UNIONED with
    the outer ones, never the class-level ones alone. (Inside a method
    the class scope is skipped entirely: Python resolves an
    unqualified name there to the module, never to the enclosing
    class.)
  - A DECORATOR is handed the definition under it and the decorated
    NAME then holds whatever the decorator hands back. Only the few
    enumerated in _DEFINITION_PRESERVING_DECORATORS give the
    definition itself back; after any other decorator the name also
    carries the unknown member, so calls through it are rejected.
  - The remaining lazily evaluated forms Python has are REFUSED
    rather than read, because their scopes are not modelled here: a
    `type X = ...` alias statement, whose right-hand side is
    evaluated on first use, and a PEP 695 type-parameter list (`def
    name[T](...)`, `class Name[T]:`), whose names are bound in a
    lazy scope wrapped around the definition and would otherwise
    stand in for an import through the whole body without any store
    being recorded. Neither appears in synthtwin source.
* Every form that BINDS a name contributes an origin, and WHICH forms
  those are is taken from Python's grammar rather than from a list of
  the ones that came up before. A binding form this audit did not
  record is a binding the trust rules never see, which is how an
  incomplete origin set turns into misplaced trust -- and three
  successive rounds of review each found one more form left out of a
  hand-written list. So the tables _BINDING_IDENTIFIER_FIELDS and
  _NON_BINDING_IDENTIFIER_FIELDS below cover every place the ast
  module's own node signatures put an identifier, split into the ones
  that bind a name and the ones that name an attribute, a module, or a
  parameter at a call site; each binding form says whether it is
  recorded or refused, and a test walks the running interpreter's ast
  module and fails on any identifier field missing from both tables.
  That covers the forms whose name is a plain string field rather than
  a Name node -- `except E as name`, `case name:`, `case [*name]`,
  `case {**name}` -- along with every Name in a store or delete
  context.
* WHEN those bindings enter each view is a rule of its own, and it is
  one step of the scope walker rather than something each form has to
  remember.
  - The TRUST view of a scope is built ON ENTRY, from the grammar
    above, before a single statement of that scope has been checked.
    It is built repeatedly until it stops growing, because a store
    reads the names around it and some of those are stored further
    down; origins accumulate, so repeating a pass can only add
    possibilities. A scope whose set has not settled by the last pass
    is refused outright rather than read.
  - The CHECKING view fills as the walk goes. The statements of a
    scope are checked first, in the order they are written, because
    that is the order they run in: a store two lines lower has not
    happened yet, and reporting an honest statement against it would
    be a defect of its own. That view's bindings are then COMPLETED
    from the grammar above, and only after that is any postponed body
    read -- a postponed body runs after the whole scope has finished,
    so it must see every name that scope binds. Leaving each form to
    record its store as the walk reached it was not enough: `:=`
    inside a generator expression binds in the scope AROUND it, but
    nothing in a generator expression runs until something draws from
    it, so that store was recorded only while the postponed body
    carrying it was itself being read -- after the function beside it
    had already been read against the name it rebinds.
* A call through a bare name is accepted only when EVERY possible
  origin of the name is a function or class defined in the scanned
  tree, an import traced to the allowlist, or one of a small fixed
  list of built-in constructors and helpers (str, len, print, ...).
  If any possible origin is unknown -- above all a function parameter
  used as a call target, even one that is rebound to an allowed API
  on some branch -- the call is rejected, because this audit cannot
  see what would run. Higher-order callback parameters are therefore
  banned in synthtwin source for Phase 0.
* Method calls (value.method(...)) are accepted in exactly two
  enumerated cases; every other method call target is rejected.
  There are NO method calls on untraced values.
  (a) On a value this audit reads as text. Three readings are
      accepted: the value is a literal constant (or a name bound only
      to literal constants); the value is a parameter whose function
      opens with the exact type gate
      "if not isinstance(name, str): raise ..." (or the equivalent
      positive branch "if isinstance(name, str): ... else:
      raise ...") before any other statement; or the value was
      PRODUCED under this audit's eyes from one of those (Phase 1
      extension E4): the result of an enumerated text-returning
      method called on an accepted text receiver, a slice or index
      of an accepted text value, the result of str(), repr(), or
      format(), or an f-string every one of whose interpolated
      values this audit already resolved -- INCLUDING the format
      specification after each colon, which is an expression in its
      own right: in f"{'x':{spec}}" the text that comes out is built
      from spec just as surely as from the value before the colon.
      Text
      spreads only from those origins; an untraced value never
      becomes text, so nothing is laundered into the accepted set.
      Methods whose result is NOT text (split returns a list, find
      returns a number, startswith returns a truth value) leave the
      result untraced, so no method call is accepted on it.
      WHAT THE GATE DOES, AND WHAT IT DOES NOT DO. The gate raises
      confidence that the value is a string, and that is what lets
      this scanner accept the enumerated string-method calls on it
      (the exact set the src tree calls, listed in _STR_METHODS
      below). The gate does NOT settle that the receiver is a
      built-in str: a str subclass passes isinstance and may
      override any of them, so the method body that runs can be
      the subclass's own -- and under E4 its return value is then
      treated as text as well. Such a call target is RESOLVED UNDER
      THE ENUMERATED POLICY, not shown to be exact. This is the
      best-effort scope ratified as D6 Amendment A3, and its
      residual is caller-supplied code, named at the top of this
      docstring; E4 carries that accepted reading one step
      further without widening the class of thing that can happen,
      because the only operations this policy permits on a text
      value are another enumerated data method or use as data.
      Any method name outside that enumeration, and any
      method call on a value with neither reading -- a bare
      parameter, a computed value, the result of a scanned call --
      is a violation. parameter.find() WITHOUT the gate is rejected,
      because at run time it would run whatever find method the
      caller's object defines, with no reading of it at all.
      EVERY argument of an accepted str-method call must still be a
      plain literal or a value this audit fully resolved as safe (an
      allowlisted API's result, a scanned function's result, a name
      bound only to literals, a gate-checked string): str.format
      invokes the formatting protocol of what it is handed, so
      unknowns and callables are rejected. The gate depends on the
      built-in names isinstance and str, so BINDING any accepted
      built-in call name to anything, anywhere in scanned source, is
      itself a violation -- a rebound built-in could make a checked
      call or a type gate mean something else.
  (b) A value returned by a call to an allowlisted API
      (parser = argparse.ArgumentParser(...)) is tracked as an
      api-instance, and method calls on it
      (parser.add_argument(...)) are accepted: the API that produced
      the value was itself checked against the allowlist. A value
      built by an operator expression with an api-instance operand
      (pathlib.Path(...) / name) is tracked the same way. The
      callable-accepting api-instance methods are enumerated in the
      slot table below (pathlib.Path.walk's on_error above all).
* A function or lambda passed as a call argument to any callee not
  defined in the scanned tree is rejected: outside code could keep
  the callable and run it at any time, in ways this audit cannot
  see. Handing a callable to a function defined in the scanned tree
  is fine, because every call site inside that function is scanned
  under the same rules. Targets put together while the program runs
  (double-underscore internals, lookups through the module table,
  subscripted call targets, star imports) are rejected as before.
* Callback SLOTS are checked by argument position. The allowlisted
  world is closed, so every allowed external API that can INVOKE one
  of its arguments is enumerated in this file with its exact
  callable-accepting slots (the full audit is below). A value placed
  in one of those slots must be a plain literal, a directly named
  accepted built-in (str, int, ...), or a directly named allowlisted
  API. Anything else -- above all a caller-supplied parameter, a
  computed value, or a first-party function or lambda -- is
  rejected, because the API would invoke it outside anything this
  audit can see. Data arguments outside these slots
  (json.loads(raw), parser.parse_args(argv)) stay accepted. Star and
  double-star expansion into an API that has callback slots is
  rejected too, because expansion hides which value lands in which
  slot.

Complete audit of the closed allowed surface. Every enumerated name
below was checked against its documented signature on every supported
interpreter (CPython 3.11 through 3.14); "data" means the API never
invokes that name's arguments. This list IS the audit record -- an
attribute absent from it is not allowed at all:

* argparse: ArgumentParser (formatter_class SLOT) and
  RawDescriptionHelpFormatter, which is the class named in that
  slot: argparse instantiates it and calls its formatting methods
  to lay out help text. Audited: it formats strings and performs
  no I/O, starts no process, and invokes nothing it is handed.
  ArgumentParser's api-instance
  methods: add_argument (action SLOT, type SLOT); add_subparsers
  (action SLOT, parser_class SLOT); register (object SLOT);
  parse_args, parse_known_args, set_defaults, add_argument_group,
  add_mutually_exclusive_group, print_help, format_help, error, and
  exit take data only (set_defaults stores values, it never calls
  them).
* dataclasses: dataclass decorates the scanned class under it -- no
  foreign callable slot; field (default_factory SLOT); asdict
  (dict_factory SLOT); astuple (tuple_factory SLOT); make_dataclass
  (bases SLOT, namespace SLOT, and decorator SLOT -- the decorator
  parameter is new in Python 3.14 and is called to build the class);
  fields, is_dataclass, replace, MISSING: data.
* json: load and loads (cls, object_hook, object_pairs_hook,
  parse_constant, parse_float, parse_int SLOTS); dump and dumps
  (cls, default SLOTS); JSONDecoder (the five hook SLOTS);
  JSONEncoder (default SLOT); JSONDecodeError: data (an exception
  type).
* pathlib: Path (constructor: data). The Path instance methods the
  src tree uses -- resolve, is_absolute, the / operator, and the
  parts attribute -- are data. Across 3.11-3.14 the ONLY Path
  instance method with a callable parameter is walk (on_error SLOT,
  added in 3.12); every other instance method (open, read_text,
  write_text, glob, rglob, iterdir, stat, lstat, mkdir, match,
  relative_to, ...) takes data only, so pathlib.Path.walk carries
  the one instance-method slot entry.
* typing: Protocol (a base class: data) and cast (returns its second
  argument unchanged: data). Nothing else -- see the typing note
  above.
* sys: platform, argv, exit, stdout, stderr, executable, version_info
  and byteorder (plan P4-D466: the text naming this computer's byte
  order, read by the audited array helper before it views the draw's
  words in place): data. Nothing else is allowed; the slot table keeps
  entries for settrace, setprofile, addaudithook, set_asyncgen_hooks,
  and call_tracing as a second layer even though the attribute
  enumeration already rejects them.
* os: fspath, getcwd, lstat, isatty, sysconf (plan P4-D397: it takes a
  configuration name and returns a number, opens nothing and runs
  nothing; since P4-D466 in synthtwin.computer alone and with the two
  memory names SC_PHYS_PAGES and SC_PAGE_SIZE alone), cpu_count (plan
  P4-D466, in synthtwin.computer alone, with no argument: it returns the
  number of logical processors or None, opens nothing, names no path,
  takes no callable and loads nothing; os.process_cpu_count, Python 3.13
  and later alone, and os.sched_getaffinity, Linux alone, are not
  admitted), and read-only os.environ: data. Every
  enumerated os.path helper (join, exists, isfile, dirname, ...) is
  a pure path-text or single-metadata function: data.
* importlib.metadata: version: data.
* csv (Phase 1 extension E3, extended by Phase 2 extension E9): reader
  (dialect SLOT -- a dialect class is instantiated by the library;
  every other parameter is a plain text or truth-value dialect
  setting); field_size_limit (reads and writes one integer of module
  state, used to raise and then restore the per-field cap); Error (an
  exception type); and writer (dialect SLOT in BOTH its positional and
  its keyword form -- the entry the shipped table carried for reader
  alone). None of the four performs I/O of its own: reader consumes an
  iterable of text lines the caller has already opened and yields
  lists of text, and writer formats rows and hands the text to the
  write method of the object it was constructed over.
  That last clause is why E9 enumerates three things beyond the name.
  THE OUTPUT HANDLE: csv.writer calls the write method of whatever it
  is handed, so it may be constructed only over a handle this audit
  watched being opened from a locally validated path
  (validate_local_path, then pathlib.Path, then .open(...) -- the
  transaction's own output target), never over a caller-supplied
  object, which would send the twin somewhere else entirely. THE
  METHODS on the value it returns are exactly writerow and writerows,
  and no attribute of it may be read at all. THE ROWS handed to those
  two methods must be sequences built under this audit's eyes -- a
  display of first-party values, a comprehension whose element is one,
  or a value this package's own code returned -- because the writer
  runs the iteration and text protocols of every row and every cell it
  is given.
  THE HANDLE WRITTEN A PIECE AT A TIME (plan P4-D415, lane SG): in
  synthtwin.writing alone, the output handle itself answers to write,
  with one positional argument, and close, with none, and to nothing
  else, no attribute either. Capability audit: the handle is the text
  file pathlib.Path.open returns on the transaction's own validated
  output target (the origin above, which nothing else can carry); its
  write encodes the text it is handed in the handle's own encoding and
  appends it to that one file, and refuses anything that is not text
  with TypeError, running no protocol of its argument; close flushes and
  closes that file. Neither opens another path, starts a program or
  reaches a network. The twin is written this way so that its text is
  never made whole: a table of 2,000,000 rows by 50 columns is about a
  gigabyte of text.
* zlib (plan P4-D415, lane SG), in the module synthtwin.twinstore
  ALONE (_MODULE_SCOPED_ADMISSIONS), zone G: compress and decompress.
  Capability audit: both are pure functions of the bytes they are
  handed (and compress of a level, a whole number): they read no file,
  open no stream, start no process and take no callable; compressobj,
  decompressobj and the checksums are not reachable. The held twin
  packs each block of a finished column's cells with compress and
  unpacks it with decompress before any cell is read. WHY IT CANNOT
  DECIDE A BYTE: DEFLATE is lossless -- decompress(compress(raw, level))
  is raw, byte for byte, for every raw, at every level and in every
  zlib version -- and what compress writes, which does differ between
  zlib versions, never leaves the process: it is held in memory and
  read back only through decompress. A twin byte therefore depends on
  the cells handed in and on nothing zlib chooses. The admission buys
  memory: the twin's text at 2,000,000 rows by 50 columns, about 0.9 GB
  as bytes, is held in about 0.3 GB.
* math (Phase 1 extension E2, revised at round 1): fsum, frexp,
  isfinite, ldexp, sqrt. Every one is a pure numeric function of
  numbers; none takes a callable, none performs I/O, and each is a
  correctly rounded IEEE-754 operation or an exact power-of-two
  manipulation. This enumeration replaced the numpy one: round 1 of the
  Phase 1 review showed that numpy's reductions made the published
  statistics depend on row order and on magnitude, so the profiler now
  computes them itself under the rules in taxonomy.py's docstring, and
  reaches no numpy reduction at all. That is still true: what E7 admits
  below is one random stream and nothing arithmetic, and what P4-D466
  admits in the one audited array helper is whole-number counting and
  arithmetic under proved bounds, stable sorts and elementwise float64
  + - * / -- no reduction of floats, no transcendental, no power. Nothing else from
  math is allowed -- prod and sumprod are reductions with their own
  ordering behaviour, and the trigonometric and special functions are
  not correctly rounded.
* pandas (Phase 1 extension E1): read_csv, and nothing else. Capability
  audit: read_csv opens its first argument, which may be a path, an
  open file, or a URL, so it IS network-capable. synthtwin never hands
  it a URL: every path reaching it has passed validate_local_path,
  which rejects URL schemes lexically before any filesystem call, and
  it is handed the resulting Path object rather than user text (plan
  phase-1-profiler.md, P1-D2.1 -- a fencing arrangement, not an
  inability, stated in exactly those terms in SECURITY.md). Its
  callable-accepting parameters are enumerated as SLOTS (converters,
  dtype, date_format, date_parser, on_bad_lines, skiprows, usecols,
  dialect, engine, storage_options), so no caller-supplied or computed
  callable can reach the library. Every parameter after the first is
  keyword-only in the supported pandas versions, so no positional slot
  can exist. Values returned by read_csv are api-instances under
  policy case (b).
* numpy (Phase 2 extension E7, with the object policy E8): the module
  numpy.random, and from it default_rng, and NOTHING else -- no
  numpy.array, no numpy.load, no other numpy submodule, and no
  numpy.random attribute but that one. Capability audit: default_rng
  builds one bit generator from a seed and performs no I/O, starts no
  process and loads no code; its arguments are a seed and (in newer
  versions) a keyword the src tree never writes. What it RETURNS is
  where the audit continues, because a library object is not covered
  by the enumeration that produced it (E8, and the three surfaces are
  described at _RESTRICTED_SURFACES below): the generator answers to
  exactly one method, integers, whose five argument slots must each
  hold a first-party value; the array integers returns answers to no
  method and no attribute at all; and a word taken out of that array,
  by index or by iteration, is still a library scalar carrying dump
  and tofile, so it keeps a surface of its own until int() turns it
  into a first-party Python whole number. spawn is not reachable: it
  is a method of the generator and the generator's method list holds
  one name.
* numpy's array names (plan P4-D466, lane ARR-a), in the module
  synthtwin.arrays ALONE (_MODULE_SCOPED_ADMISSIONS), zones D and G
  through its per-function table, one name at a time. Capability audit,
  the same for each: it COMPUTES ON THE ARRAYS IT IS HANDED, OPENS
  NOTHING, STARTS NOTHING, LOADS NOTHING -- no file, path, network,
  process, thread or callable, and no code compiled or loaded.
  frombuffer: an array viewing, in memory, the bytes of the buffer it is
  handed (a bytes or a bytearray checked at run time, or the draw array
  in its one reader), with one written dtype, never count or offset; it
  copies and reads nothing else (fromfile and memmap are not admitted).
  zeros: a new array of noughts of a written length and dtype.
  argsort, kind="stable": the order of a whole-number array's elements,
  one result whatever the algorithm. bincount without weights: how many
  times each whole number occurs, exact. cumsum: running whole-number
  sums, the bound proved first. where, three arguments: an elementwise
  choice. flatnonzero: the positions of nonzero elements. concatenate of
  a tuple: one array of the arrays handed in. min and max: the least and
  greatest whole number, for the bound checks, ended by int(). On an
  array the helper made, astype with one written dtype makes a converted
  copy, and tolist hands back plain Python values. Each of these numpy
  functions also asks an array-like it is handed for numpy's dispatch
  protocols (__array_function__, __array_ufunc__); the helper hands them
  only arrays it made from bytes and lists it checked, so the one code
  that can run there is a caller's own object converted from a list
  (residual 1 above). Not admitted, each a mutation case: sum, add and
  every ufunc's reduce, accumulate, at and reduceat, dot, matmul,
  einsum, mean, std, var, prod, exp, log, power, sqrt, sort, lexsort,
  unique, partition, load, save, fromfile, memmap, frompyfunc,
  vectorize, seterr, errstate, ctypeslib, lib, linalg and fft, and every
  other name and submodule.
* pandas.set_option (lane DEP-1, plan P4-D410), zone R. Capability
  audit: it stores one value in pandas' process-wide option registry
  and runs that option's own validator; it performs no I/O, starts no
  process and takes no callable. What an option does afterwards is the
  danger -- `compute.use_numba` turns on a code generator, others
  change readers' defaults -- so the argument rule fixes the one call
  reading.read_table makes: `mode.string_storage` set to `python`,
  both written as text. Its result (None) is a pandas value.
* pyarrow.csv (lane DEP-1, plans P4-D409 and P4-D410), zone R:
  read_csv, ReadOptions, ParseOptions, ConvertOptions, and NOTHING
  else of pyarrow -- no pyarrow.fs or pyarrow.flight, no dataset, no
  writer, no compute. Capability audit: read_csv opens its first
  argument, a path or a text pyarrow may resolve through a file
  system, so it IS fenced as pandas.read_csv is (the validated local
  path, _FENCED_APIS); it reads with a pool of threads unless
  ReadOptions(use_threads=False) is handed in, which the argument rule
  requires; its memory_pool is refused. The three option classes hold
  settings as data, save ParseOptions' invalid_row_handler, a callable
  pyarrow invokes for each row it cannot parse: a callback SLOT, and
  refused by the argument rule as well. What read_csv returns, a
  pyarrow table, answers to no method and no attribute until the
  adopting lane (SR-A) enters each one it reads with its own audit.
* pyarrow's table, its columns and their pieces (lane SR-A, plan
  P4-D414), zone R alone, as read_csv is: five names, each its own
  surface (_ARROW_TABLE_ORIGIN, _ARROW_COLUMN_ORIGIN,
  _ARROW_CHUNK_ORIGIN), every other name of them refused. Capability
  audit: the table's `num_rows` is a whole number and its
  `column(i)` hands over the i-th column it read, a chunked array --
  no I/O, no process, no callable; the column's `num_chunks` is a
  whole number and its `chunk(i)` hands over one piece, an array,
  likewise; the piece's `to_pylist()` copies its values into a plain
  Python list of text (strings_can_be_null=False in the reader's
  settings: no None), which leaves the library -- what it returns is
  a built-in list, read as any untraced value is. Not admitted, and
  refused by the surfaces: the table's and the arrays' writers and
  conversions (to_pandas, to_batches, to_numpy, cast), their buffers,
  schema and statistics, every compute kernel, and anything they
  carry. Zone R: the values are the person's file's text, compared
  with the survey's and handed to `column_values` as text; no float
  of the library is made or read.
* pyarrow.parquet (lane FORMATS, the owner's ruling of 2026-11-23 that
  synthtwin opens files from other systems), zone R, in
  synthtwin.nativereading alone: read_table and NOTHING else of it -- no
  writer, no dataset, no file system, no ParquetFile. Capability audit:
  read_table opens its first argument, a path or a text pyarrow may
  resolve through a file system, so it is fenced as pandas.read_csv is
  (the validated local path, _FENCED_APIS); it decodes with a pool of
  threads unless use_threads=False is handed in, which the argument rule
  requires written by name as the literal False, and every other setting
  is refused (a filesystem, a filter, a memory pool, a schema). What it
  returns is a table with the three surfaces of pyarrow.csv's, entered
  under their own origins (_PARQUET_TABLE_ORIGIN, _PARQUET_COLUMN_ORIGIN,
  _PARQUET_CHUNK_ORIGIN): `num_rows`, `num_columns` and `column(i)`;
  `num_chunks` and `chunk(i)`; `to_pylist()`, whose list leaves the
  library, and on a piece pyarrow read as a dictionary its `dictionary`,
  the piece's categories in the file's order, an array answering to the
  same `to_pylist()` (a categorical's categories, in pandas' order). A Parquet column chunk may name ANOTHER file (a ColumnChunk's
  file_path): the module reads the footer itself first, with the
  standard library, and refuses such a file before read_table is called.
* pyreadstat (lane FORMATS, the same ruling), zone R, in
  synthtwin.nativereading alone: read_dta, read_sav, read_sas7bdat and
  read_xport, and its two error classes, ReadstatError and
  PyreadstatError -- no writer, no read_file_multiprocessing (which
  starts processes), no read_file_in_chunks, no set_value_labels, no
  read_sas7bcat. Capability audit: each read opens the one path it is
  handed with ReadStat's C reader -- a local file, no URL form -- and is
  fenced as pandas.read_csv is all the same (_FENCED_APIS); it starts no
  thread and no process, takes no callable, and the argument rule holds
  it to the one audited form: the validated path by position and, by
  name, output_format="dict" (plain Python lists, no pandas frame),
  disable_datetime_conversion=True (each date as the number the file
  stores, so the date arithmetic is synthtwin's own, in whole numbers)
  and optionally user_missing written as a literal truth value; a
  second path (catalog_file), an encoding, a row window and every other
  setting are refused. What it returns, the data and the metadata
  together, is one surface of its own (_READSTAT_ORIGINS): the metadata
  attributes the reader reads, each a plain list, dictionary or text,
  and `copy()`, which hands back a plain built-in copy of a list or a
  dictionary -- the library's values leave it there, and the reader
  checks each copy is a list or a dictionary before it reads it.
* scipy.optimize (lane DEP-1, plans P4-D409 part 5 and P4-D410), zone D
  on the search side, and zone P: milp, Bounds, LinearConstraint.
  Capability audit: milp hands the arrays it is given to the HiGHS
  solver compiled into scipy and returns a result; it performs no file
  or network I/O, starts no process and takes no callable; it prints
  progress to the terminal unless options silence it and it stops on
  a clock if given time_limit, which the argument rule turns into
  'disp': False and a node budget. Bounds and LinearConstraint hold
  arrays as data. The result is a dictionary of arrays and answers to
  nothing -- no attribute, no key, and it is handed to nothing --
  until the adopting lane (MR, CHa) enters what it reads; what
  HiGHS exhibits is re-checked in Python integers (P4-D409 part 5).
* scipy.linalg (lane DEP-1, plan P4-D410), zone P only: cho_factor and
  cho_solve, LAPACK's Cholesky factorization and solve on arrays they
  are handed. No I/O, no process, no callable; platform floats, which
  is why zone P alone may use them (the self-test's fits, lane ST).
* numba (lane DEP-1, plan P4-D409 part 4 and P4-D410), zone G, in the
  module synthtwin.polish_kernel ALONE (_MODULE_SCOPED_ADMISSIONS):
  njit. Capability audit: njit compiles the decorated function to
  machine code through LLVM, in memory, when it is first called --
  which IS code generated at run time, and is admitted for this one
  audited module under the CI gate that proves its twin bytes equal to
  the plain-Python polish on every operating system and Python. The
  source it compiles is the body under it, read by this audit under
  every rule above; fastmath=False keeps every operation correctly
  rounded and in written order, parallel=False starts no thread,
  cache=False writes no file, and the argument rule requires all three
  written out. No other numba name -- prange, vectorize, cfunc,
  objmode, config, jit -- is reachable, and llvmlite is forbidden
  outright. numba's settings by environment variable are lane MPn's
  to close (P4-D409 part 4 (vi)).
* THE FLOAT POWERS (plan P4-D409 parts 2 and 3 (f); entered by lane
  DEP-2, plan P4-D416; _FLOAT_POWERS). No standard requires `pow` to
  round correctly, and the measuring Mac's does not: `x ** 0.5` differs
  from math.sqrt on 2,672 of 2,000,000 random doubles, `x ** 2` from
  `x * x` on 2,609 of 2,000,000, by one last bit each. So in every
  module of zones G, D, R and W, a `**` is a violation when a float
  literal stands in either operand (other than an exact power of two:
  the literal 2 or 2.0 raised to a whole-number literal, P4-D409 part
  3 (e)) or when a computed base is raised to a whole-number literal of
  2 or more -- on a float that is the platform's pow, where `x * x`
  rounds alike everywhere -- unless the site is entered in
  _FLOAT_POWERS by its module, its function and its text, with its
  audit. Today's eight are entered there as P4-D409's named exceptions
  and stated limit, each to be rewritten in operations every computer
  rounds alike (math.sqrt, `x * x`, repeated multiplication as
  validation._tail_pow does, a written constant), a method change
  under A-P4-59; one more site, an integer square, is entered as
  exact. The tests hold every entry to a site of the real source, so
  the table never outlives the code. What the syntax cannot show -- a power of a
  name that holds a float, raised to a name -- is AGENTS.md's check.
* fractions (lane CHa, plan P4-D418): Fraction, in the chain's
  modules alone (_MODULE_SCOPED_ADMISSIONS). Capability audit: a
  Fraction is a pair of Python integers and its arithmetic is exact
  integer arithmetic; it performs no I/O, starts no process, takes no
  callable and loads no code. The chain's score `u = X2 - df` and the
  draw's gaps are exact fractions because the contract (4.6b.3, 4.6b.4)
  fixes them so and plan P4-D409 part 2 names `fractions` as zone D's
  exact route. Its instances answer to every method under policy case
  (b): each is arithmetic on the pair. Lane GRa (plan P4-D449): the same,
  for the patient layer's modules (_PATIENT_MODULES), whose certificates
  plan P4-D409 places in the same zone.
* hashlib (lane CHa, plan P4-D418): blake2b, in the chain's modules
  alone. Capability audit: one keyed or unkeyed BLAKE2b digest of the
  bytes it is handed, computed in memory; no I/O, no process, no
  callable, no code loaded. The contract names it (4.6b.4: the draw's
  word, the key's fingerprint, the description digest; 4.6b.8: the row
  content hash and the sample key). Its hash object answers under
  policy case (b): update and digest, each on bytes in memory.
* secrets (lane CHa, plan P4-D418): token_bytes, in
  synthtwin.installation alone. Capability audit: reads the operating
  system's random source for the number of bytes asked; no network, no
  process, no callable, no code loaded. It makes the installation's
  32-byte private key once (4.6b.4) and nothing else.
* Accepted built-ins: sorted, min, and max (key SLOT); map and
  filter (the function argument SLOT); the two-argument form of iter
  (the callable argument SLOT); print (file SLOT -- print invokes
  the write method of whatever object sits there); every other
  accepted built-in takes data (numbers, text, iterables).
  WHAT "TAKES DATA" DOES AND DOES NOT MEAN, corrected here because the
  older wording claimed these never invoke an argument they are handed
  and that is not true of a single one of them. len runs the object's
  __len__; bool and every truth test run __bool__; iter, next and every
  for-loop and comprehension run __iter__ and __next__; int, float,
  str, repr and hash run __index__ or __int__, __float__, __str__,
  __repr__ and __hash__; format and every f-string run __format__;
  sorted and the comparisons run __lt__. An object handed to any of
  them therefore runs a method of its own. The narrower thing the
  audit does establish is what this list is for: each of these runs
  ONE named protocol method of its argument and returns a built-in
  value; none of them accepts a callable and calls it, and none
  reaches the network, starts a process, or loads code. Where the
  object at that position came from the caller, the method that runs
  is the caller's own, in the caller's own process -- residual 1 at
  the top of this docstring, and the reason the enumerated slots
  above, the restricted-object surfaces, and the first-party argument
  rules of E8 and E9 exist at all.

Adding a name to any enumeration above is a policy decision reviewed
against the threat model, not a routine code change.

Exit status: 0 clean; 1 one or more violations, each printed as
"file:line: explanation"; 2 the command line itself was wrong.

This tool uses only the Python standard library (ast, pathlib, sys,
argparse) and never imports or runs the code it checks -- nor any of
the libraries it admits.
"""

import argparse
import ast
import pathlib
import sys

_FIRST_PARTY_ROOT = "synthtwin"

# Every allowed module's usable attribute names, enumerated one by
# one: membership in an allowed module proves nothing about what an
# attribute can do, so there is no module-level trust anywhere. An
# attribute outside its module's enumeration is a violation. The
# module docstring carries the per-name audit (which of these accept
# callables, and where their slots are). Adding a name is a policy
# decision reviewed against the threat model, not a routine code
# change. (os and importlib.metadata are enumerated separately in
# _policy_for because their messages are more specific.)
# ADMISSIONS THAT ARE SCOPED TO THE MODULES THAT NEEDED THEM (repair of
# landing 2b.10). Two entries of the table below were admitted for one
# job each: reading a spreadsheet package and writing one. The table
# itself is package-wide, so admitting them for that job admitted them
# for every module in src -- the generator could have named the zip API
# and scanned clean. An admission argued from one module's need is
# enforced for that module: elsewhere the name is a violation, exactly
# as it was before the admission.
#
# `zipfile` belongs to the two modules that touch a file: `reading`
# opens the person's package, `writing` puts the twin's on disk.
# `xml.parsers.expat` belongs to `workbook`, which parses the markup
# those members hold and opens nothing.
#
# `numba` belongs to the ONE audited polish kernel (plan P4-D409 part 4,
# lane DEP-1's plan P4-D410): numba compiles that module's own source
# in memory, under the CI gate that proves it byte-identical to the
# plain-Python polish, and nowhere else. Lane MPn writes the module at
# this path; until it exists, numba is a violation everywhere.
_POLISH_KERNEL = "synthtwin.polish_kernel"

# The chain's modules (lane CHa, plan P4-D418): its rules over published
# facts (reached by the loader, so zone G), its producer (zone D) and
# the installation's key, ledger and lock (zone D).
_INSTALLATION = "synthtwin.installation"
_CHAIN_MODULES = (
    "synthtwin.chain",
    "synthtwin.chain_moments",
    # Lane RO (plan P4-D459): the order rules' inference, a chain module
    # by the same audit (its failing rows, bands and classes are exact).
    "synthtwin.chain_order",
    "synthtwin.chain_rules",
    _INSTALLATION,
)

# The patient layer's certificates and its loader read counts and grid codes
# as exact fractions too (lane GRa, plan P4-D449; contract 4.6c's setting).
_PATIENT_MODULES = (
    "synthtwin.chain_check",
    "synthtwin.patient_layer",
    "synthtwin.patient_rules",
    # ...and the patient layer's generator (lane GRb, plan P4-D465): the
    # top band's excess split and the derived columns' close read edges and
    # sums exactly, as the producer read them.
    "synthtwin.patient_walk",
    # ...and the counting process (lane GRb2-b, plan P4-D491 part b): its
    # rules read the start and stop readings exactly, its published edges are
    # rungs read exactly, and its person-time is an exact sum rounded.
    "synthtwin.patient_intervals",
    # ...and a patient's own trajectory (lane GRb2-c, plan P4-D491 part c):
    # its readings compare exactly, each published moment is rounded exactly
    # from its binary64 value to a decimal text, and the loader reads those
    # texts back exactly.
    "synthtwin.patient_trajectory",
)

# `zlib` belongs to the module that holds the twin's finished columns
# (plan P4-D415, lane SG): it packs each block of a column's cells and
# unpacks it before any cell is read, and nothing it writes leaves the
# process. Nowhere else may a module pack or unpack.
_TWIN_STORE = "synthtwin.twinstore"

# Lane ARR-a, 2026-11-05 (plan P4-D466): THE AUDITED ARRAY HELPER. numpy's
# array names belong to the ONE module plan P4-D409 part 3 (c) ratified
# and P4-D466 names for zone G: what it computes is checked at run time
# (one explicit dtype, every bound proved below 2 ** 63, unique scatter
# indices, the plain-Python path otherwise), no array it makes leaves it
# (the closure rule, _check_array_position), and nowhere else may a module
# name them. THE COMPUTER'S READER (P4-D466; LANE ARR RULINGS 1 (3)): the
# installed memory and the number of processors are read in one small
# module, and nowhere else.
_ARRAY_HELPER = "synthtwin.arrays"
_COMPUTER = "synthtwin.computer"
# Lane FORMATS: the one module that reads a Parquet, SAS, Stata or SPSS file.
_NATIVE_READER = "synthtwin.nativereading"

_MODULE_SCOPED_ADMISSIONS: "dict[str, frozenset[str]]" = {
    "zipfile": frozenset({"synthtwin.reading", "synthtwin.writing"}),
    "xml.parsers.expat": frozenset({"synthtwin.workbook"}),
    "numba": frozenset({_POLISH_KERNEL}),
    # Lane CHa (plan P4-D418): the chain's exact score and draw, its keyed
    # words and digests, and the installation's key, in their own modules.
    "fractions": frozenset(_CHAIN_MODULES) | frozenset(_PATIENT_MODULES),
    "hashlib": frozenset(_CHAIN_MODULES),
    "secrets": frozenset({_INSTALLATION}),
    "zlib": frozenset({_TWIN_STORE}),
    # Lane ARR-a, 2026-11-05 (plan P4-D466): the audited array helper.
    "numpy": frozenset({_ARRAY_HELPER}),
    # Lane FORMATS: the readers of files from other systems, in the one
    # module that reads such a file.
    "pyarrow.parquet": frozenset({_NATIVE_READER}),
    "pyreadstat": frozenset({_NATIVE_READER}),
}

# The need each scoped admission was argued from, in the words its
# violation message gives.
_SCOPED_ADMISSION_NEEDS: "dict[str, str]" = {
    "pyarrow.parquet": "reading a Parquet file's values (lane FORMATS)",
    "pyreadstat": "reading a SAS, Stata or SPSS file (lane FORMATS)",
    "zipfile": "reading a spreadsheet package and writing one",
    "xml.parsers.expat": "reading a spreadsheet package and writing one",
    "numba": (
        "compiling the one audited polish kernel, whose twin bytes CI "
        "proves equal to the plain-Python polish (plan P4-D409 part 4)"
    ),
    "fractions": (
        "the chain's exact score and the draw's exact gaps (contract "
        "4.6b.3 and 4.6b.4, plan P4-D418)"
    ),
    "hashlib": (
        "the chain's keyed words, the key's fingerprint and the "
        "description and row digests (contract 4.6b.4 and 4.6b.8, plan "
        "P4-D418)"
    ),
    "secrets": (
        "making the installation's private key once (contract 4.6b.4, "
        "plan P4-D418)"
    ),
    "zlib": (
        "holding the twin's finished columns packed in memory, unpacked "
        "before any cell is read (plan P4-D415)"
    ),
    # Lane ARR-a, 2026-11-05 (plan P4-D466).
    "numpy": (
        "the audited array helper's whole-number and elementwise row "
        "passes, checked at run time (plan P4-D409 part 3 (c) and (e), "
        "plan P4-D466)"
    ),
}


def _out_of_scope_message(
    dotted: str, prefix: str, allowed_in: "frozenset[str]"
) -> str:
    return (
        "uses '" + dotted + "', which is admitted for "
        + ", ".join(sorted(allowed_in))
        + " only. That admission was argued from those modules' own "
        "need -- " + _SCOPED_ADMISSION_NEEDS[prefix] + " -- and "
        "is enforced there rather than package-wide, so every other "
        "module names this API exactly as it did before the admission: "
        "as a violation. Moving the work to the module that holds the "
        "admission is the fix; widening the scope is a policy decision "
        "reviewed against the threat model."
    )


# THE ZONES (plan P4-D409 parts 2 and 3; lane DEP-1, plan P4-D410).
# Every product module sits in exactly one zone, and every library name
# is admitted for the zones it may run in, so that no library float
# decides a byte of the twin or of anything published:
#
#   G  generation: any byte of the twin;
#   D  description and shared report: any published byte;
#   P  private report, self-test and tests: nothing generated or
#      published depends on it;
#   R  reading: how the cells of the person's file are read;
#   W  writing: the twin file's bytes.
_ZONE_G = "G"
_ZONE_D = "D"
_ZONE_P = "P"
_ZONE_R = "R"
_ZONE_W = "W"

# THE GENERATION PATH IS COMPUTED, NOT LISTED (P4-D409 part 3 (a)): every
# first-party module the generator, the description's loader and the
# twin's three writers reach by import, at any depth and from any line
# of the file, is zone G -- so a module joins the path on the commit
# that imports it, as `tests/test_contract_loader.py` walks the loader's
# closure. A module reached from both the generation path and describe
# is G. The writers themselves are zone W (the table below).
_GENERATION_ROOTS = (
    "synthtwin.generation",
    "synthtwin.contract",
    "synthtwin.rendering",
    "synthtwin.sheetwriting",
    "synthtwin.writing",
    # Lane FORMATS: the native twin's writer is a writer like the three.
    "synthtwin.nativewriting",
)

# The modules a table names for a zone, each entered with its lane's
# plan decision; the table is read FIRST, so a reading module stays R
# and a writer stays W wherever it is imported from, and the generation
# path reaching a zone R or zone P module is a violation of its own
# (P4-D409 part 3 (b)). A module the table does not name is G when the
# generation path reaches it and D otherwise. The polish kernel is G
# wherever it is imported from: what it computes is bytes of the twin.
# Lane ST (plan P4-D458) entered the first zone P module, the self-test
# L2b, whose fits run on platform floats and decide nothing published.
_SELFTEST = "synthtwin.chain_selftest"
_MODULE_ZONES: "dict[str, str]" = {
    _POLISH_KERNEL: _ZONE_G,
    _SELFTEST: _ZONE_P,
    "synthtwin.reading": _ZONE_R,
    "synthtwin.workbook": _ZONE_R,
    # Lane FORMATS: the reader of a file from another system, and the
    # twin's writer of one (the standard library alone, as every W).
    "synthtwin.nativereading": _ZONE_R,
    "synthtwin.nativewriting": _ZONE_W,
    "synthtwin.writing": _ZONE_W,
    "synthtwin.sheetwriting": _ZONE_W,
    "synthtwin.rendering": _ZONE_W,
    # Lane ARR-a, 2026-11-05 (plan P4-D466): the audited array helper is
    # ENTERED, not computed: zone D's, as P4-D409 part 3 (c) ratified (it
    # keeps its zone-D admissions rather than becoming zone G by part (a)
    # when the generator imports it), and which of its functions a module
    # of each zone may call is _ARRAY_FUNCTION_ZONES.
    _ARRAY_HELPER: _ZONE_D,
}

# The zones each admitted LIBRARY module may run in, keyed as
# _ALLOWED_MODULE_ATTRS is. A standard-library module absent from this
# table runs in every zone: the zones govern libraries whose arithmetic
# or reach the standard library's documented behaviour does not fix.
_LIBRARY_ZONES: "dict[str, frozenset[str]]" = {
    # The twin's one random stream (E7, E8).
    "numpy.random": frozenset({_ZONE_G}),
    # The checking reader and its string storage (P1-D2, P4-D410).
    "pandas": frozenset({_ZONE_R}),
    # The fast reader (P4-D409, lane SR-A): a validated local path, one
    # thread.
    "pyarrow.csv": frozenset({_ZONE_R}),
    # Lane FORMATS: the readers of files from other systems.
    "pyarrow.parquet": frozenset({_ZONE_R}),
    "pyreadstat": frozenset({_ZONE_R}),
    # HiGHS: a SEARCH whose every exhibited arrangement is re-checked in
    # Python integers (P4-D409 part 5), so D's search side and P.
    "scipy.optimize": frozenset({_ZONE_D, _ZONE_P}),
    # The self-test's Cholesky fits: platform floats, private only.
    "scipy.linalg": frozenset({_ZONE_P}),
    # The polish kernel, behind its CI gate (P4-D409 part 4).
    "numba": frozenset({_ZONE_G}),
    "zipfile": frozenset({_ZONE_R, _ZONE_W}),
    "xml.parsers.expat": frozenset({_ZONE_R}),
    # Lane ARR-a, 2026-11-05 (plan P4-D466): numpy's array names, in the
    # audited helper alone (_MODULE_SCOPED_ADMISSIONS), whose whole-number
    # functions zone D calls and whose float functions zone G alone.
    "numpy": frozenset({_ZONE_G, _ZONE_D}),
}

_ZONE_NAMES: "dict[str, str]" = {
    _ZONE_G: "zone G (generation: any byte of the twin)",
    _ZONE_D: "zone D (description and shared report: any published byte)",
    _ZONE_P: "zone P (private report, self-test and tests)",
    _ZONE_R: "zone R (reading the person's file)",
    _ZONE_W: "zone W (writing the twin's file)",
}


# Lane ARR-a, 2026-11-05 (plan P4-D466): THE HELPER'S FUNCTIONS BY ZONE
# (plan P4-D409 part 3 (a) and (c)). The helper is one module of zone D,
# but what each of its functions computes decides who may call it: a
# whole-number function (exact counts, sorts of whole numbers, gathers
# and scatters, the exact sum rounded once) is zone D's and callable from
# zones D and G; a float function (the polish's score, the move from a
# band's mean, the running sums, the float key) and the draw's reader are
# zone G's alone. A public function the table does not name is callable
# from no other module: a new function is a row here, entered with its
# zones by the lane that writes it.
_ARRAY_INTEGER_ZONES = frozenset({_ZONE_D, _ZONE_G})
_ARRAY_FLOAT_ZONES = frozenset({_ZONE_G})
_ARRAY_FUNCTION_ZONES: "dict[str, frozenset[str]]" = {
    "code_counts": _ARRAY_INTEGER_ZONES,
    # Lane WIDE: a fit's sums over rows grouped by a parent's value and the
    # tables of term values they read (binary64 bytes), zone G alone; the
    # rows counted by value and kind (value_counts), whole numbers, D and G.
    "counted_sums": _ARRAY_FLOAT_ZONES,
    "exact_sum": _ARRAY_INTEGER_ZONES,
    # Lane WIDE: a number response's screen score, a table value times a row's residual summed by math.fsum.
    "gathered_sums": _ARRAY_FLOAT_ZONES,
    "hidden_sums": _ARRAY_FLOAT_ZONES,
    # Lane WIDE-3: a column held compactly given back a row at a time (binary64 values gathered by their places).
    "held_values": _ARRAY_FLOAT_ZONES,
    "joint_counts": _ARRAY_INTEGER_ZONES,
    "joint_groups": _ARRAY_INTEGER_ZONES,
    "move_from_means": _ARRAY_FLOAT_ZONES,
    "order_by_score": _ARRAY_FLOAT_ZONES,
    "places_by_group": _ARRAY_INTEGER_ZONES,
    "rows_by_group": _ARRAY_INTEGER_ZONES,
    "running_totals": _ARRAY_FLOAT_ZONES,
    "scatter_places": _ARRAY_INTEGER_ZONES,
    "score_rows": _ARRAY_FLOAT_ZONES,
    "take_codes": _ARRAY_INTEGER_ZONES,
    "value_counts": _ARRAY_INTEGER_ZONES,
    "value_table": _ARRAY_FLOAT_ZONES,
}


def _array_zone_message(dotted: str, zone: str, zones: "frozenset[str] | None") -> str:
    if zones is None:
        return (
            "uses '" + dotted + "', a function of the audited array helper "
            "that its per-function zone table (_ARRAY_FUNCTION_ZONES, plan "
            "P4-D466) does not name. Each function the helper offers is "
            "entered with the zones that may call it before any other "
            "module calls it."
        )
    return (
        "uses '" + dotted + "' from " + _ZONE_NAMES[zone] + ". That function "
        "of the audited array helper computes in floats or reads the "
        "generator's draw, so it is entered for "
        + ", ".join(_ZONE_NAMES[name] for name in sorted(zones))
        + " alone (plan P4-D466; P4-D409 part 3 (a) and (c)): a published "
        "byte never rests on it."
    )


# THE FLOAT POWERS (plan P4-D409 parts 2 and 3 (f); lane DEP-2, plan
# P4-D416). Each site is keyed by its module, the dotted name of the
# function it sits in ("" at module level) and its text as ast.unparse
# writes it; the value is its audit. The first eight are the named
# exceptions and stated limit of P4-D409 part 3 (f): each reaches the
# platform's pow on a float, measured on one Mac only (part 2), until
# it is rewritten in operations every computer rounds alike, a method
# change under A-P4-59 whose moved goldens and vectors are named.
_FLOAT_POWER_MEASURED_SQRT = (
    "x ** 0.5 differs from math.sqrt(x) on 2,672 of 2,000,000 random "
    "doubles on the measuring Mac, by one last bit (P4-D409 part 2); "
    "to be written math.sqrt"
)
_FLOAT_POWERS: "dict[tuple[str, str, str], str]" = {
    (
        "synthtwin.generation",
        "_repaired_pairing._away",
        "(spread[first] * spread[second]) ** 0.5",
    ): _FLOAT_POWER_MEASURED_SQRT,
    (
        "synthtwin.generation",
        "_repaired_pairing._conforming",
        "(spread[first] * spread[second]) ** 0.5",
    ): _FLOAT_POWER_MEASURED_SQRT,
    (
        "synthtwin.generation",
        "_repaired_pairing._owed",
        "(spread[first] * spread[second]) ** 0.5",
    ): _FLOAT_POWER_MEASURED_SQRT,
    (
        "synthtwin.generation",
        "",
        "10.0 ** (-parsing.RANK_AGREEMENT_PLACES)",
    ): (
        "the pair walk's margin; 10.0 ** -4 agreed with the correctly "
        "rounded value on the measuring Mac (P4-D409 part 2), still the "
        "platform's pow; to be written as a constant"
    ),
    (
        "synthtwin.parsing",
        "rank_agreement",
        "(spread_left * spread_right) ** 0.5",
    ): _FLOAT_POWER_MEASURED_SQRT,
    (
        "synthtwin.calendar_clock",
        "lattice_crowded",
        "(1.0 - 1.0 / room) ** parsed",
    ): (
        "the calendar's power differs from the correctly rounded one on 58 "
        "of 50,000 pairs on the measuring Mac (P4-D409 part 2); to be "
        "written as repeated multiplication, as validation._tail_pow does"
    ),
    (
        "synthtwin.calendar_clock",
        "lattice_crowded",
        "(1.0 - 1.0 / points) ** parsed",
    ): (
        "the calendar's power differs from the correctly rounded one on 58 "
        "of 50,000 pairs on the measuring Mac (P4-D409 part 2); to be "
        "written as repeated multiplication, as validation._tail_pow does"
    ),
    (
        "synthtwin.calendar_rules",
        "_per_freedom",
        "(observed[index] - expected) ** 2",
    ): (
        "a float squared: x ** 2 differs from x * x on 2,609 of 2,000,000 "
        "random doubles on the measuring Mac (P4-D409 part 2); to be "
        "written x * x"
    ),
}

# Powers the rule reads as float powers that are exact: Python integers
# raised to a whole number, which Python computes exactly.
_EXACT_POWERS: "dict[tuple[str, str, str], str]" = {
    (
        "synthtwin.validation",
        "_tail_power",
        "(found + 2) ** 2",
    ): (
        "found is a Python integer the loop counts up from 0, so the square "
        "is an exact integer (G7.3b's comparison, taken exactly)"
    ),
}

_POWER_ZONES = frozenset({_ZONE_G, _ZONE_D, _ZONE_R, _ZONE_W})


def _is_whole_literal(node: ast.AST) -> bool:
    """An int literal, or a negated one (bool excluded)."""
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        node = node.operand
    return (
        isinstance(node, ast.Constant)
        and isinstance(node.value, int)
        and not isinstance(node.value, bool)
    )


def _whole_literal_value(node: ast.AST) -> int:
    """The value of a node _is_whole_literal accepts: 2, -2 or +2."""
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        inner = _whole_literal_value(node.operand)
        return -inner if isinstance(node.op, ast.USub) else inner
    assert isinstance(node, ast.Constant) and isinstance(node.value, int)
    return node.value


def _holds_float_literal(node: ast.AST) -> bool:
    return any(
        isinstance(inner, ast.Constant) and isinstance(inner.value, float)
        for inner in ast.walk(node)
    )


def _float_power_reason(base: ast.AST, exponent: ast.AST) -> "str | None":
    """Why a `base ** exponent` may reach the platform's pow, or None.

    An exact power of two -- the literal 2 or 2.0 raised to a whole
    number literal -- is no float power (P4-D409 part 3 (e)). Otherwise a
    float literal in either operand makes it one, and so does a computed
    base raised to any whole-number literal but 0 and 1, a negative one
    included (`x ** -2`; lane DEP-2's skeptic, item 8), which on a float
    is the platform's pow where `x * x` or `1.0 / (x * x)` rounds alike
    everywhere.
    """
    if (
        isinstance(base, ast.Constant)
        and type(base.value) in (int, float)
        and base.value == 2
        and _is_whole_literal(exponent)
    ):
        return None
    if _holds_float_literal(base) or _holds_float_literal(exponent):
        return "a float literal stands in it"
    if (
        not isinstance(base, ast.Constant)
        and _is_whole_literal(exponent)
        and _whole_literal_value(exponent) not in (0, 1)
    ):
        return "a computed base is raised to a whole number"
    return None


def _float_power_violations(
    tree: ast.Module, module_name: str, zone: str
) -> "list[tuple[int, str]]":
    """The float-power rule (P4-D409 part 3 (f); lane DEP-2, P4-D416).

    Every `**` of a zone G, D, R or W module that _float_power_reason
    reads as a float power is a violation unless _FLOAT_POWERS or
    _EXACT_POWERS enters its site. tests/test_offline_scan.py holds the
    two tables to the code: each entry's site is found in the real
    source and is red without its entry.
    """
    if zone not in _POWER_ZONES:
        return []
    found: "list[tuple[int, str]]" = []
    walking: "list[tuple[ast.AST, str]]" = [(tree, "")]
    while walking:
        node, where = walking.pop()
        for child in ast.iter_child_nodes(node):
            inside = where
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                inside = child.name if not where else where + "." + child.name
            walking += [(child, inside)]
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow):
            base, exponent = node.left, node.right
        elif isinstance(node, ast.AugAssign) and isinstance(node.op, ast.Pow):
            base, exponent = node.target, node.value
        else:
            continue
        reason = _float_power_reason(base, exponent)
        if reason is None:
            continue
        key = (module_name, where, ast.unparse(node))
        if key in _FLOAT_POWERS or key in _EXACT_POWERS:
            continue
        found += [
            (
                getattr(node, "lineno", 1),
                "raises to a power where " + reason + " ('" + key[2] + "' in "
                + (where or "the module's body") + "): on a float `**` is "
                "the platform's pow, which no standard requires to round "
                "correctly, so the same description could give different "
                "bytes on two computers (plan P4-D409 parts 2 and 3 (f)). "
                "Write it in operations every computer rounds alike -- "
                "math.sqrt for ** 0.5, x * x for ** 2, repeated "
                "multiplication for a whole power, a written constant for "
                "a literal -- or, for an integer power, enter its site in "
                "_EXACT_POWERS with its audit.",
            )
        ]
    return found


def _zone_message(dotted: str, prefix: str, zone: str) -> str:
    allowed = " and ".join(
        _ZONE_NAMES[name] for name in sorted(_LIBRARY_ZONES[prefix])
    )
    return (
        "uses '" + dotted + "' in a module of " + _ZONE_NAMES[zone] + ", "
        "while " + prefix + " is admitted for " + allowed + " only (plan "
        "P4-D409 part 2). A library runs only in the zones its admission "
        "names, so that no library float decides a byte of the twin or "
        "of anything published. Move the work to a module of an allowed "
        "zone; admitting the library for another zone is a plan decision "
        "with its own capability audit."
    )


def _zone_import_message(name: str, prefix: str, zone: str = _ZONE_G) -> str:
    if zone == _ZONE_W:
        return (
            "imports '" + name + "' into a writer of the twin (zone W), "
            "while " + prefix + " is not admitted for zone W (plan P4-D409 "
            "part 3 (a)): the twin's three writers are roots of the "
            "generation path, so what one of them imports, every generate "
            "run loads, and a writer admits no library. Keep the import "
            "in a module the generation path does not reach."
        )
    return (
        "imports '" + name + "' into the generation path (zone G), "
        "while " + prefix + " is not admitted for zone G (plan P4-D409 "
        "part 3 (a)): every module synthtwin.generation or "
        "synthtwin.contract reaches by import decides bytes of the twin, "
        "and may import only what is admitted there. Keep the import in "
        "a module the generation path does not reach."
    )


def _reading_module_message(module: str, zone: str) -> str:
    return (
        "imports the zone R module '" + module + "' from a module of "
        + _ZONE_NAMES[zone] + " (plan P4-D409 part 3 (b)). The generation "
        "path and the twin's writers reach no module that reads the "
        "person's table: the generator reads the description and nothing "
        "else (plan P2-D1)."
    )


def _private_module_message(module: str) -> str:
    return (
        "imports the zone P module '" + module + "' from a module "
        "outside zone P (plan P4-D409 part 3 (b)). Zone P's platform "
        "floats may decide the custodian's private words and nothing "
        "else: a computation that chooses anything generated or "
        "published belongs to zone D, wherever it is written. The one "
        "site that may import it is the row of _PRIVATE_IMPORT_SITES "
        "(plan P4-D458), named by module and function; a second site is "
        "a plan decision of its own."
    )


# THE ZONE P IMPORT SITES (plan P4-D458, amending P4-D409 part 3 (b) by a
# dated amendment of lane ST, LANE ST RULINGS 1 (3)): the rule above holds
# for every import of a zone P module from outside zone P but the sites
# this table names, each by the importing module, the dotted name of the
# function the import statement stands in, and the module imported. A row
# is data: no code path reads the self-test elsewhere, and a second site,
# in another function or another module, is flagged as before.
_PRIVATE_IMPORT_SITES: "dict[tuple[str, str, str], str]" = {
    ("synthtwin.cli", "_private_report", "synthtwin.chain_selftest"): (
        "the private report of a switched profile run, written after the "
        "ledger records the run, into the private folder; the description, "
        "the questions file, the summary and the shared report are written "
        "before it and read nothing it computes (plan P4-D458)"
    ),
}


def _import_sites(tree: ast.Module) -> "dict[tuple[int, int], str]":
    """Each import statement's place, `(line, column)`, and the dotted name of the function it stands in."""
    out: "dict[tuple[int, int], str]" = {}
    walking: "list[tuple[ast.AST, str]]" = [(tree, "")]
    while walking:
        node, where = walking.pop()
        for child in ast.iter_child_nodes(node):
            inside = where
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                inside = child.name if not where else where + "." + child.name
            walking += [(child, inside)]
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            out[(node.lineno, node.col_offset)] = where
    return out


_ALLOWED_MODULE_ATTRS: "dict[str, frozenset[str]]" = {
    "argparse": frozenset({"ArgumentParser", "RawDescriptionHelpFormatter"}),
    "zipfile": frozenset(
        {"BadZipFile", "LargeZipFile", "ZipFile", "ZipInfo", "ZIP_DEFLATED"}
    ),
    "xml.parsers.expat": frozenset({"ExpatError", "ParserCreate"}),
    "csv": frozenset({"Error", "field_size_limit", "reader", "writer"}),
    "dataclasses": frozenset(
        {
            "MISSING",
            "asdict",
            "astuple",
            "dataclass",
            "field",
            "fields",
            "is_dataclass",
            "make_dataclass",
            "replace",
        }
    ),
    "json": frozenset(
        {
            "JSONDecodeError",
            "JSONDecoder",
            "JSONEncoder",
            "dump",
            "dumps",
            "load",
            "loads",
        }
    ),
    "os.path": frozenset(
        {
            "abspath",
            "altsep",
            "basename",
            "commonpath",
            "commonprefix",
            "curdir",
            "dirname",
            "exists",
            "expanduser",
            "expandvars",
            "getatime",
            "getctime",
            "getmtime",
            "getsize",
            "isabs",
            "isdir",
            "isfile",
            "isjunction",
            "islink",
            "ismount",
            "join",
            "lexists",
            "normcase",
            "normpath",
            "pardir",
            "realpath",
            "relpath",
            "samefile",
            "sep",
            "split",
            "splitdrive",
            "splitext",
            "splitroot",
        }
    ),
    "math": frozenset(
        {"fsum", "frexp", "isfinite", "ldexp", "sqrt"}
    ),
    # Lane CHa (plan P4-D418), each scoped to the chain's modules.
    "fractions": frozenset({"Fraction"}),
    "hashlib": frozenset({"blake2b"}),
    "secrets": frozenset({"token_bytes"}),
    # Lane SG (plan P4-D415): the held twin's blocks packed and unpacked,
    # in synthtwin.twinstore alone (_MODULE_SCOPED_ADMISSIONS).
    "zlib": frozenset({"compress", "decompress"}),
    # Extension E7. The key is the TWO-COMPONENT module path, which is
    # the shape os.path already uses here: it makes numpy.random the
    # module the one-attribute-step rule counts from, so
    # numpy.random.default_rng is one step and nothing else from numpy
    # is reachable at all. Bare `numpy` is a known module path too (see
    # _KNOWN_MODULE_PATHS) so that any other attribute of it lands in
    # the numpy branch of _policy_for with a message that says why.
    "numpy.random": frozenset({"default_rng"}),
    # Lane ARR-a, 2026-11-05 (plan P4-D466): the audited array helper's
    # names, one at a time, each with its capability audit in the module
    # docstring and its argument rule (_ARGUMENT_RULES), in the module
    # synthtwin.arrays alone (_MODULE_SCOPED_ADMISSIONS).
    "numpy": frozenset(
        {
            "argsort",
            "bincount",
            "concatenate",
            "cumsum",
            "flatnonzero",
            "frombuffer",
            "max",
            "min",
            "where",
            "zeros",
        }
    ),
    # Extension E1, and lane DEP-1's `set_option` (plan P4-D410): the one
    # setting reading.read_table makes, written out in full (an argument
    # rule below holds it to that one option and that one value).
    "pandas": frozenset({"read_csv", "set_option"}),
    # Lane DEP-1 (plans P4-D409 and P4-D410), each name with its audit
    # in the module docstring. The keys are TWO-COMPONENT module paths,
    # as numpy.random's is, so nothing else of pyarrow or scipy is
    # reachable at all.
    "pyarrow.csv": frozenset(
        {"ConvertOptions", "ParseOptions", "ReadOptions", "read_csv"}
    ),
    # Lane FORMATS, each name with its audit in the module docstring.
    "pyarrow.parquet": frozenset({"read_table"}),
    "pyreadstat": frozenset(
        {
            "PyreadstatError",
            "ReadstatError",
            "read_dta",
            "read_sas7bdat",
            "read_sav",
            "read_xport",
        }
    ),
    "scipy.optimize": frozenset({"Bounds", "LinearConstraint", "milp"}),
    "scipy.linalg": frozenset({"cho_factor", "cho_solve"}),
    "numba": frozenset({"njit"}),
    "pathlib": frozenset({"Path"}),
    "sys": frozenset(
        {
            "argv",
            "executable",
            "exit",
            "platform",
            "stderr",
            # THE ONE HANDLE THIS PROJECT READS FROM (plan P4-D19).
            # `synthtwin profile` asks the person who owns the table
            # which of its digit columns are coding systems, because
            # `taxonomy._decide` RULE 5 records that the values cannot
            # settle it. Asking needs the terminal, and the terminal is
            # reached through this name.
            #
            # WHY IT IS SAFE TO CLEAR, said at its size. This policy
            # exists to keep synthtwin off the network and out of
            # dynamically built code. A terminal is neither: `stdin` is
            # a local handle to the person already running the command,
            # it carries no address, and nothing read from it is
            # executed -- the answers become names in `forced_codes`,
            # compared against the table's own column names, and a name
            # that matches no column is refused. The two `stdin`
            # members reached are `isatty` and `readline`.
            "stdin",
            "stdout",
            "version_info",
            # Lane ARR-a, 2026-11-05 (plan P4-D466): the byte order of
            # this computer, a text, which the audited array helper reads
            # before it views the draw's words in place.
            "byteorder",
        }
    ),
    "typing": frozenset({"Protocol", "cast"}),
}

# typing names that evaluate annotation text as code (a string
# annotation is compiled and run to produce the object it names).
# They are outside the enumeration above anyway; naming them here lets
# the violation message say exactly why they are dangerous.
_TYPING_EVALUATORS = frozenset(
    {"ForwardRef", "evaluate_forward_ref", "get_type_hints"}
)

# Dotted paths that name a module object (as opposed to a function or
# class). Bare references to these outside an import statement or a
# direct dotted access are rejected. Per-file scanning extends this set
# with intra-package module paths seen in import statements.
_KNOWN_MODULE_PATHS = frozenset(_ALLOWED_MODULE_ATTRS) | {
    "sys",
    "os",
    "os.path",
    "importlib",
    "importlib.metadata",
    # numpy itself names a module and nothing usable: naming it here
    # keeps `numpy.anything` inside the module-path machinery, where
    # the numpy branch of _policy_for refuses it by name (E7). pyarrow
    # and scipy are named for the same reason (plan P4-D410): only the
    # enumerated submodules carry usable names.
    "numpy",
    "pyarrow",
    "scipy",
}

# The submodules each library root admits, for the message that refuses
# every other name of that root (plan P4-D410).
_LIBRARY_ROOTS: "dict[str, tuple[str, ...]]" = {
    "numpy": ("numpy.random",),
    "pyarrow": ("pyarrow.csv", "pyarrow.parquet"),
    "scipy": ("scipy.linalg", "scipy.optimize"),
}

_REFLECTION_PRIMITIVES = {
    "getattr",
    "setattr",
    "delattr",
    "hasattr",
    "vars",
    "globals",
    "locals",
    "dir",
}

_DYNAMIC_CODE_PRIMITIVES = {"exec", "eval", "compile", "__import__"}

_BANNED_BUILTINS = _REFLECTION_PRIMITIVES | _DYNAMIC_CODE_PRIMITIVES

_FORBIDDEN_MODULES = {
    "subprocess": "start other programs on this computer",
    "ctypes": "run native machine code",
    "cffi": "run native machine code",
    "multiprocessing": "launch new processes",
    # Lane DEP-1 (plans P4-D409 part 3 (c) and P4-D410): llvmlite is
    # numba's code generator, reachable only through the one audited
    # njit form; joblib is how a library's `n_jobs` starts process
    # pools.
    "llvmlite": "build and run native machine code while the program runs",
    "joblib": "launch pools of new processes",
}

# Attribute names that are banned wherever they appear, because they
# name dynamic loaders reachable through otherwise-allowed objects.
_ENTRY_POINT_TOKENS = {"EntryPoint", "entry_points"}

_ALLOWED_DUNDER_NAMES = {"__name__", "__doc__", "__file__", "__version__", "__all__"}

_ENV_READ_METHODS = {"get", "keys", "items", "values", "copy"}

# The explicit unknown member of the origin lattice. A name carrying
# this member may hold ANYTHING at run time; other origins joining the
# same set never discard it.
_UNKNOWN = ("unknown", "")

# How many times the position-blind view of one scope is recomputed
# before it is required to have settled. Each pass records every
# binding the scope makes and origins only accumulate, so the passes
# are monotone: one pass fills the set, the next confirms it, and a
# chain of local names handing a value along (a = f(x); b = a; c = b)
# needs one pass per link. A scope that has not settled by the last
# pass is REFUSED rather than read -- see _complete_trust_bindings.
_TRUST_PASSES = 8

# The only method names that may be called on a value this audit reads
# as text (policy case (a) in the module docstring): a literal
# constant, a parameter behind the exact isinstance type gate, or a
# value produced from one of those under extension E4. The gate does
# not settle that the receiver is a built-in str, so a str subclass
# could still supply its own version of any of these. That is the
# best-effort scope ratified as D6 Amendment A3 (module docstring),
# whose residual is caller-supplied code.
#
# Every name below was audited as a pure text transform: it performs no
# I/O, starts no process, loads no code, and invokes nothing it is
# handed except the formatting protocol of an argument (format, and
# the iteration protocol for join), which the safe-argument rule in
# _check_method_call already governs. This is exactly the set of str
# data methods the current src tree calls; adding a name here is a
# policy decision reviewed against the threat model, not a routine
# code change.
#
# The split matters: only a method whose result is itself text keeps
# the text origin (extension E4). split returns a list, find returns a
# number, startswith returns a truth value -- their results are
# untraced, so no further method call is accepted on them.
_TEXT_RESULT_STR_METHODS = {
    "casefold",
    "format",
    "join",
    "lower",
    "lstrip",
    "removeprefix",
    "removesuffix",
    "replace",
    "rstrip",
    "strip",
    "upper",
    "zfill",
}

_OTHER_RESULT_STR_METHODS = {
    "count",
    "endswith",
    "find",
    "isascii",
    "isdigit",
    "split",
    "startswith",
}

_STR_METHODS = _TEXT_RESULT_STR_METHODS | _OTHER_RESULT_STR_METHODS

# Built-in calls whose result is text by construction (extension E4).
# Each is already an accepted call target; this set records that the
# VALUE they return may be read as text. A shadowed name is excluded at
# the call site (and shadowing an accepted built-in is a violation in
# its own right).
_TEXT_PRODUCING_BUILTINS = {"format", "repr", "str"}

# Libraries whose api-instances may NOT be called through at all
# (Phase 1 extension E5), with the exact method names that are
# nonetheless permitted on them -- none for either library as a whole.
#
# Policy case (b) accepts any method name on a value an allowlisted API
# produced, because the API that produced it was itself checked. For
# the standard-library surfaces of Phase 0 that reasoning holds and the
# module docstring carries their per-name audit. It does NOT hold for
# these two: a pandas frame carries writers that reach the network of
# their own accord (to_sql, to_gbq, and the URL-accepting to_* family),
# and a numpy array carries tofile and dump. Accepting arbitrary method
# names on their results would silently reopen everything the E1 and E7
# enumerations close.
#
# These two tables are keyed by the FIRST component of an origin -- the
# library name -- and that is exactly their limit: one library cannot
# say two different things through them. numpy needs three different
# things said (E8), so the per-origin table below refines them, and
# these keys stay as the catch-all underneath it: any numpy-rooted or
# pandas-rooted value the per-origin table does not name falls to an
# empty method list and an empty attribute list rather than to policy
# case (b). Adding a name to any of them is a policy decision reviewed
# against the threat model, not a routine code change.
_RESTRICTED_INSTANCE_METHODS: "dict[str, frozenset[str]]" = {
    "numpy": frozenset(),
    "pandas": frozenset(),
    # Lane DEP-1 (plan P4-D410): a pyarrow table carries writers and a
    # conversion to pandas, a scipy result is a dictionary of arrays,
    # and numba's decorator factory compiles what it is handed. Nothing
    # at all is permitted on any of them until the adopting lane enters
    # each name it reads with its own audit and mutation case (lanes
    # SR-A, MR and CHa, ST and MPn).
    "numba": frozenset(),
    "pyarrow": frozenset(),
    "pyreadstat": frozenset(),
    "scipy": frozenset(),
}

# Attributes that may be READ on a value one of those libraries
# produced. Round 1 of the Phase 1 review showed that banning method
# calls is not enough: `frame.style` reaches a whole unenumerated
# capability without a call in sight, and any attribute could. Only the
# names the profiler actually reads are listed.
_RESTRICTED_INSTANCE_ATTRIBUTES: "dict[str, frozenset[str]]" = {
    "numpy": frozenset(),
    "pandas": frozenset({"columns"}),
    "numba": frozenset(),
    "pyarrow": frozenset(),
    "pyreadstat": frozenset(),
    "scipy": frozenset(),
}

# THE PER-ORIGIN SURFACES (Phase 2 extension E8/E9), and why the two
# tables above could not carry them.
#
# Those tables are keyed by the first component of an origin, so one
# library gets one answer. numpy needs THREE, because three different
# kinds of object come out of the one admitted name and each carries a
# different danger:
#
#   the generator  numpy.random.default_rng(seed) -- answers to
#                  integers, and to spawn, bit_generator, bytes,
#                  shuffle and the whole distribution family, of which
#                  exactly one name is permitted here;
#   the array      what integers returns -- answers to tofile and dump,
#                  which write files, and to hundreds of other names;
#   the word       one element of that array, reached by index or by
#                  iteration -- STILL a library scalar, carrying its
#                  own tofile, dump and data. Treating an element as
#                  untraced would hand it to the documented
#                  untraced-attribute residual at the top of this file,
#                  where reading `word.data` is accepted, so an element
#                  keeps a surface of its own until int() converts it.
#
# The lookup is therefore type-sensitive: the exact origin path first,
# the library key underneath. Each entry is (methods, attributes) and
# the empty sets mean exactly what they say -- nothing at all is
# permitted there. Adding a name is a policy decision reviewed against
# the threat model, not a routine code change.
_GENERATOR_ORIGIN = "numpy.random.default_rng"
_DRAW_ARRAY_ORIGIN = "numpy.random.default_rng.integers"
_DRAW_SCALAR_ORIGIN = "numpy.random.default_rng.integers.element"
_WRITER_ORIGIN = "csv.writer"
# THE ZIP MEMBER WRITER (plan P4-D411). `writing` writes the workbook
# twin's sheet into its zip member a piece at a time, so the sheet is
# never held whole, and the one object that takes the pieces is what
# `ZipFile.open(entry, "w")` hands back. Left untraced, its `write` is
# a method call on an untraced value and refused; traced as an ordinary
# api-instance it would accept ANY method. So it is its own surface:
# `write` and `close` and nothing else, no attribute at all. Both act
# on the zip file `writing` already opened on its validated path and
# reach no other path, no program and no network.
_ZIP_ORIGIN = "zipfile.ZipFile"
_ZIP_MEMBER_ORIGIN = "zipfile.ZipFile.open"
# PYARROW'S TABLE, ITS COLUMNS AND THEIR PIECES (lane SR-A, plan
# P4-D414), each a surface of its own: the table pyarrow.csv.read_csv
# returns answers to `column` and `num_rows`, a column to `chunk` and
# `num_chunks`, a piece to `to_pylist`, and nothing else; the audit is
# in the module docstring. `to_pylist` returns a plain list of text,
# which leaves the library.
_ARROW_TABLE_ORIGIN = "pyarrow.csv.read_csv"
_ARROW_COLUMN_ORIGIN = "pyarrow.csv.read_csv.column"
_ARROW_CHUNK_ORIGIN = "pyarrow.csv.read_csv.column.chunk"
# Lane FORMATS: the table pyarrow.parquet.read_table returns, its columns
# and their pieces, the same three surfaces as pyarrow.csv's under origins
# of their own; and what pyreadstat's four reads return (the data and the
# metadata together, unpacked from one result), one surface for each read.
_PARQUET_TABLE_ORIGIN = "pyarrow.parquet.read_table"
_PARQUET_COLUMN_ORIGIN = "pyarrow.parquet.read_table.column"
_PARQUET_CHUNK_ORIGIN = "pyarrow.parquet.read_table.column.chunk"
_READSTAT_ATTRIBUTES = frozenset(
    {
        "column_labels",
        "column_names",
        "missing_ranges",
        "original_variable_types",
        "readstat_variable_types",
        "table_name",
        "variable_measure",
        "variable_storage_width",
        "variable_to_label",
        "variable_value_labels",
    }
)
_READSTAT_ORIGINS = (
    "pyreadstat.read_dta",
    "pyreadstat.read_sas7bdat",
    "pyreadstat.read_sav",
    "pyreadstat.read_xport",
)
# Lane ARR-a, 2026-11-05 (plan P4-D466): THE HELPER'S ARRAYS. What the
# admitted numpy names make in synthtwin.arrays -- an array, or one value
# taken out of one (a numpy scalar, which carries an array's writers and
# its own `data`) -- is ONE surface of its own: astype, with one literal
# dtype, and tolist, and NO attribute (no ctypes, data, base, flags, T or
# shape: len() instead). An element keeps the surface until int() or
# float() ends it, and tolist() hands back plain values. Where an array
# may STAND is the closure rule's (_check_array_position).
_ARRAY_ORIGIN = "numpy.(an array the audited helper made)"
_ARRAY_CONSTRUCTORS = frozenset(
    {
        "numpy.argsort",
        "numpy.bincount",
        "numpy.concatenate",
        "numpy.cumsum",
        "numpy.flatnonzero",
        "numpy.frombuffer",
        "numpy.max",
        "numpy.min",
        "numpy.where",
        "numpy.zeros",
    }
)
# The dtypes the helper writes, each an explicit literal: one byte, and
# the little-endian whole numbers and binary64 (plan P4-D466).
_ARRAY_DTYPES = frozenset({"u1", "<u2", "<u4", "<u8", "<i8", "<f8"})
# The array values of both kinds the closure rule follows.
_ARRAY_FAMILY = frozenset({_ARRAY_ORIGIN, _DRAW_ARRAY_ORIGIN, _DRAW_SCALAR_ORIGIN})
# THE CLOSURE RULE (lane ARR-a, 2026-11-05, plan P4-D466; P4-D409 part 3
# (e)). No numpy object leaves the audited helper, and the generator's
# draw reaches exactly one first-party function. Each expression that may
# carry an array is checked where it STANDS, against an enumeration of the
# places it may stand (a position not listed is refused, whatever syntax
# Python adds): see _Checker._check_array_position. The operators an array
# of the helper may be an operand of: + - * / and & | ^ (whole numbers
# under the helper's run-time bound checks; floats one IEEE operation
# each), the shifts by a literal count from 0 to 63 with the array on the
# left, unary - and ~, and one comparison of < <= > >= == !=. Refused on
# an array, each by name: @, **, //, %, divmod and every in-place form; a
# chained comparison, `in` and `is`; every other operator.
_ARRAY_ARITHMETIC = (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.BitAnd, ast.BitOr, ast.BitXor)
_ARRAY_COMPARISONS = (ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.Eq, ast.NotEq)
_ARRAY_EXITS = frozenset({"float", "int", "len"})
_DRAW_EXITS = frozenset({"int", "len"})
# The draw's one first-party reader. Lane ARR-a's repair 2, 2026-11-06
# (LANE ARR RULINGS 5 (2), Codex's item 2): the reader holds the draw in
# its FIRST POSITIONAL PARAMETER, whatever that parameter is called,
# because that is where every caller hands it (by position, first: the
# closure rule refuses any other handoff); that parameter carries the
# draw's surface inside the reader, so the reader may do with it what the
# closure rule lets any module do. The reader is the helper's ONE binding
# of its name, a plain def at the module's top level with no decorator
# and a positional parameter first; any other binding or signature is
# refused (_draw_reader_problem), so no spelling of the reader takes the
# draw unwatched.
_DRAW_READER_NAME = "hidden_sums"
_DRAW_READER = _ARRAY_HELPER + "." + _DRAW_READER_NAME
# The expressions that may carry an array's origin.
_ARRAY_CARRIERS = (
    ast.Name,
    ast.Attribute,
    ast.Call,
    ast.Subscript,
    ast.BinOp,
    ast.UnaryOp,
    ast.Compare,
    ast.IfExp,
    ast.BoolOp,
)
_OPERATOR_TEXT: "dict[type, str]" = {
    ast.Add: "+",
    ast.Sub: "-",
    ast.Mult: "*",
    ast.Div: "/",
    ast.BitAnd: "&",
    ast.BitOr: "|",
    ast.BitXor: "^",
    ast.MatMult: "@",
    ast.Pow: "**",
    ast.FloorDiv: "//",
    ast.Mod: "%",
    ast.LShift: "<<",
    ast.RShift: ">>",
}


def _is_shift_count(node: ast.AST) -> bool:
    """A whole-number literal from 0 to 63, the only count an array is shifted by."""
    return (
        isinstance(node, ast.Constant)
        and isinstance(node.value, int)
        and not isinstance(node.value, bool)
        and 0 <= node.value <= 63
    )


def _array_position_text(parent: ast.AST, field: str) -> str:
    """Where an array stands, in a few words, for the closure rule's message."""
    if isinstance(parent, ast.Return):
        return "as a return value"
    if isinstance(parent, (ast.Yield, ast.YieldFrom)):
        return "as a yielded value"
    if isinstance(parent, ast.Await):
        return "as an awaited value"
    if isinstance(parent, (ast.List, ast.Tuple, ast.Set, ast.Dict)):
        return "as a member of a container"
    if isinstance(parent, (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)):
        return "as an element of a comprehension"
    if isinstance(parent, ast.comprehension):
        return "in a comprehension's loop"
    if isinstance(parent, (ast.For, ast.AsyncFor)):
        return "as the iterable of a loop"
    if isinstance(parent, ast.arguments):
        return "as a parameter's default"
    if isinstance(parent, ast.Raise):
        return "as an exception"
    if isinstance(parent, ast.FormattedValue):
        return "inside an f-string"
    if isinstance(parent, (ast.If, ast.While, ast.Assert, ast.BoolOp)) or (
        isinstance(parent, ast.IfExp) and field == "test"
    ):
        return "as a truth value"
    if isinstance(parent, ast.IfExp):
        return "as one branch of a conditional expression"
    if isinstance(parent, ast.Starred):
        return "unpacked with '*'"
    if isinstance(parent, ast.NamedExpr):
        return "bound by ':='"
    if isinstance(parent, ast.withitem):
        return "as a context manager"
    if isinstance(parent, ast.Slice):
        return "as a slice bound (int() makes it a number first)"
    if isinstance(parent, ast.Expr):
        return "as a statement whose value is thrown away"
    if isinstance(parent, ast.Lambda):
        return "as a lambda's value"
    if isinstance(parent, ast.keyword):
        return "handed by name to a call that is not an admitted numpy name"
    if isinstance(parent, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
        return "stored somewhere other than a local name of a function (a global, an attribute, a container member or an unpacking)"
    if isinstance(parent, ast.Attribute):
        return "under an attribute or a method this audit does not admit on it"
    return "in a position the closure rule does not admit (" + type(parent).__name__ + "." + field + ")"


def _array_closure_message(kinds: "set[str]", where: str) -> str:
    if "helper" in kinds:
        return (
            "lets an array the audited array helper made, or a value taken "
            "out of one, stand " + where + ". No numpy object leaves "
            "synthtwin.arrays (plan P4-D466): inside it an array may be "
            "bound to a local name, be an operand of + - * / & | ^, of a "
            "shift by a whole-number literal from 0 to 63, of unary - or ~ "
            "or of one comparison, be an argument of an admitted numpy "
            "name, the receiver of astype or tolist, indexed or written "
            "through; tolist(), int(), float() and len() are its only exits."
        )
    return (
        "lets the array the generator's integers method returned, or a "
        "word taken out of it, stand " + where + ". A drawn array may be "
        "bound to a local name, indexed, iterated, handed to "
        "synthtwin.arrays.hidden_sums -- its one first-party reader (plan "
        "P4-D466) -- or deleted, and a drawn word becomes a plain number by "
        "int(); no operator, no other call, no container, no return."
    )


def _record_parents(root: ast.AST, parents: "dict[int, tuple[ast.AST, str, int]]") -> None:
    """Map every node under `root` to the node it stands in, the field and its position in that field."""
    for node in ast.walk(root):
        for field, value in ast.iter_fields(node):
            if isinstance(value, list):
                for position, child in enumerate(value):
                    if isinstance(child, ast.AST):
                        parents[id(child)] = (node, field, position)
            elif isinstance(value, ast.AST):
                parents[id(value)] = (node, field, -1)


def _draws(statement: ast.AST) -> bool:
    """True when a statement names the generator's one draw method anywhere inside it."""
    return any(
        isinstance(node, ast.Attribute) and node.attr == _DRAW_METHOD
        for node in ast.walk(statement)
    )


# Lane ARR-a's repair 2, 2026-11-06 (LANE ARR RULINGS 5 (2), Codex's item
# 2): THE READER'S SHAPE. Every node of the helper that binds the reader's
# name, in any scope and by any form (a def, a class, an assignment, an
# import, a loop, a `with`, an `except`, a match capture, a walrus, a
# parameter, a `del`), is found; the reader is sound only where that is
# ONE plain def written at the module's top level, undecorated (a
# decorator's wrapper would take the draw, unwatched), whose parameters
# begin with a positional one (where every caller hands the draw).
def _binds_name(node: ast.AST, name: str) -> bool:
    """True when `node` binds `name` (a store, a deletion, a definition, an import, a parameter or a capture)."""
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return node.name == name
    if isinstance(node, ast.Name):
        return node.id == name and not isinstance(node.ctx, ast.Load)
    if isinstance(node, ast.alias):
        return (node.asname or node.name.partition(".")[0]) == name
    if isinstance(node, ast.arg):
        return node.arg == name
    if isinstance(node, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar)):
        return node.name == name
    if isinstance(node, ast.MatchMapping):
        return node.rest == name
    if isinstance(node, (ast.Global, ast.Nonlocal)):
        return name in node.names
    return False


def _draw_reader_problem(tree: ast.Module) -> "tuple[ast.AST, str] | None":
    """Where and how the helper's text makes the draw's reader unsound, or None."""
    binders = [node for node in ast.walk(tree) if _binds_name(node, _DRAW_READER_NAME)]
    if not binders:
        return None
    reader = binders[0]
    if len(binders) > 1:
        return binders[1], "binds that name more than once"
    if not isinstance(reader, ast.FunctionDef) or not any(statement is reader for statement in tree.body):
        return reader, "binds that name by something other than one plain def at the module's top level"
    if reader.decorator_list:
        return reader, "hands that def to a decorator, whose wrapper would take the draw"
    if not (reader.args.posonlyargs or reader.args.args):
        return reader, "gives that def no positional parameter first, where every caller hands the draw"
    return None


def _draw_reader_message(problem: str) -> str:
    return (
        "writes the draw's one reader, " + _DRAW_READER + ", so that it "
        + problem + " (plan P4-D466). The generator's draw is handed to "
        "that function alone, by position and first, and its first "
        "positional parameter carries the draw's surface inside it; the "
        "reader is the helper's one plain def of that name, undecorated, "
        "taking the draw first, or the draw would leave the closure rule's "
        "view."
    )


# Lane ARR-a's repair 2, 2026-11-06 (LANE ARR RULINGS 5 (1), Codex's item
# 1): THE HELPER'S MODULE IS NO VALUE. The per-function zone table is
# read where a function of the helper is written by its dotted path; the
# module object handed on as data -- through typing.cast, a name, a
# container, an argument or a default -- would reach the same functions
# by no path this audit reads. So outside synthtwin.arrays the module,
# and the package above it, stand only at the head of a dotted path, as
# the polish kernel's do (the verify of lane DEP-1's repair 1).
def _array_module_value_message(dotted: str) -> str:
    what = (
        "the audited array helper's module"
        if dotted == _ARRAY_HELPER
        else "the package above the audited array helper"
    )
    return (
        "refers to " + what + " ('" + dotted + "') as a bare value (plan "
        "P4-D466). Which of the helper's functions a module may call is "
        "read where the call names the function by its dotted path "
        "(_ARRAY_FUNCTION_ZONES); a module handed on as data -- through "
        "typing.cast, a name, a container, an argument or a default -- "
        "would reach its float functions and the draw's reader by no path "
        "this audit reads. Write the call as arrays.<function>(...)."
    )

_RESTRICTED_SURFACES: "dict[str, tuple[frozenset[str], frozenset[str]]]" = {
    _GENERATOR_ORIGIN: (frozenset({"integers"}), frozenset()),
    _DRAW_ARRAY_ORIGIN: (frozenset(), frozenset()),
    _DRAW_SCALAR_ORIGIN: (frozenset(), frozenset()),
    _WRITER_ORIGIN: (frozenset({"writerow", "writerows"}), frozenset()),
    _ZIP_MEMBER_ORIGIN: (frozenset({"close", "write"}), frozenset()),
    _ARROW_TABLE_ORIGIN: (frozenset({"column"}), frozenset({"num_rows"})),
    _ARROW_COLUMN_ORIGIN: (frozenset({"chunk"}), frozenset({"num_chunks"})),
    _ARROW_CHUNK_ORIGIN: (frozenset({"to_pylist"}), frozenset()),
    # Lane FORMATS.
    _PARQUET_TABLE_ORIGIN: (frozenset({"column"}), frozenset({"num_columns", "num_rows"})),
    _PARQUET_COLUMN_ORIGIN: (frozenset({"chunk"}), frozenset({"num_chunks"})),
    _PARQUET_CHUNK_ORIGIN: (frozenset({"to_pylist"}), frozenset({"dictionary"})),
    "pyreadstat.read_dta": (frozenset({"copy"}), _READSTAT_ATTRIBUTES),
    "pyreadstat.read_sas7bdat": (frozenset({"copy"}), _READSTAT_ATTRIBUTES),
    "pyreadstat.read_sav": (frozenset({"copy"}), _READSTAT_ATTRIBUTES),
    "pyreadstat.read_xport": (frozenset({"copy"}), _READSTAT_ATTRIBUTES),
    # Lane ARR-a, 2026-11-05 (plan P4-D466).
    _ARRAY_ORIGIN: (frozenset({"astype", "tolist"}), frozenset()),
}

# How each surface is named in a violation message, in words that say
# which object is meant rather than which table entry.
_SURFACE_DESCRIPTIONS: "dict[str, str]" = {
    _GENERATOR_ORIGIN: "the one random generator, made by numpy.random.default_rng",
    _DRAW_ARRAY_ORIGIN: "the array of words the generator's integers method returned",
    _DRAW_SCALAR_ORIGIN: "one word taken out of the array integers returned",
    _WRITER_ORIGIN: "the CSV writer made by csv.writer",
    _ZIP_MEMBER_ORIGIN: "the zip member writer made by ZipFile.open",
    _ARROW_TABLE_ORIGIN: "the table pyarrow.csv.read_csv returned",
    _ARROW_COLUMN_ORIGIN: "a column of the table pyarrow.csv.read_csv returned",
    _ARROW_CHUNK_ORIGIN: "a piece of a column of the table pyarrow.csv.read_csv returned",
    _PARQUET_TABLE_ORIGIN: "the table pyarrow.parquet.read_table returned",
    _PARQUET_COLUMN_ORIGIN: "a column of the table pyarrow.parquet.read_table returned",
    _PARQUET_CHUNK_ORIGIN: "a piece of a column of the table pyarrow.parquet.read_table returned",
    "pyreadstat.read_dta": "what pyreadstat.read_dta returned",
    "pyreadstat.read_sas7bdat": "what pyreadstat.read_sas7bdat returned",
    "pyreadstat.read_sav": "what pyreadstat.read_sav returned",
    "pyreadstat.read_xport": "what pyreadstat.read_xport returned",
    _ARRAY_ORIGIN: "an array the audited array helper made, or a value taken out of one",
    "numpy": "a value produced by numpy",
    "pandas": "a value produced by pandas",
    "numba": "a value produced by numba",
    "pyarrow": "a value produced by pyarrow",
    "pyreadstat": "a value produced by pyreadstat",
    "scipy": "a value produced by scipy",
}

# The origin an ELEMENT of a restricted value carries -- what a
# subscript or a loop over it hands out. A pandas frame yields pandas
# objects, which is why the shipped subscript rule kept the origin, and
# nothing here undoes that: a surface with no entry keeps its own
# origin. The array yields the word surface, and the word surface
# yields itself, so no amount of indexing or iterating turns a library
# scalar into an untraced value.
_RESTRICTED_ELEMENT: "dict[str, str]" = {
    _DRAW_ARRAY_ORIGIN: _DRAW_SCALAR_ORIGIN,
    _DRAW_SCALAR_ORIGIN: _DRAW_SCALAR_ORIGIN,
    # Lane ARR-a, 2026-11-05 (plan P4-D466): an element of a helper's
    # array keeps the array's surface.
    _ARRAY_ORIGIN: _ARRAY_ORIGIN,
}

# What a PERMITTED method call on a restricted surface hands back. Only
# the enumerated methods get this far, so this table says what the one
# draw returns: another restricted surface, not a value that has left
# the library.
_RESTRICTED_METHOD_RESULTS: "dict[tuple[str, str], str]" = {
    (_GENERATOR_ORIGIN, "integers"): _DRAW_ARRAY_ORIGIN,
    (_ARROW_TABLE_ORIGIN, "column"): _ARROW_COLUMN_ORIGIN,
    (_ARROW_COLUMN_ORIGIN, "chunk"): _ARROW_CHUNK_ORIGIN,
    (_PARQUET_TABLE_ORIGIN, "column"): _PARQUET_COLUMN_ORIGIN,
    (_PARQUET_COLUMN_ORIGIN, "chunk"): _PARQUET_CHUNK_ORIGIN,
    # Lane ARR-a, 2026-11-05 (plan P4-D466): astype makes another array;
    # tolist has no entry, so what it hands back is a plain value.
    (_ARRAY_ORIGIN, "astype"): _ARRAY_ORIGIN,
}

# What a method of an ORDINARY api-instance hands back, where the
# returned object needs a surface of its own (plan P4-D411): the zip
# member writer, which `ZipFile.open` returns, and the modules where it
# is traced. The member writer is `writing`'s alone, the one module that
# writes: zipfile's own admission also holds `reading`, and there the
# result stays untraced, so a member written in `reading` is refused
# (skeptic 1 of lane XW, item 4). Every other method result of an
# ordinary api-instance stays untraced, as before.
_INSTANCE_METHOD_RESULTS: "dict[tuple[str, str], tuple[str, frozenset[str]]]" = {
    (_ZIP_ORIGIN, "open"): (_ZIP_MEMBER_ORIGIN, frozenset({"synthtwin.writing"})),
}

# The one restricted surface whose values may still be handed to
# another API as data (interpolated into an f-string, passed to an
# enumerated str method). The profiler does exactly that with the
# frames and columns pandas returns, and E1 was written around it. The
# E8 and E9 surfaces are NOT on this list: the only operation permitted
# on a drawn word is int(), and a generator, an array or a writer
# handed to a formatting protocol would run library code this audit
# never enumerated.
_SURFACES_OPEN_AS_DATA = frozenset({"pandas"})

# The five argument names of the one permitted draw, in positional
# order (Generator.integers(low, high, size, dtype, endpoint) on every
# supported numpy version). Each must hold a first-party value: the
# method name being permitted says nothing about what the library does
# with an OBJECT placed in one of these positions, and every one of
# them is read through a protocol -- low, high and size through
# __index__, size also as a shape tuple through iteration, dtype
# through the dtype constructor, endpoint through __bool__.
_DRAW_METHOD = "integers"
_DRAW_SLOTS = ("low", "high", "size", "dtype", "endpoint")

# Built-in calls whose result is a plain built-in whole number whatever
# they were handed: int() and len() each return an exact int, never the
# argument and never an object of the caller's choosing. This is the
# origin E8 names as the END of a library value's life -- `int(word)`
# is the one operation permitted on a drawn word -- and it is also what
# a first-party argument rule can accept without asking where the
# number came from. Note what it does NOT claim: int(x) runs x's own
# __index__ or __int__ first, so a caller's object still runs its own
# method there, in the caller's process (residual 1).
_VALUE_CERTAIN_BUILTINS = {"int", "len"}

# The origin recording "a plain built-in whole number this audit
# watched being made".
_NUMBER = ("number", "")

# The origin recording "an open handle on the locally validated output
# target". It starts at .open() on a validated path and nowhere else,
# so it cannot be manufactured from a caller-supplied object (E9).
_LOCALHANDLE = ("localhandle", "")

# THE HANDLE WRITTEN A PIECE AT A TIME (plan P4-D415, lane SG): the two
# methods the output handle answers to, with how many positional
# arguments each takes, and the one module where it answers to them.
# `writing` writes the twin's text through the handle a piece at a time
# so the text is never made whole; everywhere else the handle answers
# to nothing, as before.
_LOCALHANDLE_METHODS: "dict[str, int]" = {"close": 0, "write": 1}
_LOCALHANDLE_WRITERS = frozenset({"synthtwin.writing"})

# Origin kinds a value may carry and still be read, stored, or returned
# without a message of its own. Every kind this audit records belongs
# here; what each kind may be USED for is decided by the rules that
# grant, not by this list.
_VALUE_ORIGIN_KINDS = {
    "def",
    "instance",
    "literal",
    "localhandle",
    "localpath",
    "number",
    "result",
    "str",
    "unknown",
}

# Origin kinds that are first-party by construction: a literal written
# in the scanned source, text this audit watched being built, a whole
# number int() or len() produced, or the result of a scanned def or
# class. An "instance" kind qualifies only when the API that produced
# it is one of this package's own functions -- see _is_first_party.
_FIRST_PARTY_ORIGIN_KINDS = {"literal", "number", "result", "str"}


def _surface_key(origin: str) -> "str | None":
    """Which restricted surface an api-instance origin belongs to.

    Accepts the dotted origin path recorded for an api-instance.
    Returns the exact-path key when the per-origin table names it, the
    library key when the first component is a restricted library, and
    None when the value is an ordinary api-instance under policy case
    (b). Deterministic: a pure table lookup. Raises nothing.
    """
    if origin in _RESTRICTED_SURFACES:
        return origin
    library = origin.partition(".")[0]
    if library in _RESTRICTED_INSTANCE_METHODS:
        return library
    return None


def _surface_methods(key: str) -> "frozenset[str]":
    """The method names permitted on one restricted surface."""
    if key in _RESTRICTED_SURFACES:
        return _RESTRICTED_SURFACES[key][0]
    return _RESTRICTED_INSTANCE_METHODS[key]


def _surface_attributes(key: str) -> "frozenset[str]":
    """The attribute names readable on one restricted surface."""
    if key in _RESTRICTED_SURFACES:
        return _RESTRICTED_SURFACES[key][1]
    return _RESTRICTED_INSTANCE_ATTRIBUTES[key]


def _surface_description(key: str) -> str:
    """The plain-language name a violation message uses for a surface."""
    return _SURFACE_DESCRIPTIONS.get(key, "a value produced by " + key)


def _element_origin(origin: str) -> str:
    """The origin an element taken out of `origin` carries.

    A surface with no entry in _RESTRICTED_ELEMENT keeps its own origin,
    which is how a selected pandas column stays a pandas object.
    """
    return _RESTRICTED_ELEMENT.get(origin, origin)


def _is_first_party(kind: str, origin: str) -> bool:
    """True when one origin names a value this package built itself.

    Accepts one (kind, origin) member of an origin set. A literal, text
    this audit watched being built, an int()/len() result, and the
    result of a scanned def or class qualify; so does an api-instance
    whose producing API is one of this package's own functions, because
    every statement inside those functions is scanned under these same
    rules. Nothing else does -- above all not the unknown member, which
    is what a caller's value carries. Deterministic; raises nothing.
    """
    if kind in _FIRST_PARTY_ORIGIN_KINDS:
        return True
    if kind != "instance":
        return False
    return origin == _FIRST_PARTY_ROOT or origin.startswith(_FIRST_PARTY_ROOT + ".")


# APIs that open whatever they are handed, including a URL. Each may
# appear ONLY as the direct target of a call -- never stored, passed, or
# placed in a callback slot -- and the value it is handed must be
# traceable, inside the same function, to validate_local_path. This is
# the enforcement behind the fence P1-D2.1 describes; round 1 found the
# claim resting on nothing but the order the current source happens to
# be written in.
_FENCED_APIS = frozenset(
    {
        "pandas.read_csv",
        "pyarrow.csv.read_csv",
        # Lane FORMATS: each opens the path it is handed.
        "pyarrow.parquet.read_table",
        "pyreadstat.read_dta",
        "pyreadstat.read_sas7bdat",
        "pyreadstat.read_sav",
        "pyreadstat.read_xport",
    }
)

# APIs that may appear ONLY as the function of a call written in one
# place (lane DEP-1, plan P4-D410): numba.njit is the decorator call
# `@numba.njit(fastmath=False, parallel=False, cache=False)` over the
# kernel and nothing else, so a bare `@numba.njit`, a stored reference
# or a call that is not a decorator is refused.
_CALL_ONLY_APIS = frozenset({"numba.njit"})

_LOCAL_PATH_VALIDATOR = "synthtwin.paths.validate_local_path"

# The origin recording "this value came from validate_local_path".
_LOCALPATH = ("localpath", "")

# Origin kinds accepted as ARGUMENTS of an enumerated str-method call
# (policy case (a)): a value built by an allowlisted API, a value
# returned by a scanned def or class, a name bound only to literals,
# or a gate-checked string. Everything else -- the unknown member above
# all -- is rejected, because str.format invokes the formatting
# protocol of what it is handed.
_SAFE_DATA_ARGUMENT_KINDS = {"instance", "literal", "localpath", "result", "str"}


def _is_safe_data(kind: str, origin: str) -> bool:
    """True when one origin may be handed to another API as data.

    Accepts one (kind, origin) member of an origin set. The kinds are
    the enumerated ones above, with one exception set apart from them:
    an api-instance belonging to a restricted surface is data only if
    that surface is open as data (pandas, which the profiler formats
    and reports on). A generator, a drawn array, a drawn word and a CSV
    writer are not: formatting one runs the library's own __format__ or
    __str__, and E8 permits exactly one operation on a drawn word,
    which is int(). Deterministic; raises nothing.
    """
    if kind not in _SAFE_DATA_ARGUMENT_KINDS:
        return False
    if kind != "instance":
        return True
    key = _surface_key(origin)
    return key is None or key in _SURFACES_OPEN_AS_DATA

# The only decorators after which the decorated name still holds the
# definition written under it. A decorator REBINDS that name to
# whatever it returns, so "@something" above a def or a class is a
# store like any other, and a name this audit read as a scanned
# definition could hold anything at all (review item P1-R6-F4).
# dataclasses.dataclass hands back the very class it was given;
# staticmethod, classmethod and property return the built-in wrapper
# around the scanned function, which adds no call target this audit
# cannot already see. Every other decorator leaves the decorated name
# carrying the unknown member, so calls through it are rejected.
# Adding a name here is a policy decision reviewed against the threat
# model, not a routine code change.
_DEFINITION_PRESERVING_DECORATORS = {
    "classmethod",
    "dataclasses.dataclass",
    # Lane DEP-1 (plan P4-D410): numba's dispatcher runs the compiled form
    # of exactly the scanned body under it -- every statement of which is
    # read under these same rules -- and the argument rule holds the
    # decorator to the one form with no fast-math, no threads and no
    # cache.
    "numba.njit",
    "property",
    "staticmethod",
}

# Every allowed external API that can INVOKE one of its arguments,
# mapped to its exact callable-accepting slots: a frozenset of keyword
# names plus a dict of positional index -> slot name (positions are
# counted at the call site, so an instance method's self never
# counts). The allowlisted world is closed and the module docstring
# carries the complete per-name audit behind this table; adding an
# entry is a policy decision reviewed against the threat model, not a
# routine code change. The "iter" entry applies only to the
# two-argument form (handled at the call site); one-arg iter takes
# plain data. The sys entries (settrace, setprofile, addaudithook,
# set_asyncgen_hooks, call_tracing) are a second layer: the sys
# attribute enumeration already rejects every one of them.
_CALLBACK_SLOTS: "dict[str, tuple[frozenset[str], dict[int, str]]]" = {
    "argparse.ArgumentParser": (
        frozenset({"formatter_class"}),
        {5: "formatter_class"},
    ),
    "argparse.ArgumentParser.add_argument": (
        frozenset({"action", "type"}),
        {},
    ),
    "argparse.ArgumentParser.add_subparsers": (
        frozenset({"action", "parser_class"}),
        {},
    ),
    "argparse.ArgumentParser.register": (frozenset({"object"}), {2: "object"}),
    "csv.reader": (frozenset({"dialect"}), {1: "dialect"}),
    # Extension E9. The shipped table enumerated csv.reader alone, and
    # the generic callable check does not stand in for this entry: it
    # rejects functions and lambdas, while a dialect is a caller-derived
    # DATA object the library instantiates and reads settings from. Both
    # argument forms are covered, because csv.writer takes the dialect
    # positionally as well as by keyword.
    "csv.writer": (frozenset({"dialect"}), {1: "dialect"}),
    "dataclasses.asdict": (frozenset({"dict_factory"}), {}),
    "dataclasses.astuple": (frozenset({"tuple_factory"}), {}),
    "dataclasses.field": (frozenset({"default_factory"}), {}),
    "dataclasses.make_dataclass": (
        frozenset({"bases", "decorator", "namespace"}),
        {},
    ),
    "filter": (frozenset(), {0: "function"}),
    "iter": (frozenset(), {0: "function"}),
    "json.JSONDecoder": (
        frozenset(
            {
                "object_hook",
                "object_pairs_hook",
                "parse_constant",
                "parse_float",
                "parse_int",
            }
        ),
        {},
    ),
    "json.JSONEncoder": (frozenset({"default"}), {}),
    "json.dump": (frozenset({"cls", "default"}), {}),
    "json.dumps": (frozenset({"cls", "default"}), {}),
    "json.load": (
        frozenset(
            {
                "cls",
                "object_hook",
                "object_pairs_hook",
                "parse_constant",
                "parse_float",
                "parse_int",
            }
        ),
        {},
    ),
    "json.loads": (
        frozenset(
            {
                "cls",
                "object_hook",
                "object_pairs_hook",
                "parse_constant",
                "parse_float",
                "parse_int",
            }
        ),
        {},
    ),
    "map": (frozenset(), {0: "function"}),
    "max": (frozenset({"key"}), {}),
    "min": (frozenset({"key"}), {}),
    "pandas.read_csv": (
        frozenset(
            {
                "converters",
                "date_format",
                "date_parser",
                "dialect",
                "dtype",
                "engine",
                "on_bad_lines",
                "skiprows",
                "storage_options",
                "usecols",
            }
        ),
        {},
    ),
    "pathlib.Path.walk": (frozenset({"on_error"}), {1: "on_error"}),
    # Lane DEP-1 (plan P4-D410): ParseOptions calls the handler it is
    # given for every row it cannot parse; the argument rule refuses the
    # keyword outright as well.
    "pyarrow.csv.ParseOptions": (frozenset({"invalid_row_handler"}), {}),
    "print": (frozenset({"file"}), {}),
    "sorted": (frozenset({"key"}), {}),
    "sys.addaudithook": (frozenset(), {0: "hook"}),
    "sys.call_tracing": (frozenset(), {0: "function"}),
    "sys.set_asyncgen_hooks": (
        frozenset({"finalizer", "firstiter"}),
        {0: "firstiter", 1: "finalizer"},
    ),
    "sys.setprofile": (frozenset(), {0: "function"}),
    "sys.settrace": (frozenset(), {0: "function"}),
}

# sys.modules and sys.path per the plan; the other three are the rest of
# the interpreter's import machinery reachable through sys.
_SYS_BANNED = (
    "sys.modules",
    "sys.path",
    "sys.meta_path",
    "sys.path_hooks",
    "sys.path_importer_cache",
)

# `os.isatty` joins them for plan P4-D19: `synthtwin profile` asks the
# person which digit columns are coding systems, and asking is only
# right where somebody is at the keyboard. It takes a file descriptor
# and returns a bool -- it opens nothing, names no path, and reads no
# content -- and it is reachable in ONE attribute step, which
# `sys.stdin.isatty` is not.
#
# `os.sysconf` joins them for plan P4-D397: `synthtwin doctor` weighs a
# table's file size against this computer's total memory, and the
# standard library reports that memory nowhere else without starting a
# program or calling native code. It takes the NAME of a configuration
# value -- the doctor asks for SC_PHYS_PAGES and SC_PAGE_SIZE -- and
# returns an integer; it opens nothing, names no path, takes no
# callable and loads nothing. On Windows it does not exist, and the
# doctor says the memory could not be read.
_OS_ALLOWED_EXACT = {
    "os.fspath",
    "os.getcwd",
    "os.lstat",
    "os.isatty",
    "os.sysconf",
    # Lane ARR-a, 2026-11-05 (plan P4-D466): see _OS_SCOPED.
    "os.cpu_count",
}

# Lane ARR-a, 2026-11-05 (plan P4-D466; LANE I4m RULINGS 26 (5) and LANE
# ARR RULINGS 1 (3)): THE COMPUTER'S READER. Before any hour of work the
# shipped command will tell the person what the run needs and whether this
# computer is enough, so it reads the installed memory and the number of
# processors, and both are read in synthtwin.computer alone. os.cpu_count
# takes no argument and returns a whole number or None (the logical
# processors); it opens nothing, names no path, takes no callable and
# loads nothing. os.sysconf keeps its audit above (P4-D397) and its
# argument rule holds it to the two memory names. NOT admitted:
# os.process_cpu_count (Python 3.13 and later alone), os.sched_getaffinity
# (Linux alone), multiprocessing.cpu_count (a forbidden module). On Windows
# os.sysconf does not exist and no standard-library route reads the memory
# without a native call: the reader says None, and the check says so in
# plain words.
_OS_SCOPED: "dict[str, frozenset[str]]" = {
    "os.cpu_count": frozenset({_COMPUTER}),
    "os.sysconf": frozenset({_COMPUTER}),
}


def _os_scope_message(dotted: str) -> str:
    return (
        "uses '" + dotted + "', which reads this computer and is admitted "
        "for " + ", ".join(sorted(_OS_SCOPED[dotted])) + " only (plan "
        "P4-D466): the installed memory and the number of processors are "
        "read in one small module and handed on as whole numbers. Call "
        "synthtwin.computer's installed_memory() or processor_count() "
        "instead."
    )

# Attribute names that are known to name modules when reached through
# another module's namespace (allowed modules re-export several of
# these: os.path holds os and sys, pathlib holds os, json holds its
# decoder/encoder/scanner submodules, and so on). Reaching one module
# through another module's attribute is never allowed, from any root,
# including the package's own modules (synthtwin.paths.os is how
# synthtwin.paths sees its own import of os).
_MODULE_ATTR_BLOCK = {
    "abc",
    "argparse",
    "cffi",
    "codecs",
    "collections",
    "contextlib",
    "copy",
    "copyreg",
    "csv",
    "ctypes",
    "dataclasses",
    "decoder",
    "email",
    "encoder",
    "enum",
    "errno",
    "fnmatch",
    "functools",
    "genericpath",
    "glob",
    "importlib",
    "inspect",
    "io",
    "itertools",
    "json",
    "keyword",
    "math",
    "multiprocessing",
    "nt",
    "ntpath",
    "numpy",
    "operator",
    "os",
    "pandas",
    "path",
    "pathlib",
    "pickle",
    "posix",
    "posixpath",
    "random",
    "re",
    "reprlib",
    "scanner",
    "shutil",
    "socket",
    "stat",
    "string",
    "struct",
    "subprocess",
    "sys",
    "tempfile",
    "textwrap",
    "threading",
    "time",
    "types",
    "typing",
    "unicodedata",
    "warnings",
    "zipfile",
}

# Bare-name call targets that are accepted without a traced origin:
# built-in constructors, plain data helpers, and the exception types
# product code may raise. Nothing on this list can start a program,
# open a connection, load code, or reach an attribute by computed name.
# `input` IS CLEARED HERE AND `eval` IS NOT, and the difference is the
# whole reason this list can hold it (plan P4-D19). Python 2's `input`
# evaluated what it read, which is why a policy against dynamic code
# would refuse it; Python 3's returns the line as text and runs
# nothing. What synthtwin does with that text is compare it to the
# words `1`, `2`, `3` and to the table's own column names.
_ALLOWED_CALL_BUILTINS = {
    "abs",
    "input",
    "all",
    "any",
    "bool",
    "bytearray",
    "bytes",
    "chr",
    "dict",
    "divmod",
    "enumerate",
    "filter",
    "float",
    "format",
    "frozenset",
    "hash",
    "hex",
    "int",
    "isinstance",
    "issubclass",
    "iter",
    "len",
    "list",
    "map",
    "max",
    "min",
    "next",
    "oct",
    "ord",
    "print",
    "range",
    "repr",
    "reversed",
    "round",
    "set",
    "slice",
    "sorted",
    "str",
    "sum",
    "tuple",
    "zip",
    "Exception",
    "FileNotFoundError",
    "IndexError",
    "KeyError",
    "NotImplementedError",
    "OSError",
    "PermissionError",
    "RuntimeError",
    "StopIteration",
    "TypeError",
    "ValueError",
}

_ALLOWLIST_NOTE = (
    "The Phase 0 allowlist (plan D6.2) permits only: argparse, "
    "dataclasses, json, pathlib, typing, sys (never sys.modules or "
    "sys.path), os.path plus os.fspath, os.getcwd, os.lstat, "
    "os.isatty, os.sysconf and "
    "read-only os.environ, and importlib.metadata.version() -- and "
    "within each module only the attribute names enumerated in this "
    "scanner. Adding anything is a plan-level decision, not a code "
    "change."
)


def _is_dunder(name: str) -> bool:
    return len(name) > 4 and name.startswith("__") and name.endswith("__")


def _parameters_of(args: ast.arguments) -> "list[ast.arg]":
    """Every parameter a def or lambda declares, in one list."""
    named = list(args.posonlyargs) + list(args.args) + list(args.kwonlyargs)
    if args.vararg is not None:
        named.append(args.vararg)
    if args.kwarg is not None:
        named.append(args.kwarg)
    return named


def _chain_parts(node: ast.AST) -> "list[str] | None":
    """Return ["root", "attr", ...] for a pure Name/Attribute chain.

    Returns None when the expression is anything else (a call result, a
    subscript result, a literal, ...).
    """
    parts: list[str] = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        parts.reverse()
        return parts
    return None


def _plain_target_names(target: ast.AST) -> "list[str] | None":
    """Every name a loop target binds, or None if it binds elsewhere.

    Accepts the target of a `for` statement. Returns the plain names a
    target made of names, tuples, lists and starred names binds. Returns
    None when any part of the target writes into an object instead --
    `for row.field in rows`, `for row[0] in rows` -- because what that
    store leaves behind is not something this text settles, and the
    shipped treatment (bind the untraced member) is kept for it.
    Deterministic; raises nothing.
    """
    names: list[str] = []
    stack: list[ast.AST] = [target]
    while stack:
        current = stack.pop()
        if isinstance(current, ast.Name):
            names.append(current.id)
        elif isinstance(current, ast.Starred):
            stack.append(current.value)
        elif isinstance(current, (ast.Tuple, ast.List)):
            stack.extend(current.elts)
        else:
            return None
    return names


def _first_party_module_name(path: pathlib.Path) -> "str | None":
    """Dotted first-party module name for ``path``, or None.

    A file is first-party when a folder named exactly like the
    first-party root sits on its path. The LAST such folder is taken as
    the package root, because an outer folder (for example the
    repository folder itself) may carry the same name.
    """
    parts = path.parts
    root_index = None
    for index in range(len(parts) - 1):
        if parts[index] == _FIRST_PARTY_ROOT:
            root_index = index
    if root_index is None:
        return None
    stem = parts[-1].removesuffix(".py")
    pieces = list(parts[root_index:-1])
    if stem != "__init__":
        pieces.append(stem)
    return ".".join(pieces)


def _decorator_dotted(decorator: ast.AST) -> "str | None":
    """The dotted text of a decorator, or None when it is not written
    as a plain name or a pure dotted chain."""
    target = decorator.func if isinstance(decorator, ast.Call) else decorator
    parts = _chain_parts(target)
    return ".".join(parts) if parts else None


def _module_bindings(
    tree: ast.Module,
) -> "tuple[set[str], set[str], set[str]]":
    """Split one module's top-level names into (defined, imported,
    unsettled).

    ``defined`` holds the names the module genuinely defines: def,
    class, and plain assignments to a bare name, anywhere at module
    level (including inside if/try blocks, which still bind module
    names). ``imported`` holds every name the module itself imported.
    A name in both sets counts as imported, because the source text
    alone cannot prove the assignment replaced the imported object.
    Nested function, class, and lambda bodies bind nothing at module
    level and are not entered.

    ``unsettled`` is the SAME position-blind rule applied one module
    over (review item P1-R6-F4). A sibling's exported name is trusted
    by the module that imports it, and that trust rests on the sibling
    binding the name ONCE, by a definition or a plain assignment. A
    sibling that binds it a second time anywhere at module level, or
    binds it through a form whose value this audit cannot read (a loop
    variable, a `with ... as`, an `except ... as`, a match capture, a
    walrus, an unpacking, an augmented assignment, a `del`), or hands
    the definition to a decorator that does not give it back, exports
    something the importing module cannot be told. Every such name is
    listed here, and the importing side withdraws trust from it rather
    than reading the first binding and stopping. Without this, a
    sibling could define `validate_local_path` and rebind it on its
    last line, and the module that imported it went on treating what
    the rebinding returns as a validated local path.
    """
    defined: set[str] = set()
    imported: set[str] = set()
    counts: dict[str, int] = {}
    shaky: set[str] = set()
    decorated: list[tuple[str, list[ast.expr]]] = []

    def note(name: str) -> None:
        counts[name] = counts.get(name, 0) + 1

    stack: list[ast.AST] = list(tree.body)
    while stack:
        node = stack.pop()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            defined.add(node.name)
            note(node.name)
            if node.decorator_list:
                decorated.append((node.name, list(node.decorator_list)))
        elif isinstance(node, ast.Lambda):
            continue
        elif isinstance(node, ast.Import):
            for alias in node.names:
                name = alias.asname or alias.name.partition(".")[0]
                imported.add(name)
                note(name)
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if alias.name != "*":
                    name = alias.asname or alias.name
                    imported.add(name)
                    note(name)
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    defined.add(target.id)
                    note(target.id)
                else:
                    stack.append(target)
            stack.append(node.value)
        elif isinstance(node, ast.AnnAssign):
            if isinstance(node.target, ast.Name) and node.value is not None:
                defined.add(node.target.id)
                note(node.target.id)
            elif not isinstance(node.target, ast.Name):
                stack.append(node.target)
            if node.value is not None:
                stack.append(node.value)
        elif isinstance(node, ast.Name):
            if isinstance(node.ctx, (ast.Store, ast.Del)):
                # A store this walk reached through some other
                # statement: a loop variable, an unpacking, an
                # augmented assignment, a `del`.
                shaky.add(node.id)
                note(node.id)
        elif isinstance(node, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar)):
            if node.name is not None:
                shaky.add(node.name)
                note(node.name)
            stack.extend(ast.iter_child_nodes(node))
        elif isinstance(node, ast.MatchMapping):
            if node.rest is not None:
                shaky.add(node.rest)
                note(node.rest)
            stack.extend(ast.iter_child_nodes(node))
        elif isinstance(node, ast.NamedExpr):
            if isinstance(node.target, ast.Name):
                shaky.add(node.target.id)
                note(node.target.id)
            stack.append(node.value)
        else:
            stack.extend(ast.iter_child_nodes(node))

    unsettled = shaky | {name for name, count in counts.items() if count > 1}
    for name, decorators in decorated:
        for decorator in decorators:
            dotted = _decorator_dotted(decorator)
            if dotted not in _DEFINITION_PRESERVING_DECORATORS:
                unsettled.add(name)
                continue
            # The decorator is one of the enumerated few, PROVIDED the
            # name it is written under still means what it reads as in
            # this module.
            root = dotted.partition(".")[0]
            if "." in dotted:
                if root in unsettled or root not in imported:
                    unsettled.add(name)
            elif root in defined or root in imported or root in shaky:
                unsettled.add(name)
    return defined - imported, imported, unsettled


def _primitive_message(name: str) -> str:
    if name in _REFLECTION_PRIMITIVES:
        return (
            "uses the reflection primitive '" + name + "', which can "
            "reach any function or attribute through a name computed "
            "while the program runs. That defeats this offline audit; "
            "call what you need by its direct, written-out name instead."
        )
    return (
        "uses '" + name + "', which can turn text into running code. "
        "That defeats this offline audit and is never allowed in "
        "synthtwin source."
    )


def _forbidden_module_message(name: str, how_used: str) -> str:
    return (
        how_used + " '" + name + "', which can "
        + _FORBIDDEN_MODULES[name]
        + ". synthtwin promises never to do that; remove it."
    )


def _bare_module_message(dotted: str) -> str:
    return (
        "refers to the module '" + dotted + "' as a bare value. Module "
        "objects passed through variables or containers can hide what "
        "gets called later; write the full dotted access (for example "
        "os.path.join) instead."
    )


def _module_hop_message(dotted: str, part: str) -> str:
    return (
        "uses '" + dotted + "': the attribute '" + part + "' names a "
        "module reached through another module's namespace. This audit "
        "accepts only APIs named directly on an allowlisted module, "
        "never a module re-exported by another module; import what you "
        "need directly from the allowlist instead."
    )


def _private_hop_message(dotted: str, part: str) -> str:
    return (
        "uses '" + dotted + "': the attribute '" + part + "' starts "
        "with an underscore. Underscore names are a module's internal "
        "machinery and often alias other modules; they are not part of "
        "any allowlisted API."
    )


def _deep_chain_message(dotted: str, prefix: str) -> str:
    return (
        "uses '" + dotted + "', which steps more than one attribute "
        "past the module '" + prefix + "'. Reading the source can "
        "verify only a single, directly named attribute of a module; "
        "anything deeper can reach objects this audit never cleared. "
        "Name the API you need in one step."
    )


def _unknown_call_message(name: str) -> str:
    return (
        "calls '" + name + "', but on at least one path '" + name + "' "
        "may hold a value this audit cannot trace to any function or "
        "class defined in the scanned code, to an allowlisted import, "
        "or to the fixed list of accepted built-ins. A function passed "
        "around as a value (a callback) cannot be checked by reading "
        "the source, and a possibility once recorded is never "
        "discarded, so Phase 0 synthtwin source must call every "
        "function by its written-out name."
    )


def _localhandle_message(method: str) -> str:
    return (
        "calls the method '" + method + "' on the output handle opened on "
        "the validated output target. Only synthtwin.writing writes "
        "through it, with write(text) and close(), and nothing else of "
        "it is reachable (plan P4-D415): any other method, an argument "
        "by name or expanded, or the same calls in another module, could "
        "read the file back, move within it or write it from code that "
        "writes nothing."
    )


def _localhandle_attribute_message(name: str) -> str:
    return (
        "reads the attribute '" + name + "' of the output handle opened "
        "on the validated output target. The handle answers to write(text) "
        "and close() in synthtwin.writing and to no attribute anywhere "
        "(plan P4-D415): its buffer would write past the text it is "
        "handed, and nothing else of it is needed to write a file."
    )


def _unknown_method_message(method: str) -> str:
    return (
        "calls the method '" + method + "' on a value this audit "
        "cannot trace to any allowlisted API and cannot read as a "
        "string. A caller-supplied object may define a method of any "
        "name to do anything, so no method call on an untraced value "
        "is accepted. Build the value from an allowlisted API, or "
        "check that the value is a string first with the exact type "
        "gate 'if not isinstance(name, str): raise ...' at the top of "
        "the function."
    )


def _fenced_reference_message(dotted: str) -> str:
    return (
        "names '" + dotted + "' somewhere other than directly as the "
        "function of a call. This API opens whatever it is handed, a "
        "local file or a URL alike, so it may never be stored in a "
        "variable, handed to another function, or placed in a callback "
        "slot: written that way, this audit cannot see what it would "
        "open. Call it by its full name at the point of use."
    )


def _fenced_argument_message(dotted: str) -> str:
    return (
        "hands '" + dotted + "' a first argument this audit cannot "
        "trace to validate_local_path. This API opens whatever it is "
        "handed, and a path-shaped object is not enough -- "
        "pathlib.Path('https://host/f.csv') still enters the library's "
        "URL branch, because the library turns it back into text before "
        "it decides. The argument must be a plain name bound in this "
        "same function to pathlib.Path(v), where v is the result of "
        "validate_local_path."
    )


def _restricted_attribute_message(name: str, key: str) -> str:
    allowed = sorted(_surface_attributes(key))
    listed = ", ".join(allowed) if allowed else "none at all"
    return (
        "reads the attribute '" + name + "' of " + _surface_description(key)
        + ". Attributes of these objects reach capability without a "
        "call in sight -- a data frame's style, an array's data -- so "
        "only the enumerated ones may be read: " + listed + "."
    )


def _scope_escape_message(keyword: str) -> str:
    return (
        "uses '" + keyword + "'. It rebinds a name that belongs to "
        "another scope, which lets a value change identity between the "
        "place this audit reads it and the place it is used. synthtwin "
        "source passes values as arguments and returns them instead."
    )


def _type_parameter_message() -> str:
    return (
        "declares type parameters in square brackets ('def name[T](...)' "
        "or 'class Name[T]:'). Those names live in a scope of their own "
        "that Python evaluates lazily, and this audit does not read that "
        "scope, so a name written there could quietly stand in for an "
        "import for the whole body. Phase 0 synthtwin source writes "
        "plain definitions without them."
    )


def _type_alias_message() -> str:
    return (
        "uses a 'type' alias statement. What is written after the '=' is "
        "not evaluated there: Python keeps it and evaluates it later, on "
        "first use, in a scope of its own. What its names refer to at "
        "that moment cannot be read from this line, so this audit "
        "refuses the form rather than guess. Write the alias with a "
        "plain '=' instead."
    )


def _comprehension_target_message() -> str:
    return (
        "writes a comprehension's loop variable into an attribute or a "
        "subscript ('for obj.field in items'). That store lands on some "
        "object outside the comprehension, at a moment this audit "
        "cannot place, so what the name holds afterwards cannot be read "
        "from the source. Loop over plain names and assign afterwards."
    )


def _restricted_instance_message(method: str, key: str) -> str:
    allowed = sorted(_surface_methods(key))
    listed = ", ".join(allowed) if allowed else "none at all"
    return (
        "calls the method '" + method + "' on " + _surface_description(key)
        + ". Objects like this one carry methods that reach the network "
        "and the filesystem on their own (a data frame can write to a "
        "database or a URL; an array, and every word taken out of one, "
        "can write itself to a file), so only an enumerated method may "
        "be called on it. Methods permitted on this value: " + listed
        + ". Read what you need with a subscript or an operator, turn a "
        "drawn word into a plain number with int(), and pass values to "
        "the enumerated module-level functions."
    )


def _numpy_surface_message(dotted: str) -> str:
    return (
        "uses '" + dotted + "'. From numpy only the module numpy.random "
        "and, inside it, the single name numpy.random.default_rng are "
        "allowed (extension E7): one random stream, made once from the "
        "seed; and, in the audited array helper synthtwin.arrays alone, "
        "the ten array names plan P4-D466 enumerates (frombuffer, zeros, "
        "argsort, bincount, cumsum, where, flatnonzero, concatenate, min "
        "and max). Every other numpy name -- every other array "
        "constructor, every reduction, every reader and writer, and every "
        "other submodule -- is outside the allowlist, and adding one is a "
        "plan-level decision rather than a code change."
    )


def _library_root_message(dotted: str, root: str) -> str:
    admitted = " and ".join(_LIBRARY_ROOTS[root])
    return (
        "uses '" + dotted + "'. From " + root + " only the enumerated "
        "names of " + admitted + " are allowed (plan P4-D410), each "
        "entered one at a time with its capability audit and its zones. "
        "Every other name of " + root + " -- every other submodule, "
        "reader, writer, file system, network client and reduction -- is "
        "outside the allowlist, and adding one is a plan-level decision "
        "rather than a code change."
    )


def _argument_rule_message(dotted: str, detail: str) -> str:
    return (
        "calls '" + dotted + "' " + detail + " (plan P4-D409 part 3 (d), "
        "lane DEP-1's plan P4-D410). The argument rules hold each "
        "admitted library call to the one form whose behaviour was "
        "audited, so that no thread, process, clock or cache decides "
        "what the program does."
    )


def _call_only_message(dotted: str) -> str:
    return (
        "names '" + dotted + "' somewhere other than as the decorator "
        "call written over the polish kernel, "
        "@numba.njit(fastmath=False, parallel=False, cache=False) "
        "(plan P4-D409 part 4). Stored, handed on, called on a function "
        "or written bare, it compiles code this audit never read, under "
        "settings it never saw."
    )


def _compiled_reference_message(name: str) -> str:
    return (
        "uses the compiled kernel function '" + name + "' other than by "
        "calling it (plan P4-D409 part 4; lane DEP-1's plan P4-D410). "
        "What numba.njit makes is a dispatcher, not the function written "
        "under it: it carries the compiler's settings (`targetoptions`), "
        "the uncompiled body (`py_func`) and the means to compile again, "
        "and writing fast-math into its settings compiled the kernel "
        "with fast-math (measured on numba 0.68.0). Stored, handed on, "
        "or read or written through an attribute, it escapes the one "
        "audited form, so the compiled function is called and nothing "
        "else. A plain-Python name that shares its spelling is renamed."
    )


# The attributes through which a numba dispatcher is compiled again, or
# read beneath its compiled form: its compiler's settings, its compiler,
# its uncompiled body, its cache and its compiled overloads (lane
# DEP-1's repair 2, plan P4-D410). getattr, setattr, vars and every
# double-underscore name are refused already, so a written attribute is
# the one way to reach them, and these names are refused wherever they
# are written, on whatever object: a dispatcher that reached a name this
# audit does not hold to calls still cannot be given fast-math.
_DISPATCHER_ATTRIBUTES = frozenset(
    {
        "_cache",
        "_compiler",
        "disable_compile",
        "enable_caching",
        "get_compile_result",
        "overloads",
        "py_func",
        "recompile",
        "targetoptions",
    }
)


def _dispatcher_attribute_message(name: str) -> str:
    return (
        "names the attribute '" + name + "', which a numba dispatcher "
        "carries: its compiler's settings, its compiler, its uncompiled "
        "body, its cache or its compiled forms (plan P4-D409 part 4; lane "
        "DEP-1's plan P4-D410). The name is refused on whatever object it "
        "is written, so a compiled function that reached a name this "
        "audit does not hold to calls still cannot be compiled again with "
        "fast-math. A first-party attribute that shares the spelling is "
        "renamed."
    )


def _kernel_closure_message(kind: str) -> str:
    return (
        "writes " + kind + " inside a compiled kernel function (plan "
        "P4-D409 part 4; lane DEP-1's plan P4-D410). A function made "
        "inside compiled code comes back to Python as a dispatcher of its "
        "own, under a name this audit does not hold to calls: returned "
        "from the kernel and given fast-math through its settings, it "
        "changed a product's last bits (measured on numba 0.68.0, the "
        "Codex review of lane DEP-1). A compiled function returns data; "
        "a helper it needs is a compiled function of its own, written at "
        "the top level of the module."
    )


def _argument_rule_reference_message(dotted: str) -> str:
    return (
        "names '" + dotted + "' other than as the function of a call "
        "written in place (plan P4-D409 part 3 (d); lane DEP-1's plan "
        "P4-D410). Its argument rule reads the arguments where the call "
        "is written; handed to map, stored or passed on, it is called "
        "with arguments no rule read -- map(pandas.set_option, ...) set "
        "the string storage to pyarrow and map(milp, ...) ran the solver "
        "with no budget, both scanning clean before (the Codex review of "
        "lane DEP-1). Call it directly, with its arguments written out."
    )


# The calls whose result is the solver's own dictionary of floats (plan
# P4-D409 part 5; lane DEP-1's repair 2, plan P4-D410).
_SOLVER_RESULT_ORIGINS = frozenset({"scipy.optimize.milp"})


def _solver_result_message(subscripted: bool) -> str:
    if subscripted:
        action = "reads a member of the solver's result by subscription"
    else:
        action = (
            "hands the solver's result on (returned, passed to a call, "
            "put in a container, iterated, compared or formatted)"
        )
    return (
        action + " (plan P4-D409 part 5; lane DEP-1's plan P4-D410). "
        "scipy.optimize.milp returns a dictionary of HiGHS' own floats, "
        "and `found['x']` reads what `found.x` reads. What HiGHS "
        "exhibits is re-checked in Python integers, and the result "
        "answers to no member until the adopting lane (MR, CHa) enters "
        "each one it reads, by attribute, with its audit: until then it "
        "is bound to a name and goes nowhere else, so no subscription, "
        "call, container or return carries a solver float out of the "
        "search."
    )


def _compiled_function_names(tree: ast.Module) -> "set[str]":
    """The names of the polish kernel's compiled functions, read from its text.

    Every def written at the top level of the module with a decorator
    above it. numba.njit is the decorator the kernel module exists for,
    and the argument rule admits it over a top-level def alone, so the
    set is read from the text, with no resolution an alias could fool,
    and errs only towards holding another decorated function of the
    kernel to calls as well (lane DEP-1, plan P4-D410).
    """
    return {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.decorator_list
    }


def _n_jobs_message() -> str:
    return (
        "passes 'n_jobs', which lets a library such as scikit-learn "
        "start pools of new processes through joblib (plan P4-D409 part "
        "3 (d)). synthtwin runs in one process; leave the argument out."
    )


def _n_jobs_text_message() -> str:
    return (
        "writes the text 'n_jobs', which reaches a library's n_jobs as "
        "the key of a dictionary of keywords expanded into a call, so it "
        "starts pools of new processes as the keyword does (plan P4-D409 "
        "part 3 (d)). synthtwin runs in one process; leave it out."
    )


def _draw_form_message(detail: str) -> str:
    return (
        "calls the one permitted draw, integers, " + detail + ". The "
        "draw has exactly five argument positions -- low, high, size, "
        "dtype, endpoint -- and this audit checks what is placed in "
        "each of them one by one, so every argument must be written out "
        "in its own place, by name or in order. Write the draw in the "
        "one form the generation method fixes."
    )


def _draw_argument_message(slot: str) -> str:
    return (
        "hands the '" + slot + "' argument of the one permitted draw a "
        "value this audit cannot trace to something this package built "
        "itself. The method name being permitted settles nothing about "
        "its arguments: the library reads every one of them through a "
        "protocol of the object it finds there (a whole number through "
        "__index__, a shape through iteration, a type name through the "
        "dtype constructor, a switch through __bool__), so a "
        "caller-supplied object placed in one of these positions runs "
        "its own code inside the library. Pass a literal, a name bound "
        "only to literals, a plain number made by int() or len(), or a "
        "value this package's own code returned."
    )


def _writer_handle_message() -> str:
    return (
        "builds a CSV writer over something other than the output file "
        "this run opened itself. csv.writer calls the write method of "
        "whatever object it is given, so a caller-supplied object in "
        "that position receives the twin instead of the file -- and "
        "nothing in this source text says where it would go. The handle "
        "must be opened here, from a path that passed "
        "validate_local_path and became a pathlib.Path: 'with "
        "destination.open(...) as handle' and then csv.writer(handle)."
    )


def _writer_row_message(method: str) -> str:
    return (
        "hands '" + method + "' rows this audit did not watch being "
        "built. The writer walks whatever it is given -- it iterates "
        "the rows, iterates each row, and turns each cell into text "
        "through that cell's own methods -- so a caller-supplied "
        "object handed here runs its own code inside the library. Write "
        "the rows out as a list or tuple of first-party values, build "
        "them in a comprehension whose element is one, or have one of "
        "this package's own functions return them."
    )


def _str_method_message(method: str) -> str:
    return (
        "calls the method '" + method + "' on a value this audit "
        "reads as text. Only the enumerated string data methods ("
        + ", ".join(sorted(_STR_METHODS))
        + ") are accepted there; any other name is not a call target "
        "this audit has cleared."
    )


def _unknown_method_argument_message(method: str) -> str:
    return (
        "passes a value this audit cannot fully resolve to the '"
        + method + "' method of a string receiver this audit "
        "accepted. str.format invokes the formatting protocol of "
        "what it is handed, so even on an accepted receiver the "
        "enumerated data methods accept only plain literals or "
        "values built under this audit's eyes (an allowlisted API's "
        "result, a scanned function's result). Pass a literal, or "
        "build the value from an allowlisted API first."
    )


def _builtin_shadow_message(name: str) -> str:
    return (
        "binds the name '" + name + "', which this audit accepts as a "
        "built-in call target. After a rebinding, code that looks "
        "like a checked built-in call -- or like the isinstance type "
        "gate that checks a parameter is a string -- could run "
        "something else entirely. Leave built-in names bound to "
        "Python's own built-ins and pick a different name."
    )


def _module_surface_message(dotted: str, prefix: str) -> str:
    return (
        "uses '" + dotted + "'. From " + prefix + " only the "
        "enumerated names ("
        + ", ".join(sorted(_ALLOWED_MODULE_ATTRS[prefix]))
        + ") are allowed: membership in an allowed module proves "
        "nothing about what an attribute can do, so every usable "
        "attribute is enumerated one by one. Adding a name is a "
        "policy decision reviewed against the threat model, not a "
        "routine code change."
    )


def _typing_evaluator_message(dotted: str) -> str:
    return (
        "uses '" + dotted + "', which turns annotation text into "
        "running code: a string annotation is compiled and evaluated "
        "to produce the object it names, so any expression written "
        "there runs. That is dynamic code execution and defeats this "
        "offline audit; it is never allowed in synthtwin source."
    )


def _callback_slot_message(callee: str, slot: str) -> str:
    return (
        "fills the callback slot '" + slot + "' of " + callee + " with "
        "a value this audit cannot clear. The library calls whatever "
        "sits in that slot, so only a plain literal, a directly named "
        "accepted built-in (for example str or int), or a directly "
        "named allowlisted API may appear there; a caller-supplied or "
        "computed callable, or a function of this package, would run "
        "outside anything this audit can see."
    )


def _unpacked_slot_message(callee: str, star: str) -> str:
    return (
        "expands '" + star + "' arguments into " + callee + ", an API "
        "with callback slots (argument positions whose value the "
        "library will call). Expansion hides which value lands in "
        "which slot, so this audit cannot confirm the callback slots "
        "stay empty; write each argument out explicitly."
    )


def _callable_argument_message(described: str) -> str:
    return (
        "passes " + described + " as an argument to a callee that is "
        "not defined in the scanned code. Outside code could keep the "
        "callable and run it at any time, in ways this audit cannot "
        "see; Phase 0 synthtwin source may hand functions only to its "
        "own scanned functions."
    )


def _reexport_message(module: str, name: str) -> str:
    return (
        "reaches '" + name + "' through '" + module + "', but '"
        + module + "' does not define '" + name + "': it merely "
        "imports it. Importing or reaching a name a sibling module "
        "itself imported would launder the sibling's own imports past "
        "this audit -- the object handed over is the real imported "
        "module or API, with all its power. Import what you need "
        "directly so the allowlist can check it."
    )


def _undefined_export_message(module: str, name: str) -> str:
    return (
        "reaches '" + name + "' through '" + module + "', but '"
        + module + "' does not define a top-level function, class, or "
        "plain assignment named '" + name + "'. Only names a sibling "
        "module genuinely defines can be verified from the source "
        "text; anything else is rejected."
    )


def _unsettled_export_message(module: str, name: str) -> str:
    return (
        "reaches '" + name + "' through '" + module + "', but '"
        + module + "' binds '" + name + "' more than once, or binds it "
        "through a form whose value cannot be read from the source "
        "text (a loop variable, a `with ... as`, an `except ... as`, a "
        "match capture, a walrus, an unpacking, a `del`, or a "
        "decorator that does not hand the definition back). Which of "
        "those bindings is in force when this name is used is not "
        "something the text settles, so it is refused rather than "
        "trusted. Give the exported name exactly one plain definition "
        "in '" + module + "'."
    )


def _unverified_reexport_message(module: str, name: str) -> str:
    return (
        "imports '" + name + "' from '" + module + "'. '" + name + "' "
        "is the name of a module, and the source of '" + module + "' "
        "is not part of this scan, so the import would hand over a "
        "whole module this audit never cleared. Import what you need "
        "directly so the allowlist can check it."
    )


def _attr_component_message(name: str, dotted: "str | None") -> "str | None":
    """Message for one attribute name in a chain, or None if it is fine."""
    if name in _ENTRY_POINT_TOKENS:
        return (
            "refers to '" + name + "'. Package entry points can "
            "load arbitrary code from any installed package "
            "(EntryPoint.load is a dynamic loader), so any "
            "reference is banned."
        )
    if name == "import_module":
        return (
            "calls or references importlib.import_module, which "
            "loads a module chosen while the program runs; this "
            "audit cannot see what it would load. Use a plain "
            "import statement from the allowlist instead."
        )
    if _is_dunder(name):
        return (
            "reads the double-underscore attribute '" + name + "'. "
            "These attributes expose Python's internal machinery "
            "(module tables, code objects, global state) and can "
            "reach code this audit cannot see; they are banned in "
            "synthtwin source."
        )
    if name in _DISPATCHER_ATTRIBUTES:
        return _dispatcher_attribute_message(name)
    if name == "load" and dotted != "json.load":
        return (
            "reads an attribute named 'load'. Only json.load is "
            "recognized; on anything else, 'load' can be a dynamic "
            "code loader (EntryPoint.load), so the audit rejects "
            "it."
        )
    return None


# THE BINDING GRAMMAR, TAKEN FROM PYTHON RATHER THAN FROM MEMORY.
#
# Every previous version of this audit carried a hand-written list of
# the store shapes it knew about, and every review round found the one
# shape left out of it. The list below is instead the complete set of
# places where Python's own grammar puts an IDENTIFIER inside a syntax
# node -- the ast module publishes that grammar in each node type's
# signature -- split into the fields that bind a name in some scope and
# the fields that name something else entirely. A companion test walks
# the ast module of the running interpreter and fails on any
# identifier field missing from both tables, so a shape a future Python
# adds is caught by a test here instead of by the next review.
#
# Fields that BIND a name. Everything reachable this way is either
# recorded before the scope is checked or refused outright; the
# treatment table below says which, and the same test holds each entry
# to a mutation that must go red.
_BINDING_IDENTIFIER_FIELDS: "dict[str, tuple[str, ...]]" = {
    "AsyncFunctionDef": ("name",),
    "ClassDef": ("name",),
    "ExceptHandler": ("name",),
    "FunctionDef": ("name",),
    "Global": ("names",),
    "MatchAs": ("name",),
    "MatchMapping": ("rest",),
    "MatchStar": ("name",),
    "Name": ("id",),
    "Nonlocal": ("names",),
    "ParamSpec": ("name",),
    "TypeVar": ("name",),
    "TypeVarTuple": ("name",),
    "alias": ("name", "asname"),
    "arg": ("arg",),
}

# Fields that hold an identifier WITHOUT binding a name in any scope,
# each with the reason it cannot be one.
_NON_BINDING_IDENTIFIER_FIELDS: "dict[str, tuple[str, ...]]" = {
    # 'value.attr' names an attribute of an object, not a scope name;
    # attribute stores are checked by the dotted-path policy instead.
    "Attribute": ("attr",),
    # 'from module import ...' names the module read FROM; the names it
    # binds live in the alias nodes under it.
    "ImportFrom": ("module",),
    # 'case Point(x=0)' names attributes of the matched object; the
    # names such a pattern binds live in the sub-patterns under it.
    "MatchClass": ("kwd_attrs",),
    # 'f(name=value)' names a parameter of the callee at a call site.
    "keyword": ("arg",),
}

# How each binding form above is modelled. "collected" means the
# pre-pass records it before any statement of its scope is checked,
# which is what keeps a body that runs later from being read against a
# half-built scope; "scope-local" means the name belongs to a scope
# this audit builds itself (a parameter list); "refused" means the form
# is reported as a violation instead of being modelled, because the
# scope it writes into is one this audit does not follow.
_BINDING_FORM_TREATMENT: "dict[str, str]" = {
    "AsyncFunctionDef": "collected",
    "ClassDef": "collected",
    "ExceptHandler": "collected",
    "FunctionDef": "collected",
    "Global": "refused",
    "MatchAs": "collected",
    "MatchMapping": "collected",
    "MatchStar": "collected",
    "Name": "collected",
    "Nonlocal": "refused",
    "ParamSpec": "refused",
    "TypeVar": "refused",
    "TypeVarTuple": "refused",
    "alias": "collected",
    "arg": "scope-local",
}

# The four comprehension forms. Each has a scope of its own in
# Python 3, and a generator expression's body runs only when something
# draws from it.
_Comprehension = ast.GeneratorExp | ast.ListComp | ast.SetComp | ast.DictComp
# One body whose reading was postponed: the def, async def, lambda, or
# comprehension node, plus the scope stack (scope dicts, then the flags
# saying which of them are class bodies and which are comprehension
# scopes) that was in force where it was written.
_Scopes = list[dict[str, set[tuple[str, str]]]]
_DeferredNode = (
    ast.FunctionDef | ast.AsyncFunctionDef | ast.Lambda | _Comprehension
)
_DeferredBody = tuple[_DeferredNode, _Scopes, _Scopes, list[bool], list[bool]]
# A statement that binds a name to something written under it.
_Definition = ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef


class _Checker(ast.NodeVisitor):
    """Walks one module and records policy violations."""

    def __init__(
        self,
        module_exports: "dict[str, tuple[set[str], set[str], set[str]]] | None" = None,
        first_party_modules: "set[str] | None" = None,
        module_name: str = "",
        zone: str = "",
    ) -> None:
        self.violations: list[tuple[int, str]] = []
        # Which module is being scanned, for the admissions that are
        # scoped to one (see _MODULE_SCOPED_ADMISSIONS). Empty where the
        # caller did not say, and an empty name holds no scoped
        # admission at all -- an unnamed module is not one of the two
        # that may name the zip API.
        self.module_name = module_name
        # Each import statement's function, by its place (plan P4-D458's
        # one zone P import site, _PRIVATE_IMPORT_SITES).
        self.import_sites: "dict[tuple[int, int], str]" = {}
        # The module's zone (plan P4-D409 parts 2 and 3; lane DEP-1, plan
        # P4-D410): G for a module the generation path reaches, else the
        # zone _MODULE_ZONES names, else D. Empty for a file outside the
        # first-party package, which no zone rule reads.
        self.zone = zone
        # Every call written in a decorator position, the one place
        # numba.njit may be called (_CALL_ONLY_APIS), and the ones among
        # them written over a def at the top level of the module, the one
        # def numba.njit may compile.
        self.decorator_calls: set[int] = set()
        self.top_level_decorator_calls: set[int] = set()
        # The polish kernel's compiled functions (plan P4-D409 part 4;
        # lane DEP-1, plan P4-D410), which are called and nothing else:
        # by their dotted names wherever they are imported, and by their
        # bare names inside the kernel module itself.
        self.compiled_functions: set[str] = set()
        self.compiled_names: set[str] = set()
        # The solver's result (plan P4-D409 part 5; lane DEP-1's repair 2,
        # plan P4-D410) may stand only where it is bound to a plain name,
        # thrown away, or read through an attribute the surface rule
        # governs: the ids of those positions, and of every subscripted
        # value, filled by scan_source. Watched only in a module whose
        # text names milp, the one way to make such a result (getattr and
        # star imports are refused).
        self.watch_solver_results = False
        self.solver_result_positions: set[int] = set()
        self.subscript_values: set[int] = set()
        # THE CLOSURE RULE (lane ARR-a, 2026-11-05, plan P4-D466): every
        # node of a watched part of the module -- the audited helper whole,
        # and elsewhere each top-level statement that draws -- mapped to
        # the node it stands in, the field and the position (scan_source
        # fills it); and the nodes already reported, once each.
        self.array_parents: "dict[int, tuple[ast.AST, str, int]]" = {}
        self.array_flagged: set[int] = set()
        # A stack of scopes. Each scope maps a local name to the SET of
        # possible origins it may hold: ("module", dotted),
        # ("api", dotted), ("def", name) for functions and classes
        # defined in the scanned code, ("instance", dotted) for a value
        # returned by a call to an allowlisted API, ("literal", "") for
        # a plain literal constant, ("result", name) for the result of
        # a call to a def or class defined in the scanned code, and the
        # explicit ("unknown", "") member for anything this audit
        # cannot trace.
        # Origins only accumulate -- a later store NEVER erases an
        # earlier origin (union semantics), and the unknown member is
        # never discarded when other origins join the set, so a
        # rebinding hidden behind a branch can neither launder away a
        # module nor make an untraceable callback look safe.
        self.scopes: list[dict[str, set[tuple[str, str]]]] = [{}]
        # THE POSITION-BLIND VIEW, which answers every TRUST question.
        # One entry per entry of `scopes`, pushed and popped with it,
        # holding the origins of every binding that scope makes ANYWHERE
        # in its text -- above the use, below it, inside a branch, a
        # loop, a comprehension, or a body that runs later. It is
        # completed BEFORE the first statement of the scope is checked,
        # so no question ever reaches it half-built.
        #
        # Why there are two views at all. Textual position does not
        # decide run-time order: a loop repeats, a function and a
        # comprehension defer, a module can be re-entered. Three
        # successive repairs modelled position and each was defeated one
        # boundary over -- most recently by a rebinding written LOWER IN
        # THE SAME LOOP BODY, which is in force on every iteration after
        # the first while the audit had already read the statement above
        # it and moved on. So position is not modelled on the trust side
        # at all (review item P1-R6-F4).
        self.trust_scopes: list[dict[str, set[tuple[str, str]]]] = [{}]
        # Which entries of `scopes` are class bodies. Python does not
        # let a method body see the names a class body binds -- an
        # unqualified name in a method skips straight to the module --
        # so a lookup from inside a function must skip them. Keeping
        # them visible let a class-level `pathlib.Path` stand in for a
        # module-level function of the same name (review item
        # P1-R5-F1).
        self.class_scopes: list[bool] = [False]
        # Which entries of `scopes` are comprehension scopes. A
        # comprehension's iteration variables live only inside it and
        # do not leak out; the one binding that DOES escape is a walrus,
        # which Python stores in the enclosing function or module, so
        # this flag says which scopes a walrus has to step back past
        # (review item P1-R6-F4).
        self.comprehension_scopes: list[bool] = [False]
        # Dotted paths known to name modules: the fixed allowlist plus
        # every intra-package path seen in this file's import
        # statements. The one-attribute-step rule counts from the
        # longest prefix found here.
        self.module_paths: set[str] = set(_KNOWN_MODULE_PATHS)
        # Per-module export records for every first-party module in the
        # scanned tree: module name -> (defined names, imported names).
        # First-party `from` imports and one-step attribute references
        # are verified against these records.
        self.module_exports = module_exports if module_exports is not None else {}
        self.first_party_modules = (
            set(first_party_modules) if first_party_modules is not None else set()
        )
        # Every node that sits in the function position of a call. A
        # fenced API is legal there and nowhere else.
        self.call_targets: set[int] = set()
        # Function and lambda bodies waiting to be read, each with the
        # scope stack it was written in (the same dict objects, so
        # every store recorded later is visible through them). A def
        # statement BINDS a name; the body runs afterwards, once the
        # surrounding scope has finished, so reading the body where it
        # stands read the surrounding scope half-built and a name
        # rebound below the def kept the origin it had above it
        # (review item P1-R6-F4).
        self.deferred: list[_DeferredBody] = []

    # -- bookkeeping -------------------------------------------------

    def _flag(self, node: ast.AST, message: str) -> None:
        self.violations.append((getattr(node, "lineno", 1), message))

    def _bind(
        self,
        name: str,
        value: "tuple[str, str] | None",
        scope: "dict[str, set[tuple[str, str]]] | None" = None,
    ) -> None:
        target = self.scopes[-1] if scope is None else scope
        slot = target.setdefault(name, set())
        slot.add(value if value is not None else _UNKNOWN)

    # -- answering a question against the position-blind view ---------

    def _open_trust_view(self) -> "_Scopes":
        """Put the position-blind stack in force and hand back the one
        it replaced.

        While a trust question is being answered, `self.scopes` IS the
        position-blind stack, and the walk's own position-sensitive
        stack is not reachable through `self` at all: it lives only in
        the caller's local variable until `_close_trust_view` hands it
        back. That unreachability is the whole mechanism. Round 6
        reviewed a version that kept the blind stack beside the walk's
        and unioned the two answers, on the reasoning that a union can
        only add possibilities; it cannot, because a name the blind
        stack does not bind at all is a name the walk's stack can then
        answer for alone, and that answer is drawn from what the walk
        had reached so far. There is no code path from a trust question
        to the walk's stack any more, so no future edit can reintroduce
        that answer by accident.

        Nesting is safe: opening the view twice puts the same stack in
        force, and each close hands back what its own open replaced.
        """
        walk_scopes = self.scopes
        self.scopes = self.trust_scopes
        return walk_scopes

    def _close_trust_view(self, walk_scopes: "_Scopes") -> None:
        """Put the walk's own stack back in force."""
        self.scopes = walk_scopes

    def _trust_origins(self, value: ast.AST) -> "set[tuple[str, str]]":
        """The origin set every TRUST question reads, and the only one.

        Every question whose answer GRANTS something -- this value may
        be handed to the fenced reader, this receiver may be called,
        this slot is cleared, this decorator hands the definition back
        -- asks through here or through `_trust_lookup` /
        `_resolve_exclusively`, because a grant made against half a
        scope is a grant made against a program that does not exist
        (review item P1-R6-F4).

        POSITION PLAYS NO PART. The origins come from the scope-wide
        union: every binding each name receives anywhere in the
        enclosing scope and its enclosing scopes, whether written above
        the use or below it, on a branch, at the bottom of a loop, or
        inside a body that runs later. Nothing here consults what the
        walk had seen when it arrived.
        """
        walk_scopes = self._open_trust_view()
        try:
            return self._value_origins(value)
        finally:
            self._close_trust_view(walk_scopes)

    def _trust_lookup(self, name: str) -> "set[tuple[str, str]] | None":
        """Every origin a name may hold anywhere in its scope, from the
        position-blind view alone (see _trust_origins). None only when
        no enclosing scope binds the name at all."""
        walk_scopes = self._open_trust_view()
        try:
            return self._lookup(name)
        finally:
            self._close_trust_view(walk_scopes)

    def _trust_resolve(self, parts: "list[str]") -> "list[str]":
        """`_resolve` against the position-blind view.

        The ACCUMULATING form of the trust question: which dotted APIs
        might this chain name, taking every binding the scope makes.
        Used where missing a possibility would silently skip a check
        (which callback slots a callee has, above all), as opposed to
        `_resolve_exclusively`, which answers whether the chain is that
        API and nothing else.
        """
        walk_scopes = self._open_trust_view()
        try:
            return self._resolve(parts)
        finally:
            self._close_trust_view(walk_scopes)

    def _walrus_scope(self) -> "dict[str, set[tuple[str, str]]]":
        """WHICH scope a walrus assignment writes into -- and nothing
        about when it is written.

        Every other store lands in the innermost scope, but `:=` inside
        a comprehension deliberately binds in the function or module
        AROUND the comprehension, so this steps back past comprehension
        scopes to find it. That is a question of place only: choosing
        the right scope does not by itself put the binding there in
        time for a body that is read later, and reading this method as
        if it did was the mistake that left a `:=` written inside a
        generator expression missing from the origin set until after
        the postponed bodies beside it had been read. The TIMING is
        settled elsewhere, by _collect_scope_stores, which records every
        walrus in a scope -- including the ones written inside
        comprehensions -- before any statement of that scope is checked.
        """
        active = self.scopes
        depth = len(active) - 1
        while depth > 0 and self.comprehension_scopes[depth]:
            depth = depth - 1
        return active[depth]

    def _lookup(self, name: str) -> "set[tuple[str, str]] | None":
        """Every origin the name may hold at this point in the walk.

        A class body is the one scope whose own bindings do NOT stand
        alone. Its statements run one after another while the class is
        being built, so a name used above the class-level store, or on
        a branch where that store never ran, is still the module-level
        name -- Python falls straight back to it. A class-level `from
        pathlib import Path` written below a statement that calls
        `Path` therefore proves nothing about what that statement
        calls, and reading the class-local binding alone granted trust
        the running program would not (review item P1-R6-F4). The
        class-local origins are UNIONED with the outer ones instead, so
        both possibilities are carried and neither is trusted on its
        own.

        Which stack is read is whichever is in force: the walk's own,
        position-sensitive one for "must this be checked?", and the
        position-blind one for "may this be trusted?", put in force for
        the duration of the question by `_open_trust_view`.
        """
        active = self.scopes
        top = len(active) - 1
        carried: set[tuple[str, str]] = set()
        depth = top
        while depth >= 0:
            # Skip class bodies unless the lookup is happening directly
            # in one: Python resolves an unqualified name in a method to
            # the module, never to the enclosing class.
            if self.class_scopes[depth] and depth != top:
                depth = depth - 1
                continue
            scope = active[depth]
            if name in scope:
                if depth == top and self.class_scopes[depth]:
                    carried = carried | scope[name]
                    depth = depth - 1
                    continue
                return carried | scope[name]
            depth = depth - 1
        return carried or None

    def _register_module_path(self, dotted: str) -> None:
        parts = dotted.split(".")
        for length in range(1, len(parts) + 1):
            self.module_paths.add(".".join(parts[:length]))

    def _module_prefix(self, dotted: str) -> "tuple[str | None, list[str]]":
        """Split dotted into (longest known module path, remaining parts)."""
        parts = dotted.split(".")
        for length in range(len(parts), 0, -1):
            prefix = ".".join(parts[:length])
            if prefix in self.module_paths:
                return prefix, parts[length:]
        return None, parts

    def _resolve(self, parts: "list[str]") -> "list[str]":
        """Turn a Name/Attribute chain into its possible dotted origins,
        tracing aliases back to the imports or builtins they came from.
        Yields only module/api-rooted dotted candidates; def, instance,
        and unknown possibilities carry no dotted path and are handled
        by the origin-set logic in _value_origins.

        A name resolves to an allowlisted API only when EVERY origin it
        carries is that API. A module that imports a name and also
        defines something with the same name binds the definition --
        Python's later binding wins -- while this audit used to keep the
        import in the union and go on trusting it. Two runnable examples
        in review round 4 turned that into real damage: a local `Path`
        that returned a web address was read through the fenced reader,
        and a local `cast` handed a data frame to a writer that
        overwrote the user's own table. When the origins are mixed, the
        name is reported as untraceable rather than as the API.
        """
        root = parts[0]
        bound = self._lookup(root)
        rest = parts[1:]
        if bound is None:
            if root in _BANNED_BUILTINS:
                return [".".join(["builtins." + root] + rest)]
            return []
        out = []
        for kind, origin in sorted(bound):
            if kind in ("module", "api"):
                out.append(".".join([origin] + rest))
        return out

    def _resolve_exclusively(self, parts: "list[str]") -> "list[str]":
        """Like _resolve, but only when EVERY origin is that API -- and
        taken against EVERY binding the scope makes, wherever it stands.

        The difference decides whether a name may be TRUSTED, as opposed
        to whether it must be CHECKED. `_resolve` keeps an imported
        origin even after a rebinding, because a name that might still
        hold a dangerous module must still be flagged. Trust is the
        other way round: a module that imports a name and also defines
        something with that name binds the definition, and Python calls
        the definition. Review round 4 turned that into real damage
        twice -- a local `Path` returning a web address was read through
        the fenced reader, and a local `cast` handed a data frame to a
        writer that overwrote the user's own table -- so provenance,
        value-preserving calls, and fenced call targets all ask this
        question rather than the other one.

        POSITION IS NOT PART OF THE ANSWER. The set consulted here is
        the position-blind one: the union of every binding the name
        receives anywhere in the enclosing scope and its enclosing
        scopes, whether that binding stands above the use or below it,
        inside a branch, inside a loop, or inside a body that runs
        later. Trust is granted only when every one of those origins is
        independently the allowed API; one binding anywhere in the scope
        that is not the allowed API withdraws trust everywhere in it.

        That is deliberately stricter than Python: a name rebound on the
        last line of a module was in fact the import while the lines
        above it ran, and this refuses them anyway. The refusal is the
        correct direction. Three repairs in a row tried to say WHERE a
        binding takes effect, and each was defeated by the next
        construct -- a loop body, whose last line is in force on every
        iteration but the first, was the third. A refusal is a message
        to a contributor; a trust granted from half a scope is a silent
        hole (review item P1-R6-F4).

        The fourth repair kept the walk's own answer beside this one and
        returned the union, so a name the position-blind view did not
        bind at all was still resolved from what the walk had reached.
        That is the branch this closes: the walk's stack is not
        reachable from here.
        """
        bound = self._trust_lookup(parts[0])
        if bound is not None and any(
            kind not in ("module", "api") for kind, _origin in bound
        ):
            return []
        candidates = self._trust_resolve(parts)
        if any(self._export_is_unsettled(dotted) for dotted in candidates):
            # The same rule one module over: a sibling that binds its
            # exported name more than once exports something this text
            # does not settle, so `paths.validate_local_path` is no more
            # trustworthy than `from paths import validate_local_path`.
            return []
        return candidates

    def _export_is_unsettled(self, dotted: str) -> bool:
        """True when `dotted` names a first-party export the sibling
        module binds more than once, or through a form whose value
        cannot be read (see _module_bindings)."""
        module, _dot, name = dotted.rpartition(".")
        exports = self.module_exports.get(module)
        if exports is None:
            return False
        return name in exports[2]

    def _value_origins(self, value: ast.AST) -> "set[tuple[str, str]]":
        """The possible origins of an expression's VALUE.

        Every possibility this audit cannot pin down contributes the
        explicit unknown member; other origins never displace it.
        """
        if isinstance(value, ast.Constant):
            return {("literal", "")}
        if isinstance(value, (ast.Name, ast.Attribute)):
            parts = _chain_parts(value)
            if parts is None:
                return {_UNKNOWN}
            root, rest = parts[0], parts[1:]
            bound = self._lookup(root)
            if bound is None:
                if root in _BANNED_BUILTINS:
                    return {("api", ".".join(["builtins." + root] + rest))}
                return {_UNKNOWN}
            out: set[tuple[str, str]] = set()
            for kind, origin in bound:
                if kind in ("module", "api"):
                    if rest:
                        out.add(("api", ".".join([origin] + rest)))
                    else:
                        out.add((kind, origin))
                elif (
                    kind == "instance"
                    and rest
                    and _surface_key(origin) is not None
                ):
                    # An attribute of a restricted object is still that
                    # library's object; only the enumerated names get
                    # this far, and they must not launder the origin.
                    out.add((kind, origin))
                elif rest:
                    # An attribute read on a def, instance, or unknown
                    # value produces a value this audit cannot trace.
                    out.add(_UNKNOWN)
                else:
                    out.add((kind, origin))
            return out or {_UNKNOWN}
        if isinstance(value, ast.Call):
            return self._call_result_origins(value)
        if isinstance(value, ast.BinOp):
            merged = self._value_origins(value.left) | self._value_origins(
                value.right
            )
            instances = {origin for origin in merged if origin[0] == "instance"}
            # An operator on an api-instance runs the API class's own
            # operator method; the result is a value that allowlisted
            # code produced (policy case (b) in the module docstring).
            return instances or {_UNKNOWN}
        if isinstance(value, ast.Subscript):
            # A slice or an index of a value this audit reads as text
            # is itself text (E4). A subscript of a RESTRICTED library
            # object keeps that library: frame["x"] is a pandas object
            # too, and selecting one was a route to its writers
            # (review item P1-R2-F2). Extension E8 keeps that rule and
            # says WHICH surface comes out: indexing a drawn array
            # hands over one drawn word, which is still a library
            # scalar and carries its own closed surface, and indexing a
            # word hands over a word again. A surface with no element
            # entry keeps its own origin, so the pandas rule above is
            # untouched.
            inner = self._value_origins(value.value)
            carried = {
                (kind, _element_origin(origin))
                for kind, origin in inner
                if kind == "instance" and _surface_key(origin) is not None
            }
            if carried:
                return carried
            if inner and all(kind in ("literal", "str") for kind, _origin in inner):
                return {("str", "")}
            return {_UNKNOWN}
        if isinstance(value, ast.JoinedStr):
            # An f-string. Its result is text, but only when every
            # interpolated value is one this audit already resolved:
            # formatting invokes the __format__ of what it is handed,
            # and an untraced value must never become text (E4).
            #
            # A FORMAT SPECIFICATION IS ITSELF AN EXPRESSION. In
            # f"{'x':{spec}}" the part after the colon is a nested
            # f-string, so the text that comes out is built from `spec`
            # just as surely as from the value in front of it, and
            # reading only the value let an unknown one arrive as
            # trusted text (review item P1-R6-F12). The same rule is
            # applied to it by walking it through this method, which
            # recurses into any specification nested inside it.
            # The conversion field (!r, !s, !a) needs no separate rule:
            # it applies repr, str, or ascii to the value that was just
            # checked, and produces text from text.
            for piece in value.values:
                if not isinstance(piece, ast.FormattedValue):
                    continue
                # Whether the result may be READ AS TEXT is a trust
                # question, so it is asked position-blind.
                origins = self._trust_origins(piece.value)
                if piece.format_spec is not None:
                    origins = origins | self._trust_origins(piece.format_spec)
                if not all(_is_safe_data(kind, origin) for kind, origin in origins):
                    return {_UNKNOWN}
            return {("str", "")}
        # Lane ARR-a, 2026-11-05 (plan P4-D466): a unary operator on an
        # array, and a comparison with one, make an array, which keeps the
        # surface so that the closure rule follows it; every other operand
        # is read as before (untraced).
        if isinstance(value, ast.UnaryOp):
            carried = {
                origin
                for origin in self._value_origins(value.operand)
                if origin[0] == "instance" and origin[1] in _ARRAY_FAMILY
            }
            return carried or {_UNKNOWN}
        if isinstance(value, ast.Compare):
            carried = set()
            for operand in [value.left] + list(value.comparators):
                carried |= {
                    origin
                    for origin in self._value_origins(operand)
                    if origin[0] == "instance" and origin[1] in _ARRAY_FAMILY
                }
            return carried or {_UNKNOWN}
        if isinstance(value, ast.IfExp):
            return self._value_origins(value.body) | self._value_origins(
                value.orelse
            )
        if isinstance(value, ast.BoolOp):
            out = set()
            for operand in value.values:
                out |= self._value_origins(operand)
            return out or {_UNKNOWN}
        return {_UNKNOWN}

    def _call_result_origins(self, call: ast.Call) -> "set[tuple[str, str]]":
        """Origins of a call expression's result.

        A call to an API that the allowlist accepts yields an
        api-instance (policy case (b)); a call to a name bound ONLY to
        defs or classes defined in the scanned code yields the
        ("result", name) member (every expression inside a scanned def
        was itself checked under these rules); a text-returning method
        on an accepted text receiver, and a call to str, repr, or
        format, yield the text member (extension E4); int() and len()
        yield the plain-number member and END whatever origin their
        argument had, which is the one operation E8 permits on a drawn
        word; a permitted method on a restricted surface yields the
        surface E8 names for it; opening a validated path yields the
        output-handle member (E9); every other call yields the unknown
        member.
        """
        func = call.func
        localpath = self._localpath_call_result(call)
        if localpath is not None:
            return localpath
        handle = self._localhandle_call_result(call)
        if handle is not None:
            return handle
        number = self._number_call_result(func)
        if number is not None:
            return number
        surface = self._restricted_call_result(func)
        if surface is not None:
            return surface
        # typing.cast returns its second argument unchanged. Treating it
        # as a value of its own let a pandas frame shed its origin and
        # walk past the no-method rule (review item P1-R1-F2).
        parts = _chain_parts(func) if isinstance(func, (ast.Name, ast.Attribute)) else None
        if parts is not None and self._resolve_exclusively(parts) == ["typing.cast"]:
            # Every supported call form, not just the positional one:
            # the keyword form slipped a pandas frame past the method
            # rule (review item P1-R2-F2).
            carried = None
            if len(call.args) == 2 and not isinstance(call.args[1], ast.Starred):
                carried = call.args[1]
            for keyword in call.keywords:
                if keyword.arg == "val":
                    carried = keyword.value
            if carried is not None:
                return self._value_origins(carried)
            return {_UNKNOWN}
        text = self._text_call_result(func)
        if text is not None:
            return text
        if not isinstance(func, (ast.Name, ast.Attribute)):
            return {_UNKNOWN}
        parts = _chain_parts(func)
        if parts is None:
            return {_UNKNOWN}
        out: set[tuple[str, str]] = set()
        for dotted in self._resolve(parts):
            if (
                dotted.partition(".")[0] != "builtins"
                and self._policy_for(dotted, False) is None
            ):
                # Lane ARR-a, 2026-11-05 (plan P4-D466): every admitted
                # numpy name makes the one array surface.
                if dotted in _ARRAY_CONSTRUCTORS:
                    out.add(("instance", _ARRAY_ORIGIN))
                else:
                    out.add(("instance", dotted))
            else:
                out.add(_UNKNOWN)
        bound = self._lookup(parts[0])
        if bound is None:
            if parts[0] not in _BANNED_BUILTINS:
                out.add(_UNKNOWN)
        elif len(parts) == 1 and all(kind == "def" for kind, _origin in bound):
            out.add(("result", parts[0]))
        else:
            for kind, _origin in bound:
                if kind not in ("module", "api"):
                    out.add(_UNKNOWN)
        return out or {_UNKNOWN}

    def _localpath_call_result(
        self, call: ast.Call
    ) -> "set[tuple[str, str]] | None":
        """The validated-local-path origin, or None (fence for F1).

        It starts at a call to validate_local_path and survives exactly
        one wrapping in pathlib.Path, which is how a validated result
        becomes the object the reader hands to the library. Nothing else
        produces it, so it cannot be manufactured.
        """
        parts = _chain_parts(call.func)
        if parts is None:
            return None
        resolved = self._resolve_exclusively(parts)
        if resolved and all(
            dotted == _LOCAL_PATH_VALIDATOR for dotted in resolved
        ):
            return {_LOCALPATH}
        if resolved == ["pathlib.Path"] and len(call.args) == 1:
            inner = call.args[0]
            if not isinstance(inner, ast.Starred) and self._trust_origins(
                inner
            ) == {_LOCALPATH}:
                return {_LOCALPATH}
        return None

    def _localhandle_call_result(
        self, call: ast.Call
    ) -> "set[tuple[str, str]] | None":
        """The output-handle origin, or None (extension E9).

        It starts at `.open(...)` on a value this audit already reads as
        a validated local path -- the transaction's own output target,
        which reached that origin only through validate_local_path -- and
        nowhere else. A caller-supplied object therefore cannot carry
        this origin, which is what lets csv.writer's handle rule mean
        something. pathlib.Path.open hands the same file object back
        from its `with` block, so a handle taken out of one carries the
        origin too (see _collect_store).
        """
        func = call.func
        if not isinstance(func, ast.Attribute) or func.attr != "open":
            return None
        if self._trust_origins(func.value) == {_LOCALPATH}:
            return {_LOCALHANDLE}
        return None

    def _number_call_result(self, func: ast.AST) -> "set[tuple[str, str]] | None":
        """The plain-number origin for int() and len(), else None (E8).

        Both return an exact built-in whole number whatever they were
        handed, so the value that comes out is one this package holds
        itself: this is the point where a drawn word stops being a
        library scalar, and it is also the only way an argument the
        first-party rules accept can be built out of a value this audit
        cannot trace. The name must be unshadowed, as everywhere else a
        built-in is read by name.
        """
        if not isinstance(func, ast.Name):
            return None
        if func.id not in _VALUE_CERTAIN_BUILTINS:
            return None
        if self._trust_lookup(func.id) is not None:
            return None
        return {_NUMBER}

    def _restricted_call_result(
        self, func: ast.AST
    ) -> "set[tuple[str, str]] | None":
        """What a permitted method on a restricted surface returns (E8).

        Only the enumerated methods reach this point with an entry in
        _RESTRICTED_METHOD_RESULTS -- an unenumerated one is refused by
        _check_method_call, which runs on the same node -- so the one
        answer this gives today is that the one permitted draw returns
        the array surface rather than a value that has left the library.
        Returns None for every other call, leaving the general rules to
        answer.
        """
        if not isinstance(func, ast.Attribute):
            return None
        out: set[tuple[str, str]] = set()
        for kind, origin in self._trust_origins(func.value):
            if kind != "instance":
                continue
            opened = _INSTANCE_METHOD_RESULTS.get((origin, func.attr))
            if opened is not None:
                if self.module_name in opened[1]:
                    out.add(("instance", opened[0]))
                continue
            key = _surface_key(origin)
            if key is None:
                continue
            produced = _RESTRICTED_METHOD_RESULTS.get((key, func.attr))
            if produced is None:
                continue
            out.add(("instance", produced))
        return out or None

    def _text_call_result(self, func: ast.AST) -> "set[tuple[str, str]] | None":
        """Text origin for a call whose result is text, else None (E4).

        Two shapes qualify, and only these two: an enumerated
        text-RETURNING string method called on a receiver this audit
        already reads as text, and an unshadowed call to str, repr, or
        format. A method whose result is not text (split, find,
        startswith) returns None here, so its result stays untraced and
        no method call is accepted on it. Text never originates at an
        untraced value: the receiver must already be text.
        """
        if isinstance(func, ast.Name):
            if (
                func.id in _TEXT_PRODUCING_BUILTINS
                and self._trust_lookup(func.id) is None
            ):
                return {("str", "")}
            return None
        if not isinstance(func, ast.Attribute):
            return None
        if func.attr not in _TEXT_RESULT_STR_METHODS:
            return None
        receiver = self._trust_origins(func.value)
        if not receiver:
            return None
        if all(kind in ("literal", "str") for kind, _origin in receiver):
            return {("str", "")}
        return None

    def _element_origins(self, iterable: ast.AST) -> "set[tuple[str, str]]":
        """The origins a loop variable over `iterable` carries (E8).

        Accepts the expression a `for` statement or a comprehension
        iterates. Returns the element origins of every restricted
        surface that declares one, and an empty set otherwise -- in
        which case the loop variable is bound the shipped way, to
        something untraced.

        DECLARING one is the point: only a surface whose elements are
        themselves library objects appears in _RESTRICTED_ELEMENT.
        Iterating a drawn array hands out drawn words, which is why
        that surface declares an element; iterating a pandas frame
        hands out column NAMES, which are text and not frames, so
        pandas declares none and iteration over it is left exactly as
        it was. Subscription is the other way round for pandas -- a
        selected column IS a frame -- and that rule is unchanged.

        Asked position-blind, because binding an element origin is a
        RESTRICTION and must see every binding of the iterated name,
        including one written below the loop. Raises nothing.
        """
        out: set[tuple[str, str]] = set()
        for kind, origin in self._trust_origins(iterable):
            if kind != "instance":
                continue
            element = _RESTRICTED_ELEMENT.get(origin)
            if element is None:
                continue
            out.add(("instance", element))
        return out

    def _bind_from_value(self, name: str, value: ast.AST) -> None:
        for kind, origin in self._value_origins(value):
            if kind == "api" and origin in self.module_paths:
                self._bind(name, ("module", origin))
            else:
                self._bind(name, (kind, origin))

    def _collect_scope_bindings(self, body: "list[ast.stmt]") -> None:
        """Pre-bind the imports and definitions this scope makes.

        Flow-insensitive on purpose: an import or a def/class statement
        anywhere in a scope -- inside any branch, loop, or try block --
        is visible to the whole scope before the statements are walked,
        and later stores never erase it. Nested function, class, and
        lambda bodies are separate scopes and are not entered here.

        Imports are recorded first and definitions second, so that a
        decorator written as an imported name is already traceable when
        the name it decorates is bound. Every OTHER binding form is
        recorded by _collect_scope_stores, which runs after these two
        and needs them: it reads the values being stored.
        """
        definitions: list[_Definition] = []
        stack: list[ast.AST] = list(body)
        while stack:
            node = stack.pop()
            if isinstance(
                node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
            ):
                definitions.append(node)
                continue
            if isinstance(node, ast.Lambda):
                continue
            if isinstance(node, ast.Import):
                self._handle_import(node, report=False)
            elif isinstance(node, ast.ImportFrom):
                self._handle_import_from(node, report=False)
            else:
                stack.extend(ast.iter_child_nodes(node))
        for definition in definitions:
            self._bind_definition(definition)

    # -- the position-blind view -------------------------------------

    def _build_trust_scope(
        self, nodes: "list[ast.AST]", gate_body: "list[ast.stmt] | None"
    ) -> None:
        """Fill the top TRUST scope with every binding this scope makes.

        Called once, at scope entry, before a single statement of the
        scope is checked. It replays the same three steps the walk
        itself performs -- imports and definitions, then the type-gate
        narrowing, then every other store -- into `trust_scopes` rather
        than `scopes`, and it does not stop where the walk has got to:
        the whole body is read, so a binding written below a use, at the
        bottom of a loop, or inside a body that runs later is already in
        the set when the use above it asks whether it may be trusted.

        Nothing is reported from here. The collectors it drives record
        origins and raise no message, so a scope is never counted twice.
        """
        walk_scopes = self._open_trust_view()
        try:
            statements = [node for node in nodes if isinstance(node, ast.stmt)]
            self._collect_scope_bindings(statements)
            if gate_body is not None:
                self._upgrade_gated_parameters(gate_body)
            self._complete_trust_bindings(nodes, statements)
        finally:
            self._close_trust_view(walk_scopes)

    def _trust_snapshot(self) -> "dict[str, frozenset[tuple[str, str]]]":
        """A comparable copy of the trust scope now on top."""
        return {
            name: frozenset(origins)
            for name, origins in self.trust_scopes[-1].items()
        }

    def _complete_trust_bindings(
        self, nodes: "list[ast.AST]", statements: "list[ast.stmt]"
    ) -> None:
        """Record every binding of this scope, repeatedly, until the set
        stops growing.

        One pass is not enough on its own. A store reads the names
        around it (`file_path = pathlib.Path(validated)` is a validated
        path only because `validated` is one), and those names may
        themselves be stored further down the scope, so a single pass
        would read some of them before their own origins were in. The
        passes are monotone -- origins accumulate and are never
        discarded -- so repeating one can only add possibilities, and
        the set settles once nothing new arrives.

        BOTH steps repeat, imports and definitions included. A def or a
        class statement is a store whose recorded origin depends on
        reading its decorators, and a decorator read on the first pass
        alone was read against a set the rest of the scope had not
        joined yet: a name decorated by what LOOKED like one of the
        enumerated definition-preserving decorators kept the readable
        definition origin even when the decorator itself was rebound
        further down. Repeating the step lets that later binding
        withdraw the reading, which is the same monotone direction as
        every other pass.

        A scope whose set has not settled by the last pass is one this
        audit cannot reason about, so it is REFUSED: the unknown member
        is added to every name the scope carries, which withdraws trust
        from all of them. Nothing in the src tree comes close to the
        limit; the shapes that do not settle are ones that build a
        longer attribute chain on every pass (`value = value.deeper`),
        and those are rejected on their own terms as well.
        """
        settled = None
        for _pass in range(_TRUST_PASSES):
            self._collect_scope_bindings(statements)
            self._collect_scope_stores(nodes)
            current = self._trust_snapshot()
            if current == settled:
                return
            settled = current
        for name in list(self.trust_scopes[-1]):
            self.trust_scopes[-1][name].add(_UNKNOWN)

    def _enter_scope(
        self,
        locals_: "dict[str, set[tuple[str, str]]]",
        is_class: bool,
        is_comprehension: bool,
    ) -> None:
        """Push one scope onto both stacks, seeded with the same names.

        The two views are always the same depth, so `class_scopes` and
        `comprehension_scopes` describe them both.
        """
        self.scopes.append({name: set(origins) for name, origins in locals_.items()})
        self.trust_scopes.append(
            {name: set(origins) for name, origins in locals_.items()}
        )
        self.class_scopes.append(is_class)
        self.comprehension_scopes.append(is_comprehension)

    def _leave_scope(self) -> None:
        self.scopes.pop()
        self.trust_scopes.pop()
        self.class_scopes.pop()
        self.comprehension_scopes.pop()

    # -- completing a scope's bindings -------------------------------

    def _collect_scope_stores(self, nodes: "list[ast.AST]") -> None:
        """Record every binding this scope makes, other than its
        imports and definitions (review item P1-R6-F4).

        Driven from two places, into two different views of the scope.
        The POSITION-BLIND view calls it on scope entry, repeatedly,
        before a single statement has been checked, which is what lets
        a trust decision see a binding written below it. The CHECKING
        view calls it at one moment: after the scope's own statements
        have been checked where they stand, and before the first body
        postponed inside it is read. Both halves of that second
        placement are load-bearing.

        Not earlier, because the statements of a scope run in the order
        they are written: a store two lines below a statement has not
        happened when that statement runs, and reporting the statement
        against it would call honest code a violation.

        Not later, because a postponed body -- a function, a lambda, a
        generator expression -- runs after the scope around it has
        finished, so it must be read against a scope whose bindings are
        all in. Leaving each form to record its own store as the walk
        reached it left the stores the walk had not reached yet missing
        from the set: a `:=` written inside a generator expression
        binds in the scope around it, but nothing in that expression is
        executed until something draws from it, so it was recorded only
        while that postponed body was itself being read -- after the
        function beside it had already been read, and trusted, against
        the name it rebinds.

        What is walked is Python's grammar, not a list of the shapes
        that came up in review: any Name in a store or delete context
        binds, and so does every identifier field the grammar tables
        above mark as binding. Two kinds of subtree are skipped because
        their names belong to a DIFFERENT scope -- the body of a nested
        def, lambda, or class, and a comprehension's iteration targets
        -- while the expressions such a form evaluates where it stands
        (decorators, default values, annotations, base classes, the
        iterables and conditions of a comprehension) are walked, since a
        walrus written in one of them binds right here.

        Origins only accumulate, so recording a store a second time can
        add possibilities and can never remove one: this pass can turn
        trust into suspicion, never the other way round. Nothing is
        reported from here -- every violation is raised by the checking
        walk -- so no message is doubled.
        """
        for node in nodes:
            self._collect_store(node)

    def _collect_store(self, node: ast.AST) -> None:
        """Record what one node binds in the scope now on top."""
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            # Recorded already, with the origins they carry.
            return
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            # The name is bound by _collect_scope_bindings; the body is
            # a scope of its own. What is left runs where it stands.
            self._collect_scope_stores(list(node.decorator_list))
            self._collect_argument_stores(node.args)
            if node.returns is not None:
                self._collect_store(node.returns)
            return
        if isinstance(node, ast.Lambda):
            self._collect_argument_stores(node.args)
            return
        if isinstance(node, ast.ClassDef):
            self._collect_scope_stores(list(node.decorator_list))
            self._collect_scope_stores(list(node.bases))
            self._collect_scope_stores([kw.value for kw in node.keywords])
            return
        if isinstance(
            node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
        ):
            self._collect_comprehension_stores(node)
            return
        if isinstance(node, ast.Assign):
            self._collect_store(node.value)
            for target in node.targets:
                if isinstance(target, ast.Name):
                    self._bind_from_value(target.id, node.value)
                else:
                    self._collect_store(target)
            return
        if isinstance(node, ast.AnnAssign):
            self._collect_store(node.annotation)
            if node.value is not None:
                self._collect_store(node.value)
            if isinstance(node.target, ast.Name):
                if node.value is not None:
                    self._bind_from_value(node.target.id, node.value)
                else:
                    self._bind(node.target.id, None)
            else:
                self._collect_store(node.target)
            return
        if isinstance(node, ast.NamedExpr):
            self._collect_store(node.value)
            if isinstance(node.target, ast.Name):
                # `:=` binds in the scope AROUND a comprehension; see
                # _walrus_scope.
                self._bind(node.target.id, None, scope=self._walrus_scope())
            else:
                self._collect_store(node.target)
            return
        if isinstance(node, (ast.For, ast.AsyncFor)):
            # ITERATION CARRIES A RESTRICTED ORIGIN (extension E8).
            # `for word in drawn` used to bind an untraced value, and an
            # untraced value is where the documented attribute residual
            # lives: `word.tofile` would have been read without a
            # question asked, on a value that is still a library scalar.
            # So the loop variable is bound to the ELEMENT origin of
            # whatever is iterated, and the target is not walked as an
            # ordinary store afterwards -- that store would add the
            # unknown member back and dissolve the surface again.
            elements = self._element_origins(node.iter)
            self._collect_store(node.iter)
            names = _plain_target_names(node.target)
            if elements and names is not None:
                # An unpacking target gets the same treatment: every
                # element of a library array is itself a library value,
                # at any depth, so no shape of loop variable leaves the
                # surface behind.
                for name in names:
                    for origin in sorted(elements):
                        self._bind(name, origin)
            else:
                self._collect_store(node.target)
            self._collect_scope_stores(list(node.body) + list(node.orelse))
            return
        if isinstance(node, (ast.With, ast.AsyncWith)):
            # `with destination.open(...) as handle` (extension E9).
            # pathlib.Path.open hands the same file object back from
            # __enter__, so the name bound here holds the handle this
            # audit watched being opened on the validated output target.
            # Every other context manager keeps the shipped treatment:
            # the name is bound to something untraced.
            for item in node.items:
                self._collect_store(item.context_expr)
                target = item.optional_vars
                if target is None:
                    continue
                if isinstance(target, ast.Name) and self._trust_origins(
                    item.context_expr
                ) == {_LOCALHANDLE}:
                    self._bind(target.id, _LOCALHANDLE)
                else:
                    self._collect_store(target)
            self._collect_scope_stores(list(node.body))
            return
        if isinstance(node, ast.Name):
            if isinstance(node.ctx, (ast.Store, ast.Del)):
                self._bind(node.id, None)
            return
        if isinstance(node, ast.arg):
            # A parameter belongs to the body's own scope; only the
            # annotation is evaluated here.
            if node.annotation is not None:
                self._collect_store(node.annotation)
            return
        # `except E as name`, `case name:` and `case [*name]` all keep
        # the bound name in a plain string field called `name`.
        if isinstance(node, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar)):
            if node.name is not None:
                self._bind(node.name, None)
        elif isinstance(node, ast.MatchMapping):
            if node.rest is not None:
                self._bind(node.rest, None)
        elif isinstance(node, (ast.Global, ast.Nonlocal)):
            # Both are refused by their visitors; the names are recorded
            # anyway so that nothing downstream reads a stale origin.
            for name in node.names:
                self._bind(name, None)
        self._collect_scope_stores(list(ast.iter_child_nodes(node)))

    def _collect_argument_stores(self, args: ast.arguments) -> None:
        """Walk the parts of a parameter list that are evaluated where
        the def or lambda stands: default values and annotations. The
        parameter NAMES belong to the body's own scope."""
        for default in list(args.defaults) + [
            d for d in args.kw_defaults if d is not None
        ]:
            self._collect_store(default)
        for parameter in _parameters_of(args):
            if parameter.annotation is not None:
                self._collect_store(parameter.annotation)

    def _collect_comprehension_stores(self, node: _Comprehension) -> None:
        """Walk a comprehension for bindings that land in THIS scope.

        The iteration targets are not among them: they live in the
        comprehension's own scope and are bound there. A walrus is,
        which is the whole point of walking in here -- a generator
        expression is read long after the scope around it has finished,
        so a `:=` inside one has to be in the origin set before that
        happens.
        """
        for generator in node.generators:
            self._collect_store(generator.iter)
            self._collect_scope_stores(list(generator.ifs))
        if isinstance(node, ast.DictComp):
            self._collect_store(node.key)
            self._collect_store(node.value)
        else:
            self._collect_store(node.elt)

    def _bind_definition(self, node: "_Definition") -> None:
        """Record what a def, async def, or class statement stores.

        The statement binds its name to the definition -- unless a
        decorator sits above it, because a decorator is handed the
        definition and the NAME then holds whatever it hands back. Only
        the enumerated decorators that give the definition itself back
        leave the name readable as that definition; after any other
        decorator the name carries the unknown member as well, so
        calling through it is rejected (review item P1-R6-F4).
        """
        self._bind(node.name, ("def", node.name))
        for decorator in node.decorator_list:
            if not self._decorator_keeps_definition(decorator):
                self._bind(node.name, None)
                return

    def _decorator_keeps_definition(self, decorator: ast.AST) -> bool:
        """True when a decorator is one of the enumerated few that hand
        the decorated definition back (_DEFINITION_PRESERVING_DECORATORS).
        Every other decorator -- above all one this audit cannot trace
        at all -- is treated as replacing the decorated name's value."""
        target = decorator.func if isinstance(decorator, ast.Call) else decorator
        if isinstance(target, ast.Name) and self._trust_lookup(target.id) is None:
            # An unshadowed built-in decorator name.
            return target.id in _DEFINITION_PRESERVING_DECORATORS
        parts = _chain_parts(target)
        if parts is None:
            return False
        resolved = self._resolve_exclusively(parts)
        return bool(resolved) and all(
            dotted in _DEFINITION_PRESERVING_DECORATORS for dotted in resolved
        )

    # -- bodies that run later ---------------------------------------

    def _defer_body(self, node: _DeferredNode) -> None:
        """Postpone one function, lambda, or generator-expression body
        until its surrounding scope has been walked to the end (review
        item P1-R6-F4)."""
        self.deferred.append(
            (
                node,
                list(self.scopes),
                list(self.trust_scopes),
                list(self.class_scopes),
                list(self.comprehension_scopes),
            )
        )

    def _walk_scope_body(self, body: "list[ast.stmt]") -> None:
        """Walk the statements of a scope, complete the scope's set of
        bindings, and only then read every body that was postponed
        inside it.

        The middle step is the ordering rule of review item P1-R6-F4,
        and it is one step of this method rather than a rule each
        binding form has to remember: whatever the walk did or did not
        record, EVERY name this scope binds is in the origin set before
        the first postponed body is read.
        """
        mark = len(self.deferred)
        for statement in body:
            self.visit(statement)
        self._collect_scope_stores(list(body))
        self._read_deferred_bodies(mark)

    def _read_deferred_bodies(self, mark: int) -> None:
        """Read the bodies postponed since `mark`, oldest first, each
        with the scope stack it was written in restored."""
        while len(self.deferred) > mark:
            (
                node,
                scopes,
                trust_scopes,
                class_scopes,
                comp_scopes,
            ) = self.deferred.pop(mark)
            outer_scopes = self.scopes
            outer_trust_scopes = self.trust_scopes
            outer_class_scopes = self.class_scopes
            outer_comp_scopes = self.comprehension_scopes
            self.scopes = scopes
            self.trust_scopes = trust_scopes
            self.class_scopes = class_scopes
            self.comprehension_scopes = comp_scopes
            if isinstance(node, ast.Lambda):
                self._read_lambda_body(node)
            elif isinstance(
                node,
                (ast.GeneratorExp, ast.ListComp, ast.SetComp, ast.DictComp),
            ):
                self._read_comprehension_body(node)
            else:
                self._read_function_body(node)
            self.scopes = outer_scopes
            self.trust_scopes = outer_trust_scopes
            self.class_scopes = outer_class_scopes
            self.comprehension_scopes = outer_comp_scopes

    # -- the positive policy -----------------------------------------

    def _policy_for(self, dotted: str, is_store: bool) -> "str | None":
        """Check a fully resolved dotted path against the D6.2 allowlist.

        Returns an explanation string when the path violates the policy,
        None when it is allowed.
        """
        top = dotted.partition(".")[0]

        if top in _FORBIDDEN_MODULES:
            return _forbidden_module_message(top, "uses " + repr(dotted) + " from")

        if top == "builtins":
            name = dotted.split(".")[1]
            return _primitive_message(name) + " (reached through an alias)"

        if is_store and "." in dotted:
            return (
                "writes to '" + dotted + "', an attribute of an imported "
                "module. Module state must stay exactly as Python ships it; "
                "changing it can change what code runs later. Remove the "
                "write."
            )

        prefix, rest = self._module_prefix(dotted)
        if prefix is None:
            return (
                "uses '" + dotted + "', which does not resolve to any "
                "allowlisted API. " + _ALLOWLIST_NOTE
            )
        if not rest:
            return None

        if top == "sys":
            for banned in _SYS_BANNED:
                if dotted == banned or dotted.startswith(banned + "."):
                    return (
                        "touches '" + dotted + "', part of Python's import "
                        "machinery. Reading or changing it can smuggle in "
                        "code this offline audit never sees; it is banned "
                        "in synthtwin source."
                    )

        if prefix == "os":
            if rest[0] == "environ":
                if len(rest) == 1:
                    return None
                if len(rest) == 2 and rest[1] in _ENV_READ_METHODS:
                    return None
                return (
                    "changes or misuses os.environ ('" + dotted + "'). The "
                    "allowlist permits reading environment variables only; "
                    "remove the write."
                )
            if rest[0] in {"system", "popen", "fork", "posix_spawn"} or rest[
                0
            ].startswith(("exec", "spawn")):
                return (
                    "uses '" + dotted + "', which can start or replace "
                    "programs on this computer. synthtwin promises never to "
                    "do that; remove it."
                )

        for part in rest:
            if part in _MODULE_ATTR_BLOCK:
                return _module_hop_message(dotted, part)
            if part.startswith("_"):
                return _private_hop_message(dotted, part)

        if len(rest) > 1:
            return _deep_chain_message(dotted, prefix)

        if prefix in self.module_exports:
            defined, imported_names, unsettled = self.module_exports[prefix]
            if rest[0] in imported_names:
                return _reexport_message(prefix, rest[0])
            if rest[0] not in defined:
                return _undefined_export_message(prefix, rest[0])
            if rest[0] in unsettled:
                return _unsettled_export_message(prefix, rest[0])

        if prefix == "os":
            if dotted in _OS_ALLOWED_EXACT:
                # Lane ARR-a, 2026-11-05 (plan P4-D466): the computer's
                # reader's two names, in its module alone.
                if dotted in _OS_SCOPED and self.module_name not in _OS_SCOPED[dotted]:
                    return _os_scope_message(dotted)
                return None
            return (
                "uses '" + dotted + "'. From the os module only the os.path "
                "functions, os.fspath, os.getcwd, os.lstat, os.isatty, "
                "os.sysconf and os.cpu_count (in synthtwin.computer alone, "
                "plan P4-D466), and reading "
                "os.environ are allowed."
            )

        if prefix in ("importlib", "importlib.metadata"):
            if dotted == "importlib.metadata.version":
                return None
            return (
                "uses '" + dotted + "'. From importlib only "
                "importlib.metadata.version() is allowed (it reads the "
                "installed version string); everything else can load code "
                "chosen while the program runs."
            )

        # Lane ARR-a, 2026-11-05 (plan P4-D466): a function of the audited
        # array helper reached from a module whose zone its row does not
        # name (_ARRAY_FUNCTION_ZONES).
        if (
            prefix == _ARRAY_HELPER
            and self.zone
            and self.module_name != _ARRAY_HELPER
            and (
                rest[0] not in _ARRAY_FUNCTION_ZONES
                or self.zone not in _ARRAY_FUNCTION_ZONES[rest[0]]
            )
        ):
            return _array_zone_message(
                dotted, self.zone, _ARRAY_FUNCTION_ZONES.get(rest[0])
            )

        # Lane ARR-a, 2026-11-05 (plan P4-D466): a numpy name outside the
        # helper's enumeration is refused by name wherever it is written,
        # before the question of where the enumerated ones may be used.
        if prefix == "numpy" and rest[0] not in _ALLOWED_MODULE_ATTRS["numpy"]:
            return _numpy_surface_message(dotted)

        if prefix in _ALLOWED_MODULE_ATTRS:
            if prefix == "typing" and rest[0] in _TYPING_EVALUATORS:
                return _typing_evaluator_message(dotted)
            if prefix in _MODULE_SCOPED_ADMISSIONS:
                allowed_in = _MODULE_SCOPED_ADMISSIONS[prefix]
                if self.module_name not in allowed_in:
                    return _out_of_scope_message(dotted, prefix, allowed_in)
            if (
                self.zone
                and prefix in _LIBRARY_ZONES
                and self.zone not in _LIBRARY_ZONES[prefix]
            ):
                return _zone_message(dotted, prefix, self.zone)
            if rest[0] in _ALLOWED_MODULE_ATTRS[prefix]:
                return None
            return _module_surface_message(dotted, prefix)

        if top == "numpy":
            # Anything numpy-rooted that did not resolve above resolved
            # against the bare `numpy` module path, which carries no
            # usable name at all: only numpy.random.default_rng is
            # allowed, and it is reached through the numpy.random key
            # above (extension E7).
            return _numpy_surface_message(dotted)

        if top in _LIBRARY_ROOTS:
            # The same for pyarrow and scipy (plan P4-D410): the bare
            # root carries no usable name, only its enumerated
            # submodules do.
            return _library_root_message(dotted, top)

        return None

    # -- shared identifier checks ------------------------------------

    def _check_name(self, node: ast.AST, name: str) -> None:
        if name in _BANNED_BUILTINS:
            self._flag(node, _primitive_message(name))
        elif name in _FORBIDDEN_MODULES:
            self._flag(node, _forbidden_module_message(name, "refers to"))
        elif name in _ENTRY_POINT_TOKENS:
            self._flag(
                node,
                "refers to '" + name + "'. Package entry points can "
                "load arbitrary code from any installed package "
                "(EntryPoint.load is a dynamic loader), so any "
                "reference is banned.",
            )
        elif _is_dunder(name) and name not in _ALLOWED_DUNDER_NAMES:
            self._flag(
                node,
                "uses the double-underscore name '" + name + "'. These "
                "names expose Python's internal machinery; only "
                "__name__, __doc__, __file__, __version__ and __all__ "
                "are allowed in synthtwin source.",
            )

    def _check_attr_component(
        self, node: ast.AST, name: str, dotted: "str | None"
    ) -> bool:
        """Check one attribute name in a chain. Returns True if it was
        flagged."""
        message = _attr_component_message(name, dotted)
        if message is not None:
            self._flag(node, message)
            return True
        return False

    # -- imports -----------------------------------------------------

    def visit_Import(self, node: ast.Import) -> None:
        self._handle_import(node, report=True)

    def _handle_import(self, node: ast.Import, report: bool) -> None:
        for alias in node.names:
            name = alias.name
            top = name.partition(".")[0]
            bound_name = alias.asname or top
            origin = name if alias.asname else top

            if report and bound_name in _ALLOWED_CALL_BUILTINS:
                self._flag(node, _builtin_shadow_message(bound_name))
            if top == _FIRST_PARTY_ROOT:
                self._register_module_path(name)
                self._bind(bound_name, ("module", origin))
                if report:
                    self._check_private_import(node, name)
                continue
            if name in {"argparse", "csv", "dataclasses", "json", "math",
                        "pandas", "pathlib", "typing", "sys", "os",
                        "zipfile", "numba", "fractions", "hashlib",
                        "secrets", "zlib", "pyreadstat"}:
                self._bind(bound_name, ("module", name))
                if report:
                    self._check_admitted_import(node, name)
                continue
            # Lane ARR-a, 2026-11-05 (plan P4-D466): `import numpy` in the
            # audited array helper alone; everywhere else it stays refused
            # below, with the message E7 gives.
            if name == "numpy" and self.module_name == _ARRAY_HELPER:
                self._bind(bound_name, ("module", origin))
                if report:
                    self._check_admitted_import(node, name)
                continue
            if name in {"os.path", "importlib.metadata", "numpy.random",
                        "xml.parsers.expat", "pyarrow.csv", "pyarrow.parquet",
                        "scipy.optimize", "scipy.linalg"}:
                # The same two-component shape os.path has: the import
                # statement names the submodule, and the one-step rule
                # then counts from it. `import numpy` on its own is NOT
                # here: it would bind a module whose only usable name
                # sits one level down, and E7 admits the submodule. The
                # same holds for pyarrow and scipy (plan P4-D410).
                self._bind(bound_name, ("module", origin))
                if report:
                    self._check_admitted_import(node, name)
                continue

            # Not allowed. Bind anyway so later uses are reported too.
            self._bind(bound_name, ("module", origin))
            if not report:
                continue
            if top in _FORBIDDEN_MODULES:
                self._flag(node, _forbidden_module_message(top, "imports"))
            elif top == "importlib":
                self._flag(
                    node,
                    "imports '" + name + "'. Only 'import "
                    "importlib.metadata' is allowed, and from it only "
                    "the version() function may be used.",
                )
            elif top == "os":
                self._flag(
                    node,
                    "imports '" + name + "'. From os only 'import os' "
                    "or 'import os.path' is allowed. " + _ALLOWLIST_NOTE,
                )
            elif top == "numpy":
                self._flag(
                    node,
                    "imports '" + name + "'. From numpy only 'import "
                    "numpy.random' is allowed, and from that module only "
                    "default_rng: one random stream, made once from the "
                    "seed (extension E7). Importing numpy itself, or any "
                    "other numpy module, brings in array constructors, "
                    "reductions, readers and writers this audit has not "
                    "cleared; the one module that imports numpy itself is "
                    "the audited array helper, synthtwin.arrays (plan "
                    "P4-D466).",
                )
            elif top in _LIBRARY_ROOTS:
                self._flag(node, _library_root_message(name, top))
            else:
                self._flag(
                    node,
                    "imports '" + name + "', which is not on the "
                    "Phase 0 allowlist. " + _ALLOWLIST_NOTE,
                )

    def _check_admitted_import(self, node: ast.AST, name: str) -> None:
        """An admitted library import, held to its scope and its zones.

        A scoped admission (zipfile, expat, numba, zlib) is refused at the
        import itself outside the modules that hold it: importing numba
        alone loads its compiler. And a module of the generation path,
        or one of the twin's writers that root it, may not even import a
        library that is not admitted for its zone (plan P4-D409 part 3
        (a)): what such a module loads is what a generate run loads.
        """
        prefix = name if name in _ALLOWED_MODULE_ATTRS else None
        if prefix is None:
            return
        if prefix in _MODULE_SCOPED_ADMISSIONS:
            allowed_in = _MODULE_SCOPED_ADMISSIONS[prefix]
            if self.module_name not in allowed_in:
                self._flag(node, _out_of_scope_message(name, prefix, allowed_in))
                return
        if (
            self.zone in (_ZONE_G, _ZONE_W)
            and prefix in _LIBRARY_ZONES
            and self.zone not in _LIBRARY_ZONES[prefix]
        ):
            self._flag(node, _zone_import_message(name, prefix, self.zone))

    def _check_private_import(self, node: ast.AST, module: str) -> None:
        """P4-D409 part 3 (b), at the import that would break it.

        No module outside zone P imports a zone P module, and no module
        of the generation path or of the twin's writers (zones G and W)
        imports a reading module (zone R): what those modules import, a
        generate run loads, and the generator reads the description and
        nothing else (P2-D1).
        """
        if not self.zone:
            return
        target = _MODULE_ZONES.get(module)
        if target == _ZONE_P and self.zone != _ZONE_P:
            place = (getattr(node, "lineno", 0), getattr(node, "col_offset", 0))
            where = self.import_sites[place] if place in self.import_sites else ""
            if (self.module_name, where, module) not in _PRIVATE_IMPORT_SITES:
                self._flag(node, _private_module_message(module))
        elif target == _ZONE_R and self.zone in (_ZONE_G, _ZONE_W):
            self._flag(node, _reading_module_message(module, self.zone))

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        self._handle_import_from(node, report=True)

    def _handle_import_from(self, node: ast.ImportFrom, report: bool) -> None:
        if node.level and node.level > 0:
            base = _FIRST_PARTY_ROOT
            if node.module:
                base = base + "." + node.module
            self._register_module_path(base)
            for alias in node.names:
                if alias.name == "*":
                    if report:
                        self._flag_star(node, base)
                    continue
                self._first_party_from_alias(node, base, alias, report)
            return

        module = node.module or ""
        top = module.partition(".")[0]

        if top == _FIRST_PARTY_ROOT:
            self._register_module_path(module)
            for alias in node.names:
                if alias.name == "*":
                    if report:
                        self._flag_star(node, module)
                    continue
                self._first_party_from_alias(node, module, alias, report)
            return

        for alias in node.names:
            if alias.name == "*":
                if report:
                    self._flag_star(node, module)
                continue
            if report and (alias.asname or alias.name) in _ALLOWED_CALL_BUILTINS:
                self._flag(
                    node, _builtin_shadow_message(alias.asname or alias.name)
                )
            dotted = module + "." + alias.name
            problem = _attr_component_message(alias.name, dotted)
            if problem is not None:
                if report:
                    self._flag(node, problem)
                continue
            message = self._policy_for(dotted, False)
            if message is not None:
                if report:
                    self._flag(node, message)
                continue
            kind = "module" if dotted in self.module_paths else "api"
            self._bind(alias.asname or alias.name, (kind, dotted))
            if report and kind == "module":
                # `from pyarrow import csv` imports the admitted module
                # as surely as `import pyarrow.csv` does (plan P4-D410).
                self._check_admitted_import(node, dotted)

    def _first_party_from_alias(
        self, node: ast.ImportFrom, module: str, alias: ast.alias, report: bool
    ) -> None:
        """Handle one name in a first-party `from` import.

        The name must be a submodule of the scanned tree or a name the
        sibling module genuinely defines. A name the sibling itself
        imported is rejected: importing it would launder the sibling's
        own imports past this audit (plan D6.2).
        """
        bound_name = alias.asname or alias.name
        dotted = module + "." + alias.name

        if report and bound_name in _ALLOWED_CALL_BUILTINS:
            self._flag(node, _builtin_shadow_message(bound_name))
        if dotted in self.first_party_modules:
            self._register_module_path(dotted)
            self._bind(bound_name, ("module", dotted))
            if report:
                self._check_private_import(node, dotted)
            return
        if report:
            self._check_private_import(node, module)

        exports = self.module_exports.get(module)
        if exports is not None:
            defined, imported_names, unsettled = exports
            if alias.name in defined:
                self._bind(bound_name, ("api", dotted))
                if alias.name in unsettled:
                    # The sibling binds this name more than once, or
                    # through a form whose value cannot be read. Which
                    # binding is in force is not settled by the text, so
                    # the unknown member joins and trust is withdrawn
                    # here rather than at the sibling's last line
                    # (review item P1-R6-F4).
                    self._bind(bound_name, None)
                    if report:
                        self._flag(
                            node, _unsettled_export_message(module, alias.name)
                        )
                return
            if report:
                if alias.name in imported_names:
                    self._flag(node, _reexport_message(module, alias.name))
                else:
                    self._flag(node, _undefined_export_message(module, alias.name))
            self._bind(bound_name, ("api", dotted))
            return

        # The sibling module's source is not part of this scan, so its
        # exports cannot be verified. A name that matches a known
        # module name would hand over a whole module; reject it.
        if alias.name in _MODULE_ATTR_BLOCK:
            if report:
                self._flag(node, _unverified_reexport_message(module, alias.name))
            self._bind(bound_name, ("api", dotted))
            return

        # The alias may itself be a module; register it so the
        # one-step rule counts from it, not through it.
        self._register_module_path(dotted)
        self._bind(bound_name, ("module", dotted))

    def _flag_star(self, node: ast.AST, module: str) -> None:
        self._flag(
            node,
            "uses 'from " + module + " import *', which creates names "
            "this audit cannot enumerate. Import each name explicitly.",
        )

    # -- expressions -------------------------------------------------

    # -- the closure rule (lane ARR-a, 2026-11-05, plan P4-D466) --------

    def visit(self, node: ast.AST) -> None:
        if self.array_parents and id(node) in self.array_parents:
            self._check_array_position(node)
        super().visit(node)

    def _array_kinds(self, node: ast.AST) -> "set[str]":
        """Which arrays an expression may hold: 'helper' (the audited
        helper's), 'draw' (the generator's draw or a word of it), both or
        neither, read position-blind (a restriction sees every binding)."""
        kinds: set[str] = set()
        for kind, origin in self._trust_origins(node):
            if kind != "instance":
                continue
            if origin == _ARRAY_ORIGIN:
                kinds.add("helper")
            elif origin in (_DRAW_ARRAY_ORIGIN, _DRAW_SCALAR_ORIGIN):
                kinds.add("draw")
        return kinds

    def _in_function_scope(self) -> bool:
        """True when the walk stands in a function's own scope (not the module, a class or a comprehension)."""
        return (
            len(self.scopes) > 1
            and not self.class_scopes[-1]
            and not self.comprehension_scopes[-1]
        )

    def _calls_exactly(self, call: ast.Call, names: "frozenset[str]") -> bool:
        """True when a call's function resolves, on every binding, to one of `names`."""
        parts = _chain_parts(call.func)
        if parts is None:
            return False
        resolved = self._resolve_exclusively(parts)
        return bool(resolved) and all(dotted in names for dotted in resolved)

    def _names_array_helper(self, dotted: str) -> bool:
        """True where a module path is the audited array helper or a package above it, read outside the helper.

        Lane ARR-a's repair 2, 2026-11-06 (LANE ARR RULINGS 5 (1)): such a
        path stands only at the head of a dotted path (_array_module_value_message).
        """
        return self.module_name != _ARRAY_HELPER and (
            dotted == _ARRAY_HELPER or _ARRAY_HELPER.startswith(dotted + ".")
        )

    def _calls_builtin(self, call: ast.Call, names: "frozenset[str]") -> bool:
        """True when a call's function is one of the built-ins `names`, unshadowed."""
        return (
            isinstance(call.func, ast.Name)
            and call.func.id in names
            and self._trust_lookup(call.func.id) is None
        )

    def _check_array_position(self, node: ast.AST) -> None:
        """Refuse an array standing where it could leave its module or reach
        library code this audit never enumerated (plan P4-D466).

        Outside the helper only the draw can be held, and only a name, a
        subscript, an attribute or the draw's own call can hold it there:
        an operator's result is refused through its operand.
        """
        if not isinstance(node, _ARRAY_CARRIERS):
            return
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            return
        if isinstance(node, ast.Attribute):
            # A method or an attribute of an array: the surface's own
            # rules govern it, and its receiver stands where it is checked.
            return
        if self.module_name != _ARRAY_HELPER and (
            isinstance(node, (ast.BinOp, ast.UnaryOp, ast.Compare, ast.IfExp, ast.BoolOp))
            or (
                isinstance(node, ast.Call)
                and not (isinstance(node.func, ast.Attribute) and node.func.attr == _DRAW_METHOD)
            )
        ):
            return
        if id(node) in self.array_flagged:
            return
        kinds = self._array_kinds(node)
        if not kinds:
            return
        parent, field, position = self.array_parents[id(node)]
        problem = None
        if "helper" in kinds:
            problem = self._helper_position_problem(node, parent, field)
        if problem is None and "draw" in kinds:
            problem = self._draw_position_problem(node, parent, field, position)
        if (
            problem is None
            and isinstance(node, ast.Name)
            and isinstance(node.ctx, ast.Load)
            and node.id not in self.trust_scopes[-1]
        ):
            problem = "taken from an enclosing scope (a closure capture)"
        if problem is not None:
            self.array_flagged.add(id(node))
            self._flag(node, _array_closure_message(kinds, problem))

    def _helper_position_problem(self, node: ast.AST, parent: ast.AST, field: str) -> "str | None":
        """None where an array of the helper may stand, else where it stands."""
        if isinstance(node, ast.Subscript) and not isinstance(node.ctx, ast.Load):
            if isinstance(node.ctx, ast.Store) and isinstance(parent, ast.Assign) and field == "targets":
                return None
            return "as the target of a deletion or an in-place operator"
        if isinstance(parent, ast.Assign) and field == "value":
            if all(isinstance(target, ast.Name) for target in parent.targets) and self._in_function_scope():
                return None
            if all(
                isinstance(target, ast.Subscript) and "helper" in self._array_kinds(target.value)
                for target in parent.targets
            ):
                return None
            return _array_position_text(parent, field)
        if isinstance(parent, ast.AnnAssign) and field == "value":
            if isinstance(parent.target, ast.Name) and self._in_function_scope():
                return None
            return _array_position_text(parent, field)
        if isinstance(parent, ast.Subscript) and field == "value":
            return None
        if isinstance(parent, ast.Subscript) and field == "slice":
            # An index array or a mask into an array; a lookup in a list or
            # a dictionary by a value of the helper keeps nothing of it, but
            # a store or a deletion there would keep it as a key.
            if isinstance(parent.ctx, ast.Load) or "helper" in self._array_kinds(parent.value):
                return None
            return "as the key of a store into a container"
        if isinstance(parent, ast.BinOp):
            if isinstance(parent.op, _ARRAY_ARITHMETIC):
                return None
            if isinstance(parent.op, (ast.LShift, ast.RShift)):
                if field == "left" and _is_shift_count(parent.right):
                    return None
                return "in a shift whose count is not a whole-number literal from 0 to 63 (or as the count)"
            return "as an operand of '" + _OPERATOR_TEXT.get(type(parent.op), type(parent.op).__name__) + "'"
        if isinstance(parent, ast.UnaryOp):
            if isinstance(parent.op, (ast.USub, ast.Invert)):
                return None
            return "under a unary operator other than - and ~"
        if isinstance(parent, ast.Compare):
            if len(parent.ops) == 1 and isinstance(parent.ops[0], _ARRAY_COMPARISONS):
                return None
            return "in a chained comparison, or under 'in' or 'is'"
        if isinstance(parent, ast.Call) and field == "args":
            if self._calls_builtin(parent, _ARRAY_EXITS) or self._calls_exactly(parent, _ARRAY_CONSTRUCTORS):
                return None
            return "as an argument of a call that is not an admitted numpy name nor int(), float() or len()"
        if isinstance(parent, ast.keyword):
            holder = self.array_parents.get(id(parent))
            if holder is not None and isinstance(holder[0], ast.Call) and self._calls_exactly(holder[0], _ARRAY_CONSTRUCTORS):
                return None
            return _array_position_text(parent, field)
        if isinstance(parent, ast.Tuple) and field == "elts" and isinstance(parent.ctx, ast.Load):
            holder = self.array_parents.get(id(parent))
            if (
                holder is not None
                and isinstance(holder[0], ast.Call)
                and holder[1] == "args"
                and holder[2] == 0
                and self._calls_exactly(holder[0], frozenset({"numpy.concatenate"}))
            ):
                return None
            return _array_position_text(parent, field)
        if isinstance(parent, ast.Attribute) and field == "value":
            if id(parent) in self.call_targets and parent.attr in ("astype", "tolist"):
                return None
            return _array_position_text(parent, field)
        if isinstance(parent, ast.Delete):
            return None
        return _array_position_text(parent, field)

    def _draw_position_problem(self, node: ast.AST, parent: ast.AST, field: str, position: int) -> "str | None":
        """None where the draw (or a word of it) may stand, else where it stands."""
        if isinstance(node, ast.Subscript) and not isinstance(node.ctx, ast.Load):
            return "as the target of a store, a deletion or an in-place operator"
        if isinstance(parent, ast.Assign) and field == "value":
            if all(isinstance(target, ast.Name) for target in parent.targets) and self._in_function_scope():
                return None
            return _array_position_text(parent, field)
        if isinstance(parent, ast.AnnAssign) and field == "value":
            if isinstance(parent.target, ast.Name) and self._in_function_scope():
                return None
            return _array_position_text(parent, field)
        if isinstance(parent, ast.Subscript) and field == "value" and isinstance(parent.ctx, ast.Load):
            return None
        if isinstance(parent, (ast.For, ast.comprehension)) and field == "iter":
            return None
        if isinstance(parent, ast.Call) and field == "args":
            if self._calls_builtin(parent, _DRAW_EXITS):
                return None
            if position == 0 and self._calls_exactly(parent, frozenset({_DRAW_READER})):
                return None
            if (
                position == 0
                and self.module_name == _ARRAY_HELPER
                and self._calls_exactly(parent, frozenset({"numpy.frombuffer"}))
            ):
                return None
            return (
                "as an argument of a call other than int(), len() and the "
                "draw's one reader, synthtwin.arrays.hidden_sums"
            )
        if isinstance(parent, ast.Delete):
            return None
        if isinstance(parent, ast.BinOp):
            return "as an operand of '" + _OPERATOR_TEXT.get(type(parent.op), type(parent.op).__name__) + "'"
        if isinstance(parent, (ast.UnaryOp, ast.Compare)):
            return "under an operator"
        return _array_position_text(parent, field)

    def visit_Name(self, node: ast.Name) -> None:
        self._check_name(node, node.id)
        if isinstance(node.ctx, ast.Load) and id(node) not in self.call_targets:
            # Missing a fenced reference would let the reader be stored
            # or passed unremarked, so the identities are the
            # position-blind ones (review item P1-R6-F4).
            for dotted in self._trust_resolve([node.id]):
                if dotted in _FENCED_APIS:
                    self._flag(node, _fenced_reference_message(dotted))
                    return
                if dotted in _CALL_ONLY_APIS:
                    self._flag(node, _call_only_message(dotted))
                    return
                if dotted in self.compiled_functions:
                    self._flag(node, _compiled_reference_message(dotted))
                    return
                if dotted in _ARGUMENT_RULES:
                    self._flag(node, _argument_rule_reference_message(dotted))
                    return
        if isinstance(node.ctx, ast.Load):
            self._check_solver_result(node)
            bound = self._lookup(node.id)
            if bound:
                seen: set[str] = set()
                for kind, origin in sorted(bound):
                    # Lane ARR-a's repair 2, 2026-11-06 (LANE ARR RULINGS 5
                    # (1)): the helper's module, or the package above it, as
                    # a bare value outside the helper.
                    # The package above it may hold the polish kernel too,
                    # whose own rule below still speaks.
                    if kind in ("module", "api") and self._names_array_helper(origin):
                        message_text = _array_module_value_message(origin)
                        if message_text not in seen:
                            seen.add(message_text)
                            self._flag(node, message_text)
                    if kind in _VALUE_ORIGIN_KINDS:
                        # Reading a scanned definition, an api-instance,
                        # a literal, a plain number, an open output
                        # handle, a scanned call's result, a gate-checked
                        # string, or an untraced value is fine; only what
                        # is DONE with them is restricted.
                        continue
                    # A first-party module may be a bare value, save one
                    # that holds a compiled kernel function, and the
                    # package above it: through `[kernel][0].propose` the
                    # dispatcher is reached by no name this audit holds
                    # to calls (the verify of lane DEP-1's repair 1).
                    if kind == "module" and (
                        not origin.startswith(_FIRST_PARTY_ROOT)
                        or any(
                            compiled.startswith(origin + ".")
                            for compiled in self.compiled_functions
                        )
                    ):
                        message: str | None = _bare_module_message(origin)
                    else:
                        message = self._policy_for(origin, False)
                    if message is not None and message not in seen:
                        seen.add(message)
                        self._flag(node, message)
        elif isinstance(node.ctx, (ast.Store, ast.Del)):
            if node.id in _ALLOWED_CALL_BUILTINS:
                self._flag(node, _builtin_shadow_message(node.id))
            # Record that the name is bound to something untraced here.
            # Every origin the name already had is kept: a store on one
            # path never proves the old value is gone on another path,
            # and the unknown member this store adds is never discarded.
            self._bind(node.id, None)

    def _check_restricted_attribute(self, node: ast.Attribute) -> bool:
        """Reject an unenumerated attribute of a pandas/numpy value.

        Letting the read through GRANTS -- `frame.style` reaches a whole
        unenumerated capability with no call in sight -- so the receiver
        is read position-blind. From the walk's own view, a name that
        holds the library's object on a binding written BELOW the read
        carried no library origin there at all and every attribute of it
        was allowed (review item P1-R6-F4).
        """
        if id(node) in self.call_targets:
            # A method call; the method rule governs it.
            return False
        for kind, origin in sorted(self._trust_origins(node.value)):
            if kind == "localhandle":
                # The output handle answers to two methods and no
                # attribute at all (plan P4-D415): its `buffer` would
                # write bytes past the text rule, its `name` reads back
                # where it is.
                self._flag(node, _localhandle_attribute_message(node.attr))
                return True
            if kind != "instance":
                continue
            key = _surface_key(origin)
            if key is None:
                continue
            if node.attr in _surface_attributes(key):
                continue
            self._flag(node, _restricted_attribute_message(node.attr, key))
            return True
        return False

    def _check_solver_result(self, node: ast.expr) -> None:
        """The solver's result is bound to a name and goes nowhere else.

        Plan P4-D409 part 5, lane DEP-1's repair 2 (plan P4-D410): what
        scipy.optimize.milp returns is a dictionary of HiGHS' floats, so
        `found['x']` reads what the closed attribute `found.x` reads, and
        a result returned, passed or put in a container leaves for code
        this audit then reads as untraced. The value may stand only in
        the positions scan_source records -- bound to a plain name,
        thrown away, or read through an attribute, which the surface
        rule governs -- and asked position-blind, as every restriction
        is, so a binding written below the use counts too.
        """
        if not self.watch_solver_results:
            return
        if id(node) in self.solver_result_positions:
            return
        for kind, origin in sorted(self._trust_origins(node)):
            if kind == "instance" and origin in _SOLVER_RESULT_ORIGINS:
                self._flag(
                    node, _solver_result_message(id(node) in self.subscript_values)
                )
                return

    def visit_Attribute(self, node: ast.Attribute) -> None:
        if self._check_restricted_attribute(node):
            return
        parts = _chain_parts(node)
        if parts is not None and id(node) not in self.call_targets:
            # Position-blind, for the reason given in visit_Name.
            for dotted in self._trust_resolve(parts):
                if dotted in _FENCED_APIS:
                    self._flag(node, _fenced_reference_message(dotted))
                    return
                if dotted in _CALL_ONLY_APIS:
                    self._flag(node, _call_only_message(dotted))
                    return
                if dotted in _ARGUMENT_RULES:
                    self._flag(node, _argument_rule_reference_message(dotted))
                    return
        if parts is not None:
            # A compiled kernel function reached through a module, or an
            # attribute of one: called and nothing else, so a method
            # call on it (`recompile`) is refused here too.
            for dotted in self._trust_resolve(parts):
                for compiled in sorted(self.compiled_functions):
                    if dotted == compiled and id(node) in self.call_targets:
                        continue
                    if dotted == compiled or dotted.startswith(compiled + "."):
                        self._flag(node, _compiled_reference_message(compiled))
                        return
        if parts is None:
            # Attribute on a computed value (call result, subscript,
            # literal): only the attribute-name bans apply to the READ;
            # calling the attribute is checked in visit_Call.
            self._check_attr_component(node, node.attr, None)
            self.generic_visit(node)
            return

        candidates = self._resolve(parts)
        primary = candidates[0] if len(candidates) == 1 else None
        flagged = False
        for part in parts[1:]:
            if self._check_attr_component(node, part, primary):
                flagged = True
        if flagged:
            return
        if not candidates:
            self._check_name(node, parts[0])
            return
        is_store = isinstance(node.ctx, (ast.Store, ast.Del))
        seen: set[str] = set()
        for dotted in candidates:
            # Lane ARR-a's repair 2, 2026-11-06 (LANE ARR RULINGS 5 (1)): a
            # whole chain naming the helper's module, or the package above
            # it, is that module used as a bare value.
            if not is_store and self._names_array_helper(dotted):
                message_text = _array_module_value_message(dotted)
                if message_text not in seen:
                    seen.add(message_text)
                    self._flag(node, message_text)
                continue
            message = self._policy_for(dotted, is_store)
            if message is None and not is_store and dotted in self.module_paths:
                # The chain resolves to a module object used as a plain
                # value (for example passing os.path into a function).
                message = _bare_module_message(dotted)
            if message is not None and message not in seen:
                seen.add(message)
                self._flag(node, message)
        # A pure chain has no other children worth visiting; skipping
        # them avoids reporting the same chain twice.

    def _check_fenced_call(self, node: ast.Call) -> None:
        """A fenced API may only be called with a validated local path.

        The identities are the ACCUMULATING position-blind ones: if the
        callee might be the fenced reader on any binding the scope
        makes, the argument rule applies. Asked exclusively, a callee
        with a second possible origin named the fenced API on neither
        answer and the call went unchecked; asked from the walk's own
        view, a callee named above its binding did the same (review
        item P1-R6-F4).
        """
        parts = _chain_parts(node.func)
        if parts is None:
            return
        for dotted in self._trust_resolve(parts):
            if dotted not in _FENCED_APIS:
                continue
            if not node.args or isinstance(node.args[0], ast.Starred):
                self._flag(node, _fenced_argument_message(dotted))
                return
            if self._trust_origins(node.args[0]) != {_LOCALPATH}:
                self._flag(node, _fenced_argument_message(dotted))
            return

    def _check_argument_rules(self, node: ast.Call) -> None:
        """The argument rules of plan P4-D409 part 3 (d) (lane DEP-1, P4-D410).

        The identities are the accumulating position-blind ones, for the
        reason _check_fenced_call gives: a callee that might be one of
        these APIs on any binding the scope makes is checked as that API.
        `n_jobs` is refused on every call whatever its callee, because the
        rule is about what a keyword can start, not about one library.
        """
        for keyword in node.keywords:
            if keyword.arg == "n_jobs":
                self._flag(node, _n_jobs_message())
        parts = _chain_parts(node.func)
        if parts is None:
            return
        for dotted in sorted(set(self._trust_resolve(parts))):
            rule = _ARGUMENT_RULES.get(dotted)
            if rule is None:
                continue
            detail = rule(self, node)
            if detail is not None:
                self._flag(node, _argument_rule_message(dotted, detail))

    def _is_call_of(self, value: ast.AST, dotted: str) -> bool:
        """True when ``value`` is written as a direct call of exactly ``dotted``."""
        if not isinstance(value, ast.Call):
            return False
        parts = _chain_parts(value.func)
        if parts is None:
            return False
        resolved = self._trust_resolve(parts)
        return bool(resolved) and set(resolved) == {dotted}

    def _check_writer_handle(self, node: ast.Call) -> None:
        """A CSV writer may be built only over this run's own output
        file (extension E9).

        csv.writer calls the write method of whatever object it is
        handed, so the object in that position decides where the twin
        goes. The only value accepted there is a handle this audit
        watched being opened on a path that passed validate_local_path
        -- the transaction's own target -- and a caller-supplied object,
        a computed value, or a handle opened on an unvalidated path is
        refused. The identities are the accumulating position-blind
        ones, for the reason _check_fenced_call gives: a callee that
        might be csv.writer on any binding the scope makes must be
        checked as csv.writer.
        """
        parts = _chain_parts(node.func)
        if parts is None:
            return
        if _WRITER_ORIGIN not in self._trust_resolve(parts):
            return
        if not node.args or isinstance(node.args[0], ast.Starred):
            self._flag(node, _writer_handle_message())
            return
        if self._trust_origins(node.args[0]) != {_LOCALHANDLE}:
            self._flag(node, _writer_handle_message())

    def _check_type_parameters(self, node: ast.AST) -> None:
        """Refuse a PEP 695 type-parameter list.

        `def name[T](...)`, `class Name[T]:` and `type X[T] = ...` bind
        T in a lazily evaluated scope of its own, wrapped around the
        definition. The name lives in a plain string field there, so no
        store is recorded, and inside the body T wins over anything of
        the same name from the module -- `def fetch[Path](...)` makes
        every `Path` in the body the type parameter, not the import.
        This audit does not model that scope, so it refuses the form
        instead of reading the body under a binding it cannot see
        (review item P1-R6-F4).
        """
        if getattr(node, "type_params", ()):
            self._flag(node, _type_parameter_message())

    def visit_TypeAlias(self, node: ast.AST) -> None:
        """Refuse `type X = ...`: its right-hand side is evaluated
        lazily, on first use, in a scope of its own (review item
        P1-R6-F4)."""
        self._flag(node, _type_alias_message())
        self._check_type_parameters(node)

    def visit_Global(self, node: ast.Global) -> None:
        self._flag(node, _scope_escape_message("global"))

    def visit_Nonlocal(self, node: ast.Nonlocal) -> None:
        self._flag(node, _scope_escape_message("nonlocal"))

    def visit_Call(self, node: ast.Call) -> None:
        self._check_fenced_call(node)
        self._check_writer_handle(node)
        self._check_argument_rules(node)
        self._check_solver_result(node)
        # A CLOSED GRAMMAR for call targets (review item P1-R3-F7). A
        # call target is either a bare name or a pure dotted chain, and
        # nothing else. Every other shape -- a conditional expression, a
        # boolean expression, a walrus, a starred or awaited value, a
        # comparison -- is a target this audit cannot resolve, and each
        # of those forms was found invoking a caller-supplied callback
        # through a receiver whose identity the slot rules then could not
        # see. Rejecting the shape outright is the only version of this
        # rule that does not need a new case for every syntax Python
        # gains.
        if not isinstance(node.func, (ast.Name, ast.Attribute)):
            self._flag(
                node,
                "calls a target written in a form this audit does not "
                "resolve. A call must name its function directly -- a "
                "plain name, or a dotted path -- so that reading the "
                "source shows what runs. Conditional, boolean, "
                "assignment and unpacking expressions in the function "
                "position hide the receiver, and with it the rules "
                "about what may be handed to it.",
            )
            self.generic_visit(node)
            return
        if isinstance(node.func, ast.Attribute) and not isinstance(
            node.func.value,
            (
                ast.Name,
                ast.Attribute,
                ast.Call,
                ast.Constant,
                ast.Subscript,
                ast.JoinedStr,
            ),
        ):
            self._flag(
                node,
                "calls a method on a value written in a form this audit "
                "does not resolve (a conditional, boolean, assignment "
                "or unpacking expression). The receiver decides which "
                "rules apply to the call, so it must be written as a "
                "name, a dotted path, or a call whose target this audit "
                "can read.",
            )
            self.generic_visit(node)
            return
        if isinstance(node.func, (ast.Subscript, ast.Call)):
            self._flag(
                node,
                "calls a target that is computed while the program "
                "runs (the result of a lookup or of another call), so "
                "this audit cannot tell what would run. Call the "
                "function by its direct dotted name.",
            )
        elif isinstance(node.func, ast.Name):
            self._check_call_target(node, node.func.id)
        elif isinstance(node.func, ast.Attribute):
            self._check_method_call(node)
        self._check_callable_arguments(node)
        self._check_callback_slots(node)
        self.generic_visit(node)

    def _check_call_target(self, node: ast.Call, name: str) -> None:
        """Reject a bare-name call unless EVERY possible origin of the
        name is something this audit can check (plan D6.2: callback
        parameters are banned in Phase 0 source). The unknown member is
        never discarded, so a name that might still hold an untraced
        value is rejected even when another branch rebound it to an
        allowed API. Traced origins are checked where the name is read.
        """
        # Accepting this call GRANTS something, so both halves of the
        # decision read the position-blind view: whether the name is
        # bound in this scope at all, and which origins it may hold.
        # Asking the walk's own view whether the name was bound YET let
        # a call above every binding of a shadowing name fall through to
        # the built-in branch below -- the built-in is what Python runs
        # only if no binding of that name exists anywhere in the scope,
        # which is a scope-wide question and never a positional one
        # (review item P1-R6-F4).
        bound = self._trust_lookup(name)
        if bound is None:
            if (
                name in _ALLOWED_CALL_BUILTINS
                or name in _BANNED_BUILTINS
                or name in _FORBIDDEN_MODULES
                or name in _ENTRY_POINT_TOKENS
                or _is_dunder(name)
            ):
                # Either an accepted builtin, or already flagged by the
                # name checks that run on the same node.
                return
            self._flag(node, _unknown_call_message(name))
            return
        for kind, _origin in bound:
            if kind not in ("def", "module", "api"):
                self._flag(node, _unknown_call_message(name))
                return

    def _check_method_call(self, node: ast.Call) -> None:
        """Apply the two-case method-call policy from the module
        docstring: api-instances accept any method (with the
        callable-accepting ones enumerated as slots); values this
        audit reads as plain built-in constants -- a literal, or a
        parameter behind the exact isinstance type gate -- accept
        only the enumerated str data methods, and then only with
        literal or fully resolved known-safe arguments. EVERY other
        receiver is rejected: there are no method calls on untraced
        values. The type gate raises confidence that a receiver is a
        string; it does not settle that the receiver is a built-in
        str, so an accepted call target is resolved under this
        enumerated policy rather than shown to be exact (the
        best-effort scope ratified as D6 Amendment A3, whose residual
        is caller-supplied code -- see the module docstring).
        Module and api-rooted chains are checked by the dotted-path
        policy in visit_Attribute."""
        func = node.func
        if not isinstance(func, ast.Attribute):
            return
        method = func.attr
        receiver = self._trust_origins(func.value)
        kinds = {kind for kind, _origin in receiver}
        if kinds == {"localhandle"}:
            # The output handle (plan P4-D415): write and close, in
            # `writing` alone, each with its own count of positional
            # arguments and nothing by name or expanded.
            if (
                method not in _LOCALHANDLE_METHODS
                or self.module_name not in _LOCALHANDLE_WRITERS
                or node.keywords
                or len(node.args) != _LOCALHANDLE_METHODS[method]
                or any(isinstance(value, ast.Starred) for value in node.args)
            ):
                self._flag(node, _localhandle_message(method))
            return
        if kinds <= {"module", "api", "instance", "localpath"}:
            for kind, origin in sorted(receiver):
                if kind != "instance":
                    continue
                key = _surface_key(origin)
                if key is None:
                    continue
                if method not in _surface_methods(key):
                    self._flag(node, _restricted_instance_message(method, key))
                    return
                # A PERMITTED method on an ATTRIBUTE of the surface is a read
                # of that attribute first (lane FORMATS): `meta.notes.copy()`
                # reads `notes` before `copy` runs, so the receiver's chain is
                # held to the surface's attributes as a plain read is. Until
                # a surface admitted a method a chain could end in (pyreadstat's
                # `copy`), no permitted method made this reachable.
                inner = func.value
                while isinstance(inner, ast.Attribute):
                    if self._check_restricted_attribute(inner):
                        return
                    inner = inner.value
                # A PERMITTED name is not a permitted call: what the
                # library does with the ARGUMENTS is a second question,
                # and the surfaces that have an answer give it here
                # (E8's draw, E9's two row methods).
                if self._check_surface_arguments(node, key, method):
                    return
            return
        if not kinds <= {
            "module",
            "api",
            "instance",
            "localpath",
            "literal",
            "str",
        }:
            self._flag(node, _unknown_method_message(method))
            return
        if method not in _STR_METHODS:
            self._flag(node, _str_method_message(method))
            return
        # An enumerated str data method on an accepted string receiver:
        # every argument must be a plain literal or a value this audit
        # fully resolved as safe -- no unknowns, no callables.
        # str.format invokes the formatting protocol of what it is
        # handed.
        values = list(node.args) + [keyword.value for keyword in node.keywords]
        for value in values:
            inner = value.value if isinstance(value, ast.Starred) else value
            if isinstance(inner, ast.Constant):
                continue
            origins = self._trust_origins(inner)
            if all(_is_safe_data(kind, origin) for kind, origin in origins):
                continue
            self._flag(node, _unknown_method_argument_message(method))

    def _check_surface_arguments(
        self, node: ast.Call, key: str, method: str
    ) -> bool:
        """Check the arguments of a permitted call on a restricted
        surface. Returns True when something was flagged.

        Accepts the call node, the surface the receiver belongs to, and
        the method name, which the caller has already found in that
        surface's enumeration. Two surfaces have argument rules and the
        rest have none:

        - the one permitted draw (E8), whose five argument slots are
          enumerated in both the positional and the keyword form and
          must each hold a first-party value;
        - the CSV writer's two row methods (E9), whose rows must be
          sequences built under this audit's eyes.

        Deterministic; raises nothing; reports through self._flag.
        """
        if key == _GENERATOR_ORIGIN and method == _DRAW_METHOD:
            return self._check_draw_arguments(node)
        if key == _ARRAY_ORIGIN:
            # Lane ARR-a, 2026-11-05 (plan P4-D466): astype takes one dtype
            # written as a literal, by position; tolist takes nothing.
            detail = _array_method_detail(node, method)
            if detail is not None:
                self._flag(node, _array_method_message(method, detail))
                return True
            return False
        if key == _WRITER_ORIGIN and method in _surface_methods(_WRITER_ORIGIN):
            return self._check_writer_rows(node, method)
        return False

    def _check_draw_arguments(self, node: ast.Call) -> bool:
        """Hold the one permitted draw to its enumerated argument form.

        The five slots are low, high, size, dtype and endpoint, in that
        positional order, and every one of them must hold a value this
        package built itself: a literal, a name bound only to literals,
        a plain number int() or len() made, or something this package's
        own code returned. A caller-derived value in ANY of them is
        refused in EITHER form, because the library reads each argument
        through a protocol of the object it finds there, and the method
        name being permitted settles nothing about that.

        Expansion is refused for the same reason the callback-slot rule
        refuses it: `*values` and `**options` hide which value lands in
        which slot. A positional argument past the fifth, or a keyword
        outside the five names, is refused as a form this audit does not
        recognize rather than read as something it might mean.

        Returns True when something was flagged.
        """
        flagged = False
        if len(node.args) > len(_DRAW_SLOTS):
            self._flag(node, _draw_form_message("with more arguments than it has"))
            flagged = True
        for index, argument in enumerate(node.args):
            if isinstance(argument, ast.Starred):
                self._flag(node, _draw_form_message("with '*' expansion"))
                flagged = True
                continue
            if index >= len(_DRAW_SLOTS):
                continue
            if not self._is_first_party_value(argument):
                self._flag(node, _draw_argument_message(_DRAW_SLOTS[index]))
                flagged = True
        for keyword in node.keywords:
            if keyword.arg is None:
                self._flag(node, _draw_form_message("with '**' expansion"))
                flagged = True
                continue
            if keyword.arg not in _DRAW_SLOTS:
                self._flag(
                    node,
                    _draw_form_message(
                        "with an argument named '" + keyword.arg + "'"
                    ),
                )
                flagged = True
                continue
            if not self._is_first_party_value(keyword.value):
                self._flag(node, _draw_argument_message(keyword.arg))
                flagged = True
        return flagged

    def _check_writer_rows(self, node: ast.Call, method: str) -> bool:
        """Hold writerow and writerows to first-party rows (E9).

        The writer iterates whatever it is handed and turns every cell
        into text through that cell's own methods, so a row source this
        audit did not watch being built is a caller's object running its
        own code inside the library. Expansion is refused as well: it
        hides what is being handed over. Returns True when something was
        flagged.
        """
        flagged = False
        values = list(node.args) + [keyword.value for keyword in node.keywords]
        for keyword in node.keywords:
            if keyword.arg is None:
                self._flag(node, _writer_row_message(method))
                return True
        for value in values:
            if isinstance(value, ast.Starred):
                self._flag(node, _writer_row_message(method))
                flagged = True
                continue
            if not self._is_first_party_value(value):
                self._flag(node, _writer_row_message(method))
                flagged = True
        return flagged

    def _is_first_party_value(self, value: ast.AST) -> bool:
        """True when an expression is one this package built itself.

        Accepts any expression node. A literal, a display (list, tuple
        or set) whose every element is first-party, a comprehension
        whose element is first-party, and a name or call whose every
        origin is first-party all qualify; a caller-supplied parameter,
        an attribute of an untraced value, and any library object do
        not. A comprehension is read with its own target names bound to
        the unknown member, exactly as the comprehension scope binds
        them, so `[cell for cell in rows]` is not first-party while
        `[str(cell) for cell in rows]` is: the second builds every cell
        under this audit's eyes.

        Asked position-blind throughout, because a True here GRANTS.
        Raises nothing.
        """
        if isinstance(value, ast.Constant):
            return True
        if isinstance(value, (ast.List, ast.Tuple, ast.Set)):
            return all(
                self._is_first_party_value(
                    element.value if isinstance(element, ast.Starred) else element
                )
                for element in value.elts
            )
        if isinstance(value, (ast.ListComp, ast.SetComp, ast.GeneratorExp)):
            return self._comprehension_element_is_first_party(value)
        origins = self._trust_origins(value)
        return bool(origins) and all(
            _is_first_party(kind, origin) for kind, origin in origins
        )

    def _comprehension_element_is_first_party(
        self, node: "ast.ListComp | ast.SetComp | ast.GeneratorExp"
    ) -> bool:
        """True when a comprehension builds every element itself.

        The element expression is read in a scope of its own where every
        target name the comprehension binds carries the unknown member,
        which is what the comprehension scope itself does: the value
        yielded by an iterable is not something this audit can read, so
        an element that is just a target name is not first-party, while
        one built from it by str() or by a scanned function is.
        """
        shadow: dict[str, set[tuple[str, str]]] = {}
        for generator in node.generators:
            for inner in ast.walk(generator.target):
                if isinstance(inner, ast.Name):
                    shadow[inner.id] = {_UNKNOWN}
        walk_scopes = self._open_trust_view()
        self.scopes.append(shadow)
        self.class_scopes.append(False)
        self.comprehension_scopes.append(True)
        try:
            return self._is_first_party_value(node.elt)
        finally:
            self.scopes.pop()
            self.class_scopes.pop()
            self.comprehension_scopes.pop()
            self._close_trust_view(walk_scopes)

    def _callee_is_first_party(self, func: ast.AST) -> bool:
        """True when every possible call target is defined in the
        scanned tree (a scanned def/class or a first-party module
        member)."""
        if isinstance(func, ast.Name):
            # True here GRANTS -- it lets a callable be handed over
            # unquestioned -- so the whole decision reads the
            # position-blind view and nothing else. A second, positional
            # test for "is the name bound yet" used to stand in front of
            # this one; it is gone (review item P1-R6-F4).
            bound = self._trust_lookup(func.id)
            if not bound:
                return False
            for kind, origin in bound:
                if kind == "def":
                    continue
                if kind in ("module", "api") and (
                    origin == _FIRST_PARTY_ROOT
                    or origin.startswith(_FIRST_PARTY_ROOT + ".")
                ):
                    continue
                return False
            return True
        if isinstance(func, ast.Attribute):
            parts = _chain_parts(func)
            if parts is None:
                return False
            candidates = self._resolve_exclusively(parts)
            if not candidates:
                return False
            for dotted in candidates:
                if dotted != _FIRST_PARTY_ROOT and not dotted.startswith(
                    _FIRST_PARTY_ROOT + "."
                ):
                    return False
            return True
        return False

    def _check_callable_arguments(self, node: ast.Call) -> None:
        """Reject a function or lambda passed as an argument to a
        callee that is not defined in the scanned tree. Outside code
        could keep the callable and run it at any time; a scanned
        callee is fine because every call site inside it is scanned
        under the same rules."""
        if self._callee_is_first_party(node.func):
            return
        values = list(node.args) + [keyword.value for keyword in node.keywords]
        for value in values:
            inner = value.value if isinstance(value, ast.Starred) else value
            if isinstance(inner, ast.Lambda):
                self._flag(node, _callable_argument_message("a lambda function"))
            elif isinstance(inner, ast.Name):
                bound = self._lookup(inner.id)
                if bound and any(kind == "def" for kind, _origin in bound):
                    self._flag(
                        node,
                        _callable_argument_message(
                            "the function '" + inner.id + "'"
                        ),
                    )

    def _callee_slot_identities(self, node: ast.Call) -> "set[str]":
        """The call target's possible identities for the callback-slot
        table: a bare accepted built-in name, an allowlist-traced
        dotted API, or an api-instance method (the producing API's
        dotted path plus the method name).

        An identity MISSING from this set silently skips the slot rules
        for that callee, which is a grant of silence, so the whole set
        is drawn from the position-blind view: every binding the scope
        makes, wherever it stands. Read from the walk's own view, a
        callee named above the binding that gives it its identity
        carried no identity at all and its callable-accepting slots
        went unchecked (review item P1-R6-F4).
        """
        func = node.func
        identities: set[str] = set()
        if isinstance(func, ast.Name):
            bound = self._trust_lookup(func.id)
            if bound is None:
                if func.id in _ALLOWED_CALL_BUILTINS:
                    identities.add(func.id)
            else:
                for kind, origin in bound:
                    if kind == "api":
                        identities.add(origin)
        elif isinstance(func, ast.Attribute):
            parts = _chain_parts(func)
            if parts is not None:
                identities.update(self._trust_resolve(parts))
                for kind, origin in self._trust_origins(func.value):
                    if kind == "instance":
                        identities.add(origin + "." + func.attr)
                    elif kind == "localpath":
                        # A validated path is a pathlib.Path. The
                        # fence repair must not cost Path its slot
                        # rules (review item P1-R2-F10).
                        identities.add("pathlib.Path." + func.attr)
        return identities

    def _callback_slot_ok(self, value: ast.AST) -> bool:
        """True when a value placed in a callback slot is cleared: a
        plain literal, an unshadowed accepted built-in named directly
        (str, int, ...), or a directly named non-first-party
        allowlisted API. Everything else -- a caller-supplied
        parameter above all -- would run outside scanned control."""
        if isinstance(value, ast.Constant):
            return True
        if isinstance(value, ast.Name) and self._trust_lookup(value.id) is None:
            return value.id in _ALLOWED_CALL_BUILTINS
        for kind, origin in self._trust_origins(value):
            if kind != "api":
                return False
            top = origin.partition(".")[0]
            if top == "builtins" or top == _FIRST_PARTY_ROOT:
                return False
            if self._policy_for(origin, False) is not None:
                return False
        return True

    def _slot_flagged_elsewhere(self, value: ast.AST) -> bool:
        """True when the any-position callable-argument rule already
        rejects this slot value (a lambda, or a name bound to a
        scanned def), so a second message would only repeat it."""
        if isinstance(value, ast.Lambda):
            return True
        if isinstance(value, ast.Name):
            bound = self._lookup(value.id)
            if bound and any(kind == "def" for kind, _origin in bound):
                return True
        return False

    def _check_callback_slots(self, node: ast.Call) -> None:
        """Reject an untraceable value in a callable-accepting slot of
        an allowed external API (the enumerated _CALLBACK_SLOTS table).
        The API would invoke whatever sits there, so an unknown or
        parameter-derived value in such a slot is a call target this
        audit cannot see."""
        keyword_slots: set[str] = set()
        positional_slots: dict[int, str] = {}
        names: list[str] = []
        for identity in sorted(self._callee_slot_identities(node)):
            slots = _CALLBACK_SLOTS.get(identity)
            if slots is None:
                continue
            if identity == "iter" and len(node.args) < 2:
                # One-argument iter takes plain data; only the
                # two-argument form calls its first argument.
                continue
            names.append("'" + identity + "'")
            keyword_slots |= slots[0]
            positional_slots.update(slots[1])
        if not names:
            return
        callee = " or ".join(names)
        for keyword in node.keywords:
            if keyword.arg is None:
                if keyword_slots:
                    self._flag(node, _unpacked_slot_message(callee, "**"))
                continue
            if (
                keyword.arg in keyword_slots
                and not self._slot_flagged_elsewhere(keyword.value)
                and not self._callback_slot_ok(keyword.value)
            ):
                self._flag(node, _callback_slot_message(callee, keyword.arg))
        for index, argument in enumerate(node.args):
            if isinstance(argument, ast.Starred):
                if positional_slots:
                    self._flag(node, _unpacked_slot_message(callee, "*"))
                continue
            slot = positional_slots.get(index)
            if slot is None or self._slot_flagged_elsewhere(argument):
                continue
            if not self._callback_slot_ok(argument):
                self._flag(node, _callback_slot_message(callee, slot))

    def visit_MatchAs(self, node: ast.MatchAs) -> None:
        # `case path:` and `case X() as path:` bind `path`. The name is a
        # plain string field here, not a Name node, so no ordinary store
        # was ever recorded and the captured value inherited the old
        # origin -- which let a data frame be captured under a name that
        # still looked like a validated path (review item P1-R5-F1).
        if node.name is not None:
            self._bind(node.name, None)
        self.generic_visit(node)

    def visit_MatchStar(self, node: ast.MatchStar) -> None:
        if node.name is not None:
            self._bind(node.name, None)
        self.generic_visit(node)

    def visit_MatchMapping(self, node: ast.MatchMapping) -> None:
        if node.rest is not None:
            self._bind(node.rest, None)
        self.generic_visit(node)

    def visit_Subscript(self, node: ast.Subscript) -> None:
        parts = _chain_parts(node.value)
        candidates = self._resolve(parts) if parts else []
        if "os.environ" in candidates and isinstance(
            node.ctx, (ast.Store, ast.Del)
        ):
            self._flag(
                node,
                "changes os.environ. The allowlist permits reading "
                "environment variables only; remove the write.",
            )
        self.generic_visit(node)

    # -- statements that bind names ----------------------------------

    def visit_Assign(self, node: ast.Assign) -> None:
        self.visit(node.value)
        for target in node.targets:
            if isinstance(target, ast.Name):
                self._check_name(target, target.id)
                if target.id in _ALLOWED_CALL_BUILTINS:
                    self._flag(target, _builtin_shadow_message(target.id))
                self._bind_from_value(target.id, node.value)
            else:
                self.visit(target)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        self.visit(node.annotation)
        if node.value is not None:
            self.visit(node.value)
        if isinstance(node.target, ast.Name):
            self._check_name(node.target, node.target.id)
            if node.target.id in _ALLOWED_CALL_BUILTINS:
                self._flag(node.target, _builtin_shadow_message(node.target.id))
            if node.value is not None:
                self._bind_from_value(node.target.id, node.value)
            else:
                self._bind(node.target.id, None)
        else:
            self.visit(node.target)

    def visit_AugAssign(self, node: ast.AugAssign) -> None:
        # Lane ARR-a, 2026-11-05 (plan P4-D466): no in-place operator on an
        # array (its operator and its result's dtype are numpy's choice).
        if self.array_parents and id(node.target) in self.array_parents:
            target = node.target
            held = target.value if isinstance(target, (ast.Subscript, ast.Attribute)) else target
            kinds = (
                {
                    "helper" if origin[1] == _ARRAY_ORIGIN else "draw"
                    for origin in (self._trust_lookup(held.id) or set())
                    if origin[0] == "instance" and origin[1] in _ARRAY_FAMILY
                }
                if isinstance(held, ast.Name)
                else self._array_kinds(held)
            ) | self._array_kinds(node.value)
            if kinds:
                self._flag(node, _array_closure_message(kinds, "under an in-place operator"))
        self.visit(node.value)
        self.visit(node.target)

    def visit_NamedExpr(self, node: ast.NamedExpr) -> None:
        """`name := value` binds like any other store -- the value is
        left untraced, exactly as an ordinary Name store leaves it --
        but inside a comprehension it binds in the scope AROUND the
        comprehension, not in the comprehension's own scope. Recording
        it in the comprehension scope would have hidden the rebinding
        from the surrounding code, which would go on trusting the origin
        the name held before (review item P1-R6-F4)."""
        self.visit(node.value)
        target = node.target
        if isinstance(target, ast.Name):
            self._check_name(target, target.id)
            if target.id in _ALLOWED_CALL_BUILTINS:
                self._flag(target, _builtin_shadow_message(target.id))
            self._bind(target.id, None, scope=self._walrus_scope())
        else:
            self.visit(target)

    # -- scopes ------------------------------------------------------

    def visit_Module(self, node: ast.Module) -> None:
        self._collect_scope_bindings(node.body)
        self._build_trust_scope(list(node.body), None)
        self._walk_scope_body(node.body)
        self._check_compiled_names(node)

    def _check_compiled_names(self, node: ast.Module) -> None:
        """Inside the polish kernel, its compiled functions are called and nothing else.

        Read from the text, not from the walk: every name written with a
        compiled function's spelling, in any scope and on any line, is
        the function of a call or a violation, so no alias, attribute,
        argument, store or deletion of the dispatcher passes, whichever
        order the lines run in (lane DEP-1, plan P4-D410).
        """
        if not self.compiled_names:
            return
        for inner in ast.walk(node):
            if (
                isinstance(inner, ast.Name)
                and inner.id in self.compiled_names
                and id(inner) not in self.call_targets
            ):
                self._flag(inner, _compiled_reference_message(inner.id))
        # A compiled function makes no function of its own: a lambda, a
        # def or a class written anywhere under it -- its defaults, its
        # body, at any depth -- would come back to Python as a dispatcher
        # under a name the rule above never sees (the Codex review of
        # lane DEP-1, plan P4-D410). Its decorators are read by the njit
        # argument rule, which admits literals alone.
        made: "dict[type[ast.AST], str]" = {
            ast.Lambda: "a lambda",
            ast.FunctionDef: "a def",
            ast.AsyncFunctionDef: "a def",
            ast.ClassDef: "a class",
        }
        for statement in node.body:
            if not (
                isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef))
                and statement.name in self.compiled_names
            ):
                continue
            for part in (statement.args, *statement.body):
                for inner in ast.walk(part):
                    kind = made.get(type(inner))
                    if kind is not None:
                        self._flag(inner, _kernel_closure_message(kind))

    def visit_Constant(self, node: ast.Constant) -> None:
        if node.value == "n_jobs":
            self._flag(node, _n_jobs_text_message())

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._handle_function(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._handle_function(node)

    def _handle_function(self, node: "ast.FunctionDef | ast.AsyncFunctionDef") -> None:
        """Check everything a def statement does WHERE IT STANDS, and
        postpone the body, which runs later (review item P1-R6-F4)."""
        self._check_name(node, node.name)
        if node.name in _ALLOWED_CALL_BUILTINS:
            self._flag(node, _builtin_shadow_message(node.name))
        self._check_type_parameters(node)
        for decorator in node.decorator_list:
            self.visit(decorator)
        args = node.args
        for default in list(args.defaults) + [
            d for d in args.kw_defaults if d is not None
        ]:
            self.visit(default)
        for arg in _parameters_of(args):
            if arg.arg in _ALLOWED_CALL_BUILTINS:
                self._flag(arg, _builtin_shadow_message(arg.arg))
            if arg.annotation is not None:
                self.visit(arg.annotation)
        if node.returns is not None:
            self.visit(node.returns)
        self._bind_definition(node)
        self._defer_body(node)

    def _read_function_body(
        self, node: "ast.FunctionDef | ast.AsyncFunctionDef"
    ) -> None:
        all_args = _parameters_of(node.args)
        # Parameters hold caller-supplied values: the explicit unknown
        # member, never discarded when other origins join.
        seeds = {arg.arg: {_UNKNOWN} for arg in all_args}
        # Lane ARR-a, 2026-11-05 (plan P4-D466): the draw's one reader, a
        # top-level function of the helper, holds the draw in a parameter,
        # so the closure rule follows the draw inside it too. Lane ARR-a's
        # repair 2, 2026-11-06 (LANE ARR RULINGS 5 (2)): that parameter is
        # the FIRST POSITIONAL one, where every caller hands the draw,
        # whatever it is called (scan_source refuses a reader without one).
        positional = list(node.args.posonlyargs) + list(node.args.args)
        if (
            self.module_name == _ARRAY_HELPER
            and node.name == _DRAW_READER_NAME
            and len(self.scopes) == 1
            and positional
        ):
            seeds[positional[0].arg] = {_UNKNOWN, ("instance", _DRAW_ARRAY_ORIGIN)}
        self._enter_scope(seeds, False, False)
        self._collect_scope_bindings(node.body)
        self._upgrade_gated_parameters(node.body)
        self._build_trust_scope(list(node.body), node.body)
        self._walk_scope_body(node.body)
        self._leave_scope()

    def _upgrade_gated_parameters(self, body: "list[ast.stmt]") -> None:
        """Upgrade parameters checked as str by a leading type gate.

        Recognizes the exact shape 'if not isinstance(name, str):
        raise ...' (no else branch), or the equivalent positive branch
        'if isinstance(name, str): ... else: raise ...', appearing
        before any other statement (the docstring and further gate
        statements may precede it). The raise makes everything after
        the gate unreachable unless the parameter is a str instance,
        so replacing the parameter's pristine unknown origin with the
        checked-str origin is warranted -- and it is the ONE
        sanctioned narrowing in this otherwise accumulate-only origin
        lattice. isinstance also passes for a str subclass, so the
        upgrade raises confidence in the value rather than settling
        that it is a built-in str; the module docstring records that
        as the best-effort scope ratified as D6 Amendment A3.
        The upgrade never applies when the gate could mean something
        else: a binding of 'isinstance' or 'str' in any scope blocks
        it (and such a binding is a violation in its own right), and a
        parameter already carrying other origins is left alone.
        """
        index = 0
        if body:
            head = body[0]
            if isinstance(head, ast.Expr) and isinstance(head.value, ast.Constant):
                index = 1
        scope = self.scopes[-1]
        while index < len(body):
            name = self._gated_parameter(body[index])
            if name is None:
                return
            slot = scope.get(name)
            if slot == {_UNKNOWN}:
                scope[name] = {("str", "")}
            index += 1

    def _gated_parameter(self, stmt: ast.stmt) -> "str | None":
        """The parameter name a statement checks as str, or None.

        Matches exactly 'if not isinstance(name, str): raise ...'
        (with no else branch), or 'if isinstance(name, str): ...
        else: raise ...'.
        """
        if not isinstance(stmt, ast.If):
            return None
        test = stmt.test
        if isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not):
            if stmt.orelse:
                return None
            if len(stmt.body) != 1 or not isinstance(stmt.body[0], ast.Raise):
                return None
            return self._isinstance_str_target(test.operand)
        if len(stmt.orelse) == 1 and isinstance(stmt.orelse[0], ast.Raise):
            return self._isinstance_str_target(test)
        return None

    def _isinstance_str_target(self, test: ast.AST) -> "str | None":
        """The name checked by a genuine 'isinstance(name, str)' call,
        or None. The call must reach the real built-ins: a binding of
        'isinstance' or 'str' in any scope blocks recognition (Python
        would not run the built-in there either)."""
        if not isinstance(test, ast.Call) or test.keywords or len(test.args) != 2:
            return None
        func = test.func
        if not isinstance(func, ast.Name) or func.id != "isinstance":
            return None
        if (
            self._trust_lookup("isinstance") is not None
            or self._trust_lookup("str") is not None
        ):
            return None
        target, type_name = test.args
        if not isinstance(target, ast.Name):
            return None
        if not isinstance(type_name, ast.Name) or type_name.id != "str":
            return None
        return target.id

    def visit_Lambda(self, node: ast.Lambda) -> None:
        args = node.args
        for default in list(args.defaults) + [
            d for d in args.kw_defaults if d is not None
        ]:
            self.visit(default)
        for arg in _parameters_of(args):
            if arg.arg in _ALLOWED_CALL_BUILTINS:
                self._flag(arg, _builtin_shadow_message(arg.arg))
        # A lambda body runs later too, for the same reason a def body
        # does (review item P1-R6-F4).
        self._defer_body(node)

    def _read_lambda_body(self, node: ast.Lambda) -> None:
        all_args = _parameters_of(node.args)
        self._enter_scope({arg.arg: {_UNKNOWN} for arg in all_args}, False, False)
        self._build_trust_scope([node.body], None)
        mark = len(self.deferred)
        self.visit(node.body)
        # The same ordering step _walk_scope_body performs for a
        # statement body: complete this scope before anything postponed
        # inside it is read.
        self._collect_scope_stores([node.body])
        self._read_deferred_bodies(mark)
        self._leave_scope()

    # -- comprehensions ----------------------------------------------

    def visit_GeneratorExp(self, node: ast.GeneratorExp) -> None:
        self._handle_comprehension(node)

    def visit_ListComp(self, node: ast.ListComp) -> None:
        self._handle_comprehension(node)

    def visit_SetComp(self, node: ast.SetComp) -> None:
        self._handle_comprehension(node)

    def visit_DictComp(self, node: ast.DictComp) -> None:
        self._handle_comprehension(node)

    def _handle_comprehension(self, node: _Comprehension) -> None:
        """Read one comprehension where Python would evaluate it.

        The FIRST iterable is the one part evaluated where the
        comprehension stands, in the surrounding scope, so it is read
        here. Everything else belongs to the comprehension's own scope.

        A GENERATOR EXPRESSION is the third form whose body runs later,
        beside a def and a lambda: nothing in it runs until something
        draws from it, which can be long after the surrounding scope has
        finished. Reading it where it stands read the surrounding scope
        half-built, so a name rebound below the expression kept the
        origin it had above it -- the same temporal error the def repair
        closed (review item P1-R6-F4). Its body is therefore postponed.
        A comprehension carrying an `async for` is postponed for the
        same reason. A list, set, or dict comprehension without one is
        evaluated on the spot, so its body is read on the spot.
        """
        if node.generators:
            self.visit(node.generators[0].iter)
        deferred = isinstance(node, ast.GeneratorExp) or any(
            generator.is_async for generator in node.generators
        )
        if deferred:
            self._defer_body(node)
        else:
            self._read_comprehension_body(node)

    def _read_comprehension_body(self, node: _Comprehension) -> None:
        """Read a comprehension's body in a scope of its own.

        A comprehension is its own scope in Python 3 and its iteration
        variables live only inside it. Two things follow, and neither
        held before: a target name SHADOWS the surrounding name for
        everything inside the comprehension, so `[Path(v) for Path in
        items]` calls whatever `items` yields rather than the imported
        `Path` and every target starts as the unknown member; and the
        binding does not leak out, so the surrounding scope keeps the
        name it had. The first iterable was already read in the
        surrounding scope by the caller.

        ONE TARGET IS NOT UNTRACED: one taken out of a restricted
        surface that declares an element (extension E8). `[int(word)
        for word in drawn]` is the shape the generator draws in, and
        leaving `word` untraced would put every attribute of a library
        scalar back inside the documented attribute residual. The scope
        is therefore entered empty and each generator's target is bound
        as that generator is read, in Python's own order: the first
        iterable is read with no target in force, which is where Python
        evaluates it, and a later iterable is read with the targets
        before it already bound.
        """
        targets = [
            self._comprehension_target_names(generator.target)
            for generator in node.generators
        ]
        locals_: dict[str, set[tuple[str, str]]] = {}
        for names in targets:
            for name in names:
                locals_[name] = {_UNKNOWN}
        self._enter_scope(locals_, False, True)
        # Then refine, generator by generator in the order Python runs
        # them: a target taken out of a restricted surface carries that
        # surface's element origin instead of the unknown member, and a
        # later iterable is read with the targets before it already
        # refined, so `[word for row in drawn for word in row]` keeps
        # the surface at both levels.
        for index, generator in enumerate(node.generators):
            elements = self._element_origins(generator.iter)
            if not elements:
                continue
            for name in targets[index]:
                self.scopes[-1][name] = set(elements)
                self.trust_scopes[-1][name] = set(elements)
        self._build_trust_scope(self._comprehension_parts(node), None)
        mark = len(self.deferred)
        for index, generator in enumerate(node.generators):
            self.visit(generator.target)
            if index:
                self.visit(generator.iter)
            for condition in generator.ifs:
                self.visit(condition)
        if isinstance(node, ast.DictComp):
            self.visit(node.key)
            self.visit(node.value)
        else:
            self.visit(node.elt)
        # The same ordering step _walk_scope_body performs: complete the
        # bindings before anything postponed inside is read. A
        # comprehension binds only its targets, which were bound above;
        # a walrus written inside it lands in the scope around it, where
        # this records it a second time and harmlessly.
        self._collect_comprehension_stores(node)
        self._read_deferred_bodies(mark)
        self._leave_scope()

    def _comprehension_parts(self, node: _Comprehension) -> "list[ast.AST]":
        """The expressions a comprehension evaluates inside its own
        scope: every iterable but the first, every condition, and the
        element (or the key and value of a dict comprehension). The
        first iterable belongs to the surrounding scope."""
        parts: list[ast.AST] = []
        for index, generator in enumerate(node.generators):
            if index:
                parts.append(generator.iter)
            parts.extend(generator.ifs)
        if isinstance(node, ast.DictComp):
            parts.append(node.key)
            parts.append(node.value)
        else:
            parts.append(node.elt)
        return parts

    def _comprehension_target_names(self, target: ast.AST) -> "list[str]":
        """Every plain name a comprehension target binds.

        A target that is not a plain name or a nesting of tuples, lists,
        and starred names -- `for obj.field in items`, `for row[0] in
        items` -- stores into an object that outlives the comprehension,
        at a moment this audit cannot place. It is refused rather than
        read (review item P1-R6-F4).
        """
        names: list[str] = []
        stack: list[ast.AST] = [target]
        while stack:
            current = stack.pop()
            if isinstance(current, ast.Name):
                names.append(current.id)
            elif isinstance(current, ast.Starred):
                stack.append(current.value)
            elif isinstance(current, (ast.Tuple, ast.List)):
                stack.extend(current.elts)
            else:
                self._flag(current, _comprehension_target_message())
        return names

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        if node.name is not None:
            if node.name in _ALLOWED_CALL_BUILTINS:
                self._flag(node, _builtin_shadow_message(node.name))
            # `except OSError as error:` BINDS `error` (and unbinds it
            # again at the end of the handler). The name lives in a
            # plain string field here, not in a Name node, so no
            # ordinary store was ever recorded and a name that had held
            # an allowlisted API went on looking like one -- the same
            # omission the match-capture repair closed in round 5.
            self._bind(node.name, None)
        self.generic_visit(node)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self._check_name(node, node.name)
        if node.name in _ALLOWED_CALL_BUILTINS:
            self._flag(node, _builtin_shadow_message(node.name))
        self._check_type_parameters(node)
        for decorator in node.decorator_list:
            self.visit(decorator)
        for base in node.bases:
            self.visit(base)
        for keyword in node.keywords:
            self.visit(keyword.value)
        self._bind_definition(node)
        self._enter_scope({}, True, False)
        self._collect_scope_bindings(node.body)
        self._build_trust_scope(list(node.body), None)
        # A class body RUNS while the class is being built, so its
        # statements are read here and now. The method bodies written
        # inside it run later still and stay on the postponed list, to
        # be read once the surrounding module or function has finished
        # (review item P1-R6-F4).
        for statement in node.body:
            self.visit(statement)
        # The class scope is then completed, before the surrounding
        # scope reads those postponed bodies -- the same ordering step
        # _walk_scope_body performs, done here because a class body's
        # statements are walked here rather than there.
        self._collect_scope_stores(list(node.body))
        self._leave_scope()


# -- the argument rules (plan P4-D409 part 3 (d); lane DEP-1, P4-D410) --
#
# Each admitted library call whose behaviour depends on a setting is held
# to the one form whose behaviour was audited. A rule reads the call as
# written: a setting this audit cannot read where the call is written --
# a ** expansion, a dictionary built elsewhere, a value computed -- is
# refused rather than trusted. Each rule returns the words of its
# violation, or None when the call keeps the form.


def _rule_set_option(checker: "_Checker", node: ast.Call) -> "str | None":
    """pandas.set_option: the one option reading.read_table sets, to its one value."""
    values = [
        argument.value if isinstance(argument, ast.Constant) else None
        for argument in node.args
    ]
    if node.keywords or values != ["mode.string_storage", "python"]:
        return (
            "with other arguments than the two written texts "
            "'mode.string_storage' and 'python': pandas' options reach "
            "its compute engines, numba's among them, its readers' "
            "defaults and its display, so set_option may set the one "
            "option reading.read_table sets, to the one value, written out"
        )
    return None


_PYARROW_READ_SETTINGS: "dict[str, str]" = {
    "read_options": "pyarrow.csv.ReadOptions",
    "parse_options": "pyarrow.csv.ParseOptions",
    "convert_options": "pyarrow.csv.ConvertOptions",
}


def _rule_pyarrow_read_csv(checker: "_Checker", node: ast.Call) -> "str | None":
    """pyarrow.csv.read_csv: the validated path, then its settings by name, one thread."""
    if len(node.args) > 1 or any(
        isinstance(argument, ast.Starred) for argument in node.args
    ):
        return (
            "with more than the one positional argument, the validated "
            "local path: every setting goes by name, so that the reader's "
            "threads can be read where the call is written"
        )
    named: "dict[str, ast.expr]" = {}
    for keyword in node.keywords:
        if keyword.arg is None:
            return "with ** expansion, which hides which setting lands where"
        if keyword.arg not in _PYARROW_READ_SETTINGS:
            return (
                "with '" + keyword.arg + "', which is none of read_options, "
                "parse_options and convert_options (a memory pool and every "
                "other setting are refused)"
            )
        named[keyword.arg] = keyword.value
    if "read_options" not in named:
        return (
            "without read_options: pyarrow's reader starts a pool of "
            "threads unless it is told otherwise, so "
            "read_options=pyarrow.csv.ReadOptions(use_threads=False, ...) "
            "is written in the call"
        )
    for setting, value in sorted(named.items()):
        if not checker._is_call_of(value, _PYARROW_READ_SETTINGS[setting]):
            return (
                "with " + setting + " that is not a call of "
                + _PYARROW_READ_SETTINGS[setting] + " written in place, so "
                "this audit cannot read the settings it holds"
            )
    return None


def _rule_pyarrow_read_options(checker: "_Checker", node: ast.Call) -> "str | None":
    """pyarrow.csv.ReadOptions: use_threads=False, written by name as the literal False."""
    if node.args:
        return "with positional arguments, where use_threads=False is written by name"
    threads: "ast.expr | None" = None
    for keyword in node.keywords:
        if keyword.arg is None:
            return "with ** expansion, which hides whether use_threads is set"
        if keyword.arg == "use_threads":
            threads = keyword.value
    if not (isinstance(threads, ast.Constant) and threads.value is False):
        return (
            "without use_threads=False written as the literal False: the "
            "reader otherwise starts a pool of threads, and one thread read "
            "500,000 rows by 20 columns in 0.27 s (plan P4-D409)"
        )
    return None


def _rule_pyarrow_parse_options(checker: "_Checker", node: ast.Call) -> "str | None":
    """pyarrow.csv.ParseOptions: no row handler, every setting by name.

    pyarrow 26.0.0 takes no positional argument here: ParseOptions(",")
    raises TypeError, so a positional delimiter is a reader that fails
    before it reads (the Codex review of lane DEP-1).
    """
    if node.args:
        return (
            "with positional arguments: pyarrow takes every setting of "
            "ParseOptions by name (ParseOptions(delimiter=',')), and "
            "ParseOptions(',') raises TypeError on pyarrow 26.0.0"
        )
    for keyword in node.keywords:
        if keyword.arg is None:
            return "with ** expansion, which hides whether a row handler is set"
        if keyword.arg == "invalid_row_handler":
            return (
                "with invalid_row_handler, a function pyarrow would call for "
                "every row it cannot parse: a row the reader cannot parse is "
                "a refusal the product's own survey decides"
            )
    return None


def _rule_parquet_read_table(checker: "_Checker", node: ast.Call) -> "str | None":
    """pyarrow.parquet.read_table: the validated path, then use_threads=False by name, and nothing else."""
    if len(node.args) != 1 or isinstance(node.args[0], ast.Starred):
        return (
            "with other than the one positional argument, the validated local "
            "path: every setting goes by name, so that the reader's threads can "
            "be read where the call is written"
        )
    threads: "ast.expr | None" = None
    for keyword in node.keywords:
        if keyword.arg is None:
            return "with ** expansion, which hides which setting lands where"
        if keyword.arg != "use_threads":
            return (
                "with '" + keyword.arg + "': read_table takes the validated path "
                "and use_threads=False alone (a file system, a filter, a memory "
                "pool and every other setting are refused, lane FORMATS)"
            )
        threads = keyword.value
    if not (isinstance(threads, ast.Constant) and threads.value is False):
        return (
            "without use_threads=False written as the literal False: the "
            "Parquet reader otherwise decodes with a pool of threads"
        )
    return None


_READSTAT_REQUIRED = {"output_format": "dict", "disable_datetime_conversion": True}
_READSTAT_OPTIONAL = frozenset({"user_missing"})


def _rule_readstat_read(checker: "_Checker", node: ast.Call) -> "str | None":
    """pyreadstat's reads: the validated path, output_format="dict", disable_datetime_conversion=True, and at most user_missing."""
    if len(node.args) != 1 or isinstance(node.args[0], ast.Starred):
        return (
            "with other than the one positional argument, the validated local "
            "path: every setting goes by name, so that what the reader hands "
            "back can be read where the call is written"
        )
    found: "dict[str, ast.expr]" = {}
    for keyword in node.keywords:
        if keyword.arg is None:
            return "with ** expansion, which hides which setting lands where"
        if keyword.arg not in _READSTAT_REQUIRED and keyword.arg not in _READSTAT_OPTIONAL:
            return (
                "with '" + keyword.arg + "': a pyreadstat read takes the validated "
                "path, output_format='dict', disable_datetime_conversion=True and "
                "user_missing alone (a second path such as catalog_file, an "
                "encoding, a row window and every other setting are refused, "
                "lane FORMATS)"
            )
        found[keyword.arg] = keyword.value
    for name, wanted in sorted(_READSTAT_REQUIRED.items()):
        value = found.get(name)
        if not (isinstance(value, ast.Constant) and value.value == wanted and type(value.value) is type(wanted)):
            return (
                "without " + name + "=" + repr(wanted) + " written as that literal: "
                "the reader then hands back pandas frames, or dates pandas made, "
                "which this audit does not follow"
            )
    if "user_missing" in found:
        value = found["user_missing"]
        if not (isinstance(value, ast.Constant) and isinstance(value.value, bool)):
            return "with user_missing that is not the literal True or False"
    return None


_MILP_OPTIONS = frozenset({"disp", "mip_rel_gap", "node_limit", "presolve"})

# The largest node budget the scanner admits (lane DEP-1's repair 2, plan
# P4-D410): a search that needs more than ten million branch-and-bound
# nodes is one the adopting lane argues for in its own plan decision.
# HiGHS' own default, 2,147,483,647, is no budget at all.
_HIGHS_NODE_LIMIT_MAX = 10_000_000


def _rule_milp(checker: "_Checker", node: ast.Call) -> "str | None":
    """scipy.optimize.milp: output silenced, the budget in nodes, never seconds."""
    options: "ast.expr | None" = None
    for keyword in node.keywords:
        if keyword.arg is None:
            return "with ** expansion, which hides the solver's options"
        if keyword.arg == "options":
            options = keyword.value
    if not isinstance(options, ast.Dict):
        return (
            "without options written as a dictionary in the call: HiGHS "
            "prints to the terminal and is bounded by nothing unless told "
            "otherwise, so options={'disp': False, 'node_limit': N} is "
            "written out"
        )
    keys: "dict[str, ast.expr]" = {}
    for key, value in zip(options.keys, options.values):
        if not (isinstance(key, ast.Constant) and isinstance(key.value, str)):
            return (
                "with an option that is not a name written as text (a ** "
                "expansion inside options hides which ones are set)"
            )
        keys[key.value] = value
    if "time_limit" in keys:
        return (
            "with time_limit: a budget in seconds lets a slow computer "
            "decide otherwise than a fast one, so the budget is counted in "
            "branch-and-bound nodes (node_limit)"
        )
    unknown = sorted(set(keys) - _MILP_OPTIONS)
    if unknown:
        return (
            "with the option '" + unknown[0] + "', outside disp, node_limit, "
            "presolve and mip_rel_gap"
        )
    silenced = keys.get("disp")
    if not (isinstance(silenced, ast.Constant) and silenced.value is False):
        return "without 'disp': False written as the literal False, which silences the solver"
    if "node_limit" not in keys:
        return (
            "without 'node_limit': the search's budget is counted in "
            "branch-and-bound nodes, the same on every computer"
        )
    budget = keys["node_limit"]
    if not (
        isinstance(budget, ast.Constant)
        and type(budget.value) is int
        and 1 <= budget.value <= _HIGHS_NODE_LIMIT_MAX
    ):
        return (
            "with a 'node_limit' that is not a whole number from 1 to "
            + format(_HIGHS_NODE_LIMIT_MAX, ",")
            + " written in the call: scipy passes None on as no option "
            "at all, and HiGHS ignores a value outside its range, so "
            "either leaves HiGHS' own default of 2,147,483,647 nodes, no "
            "budget at all; a budget computed while the program runs is "
            "one this audit cannot read (the Codex review of lane DEP-1)"
        )
    gap = keys.get("mip_rel_gap")
    if not (
        isinstance(gap, ast.Constant)
        and type(gap.value) in (int, float)
        and gap.value == 0
    ):
        return (
            "without 'mip_rel_gap': 0 written as the literal 0: plan "
            "P4-D409 runs HiGHS with no optimality gap, so that what it "
            "exhibits is the optimum it proves, not one within a tolerance"
        )
    return None


_NJIT_SETTINGS = frozenset({"cache", "fastmath", "parallel"})


def _rule_njit(checker: "_Checker", node: ast.Call) -> "str | None":
    """numba.njit: the decorator over the kernel, fastmath, parallel and cache all False."""
    if id(node) not in checker.decorator_calls:
        return (
            "other than as the decorator written over the kernel: it may "
            "compile only the scanned body under it"
        )
    if id(node) not in checker.top_level_decorator_calls:
        return (
            "over something other than a def written at the top level of "
            "the module: a compiled function is reached by its one name "
            "in the module, which this audit holds to calls, never "
            "through a class or another function"
        )
    if node.args:
        return (
            "with positional arguments, where exactly fastmath=False, "
            "parallel=False and cache=False are written by name"
        )
    seen: "dict[str, ast.expr]" = {}
    for keyword in node.keywords:
        if keyword.arg is None:
            return "with ** expansion, which hides the compiler's settings"
        seen[keyword.arg] = keyword.value
    if set(seen) != _NJIT_SETTINGS:
        return (
            "with the settings (" + ", ".join(sorted(seen)) + ") where "
            "exactly fastmath, parallel and cache are written: fast-math "
            "allows contractions that change the last bit, parallel starts "
            "threads, cache writes compiled files, and every other setting "
            "is refused"
        )
    for name, value in sorted(seen.items()):
        if not (isinstance(value, ast.Constant) and value.value is False):
            return "with " + name + " not written as the literal False"
    return None


def _rule_stable_sort(checker: "_Checker", node: ast.Call) -> "str | None":
    """numpy's sort and argsort, wherever admitted: kind='stable' (P4-D409 part 3 (d))."""
    for keyword in node.keywords:
        if (
            keyword.arg == "kind"
            and isinstance(keyword.value, ast.Constant)
            and keyword.value.value == "stable"
        ):
            return None
    return (
        "without kind='stable': numpy's default sort is not stable, so "
        "equal values could leave in a different order from another build"
    )


# Lane ARR-a, 2026-11-05 (plan P4-D466): THE HELPER'S ARGUMENT RULES, read
# where each call is written. Every dtype is one literal of _ARRAY_DTYPES;
# frombuffer never writes count or offset (it views the whole buffer, a
# bytes or a bytearray checked at run time, or the one draw array);
# argsort is stable; bincount takes no weights, as a keyword or as a
# second positional; cumsum, flatnonzero, min and max take the array
# alone (no axis, dtype, out, initial or where); where takes exactly
# three; concatenate takes a tuple written in place. No keyword is
# expanded and no argument starred: the rule must see what is handed in.


def _array_call_shape(node: ast.Call, positional: int, keywords: "frozenset[str]") -> "str | None":
    """The common part of the helper's argument rules: the counts and names of the arguments."""
    if any(isinstance(value, ast.Starred) for value in node.args):
        return "with a '*' argument, which hides what is handed in"
    if len(node.args) != positional:
        return (
            "with " + str(len(node.args)) + " positional argument(s) where "
            "exactly " + str(positional) + " is written"
        )
    for keyword in node.keywords:
        if keyword.arg is None:
            return "with ** expansion, which hides the settings"
        if keyword.arg not in keywords:
            return "with the argument '" + keyword.arg + "', which the audited form never writes"
    return None


def _is_dtype_literal(value: ast.AST) -> bool:
    return isinstance(value, ast.Constant) and isinstance(value.value, str) and value.value in _ARRAY_DTYPES


def _keyword_value(node: ast.Call, name: str) -> "ast.expr | None":
    for keyword in node.keywords:
        if keyword.arg == name:
            return keyword.value
    return None


def _rule_frombuffer(checker: "_Checker", node: ast.Call) -> "str | None":
    """numpy.frombuffer(buffer, dtype=LITERAL): the whole buffer, viewed with one written dtype."""
    shape = _array_call_shape(node, 1, frozenset({"dtype"}))
    if shape is not None:
        return shape
    if not _is_dtype_literal(_keyword_value(node, "dtype") or ast.Constant(None)):
        return "without dtype written by name as one of " + ", ".join(sorted(_ARRAY_DTYPES))
    return None


def _rule_zeros(checker: "_Checker", node: ast.Call) -> "str | None":
    """numpy.zeros(n, dtype=LITERAL)."""
    shape = _array_call_shape(node, 1, frozenset({"dtype"}))
    if shape is not None:
        return shape
    if not _is_dtype_literal(_keyword_value(node, "dtype") or ast.Constant(None)):
        return "without dtype written by name as one of " + ", ".join(sorted(_ARRAY_DTYPES))
    return None


def _rule_argsort(checker: "_Checker", node: ast.Call) -> "str | None":
    """numpy.argsort(a, kind="stable"): one result whatever the algorithm."""
    shape = _array_call_shape(node, 1, frozenset({"kind"}))
    if shape is not None:
        return shape
    return _rule_stable_sort(checker, node)


def _rule_bincount(checker: "_Checker", node: ast.Call) -> "str | None":
    """numpy.bincount(x) or numpy.bincount(x, minlength=n): whole-number counts, never weights."""
    if len(node.args) > 1 or _keyword_value(node, "weights") is not None:
        return (
            "with weights: a weighted count is a float sum in an order no "
            "build promises (plan P4-D409 part 2); counts are whole numbers"
        )
    return _array_call_shape(node, 1, frozenset({"minlength"}))


def _rule_array_alone(checker: "_Checker", node: ast.Call) -> "str | None":
    """numpy.cumsum, numpy.flatnonzero, numpy.min and numpy.max: the array alone."""
    return _array_call_shape(node, 1, frozenset())


def _rule_where(checker: "_Checker", node: ast.Call) -> "str | None":
    """numpy.where(condition, chosen, other): exactly three."""
    return _array_call_shape(node, 3, frozenset())


def _rule_concatenate(checker: "_Checker", node: ast.Call) -> "str | None":
    """numpy.concatenate((first, second, ...)): a tuple written in place."""
    shape = _array_call_shape(node, 1, frozenset())
    if shape is not None:
        return shape
    first = node.args[0]
    if not isinstance(first, ast.Tuple) or any(isinstance(item, ast.Starred) for item in first.elts):
        return "with something other than a tuple of arrays written in place"
    return None


def _array_method_detail(node: ast.Call, method: str) -> "str | None":
    """What breaks the audited form of astype or tolist, or None."""
    if method == "tolist":
        if node.args or node.keywords:
            return "with arguments, where tolist takes none"
        return None
    if node.keywords or len(node.args) != 1 or not _is_dtype_literal(node.args[0]):
        return (
            "with other than one dtype written by position as one of "
            + ", ".join(sorted(_ARRAY_DTYPES))
        )
    return None


def _array_method_message(method: str, detail: str) -> str:
    return (
        "calls '" + method + "' on an array the audited array helper made "
        + detail + " (plan P4-D466): what the array becomes is read where "
        "the call is written."
    )


# THE COMPUTER'S READER'S ARGUMENT RULES (lane ARR-a, 2026-11-05, plan
# P4-D466): os.sysconf with one of the two memory names written as text,
# os.cpu_count with nothing.
_SYSCONF_NAMES = frozenset({"SC_PHYS_PAGES", "SC_PAGE_SIZE"})


def _rule_sysconf(checker: "_Checker", node: ast.Call) -> "str | None":
    """os.sysconf("SC_PHYS_PAGES") or os.sysconf("SC_PAGE_SIZE")."""
    if (
        node.keywords
        or len(node.args) != 1
        or not isinstance(node.args[0], ast.Constant)
        or node.args[0].value not in _SYSCONF_NAMES
    ):
        return (
            "with other than one of " + ", ".join(sorted(_SYSCONF_NAMES))
            + " written as text: the computer's reader asks for its memory "
            "and nothing else"
        )
    return None


def _rule_cpu_count(checker: "_Checker", node: ast.Call) -> "str | None":
    """os.cpu_count(), with nothing."""
    if node.args or node.keywords:
        return "with an argument, where it takes none"
    return None


_ARGUMENT_RULES = {
    "numba.njit": _rule_njit,
    # Lane ARR-a, 2026-11-05 (plan P4-D466): the helper's ten names and
    # the computer's reader's two.
    "numpy.argsort": _rule_argsort,
    "numpy.bincount": _rule_bincount,
    "numpy.concatenate": _rule_concatenate,
    "numpy.cumsum": _rule_array_alone,
    "numpy.flatnonzero": _rule_array_alone,
    "numpy.frombuffer": _rule_frombuffer,
    "numpy.max": _rule_array_alone,
    "numpy.min": _rule_array_alone,
    "numpy.where": _rule_where,
    "numpy.zeros": _rule_zeros,
    "os.cpu_count": _rule_cpu_count,
    "os.sysconf": _rule_sysconf,
    "numpy.sort": _rule_stable_sort,
    "pandas.set_option": _rule_set_option,
    "pyarrow.csv.ParseOptions": _rule_pyarrow_parse_options,
    "pyarrow.csv.ReadOptions": _rule_pyarrow_read_options,
    "pyarrow.csv.read_csv": _rule_pyarrow_read_csv,
    "pyarrow.parquet.read_table": _rule_parquet_read_table,
    "pyreadstat.read_dta": _rule_readstat_read,
    "pyreadstat.read_sas7bdat": _rule_readstat_read,
    "pyreadstat.read_sav": _rule_readstat_read,
    "pyreadstat.read_xport": _rule_readstat_read,
    "scipy.optimize.milp": _rule_milp,
}


def _first_party_imports(
    tree: ast.Module, first_party_modules: "set[str]"
) -> "set[str]":
    """Every first-party module one module imports, from any line of it.

    Read from the syntax tree alone, as every other part of this audit
    is: `import synthtwin.x`, `from synthtwin import x`, `from
    synthtwin.x import name` and the relative forms, the latter taken
    against the package root as the rest of this file takes them. An
    import inside a function counts: the path is about what a run CAN
    load (plan P4-D409 part 3 (a)).
    """
    found: "set[str]" = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                pieces = alias.name.split(".")
                for length in range(len(pieces), 0, -1):
                    candidate = ".".join(pieces[:length])
                    if candidate in first_party_modules:
                        found.add(candidate)
                        break
        elif isinstance(node, ast.ImportFrom):
            if node.level and node.level > 0:
                base = _FIRST_PARTY_ROOT
                if node.module:
                    base = base + "." + node.module
            else:
                base = node.module or ""
            if base not in first_party_modules:
                continue
            for alias in node.names:
                candidate = base + "." + alias.name
                found.add(candidate if candidate in first_party_modules else base)
    return found


def _generation_path(imports: "dict[str, set[str]]") -> "set[str]":
    """The modules _GENERATION_ROOTS reach by import, the roots among them.

    Importing a module runs every package above it first, so each
    package's `__init__` a reached module sits under is reached too, at
    every depth, and what that `__init__` imports with it: on this tree
    `synthtwin/__init__.py` runs before the generator does (the Codex
    review of lane DEP-1, plan P4-D410). A package's `__init__` carries
    the package's own dotted name, as _first_party_module_name gives it.
    """
    reached: "set[str]" = set()
    waiting = [root for root in _GENERATION_ROOTS if root in imports]
    while waiting:
        name = waiting.pop()
        if name in reached:
            continue
        reached.add(name)
        waiting += sorted(imports.get(name, set()) - reached)
        pieces = name.split(".")
        for length in range(1, len(pieces)):
            package = ".".join(pieces[:length])
            if package in imports and package not in reached:
                waiting += [package]
    return reached


def _zone_of(module_name: str, generation_path: "set[str]") -> str:
    """A first-party module's zone: its table entry, else G on the path, else D."""
    if module_name in _MODULE_ZONES:
        return _MODULE_ZONES[module_name]
    if module_name in generation_path:
        return _ZONE_G
    return _ZONE_D


def scan_source(
    source_text: str,
    module_exports: "dict[str, tuple[set[str], set[str], set[str]]] | None" = None,
    first_party_modules: "set[str] | None" = None,
    module_name: str = "",
    zone: str = "",
    compiled_functions: "set[str] | None" = None,
) -> "list[tuple[int, str]]":
    """Scan one module's source text. Returns (line, message) pairs.

    ``module_exports`` and ``first_party_modules`` carry the per-module
    export records for the surrounding scanned tree (see scan_files);
    without them, first-party `from` imports fall back to rejecting
    known module names only.

    ``module_name`` is the dotted name of the module this text is, where
    the caller knows it. It decides only the admissions that are scoped
    to one module (_MODULE_SCOPED_ADMISSIONS); left out, no scoped
    admission applies and those names are violations wherever they
    appear.

    ``zone`` is the module's zone (plan P4-D409 part 2), which scan_files
    works out from the whole tree's imports. Left out, a first-party
    module is G when it is one of _GENERATION_ROOTS and otherwise takes
    its _MODULE_ZONES entry or D; a file outside the package has no zone
    and no zone rule reads it.

    ``compiled_functions`` holds the dotted names of the polish kernel's
    compiled functions, which scan_files reads from the kernel's text
    (_compiled_function_names): every module calls them and does nothing
    else with them. The kernel module reads its own from its text here.
    """
    try:
        tree = ast.parse(source_text)
    except SyntaxError as error:
        line = error.lineno if error.lineno else 1
        detail = error.msg if error.msg else "invalid syntax"
        return [
            (
                line,
                "could not be parsed as Python (" + detail + "). Fix "
                "the syntax so the file can be audited.",
            )
        ]
    if not zone and _first_party_module_name_is(module_name):
        zone = _zone_of(module_name, set(_GENERATION_ROOTS))
    checker = _Checker(module_exports, first_party_modules, module_name, zone)
    checker.import_sites = _import_sites(tree)
    checker.compiled_functions = set(compiled_functions or set())
    if module_name == _POLISH_KERNEL:
        checker.compiled_names = _compiled_function_names(tree)
        checker.compiled_functions |= {
            _POLISH_KERNEL + "." + name for name in checker.compiled_names
        }
    checker.watch_solver_results = "milp" in source_text
    # Lane ARR-a, 2026-11-05 (plan P4-D466): THE CLOSURE RULE watches the
    # audited helper whole and, in every other module, each top-level
    # statement that draws: the draw is made nowhere else, and it reaches
    # no other module but through its one reader.
    if module_name == _ARRAY_HELPER:
        _record_parents(tree, checker.array_parents)
        # Lane ARR-a's repair 2, 2026-11-06 (LANE ARR RULINGS 5 (2)): the
        # draw's reader is one plain def taking the draw first.
        reader_problem = _draw_reader_problem(tree)
        if reader_problem is not None:
            checker._flag(reader_problem[0], _draw_reader_message(reader_problem[1]))
    elif _DRAW_METHOD in source_text:
        for statement in tree.body:
            if _draws(statement):
                _record_parents(statement, checker.array_parents)
    # A binding at module or class level is an export: another module
    # imports it, unwatched, and subscripts it there, so the solver's
    # result is bound to a name inside a function alone (the verify of
    # lane DEP-1's repair 2).
    exported: "set[int]" = set()
    holders: "list[tuple[ast.AST, bool]]" = [(tree, False)]
    while holders:
        holder, in_function = holders.pop()
        for child in ast.iter_child_nodes(holder):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                holders += [(child, True)]
            elif isinstance(child, ast.ClassDef):
                holders += [(child, False)]
            else:
                if (
                    not in_function
                    and isinstance(child, (ast.Assign, ast.AnnAssign))
                    and child.value is not None
                ):
                    exported.add(id(child.value))
                holders += [(child, in_function)]
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            checker.call_targets.add(id(node.func))
        # Where the solver's result may stand (_check_solver_result):
        # bound to plain names, thrown away, or read through an attribute.
        if isinstance(node, ast.Assign) and all(
            isinstance(target, ast.Name) for target in node.targets
        ):
            if id(node.value) not in exported:
                checker.solver_result_positions.add(id(node.value))
        elif (
            isinstance(node, ast.AnnAssign)
            and isinstance(node.target, ast.Name)
            and node.value is not None
            and id(node.value) not in exported
        ):
            checker.solver_result_positions.add(id(node.value))
        elif isinstance(node, (ast.Expr, ast.Attribute)):
            checker.solver_result_positions.add(id(node.value))
        elif isinstance(node, ast.Subscript):
            checker.subscript_values.add(id(node.value))
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            for decorator in node.decorator_list:
                if isinstance(decorator, ast.Call):
                    checker.decorator_calls.add(id(decorator))
    for statement in tree.body:
        if isinstance(statement, ast.FunctionDef):
            for decorator in statement.decorator_list:
                checker.top_level_decorator_calls.add(id(decorator))
    checker.visit(tree)
    checker.violations += _float_power_violations(tree, module_name, zone)
    return sorted(checker.violations)


def _first_party_module_name_is(module_name: str) -> bool:
    """True when a dotted name is this package or one of its modules."""
    return module_name == _FIRST_PARTY_ROOT or module_name.startswith(
        _FIRST_PARTY_ROOT + "."
    )


def _python_files(root: pathlib.Path) -> "list[pathlib.Path]":
    if root.is_file():
        return [root]
    return sorted(root.rglob("*.py"))


def scan_files(files: "list[pathlib.Path]") -> "list[str]":
    """Scan the given files. Returns formatted 'file:line: message'
    violation lines (empty list = clean).

    Before any file is judged, every first-party module in the batch is
    parsed and its top-level names are recorded, so that first-party
    `from` imports and one-step attribute references can be verified
    against what the named sibling module really defines.
    """
    lines: list[str] = []
    texts: dict[pathlib.Path, str] = {}
    trees: dict[str, ast.Module] = {}
    module_exports: dict[str, tuple[set[str], set[str], set[str]]] = {}
    first_party_modules: set[str] = set()
    for path in files:
        try:
            texts[path] = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            lines.append(
                str(path) + ":1: could not be decoded as UTF-8 text. "
                "Source files must be plain UTF-8; re-save the file "
                "with UTF-8 encoding."
            )
            continue
        module_name = _first_party_module_name(path)
        if module_name is None:
            continue
        try:
            tree = ast.parse(texts[path])
        except SyntaxError:
            # scan_source reports the parse failure for this file below.
            continue
        module_exports[module_name] = _module_bindings(tree)
        trees[module_name] = tree
        pieces = module_name.split(".")
        for length in range(1, len(pieces) + 1):
            first_party_modules.add(".".join(pieces[:length]))
    # THE GENERATION PATH, from the whole batch's imports (plan P4-D409
    # part 3 (a)): computed before any file is judged, so a module's zone
    # never depends on the order the files are read in.
    imports = {
        name: _first_party_imports(tree, first_party_modules)
        for name, tree in trees.items()
    }
    generation_path = _generation_path(imports)
    # The polish kernel's compiled functions, read from its text before
    # any file is judged, so every module that imports one holds it to
    # calls (lane DEP-1, plan P4-D410).
    compiled: "set[str]" = set()
    if _POLISH_KERNEL in trees:
        compiled = {
            _POLISH_KERNEL + "." + name
            for name in _compiled_function_names(trees[_POLISH_KERNEL])
        }
    for path in files:
        if path not in texts:
            continue
        scanned_name = _first_party_module_name(path)
        for lineno, message in scan_source(
            texts[path],
            module_exports,
            first_party_modules,
            scanned_name if scanned_name is not None else "",
            _zone_of(scanned_name, generation_path) if scanned_name else "",
            compiled,
        ):
            lines.append(str(path) + ":" + str(lineno) + ": " + message)
    return lines


def scan_tree(root: "pathlib.Path | str") -> "list[str]":
    """Scan every .py file under root (or a single .py file)."""
    return scan_files(_python_files(pathlib.Path(root)))


def main(argv: "list[str] | None" = None) -> int:
    parser = argparse.ArgumentParser(
        prog="scan_imports",
        description=(
            "Check a Python source tree against synthtwin's offline "
            "allowlist (plan D6.2) without running any of it. Prints "
            "one line per violation and exits 1 if any were found, 0 "
            "when the tree is clean."
        ),
    )
    parser.add_argument(
        "source",
        help=(
            "folder that holds the Python source to audit (for "
            "synthtwin CI this is src/), or a single .py file"
        ),
    )
    args = parser.parse_args(argv)

    root = pathlib.Path(args.source)
    if not root.exists():
        parser.error(
            "the path '" + args.source + "' does not exist. Give the "
            "folder that holds the Python source to audit, for "
            "example src/."
        )
    files = _python_files(root)
    if not files:
        parser.error(
            "no Python files were found under '" + args.source + "'. "
            "Check that you gave the right folder; an empty scan "
            "proves nothing."
        )

    violations = scan_files(files)
    for line in violations:
        print(line)
    print(
        "scan_imports: checked "
        + str(len(files))
        + " Python file(s) under '"
        + str(root)
        + "': "
        + str(len(violations))
        + " violation(s)."
    )
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main())
