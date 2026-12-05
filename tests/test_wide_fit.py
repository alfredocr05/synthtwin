"""Gate file of lane WIDE: the relations fit on wide tables made faster, every number it makes the same bits.

WHERE THE FIT'S TIME WENT. Each modelled column is screened against
every column before it (a square in the columns) and then fitted on the
parents its screen and conditional pass choose (a design that widens
with the parents' levels until `PARENT_CAP`). Three changes cut the
work, each held here to the release 36 routines, frozen below, bit for
bit:

THE SCREEN FROM COUNTS. Every term a screen reads is a function of one
parent's value on the row, and a fit on the intercept alone gives every
row of a level one weight and one residual: so every sum of the screen's
statistic is a multiset of a value's products, each taken as many times
as the rows holding that value and level. `arrays.counted_sums` sums
such a multiset exactly, rounded once (Veltkamp's split, each part times
its count, `math.fsum`), and a label parent's levels are read from the
counts as `indicator_statistic` reads them. Each parent's terms are made
once a value (`Grouped`, held on its frame), not once a row and target.

THE SUMS OVER THE ROWS THAT ADD. Every sum of a fit's information, a
score statistic's cross products, a conditional pass's plain score and
the predictor is taken over the rows where its factors hold anything but
a nought: `math.fsum` is the exact sum rounded once, and a nought's
product changes no exact sum (an exact sum of nought is +0.0 on every
CPython measured, 3.10 to 3.14, whatever noughts are summed). A label
parent's plain score is read in one pass a fit.

EACH LEVEL'S ROWS MADE ONCE a target.

Cases: the zone of three invented tables (a dense table of letters,
labels and chained numbers; the same with its numbers' squared term held
in a band; a health-like mix of letters, codes of 3 to 15 levels,
measurement chains, counts, sparse and skewed columns) against the zone
the frozen selection makes, byte for byte; each routine on drawn designs
(a minus nought, a column of noughts alone, a level with no row, weights
past one, a value that is not finite); `counted_sums` against `math.fsum`
of the expanded multiset, on numpy's path and the plain path, with
values too small or too large to split, noughts of both signs and exact
cancellations. Every table here is drawn by the standard library's
`random` from a seed at run time; nothing is committed.
"""

from __future__ import annotations

import json
import math
import random
import struct

import pytest

from synthtwin import arrays, inside_relations as R


# -- the release 36 routines, frozen --------------------------------------------------------------------------------


def _built_dot(first: "list[float]", second: "list[float]") -> float:
    return math.fsum([a * b for a, b in zip(first, second)])


def _built_gram(columns: "list[list[float]]", weights: "list[float] | None") -> "list[list[float]]":
    size = len(columns)
    weighted = columns if weights is None else [[x * w for x, w in zip(column, weights)] for column in columns]
    out = [[0.0 for _b in range(size)] for _a in range(size)]
    for a in range(size):
        for b in range(a + 1):
            value = _built_dot(weighted[a], columns[b])
            out[a][b] = value
            out[b][a] = value
    return out


def _built_predictor(columns: "list[list[float]]", beta: "list[float]", rows: int) -> "list[float]":
    eta = [0.0 for _row in range(rows)]
    for place in range(len(columns)):
        weight = beta[place]
        if weight == 0.0:
            continue
        eta = [e + weight * x for e, x in zip(eta, columns[place])]
    return eta


def _built_deviance(response: "list[float]", eta: "list[float]") -> float:
    terms: "list[float]" = []
    for y, e in zip(response, eta):
        mean = min(1.0 - 1e-15, max(1e-15, R.expit(e)))
        terms += [y * R.chain_walk.natural_log(mean) + (1.0 - y) * R.chain_walk.natural_log(1.0 - mean)]
    return -2.0 * math.fsum(terms)


def _built_logistic(columns: "list[list[float]]", response: "list[float]") -> R.Fit:
    rows = len(response)
    size = len(columns)
    share = math.fsum(response) / max(1, rows)
    beta = [0.0 for _a in range(size)]
    beta[0] = R._log_odds(share)
    lower: "list[list[float]]" = []
    dropped: "list[bool]" = []
    deviance = _built_deviance(response, _built_predictor(columns, beta, rows))
    for _step in range(R._ITERATIONS):
        eta = _built_predictor(columns, beta, rows)
        means = [R.expit(e) for e in eta]
        weights = [max(m * (1.0 - m), 1e-10) for m in means]
        working = [e + (y - m) / w for e, y, m, w in zip(eta, response, means, weights)]
        lower, dropped = R._cholesky(R._ridged(_built_gram(columns, weights)))
        weighted = [w * z for w, z in zip(weights, working)]
        moved = R._solve(lower, dropped, [0.0 if dropped[a] else _built_dot(columns[a], weighted) for a in range(size)])
        if not all([math.isfinite(value) for value in moved]):
            beta = moved
            break
        reached = _built_deviance(response, _built_predictor(columns, moved, rows))
        halved = 0
        while not reached <= deviance + 1e-9 * (1.0 + abs(deviance)) and halved < R._HALVINGS:
            moved = [(a + b) / 2.0 for a, b in zip(moved, beta)]
            reached = _built_deviance(response, _built_predictor(columns, moved, rows))
            halved += 1
        change = max([abs(a - b) for a, b in zip(moved, beta)]) if size else 0.0
        beta = moved
        deviance = reached
        if change < R._CHANGE:
            break
    if not all([math.isfinite(value) for value in beta]):
        beta = [0.0 for _a in range(size)]
        beta[0] = R._log_odds(share)
    eta = _built_predictor(columns, beta, rows)
    means = [R.expit(e) for e in eta]
    weights = [max(m * (1.0 - m), 1e-10) for m in means]
    lower, dropped = R._cholesky(R._ridged(_built_gram(columns, weights)))
    return R.Fit(beta, weights, [y - m for y, m in zip(response, means)], lower, dropped, 1.0)


def _built_least_squares(columns: "list[list[float]]", response: "list[float]") -> R.Fit:
    rows = len(response)
    lower, dropped = R._cholesky(R._ridged(_built_gram(columns, None)))
    beta = R._solve(lower, dropped, [0.0 if dropped[a] else _built_dot(columns[a], response) for a in range(len(columns))])
    eta = _built_predictor(columns, beta, rows)
    residuals = [y - e for y, e in zip(response, eta)]
    kept = len([flag for flag in dropped if not flag])
    scale = math.fsum([r * r for r in residuals]) / max(1, rows - kept)
    return R.Fit(beta, [1.0 for _row in range(rows)], residuals, lower, dropped, max(scale, 1e-12))


def _built_label_rows(target: R.Target, level: int) -> "list[int]":
    return [row for row in target.rows if target.codes[row] == level or target.codes[row] == 0]


def _built_fits(target: R.Target, columns_of: "list[list[list[float]]]") -> "list[R.Fit | None]":
    if target.kind == R.NUMBER:
        return [_built_least_squares(columns_of[0], target.response)]
    out: "list[R.Fit | None]" = []
    for level in range(1, target.levels):
        columns = columns_of[level]
        if not columns or len(columns[0]) == 0:
            out += [None]
            continue
        response = [1.0 if target.codes[row] == level else 0.0 for row in _built_label_rows(target, level)]
        if len([y for y in response if y > 0.5]) < R.MIN_ROWS or len([y for y in response if y < 0.5]) < R.MIN_ROWS:
            out += [None]
            continue
        out += [_built_logistic(columns, response)]
    return out


def _built_design(target: R.Target, blocks: "list[R.Block]", frames: "dict[str, R.Frame]",
                  rows: int) -> "list[list[list[float]]]":
    whole: "list[list[float]]" = [[1.0 for _row in range(rows)]]
    for block in blocks:
        whole += R._evaluated(block, frames, rows, None)
    if target.kind == R.NUMBER:
        return [[[column[row] for row in target.rows] for column in whole]]
    out: "list[list[list[float]]]" = [[]]
    for level in range(1, target.levels):
        keep = _built_label_rows(target, level)
        out += [[[column[row] for row in keep] for column in whole]]
    return out


def _built_score_statistic(fit: R.Fit, columns: "list[list[float]]", block: "list[list[float]]") -> float:
    size = len(columns)
    width = len(block)
    if width == 0:
        return 0.0
    weighted_block = [[b * w for b, w in zip(term, fit.weights)] for term in block]
    score = [_built_dot(term, fit.residuals) for term in block]
    cross = [[0.0 if fit.dropped[a] else _built_dot(weighted_block[k], columns[a]) for a in range(size)]
             for k in range(width)]
    solved = [R._solve(fit.lower, fit.dropped, cross[k]) for k in range(width)]
    variance = [[0.0 for _b in range(width)] for _a in range(width)]
    for k in range(width):
        for m in range(k + 1):
            value = _built_dot(weighted_block[k], block[m]) - _built_dot(cross[k], solved[m])
            variance[k][m] = value
            variance[m][k] = value
    lower, dropped = R._cholesky(variance)
    if all(dropped):
        return 0.0
    solved_score = R._solve(lower, dropped, [0.0 if dropped[k] else score[k] for k in range(width)])
    statistic = _built_dot(score, solved_score) / fit.scale
    return statistic if statistic > 0.0 else 0.0


def _built_indicator_statistic(fit: R.Fit, codes: "list[int]", wanted: "list[int]", used: "list[int]") -> float:
    width = len(wanted)
    place: "dict[int, int]" = {}
    for k in range(width):
        place[wanted[k]] = k
    weights_at: "list[list[float]]" = [[] for _k in range(width)]
    residuals_at: "list[list[float]]" = [[] for _k in range(width)]
    for i in range(len(used)):
        code = codes[used[i]]
        if code in place:
            k = place[code]
            weights_at[k] += [fit.weights[i]]
            residuals_at[k] += [fit.residuals[i]]
    score = [math.fsum(residuals_at[k]) for k in range(width)]
    weight_sums = [math.fsum(weights_at[k]) for k in range(width)]
    cross = [[0.0 if fit.dropped[0] else weight_sums[k]] for k in range(width)]
    solved = [R._solve(fit.lower, fit.dropped, cross[k]) for k in range(width)]
    variance = [[0.0 for _b in range(width)] for _a in range(width)]
    for k in range(width):
        for m in range(k + 1):
            value = (weight_sums[k] if k == m else 0.0) - _built_dot(cross[k], solved[m])
            variance[k][m] = value
            variance[m][k] = value
    lower, dropped = R._cholesky(variance)
    if all(dropped):
        return 0.0
    solved_score = R._solve(lower, dropped, [0.0 if dropped[k] else score[k] for k in range(width)])
    statistic = _built_dot(score, solved_score) / fit.scale
    return statistic if statistic > 0.0 else 0.0


def _built_block_statistic(target: R.Target, fits: "list[R.Fit | None]", design: "list[list[list[float]]]",
                           block: R.Block, frames: "dict[str, R.Frame]", rows: int) -> "tuple[float, int]":
    indicators = R._indicators_of(block, frames, rows)
    if indicators is not None:
        codes, wanted = indicators
        if target.kind == R.NUMBER:
            fit = fits[0]
            if fit is None:
                return 0.0, 0
            if len(design[0]) == 1:
                return _built_indicator_statistic(fit, codes, wanted, target.rows), len(wanted)
        elif all(len(design[level]) == 1 for level in range(1, target.levels) if fits[level - 1] is not None):
            total = 0.0
            freedom = 0
            for level in range(1, target.levels):
                fit = fits[level - 1]
                if fit is None:
                    continue
                total += _built_indicator_statistic(fit, codes, wanted, _built_label_rows(target, level))
                freedom += len(wanted)
            return total, freedom
    values = R._evaluated(block, frames, rows, None)
    total = 0.0
    freedom = 0
    if target.kind == R.NUMBER:
        fit = fits[0]
        if fit is None:
            return 0.0, 0
        return (_built_score_statistic(fit, design[0], [[column[row] for row in target.rows] for column in values]),
                len(values))
    for level in range(1, target.levels):
        fit = fits[level - 1]
        if fit is None:
            continue
        keep = _built_label_rows(target, level)
        total += _built_score_statistic(fit, design[level], [[column[row] for row in keep] for column in values])
        freedom += len(values)
    return total, freedom


def _built_residual_score(target: R.Target, fits: "list[R.Fit | None]", block: R.Block, frames: "dict[str, R.Frame]",
                          rows: int) -> float:
    values = R._evaluated(block, frames, rows, None)
    total = 0.0
    for level in range(len(fits)):
        fit = fits[level]
        if fit is None or fit.scale <= 0.0:
            continue
        keep = target.rows if target.kind == R.NUMBER else _built_label_rows(target, level + 1)
        for column in values:
            term = [column[row] for row in keep]
            if len(term) != len(fit.residuals):
                continue
            information = math.fsum([x * x * w for x, w in zip(term, fit.weights)])
            if information <= 0.0:
                continue
            score = math.fsum([x * r for x, r in zip(term, fit.residuals)])
            total += score * score / (information * fit.scale)
    return total


def _built_select(target: R.Target, candidates: "list[R.Block]", frames: "dict[str, R.Frame]",
                  rows: int) -> "tuple[list[R.Block], list[R.Fit | None]]":
    """Release 36's `select` (its screen, conditional pass and refinement), every sum as it was written."""
    chosen: "list[R.Block]" = []
    design = _built_design(target, chosen, frames, rows)
    fits = _built_fits(target, design)
    ranked: "list[tuple[float, int]]" = []
    for place in range(len(candidates)):
        screened = candidates[place]
        curve = R._curve_block(screened.parent, frames[screened.parent])
        if curve is not None:
            screened = R.Block(screened.terms + curve.terms, screened.parent, "screen")
        statistic, freedom = _built_block_statistic(target, fits, design, screened, frames, rows)
        if freedom > 0 and statistic >= R.critical(freedom):
            ranked += [(-R._standardised(statistic, freedom), place)]
    for _negative, place in sorted(ranked)[:R.PARENT_CAP]:
        chosen += [candidates[place]]
    if chosen:
        design = _built_design(target, chosen, frames, rows)
        fits = _built_fits(target, design)
    # ...and lane STATS-H's: a full screen read again too, up to `PARENT_LATE` parents past the cap.
    if chosen and len(chosen) < R.PARENT_CAP + R.PARENT_LATE:
        again: "list[tuple[float, int]]" = []
        taken = [False for _place in range(len(candidates))]
        for _negative, place in sorted(ranked)[:R.PARENT_CAP]:
            taken[place] = True
        cheap: "list[tuple[float, int]]" = []
        for place in range(len(candidates)):
            if not taken[place]:
                cheap += [(-_built_residual_score(target, fits, candidates[place], frames, rows), place)]
        for _negative, place in sorted(cheap)[:R.CONDITIONAL_EXACT]:
            statistic, freedom = _built_block_statistic(target, fits, design, candidates[place], frames, rows)
            if freedom > 0 and statistic >= R.critical(freedom):
                again += [(-R._standardised(statistic, freedom), place)]
        if again:
            for _negative, place in sorted(again)[:R.PARENT_CAP + R.PARENT_LATE - len(chosen)]:
                chosen += [candidates[place]]
            design = _built_design(target, chosen, frames, rows)
            fits = _built_fits(target, design)
    extras: "list[R.Block]" = []
    for block in chosen:
        curve = R._curve_block(block.parent, frames[block.parent])
        if curve is not None:
            extras += [curve]
    if target.kind == R.LABEL and target.levels > R.EXTRA_LEVELS_CAP:
        return chosen, fits
    for a in range(len(chosen)):
        for b in range(a + 1, len(chosen)):
            first, second = chosen[a], chosen[b]
            # ...lane STATS-H: a parent past the cap is offered no product with a number.
            if b >= R.PARENT_CAP and (frames[first.parent].kind == R.NUMBER or frames[second.parent].kind == R.NUMBER):
                continue
            if frames[first.parent].kind == R.NUMBER and frames[second.parent].kind == R.LABEL:
                first, second = second, first
            joined = R._interactions(first, second, frames)
            if joined is not None:
                extras += [joined]
    for _step in range(R.EXTRA_CAP):
        best = -math.inf
        best_place = -1
        for place in range(len(extras)):
            statistic, freedom = _built_block_statistic(target, fits, design, extras[place], frames, rows)
            if freedom > 0 and statistic >= R.critical(freedom) and R._standardised(statistic, freedom) > best:
                best = R._standardised(statistic, freedom)
                best_place = place
        if best_place < 0:
            break
        chosen += [extras[best_place]]
        extras = [extras[place] for place in range(len(extras)) if place != best_place]
        design = _built_design(target, chosen, frames, rows)
        fits = _built_fits(target, design)
    return chosen, fits


def _bits(values: object) -> str:
    """Every float of a nested value spelled exactly (`float.hex`, the sign of a nought kept)."""
    if isinstance(values, float):
        return values.hex()
    if isinstance(values, (list, tuple)):
        return "[" + ",".join(_bits(each) for each in values) + "]"
    return repr(values)


def _fit_bits(fit: "R.Fit | None") -> str:
    if fit is None:
        return "None"
    return _bits([fit.beta, fit.weights, fit.residuals, fit.lower, [float(flag) for flag in fit.dropped], fit.scale])


# -- invented tables --------------------------------------------------------------------------------------------------


def _dense_table(rows: int, columns: int, bounded: bool) -> "tuple[list[str], list[str], list[list[str]]]":
    """Letters, five-level labels moved by them and numbers each a curve of the two before it (the scale harness's
    dense shape); ``bounded`` holds the squared term's input to [-30, 30], so no number grows past binary64."""
    labels = (columns - 7) * 2 // 5
    numbers = columns - 7 - labels
    names = ["pid"] + [f"f{k}" for k in range(5)] + [f"g{k:02d}" for k in range(labels)] + [
        f"n{k:02d}" for k in range(numbers)] + ["code"]
    kinds = ["person"] + ["label"] * (5 + labels) + ["number"] * numbers + ["kept"]
    draw = random.Random(f"wide-dense-{rows}-{columns}-{bounded}")
    out: "list[list[str]]" = []
    person, left, f0, share = 0, 0, False, 0.0
    for row in range(rows):
        if left == 0:
            person += 1
            left = 1 + min(19, int(draw.expovariate(0.25)))
            f0 = draw.random() < 0.45
            share = draw.gauss(0.0, 4.0)
        left -= 1
        f = [f0] + [draw.random() < 0.2 + 0.1 * k for k in range(1, 5)]
        g: "list[str]" = []
        for k in range(labels):
            shift = 0.25 if f[k % 5] else 0.0
            u = draw.random()
            g += ["A" if u < 0.15 + shift else "B" if u < 0.45 + shift / 2 else "C" if u < 0.7 else "D" if u < 0.9 else "E"]
        n: "list[float]" = []
        for k in range(numbers):
            prev = n[k - 1] - 50.0 if k else 0.0
            prev2 = n[k - 2] - 50.0 if k > 1 else 0.0
            if bounded:
                prev2 = max(-30.0, min(30.0, prev2))
            n += [50.0 + 0.5 * prev + 4.0 * f[k % 5] + 0.02 * prev2 * prev2 + 3.0 * (g[k % labels] == "A")
                  + 3.0 * (f[k % 5] and g[k % labels] == "B") + (share if k % 3 == 0 else 0.0) + draw.gauss(0.0, 8.0)]
        cells = [f"P{1000000 + 7 * person}"] + ["Y" if x else "N" for x in f] + g
        cells += ["" if draw.random() < 0.02 else f"{x:.1f}" for x in n] + [f"C{100000 + 13 * row}"]
        out += [cells]
    return names, kinds, out


_UNIT = ("flag", "flag", "code", "code", "code", "chain", "chain", "chain", "chain", "count", "sparse_n", "sparse_c",
         "skewed")


def _mix_table(rows: int, columns: int) -> "tuple[list[str], list[str], list[list[str]]]":
    """A health-like mix: letters, codes of 3 to 15 levels, measurement chains moved by a letter and a code, counts,
    sparse numbers and codes present mostly beside a letter, and a skewed measure with a detection limit."""
    body = [_UNIT[k % len(_UNIT)] for k in range(columns - 2)]
    names = ["pid"] + [f"c{k:03d}" for k in range(len(body))] + ["rec"]
    kinds = ["person"] + ["label" if family in ("flag", "code", "sparse_c") else "number" for family in body] + ["kept"]
    draw = random.Random(f"wide-mix-{rows}-{columns}")
    levels = [3 + draw.randrange(13) for _family in body]
    shares = [0.1 + 0.4 * draw.random() for _family in body]
    out: "list[list[str]]" = []
    person, left = 0, 0
    for row in range(rows):
        if left == 0:
            person += 1
            left = 1 + min(11, int(draw.expovariate(1.0 / 3.0)))
        left -= 1
        cells = [f"P{1_000_000 + 7 * person}"]
        flag, code, chain = 0.0, 0, 0.0
        for k, family in enumerate(body):
            if family == "flag":
                flag = 1.0 if draw.random() < min(0.95, shares[k] + 0.2 * flag) else 0.0
                cells += ["Y" if flag else "N"]
            elif family in ("code", "sparse_c"):
                if family == "sparse_c" and draw.random() >= 0.08 + 0.2 * flag:
                    cells += [""]
                    continue
                u = draw.random()
                code = (code + int(flag)) % levels[k] if u < 0.35 else min(levels[k] - 1, int(levels[k] * u * u))
                cells += [f"K{k % 7}{code:02d}"]
            elif family == "chain":
                chain = max(-40.0, min(40.0, 0.6 * chain + 3.0 * flag + 1.5 * (code == 0) + draw.gauss(0.0, 6.0)))
                cells += ["" if draw.random() < 0.02 else f"{50.0 + chain:.1f}"]
            elif family == "count":
                cells += [str(int(draw.expovariate(1.0 / (2.0 + 2.0 * flag))))]
            elif family == "sparse_n":
                cells += [f"{draw.gauss(20.0 + 0.3 * chain, 5.0):.1f}" if draw.random() < 0.1 + 0.2 * flag else ""]
            else:
                value = 1.5 * math.exp(draw.gauss(0.0, 0.8) + 0.02 * chain)
                cells += ["<0.10" if value < 0.10 else f"{value:.2f}"]
        cells += [f"R{50_000_000 + 13 * row}"]
        out += [cells]
    return names, kinds, out


def _encoded(names: "list[str]", kinds: "list[str]",
             table: "list[list[str]]") -> "tuple[list[R.Encoded], int, int, list[int] | None]":
    rows = len(table)
    columns = [[line[place] for line in table] for place in range(len(names))]
    persons = R.persons_of(columns[kinds.index("person")])
    sample = R.sample_rows(rows, persons=persons)
    encoded: "list[R.Encoded]" = []
    for place, kind in enumerate(kinds):
        if kind == "number":
            spec = R.ColumnSpec(names[place], place, R.NUMBER, 0, (), "")
        elif kind == "label":
            spec = R.ColumnSpec(names[place], place, R.LABEL, 0, tuple(sorted(set(c for c in columns[place] if c))), "")
        else:
            continue
        found = R.encode(spec, columns[place], sample, persons)
        if found is not None:
            encoded += [found]
    return encoded, len(sample), rows, [persons.person[row] for row in sample]


def _zone(encoded: "list[R.Encoded]", sample: int, rows: int, owners: "list[int] | None") -> str:
    import copy

    zone = R.fit_zone(copy.deepcopy(encoded), sample, rows, owners, "pid")
    return json.dumps(zone, sort_keys=True, separators=(",", ":"), allow_nan=False)


TABLES = {
    "dense": lambda: _dense_table(3000, 40, False),
    "bounded": lambda: _dense_table(3000, 40, True),
    "mix": lambda: _mix_table(3000, 45),
}


def _as_built(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every routine this lane changed put back as release 36 wrote it, on whatever line the file runs on: no sum
    over a list of rows (`_sparse_dot` gives none, so each caller sums as written), no screen from counts, and the
    Gram matrix, the predictor, a score statistic and the plain score frozen above."""
    monkeypatch.setattr(R, "_sparse_dot", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(R, "_counted_block", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(R, "_gram", lambda columns, weights, facts=None: _built_gram(columns, weights))
    monkeypatch.setattr(R, "_predictor", lambda columns, beta, rows, facts=None: _built_predictor(columns, beta, rows))
    monkeypatch.setattr(R, "score_statistic", _built_score_statistic)
    monkeypatch.setattr(R, "indicator_statistic", _built_indicator_statistic)
    monkeypatch.setattr(R, "_residual_score", _built_residual_score)


@pytest.mark.parametrize("name", sorted(TABLES))
def test_the_zone_of_a_wide_table_is_the_as_built_zone_byte_for_byte(name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    encoded, sample, rows, owners = _encoded(*TABLES[name]())
    made = _zone(encoded, sample, rows, owners)
    _as_built(monkeypatch)
    built = _zone(encoded, sample, rows, owners)
    assert made == built


def test_the_zone_of_a_wide_table_is_release_36_s_selection_byte_for_byte(monkeypatch: pytest.MonkeyPatch) -> None:
    """Release 36's whole selection, frozen (`_built_select`), on the health-like mix: the line this lane was cut from."""
    if not hasattr(R, "_tied_refit") and not hasattr(R, "_band_block"):
        encoded, sample, rows, owners = _encoded(*TABLES["mix"]())
        made = _zone(encoded, sample, rows, owners)
        monkeypatch.setattr(R, "select", _built_select)
        assert made == _zone(encoded, sample, rows, owners)


# -- each routine on drawn designs ------------------------------------------------------------------------------------


def _design(rows: int, seed: int) -> "list[list[float]]":
    """An intercept, two letters, a five-level label's indicators, a state, a score, its curve, a level times the
    score, a column of noughts alone (one a minus nought) and a score holding minus noughts."""
    r = random.Random(f"wide-design-{seed}")
    codes = [min(4, int(5 * r.random() ** 1.5)) for _row in range(rows)]
    score = [round(r.gauss(0.0, 1.0), 2) for _row in range(rows)]
    columns: "list[list[float]]" = [[1.0 for _row in range(rows)]]
    columns += [[1.0 if r.random() < 0.3 else 0.0 for _row in range(rows)] for _k in range(2)]
    columns += [[1.0 if code == level else 0.0 for code in codes] for level in range(1, 5)]
    columns += [[1.0 if r.random() < 0.03 else 0.0 for _row in range(rows)]]
    columns += [score, [R.spline(x, 0) for x in score], [R.spline(x, 1) for x in score]]
    columns += [[x * (1.0 if code == 2 else 0.0) for x, code in zip(score, codes)]]
    columns += [[0.0 for _row in range(rows - 1)] + [-0.0]]
    columns += [[-0.0 if x == 0.0 else x for x in score]]
    return columns


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_the_gram_and_the_predictor_are_the_as_built_ones_bit_for_bit(seed: int) -> None:
    columns = _design(1500, seed)
    r = random.Random(f"wide-weights-{seed}")
    for weights in ([max(1e-10, 0.25 * r.random()) for _row in range(1500)], None,
                    [1.0 + 3.0 * r.random() for _row in range(1500)]):
        facts = R.design_facts(columns)
        assert _bits(R._gram(columns, weights, facts)) == _bits(_built_gram(columns, weights))
    beta = [r.gauss(0.0, 1.0) for _column in columns]
    beta[3] = 0.0
    assert _bits(R._predictor(columns, beta, 1500, R.design_facts(columns))) == _bits(
        _built_predictor(columns, beta, 1500))
    # ...and a column that is not finite is read as built.
    columns[4][7] = math.inf
    assert _bits(R._gram(columns, None, R.design_facts(columns))) == _bits(_built_gram(columns, None))


@pytest.mark.parametrize("seed", [4, 5])
def test_the_fits_and_their_score_statistics_are_the_as_built_ones_bit_for_bit(seed: int) -> None:
    columns = _design(2000, seed)
    r = random.Random(f"wide-response-{seed}")
    response = [1.0 if r.random() < 1.0 / (1.0 + math.exp(0.4 - columns[1][row] + 0.5 * columns[8][row])) else 0.0
                for row in range(2000)]
    design, block = columns[:9], columns[9:]
    # ...the block as drawn, and with its sparse term (a level times the score) first.
    blocks = [block, [block[2], block[0], block[1], block[3], block[4]]]
    made = R.logistic(design, response)
    built = _built_logistic(design, response)
    assert _fit_bits(made) == _fit_bits(built)
    for each in blocks:
        assert _bits(R.score_statistic(made, design, each)) == _bits(_built_score_statistic(built, design, each))
    numbers = [round(r.gauss(0.0, 1.0), 3) for _row in range(2000)]
    made = R.least_squares(design, numbers)
    built = _built_least_squares(design, numbers)
    assert _fit_bits(made) == _fit_bits(built)
    for each in blocks:
        assert _bits(R.score_statistic(made, design, each)) == _bits(_built_score_statistic(built, design, each))


def _frames_of(encoded: "list[R.Encoded]") -> "dict[str, R.Frame]":
    frames: "dict[str, R.Frame]" = {}
    for column in encoded:
        name = str(column.entry["name"])
        if column.entry["kind"] == R.NUMBER:
            frames[name] = R.Frame(R.NUMBER, R.normal_scores(column.states, column.positions), column.states, [])
        else:
            frames[name] = R.Frame(R.LABEL, [], [], column.codes)
    return frames


def _targets_of(encoded: "list[R.Encoded]", sample: int) -> "list[R.Target]":
    out: "list[R.Target]" = []
    for column in encoded:
        if column.entry["kind"] == R.LABEL:
            levels = len(column.entry["levels"]) + (1 if int(column.entry["rest"]) > 0 else 0)  # type: ignore[arg-type]
            out += [R.Target(R.LABEL, [], [row for row in range(sample)], column.codes, levels)]
        else:
            present = [row for row in range(sample) if column.states[row] == R.PRESENT]
            middle = R.normal_scores(column.states, column.positions, (R.PRESENT,))
            out += [R.Target(R.NUMBER, [middle[row] for row in present], present, [], 0)]
    return out


def test_the_screen_from_counts_and_the_plain_scores_are_the_as_built_ones_bit_for_bit() -> None:
    names, kinds, table = _mix_table(2500, 30)
    encoded, sample, _rows, _owners = _encoded(names, kinds, table)
    frames = _frames_of(encoded)
    targets = _targets_of(encoded, sample)
    names_of = [str(column.entry["name"]) for column in encoded]
    checked = 0
    for place in range(len(targets)):
        target = targets[place]
        design = _built_design(target, [], frames, sample)
        fits = _built_fits(target, design)
        levels = R._level_fits(target, fits) if target.kind == R.LABEL else None
        others = [name for name in names_of if name != names_of[place]][:14]
        for parent in others:
            main = R._main_block(parent, frames[parent])
            if main is None:
                continue
            curve = R._curve_block(parent, frames[parent])
            screened = R.Block(main.terms + (curve.terms if curve is not None else ()), parent, "screen")
            counted = R._counted_block(target, fits, screened, frames[parent], levels)
            built = _built_block_statistic(target, fits, design, screened, frames, sample)
            if counted is not None:
                assert _bits(counted) == _bits(built), (place, parent)
                checked += 1
            assert _bits(R._residual_score(target, fits, main, frames, sample)) == _bits(
                _built_residual_score(target, fits, main, frames, sample))
    assert checked > 200


def test_a_label_screen_reads_a_level_no_row_of_the_fit_holds_and_a_fit_of_another_shape_as_built() -> None:
    rows = 600
    r = random.Random("wide-empty-level")
    # The parent's level 3 is held only by rows of the target's level 2, so the fits of level 1 read none of it.
    parent = [3 if code == 2 and r.random() < 0.5 else r.randrange(3) for code in
              [r.randrange(3) for _row in range(rows)]]
    target_codes = [2 if code == 3 else r.randrange(2) for code in parent]
    frames = {"p": R.Frame(R.LABEL, [], [], parent)}
    target = R.Target(R.LABEL, [], [row for row in range(rows)], target_codes, 3)
    design = _built_design(target, [], frames, rows)
    fits = _built_fits(target, design)
    block = R._main_block("p", frames["p"])
    assert block is not None
    counted = R._counted_block(target, fits, block, frames["p"], R._level_fits(target, fits))
    assert counted is not None
    assert _bits(counted) == _bits(_built_block_statistic(target, fits, design, block, frames, rows))
    # A fit whose weights are not one level's alone is not read from counts.
    other = fits[0]
    assert other is not None
    bent = R.Fit(other.beta, [w * (1.0 + 1e-9 * (row % 2)) for row, w in enumerate(other.weights)], other.residuals,
                 other.lower, other.dropped, other.scale)
    assert R._level_fits(target, [bent] + fits[1:]) is None


# -- the counted sums against math.fsum of the multiset ---------------------------------------------------------------


def _hexes(values: "list[float]") -> "list[str]":
    return [value.hex() for value in values]


def _expected(tables: "list[list[float]]", counts: "list[int]", kinds: int,
              groups: "list[tuple[int, int, float, tuple[float, float] | None]]") -> "list[list[float]]":
    distinct = len(counts) // kinds
    out: "list[list[float]]" = []
    for first, second, weight, residuals in groups:
        def taken(v: int) -> int:
            return counts[v * kinds + first] + (counts[v * kinds + second] if second >= 0 else 0)
        sums: "list[float]" = []
        if residuals is not None:
            for table in tables:
                listed: "list[float]" = []
                for v in range(distinct):
                    listed += [table[v] * residuals[0]] * counts[v * kinds + first]
                    if second >= 0:
                        listed += [table[v] * residuals[1]] * counts[v * kinds + second]
                sums += [math.fsum(listed)]
        for table in tables:
            sums += [math.fsum([value for v in range(distinct) for value in [table[v] * weight] * taken(v)])]
        for k in range(len(tables)):
            for m in range(k + 1):
                sums += [math.fsum([value for v in range(distinct)
                                    for value in [(tables[k][v] * weight) * tables[m][v]] * taken(v)])]
        out += [sums]
    return out


def _drawn_tables(r: random.Random, distinct: int, width: int) -> "list[list[float]]":
    tables: "list[list[float]]" = []
    for k in range(width):
        table: "list[float]" = []
        for v in range(distinct):
            pick = r.random()
            if pick < 0.05:
                table += [0.0 if r.random() < 0.5 else -0.0]
            elif pick < 0.08:
                # ...too small to split (a subnormal among them): their sums are made by `exact_sum`.
                table += [math.ldexp(r.uniform(-1.0, 1.0), r.choice([-1060, -1030, -950, -920]))]
            else:
                table += [r.gauss(0.0, 2.0) * (1.0 if k % 2 else 1e-3)]
        tables += [table]
    return tables


@pytest.mark.parametrize("plain", [False, True])
def test_the_counted_sums_are_math_fsum_of_the_multiset(plain: bool, monkeypatch: pytest.MonkeyPatch) -> None:
    if plain:
        monkeypatch.setattr(arrays, "_fast", lambda: False)
    r = random.Random(f"wide-counted-{plain}")
    for trial in range(60):
        distinct = 1 + r.randrange(40)
        kinds = 1 + r.randrange(4)
        width = 1 + r.randrange(4)
        tables = _drawn_tables(r, distinct, width)
        counts = [r.randrange(30) if r.random() < 0.8 else 0 for _cell in range(distinct * kinds)]
        groups: "list[tuple[int, int, float, tuple[float, float] | None]]" = []
        for first in range(kinds):
            second = -1 if first == 0 or r.random() < 0.3 else 0
            residuals = (r.uniform(0.0, 1.0), -r.uniform(0.0, 1.0)) if r.random() < 0.7 else None
            groups += [(first, second, r.uniform(1e-10, 0.25), residuals)]
        made = arrays.counted_sums([arrays.value_table(table) for table in tables], counts, kinds, groups)
        want = _expected(tables, counts, kinds, groups)
        assert [_hexes(sums) for sums in made] == [_hexes(sums) for sums in want], trial
    # An exact cancellation and noughts alone; values too large to split, whose products stay finite.
    for tables, counts, groups in (
        ([[1.0, -1.0, 0.0], [-0.0, -0.0, -0.0]], [3, 3, 2], [(0, -1, 0.5, None)]),
        ([[math.ldexp(1.0, 905), math.ldexp(-3.0, 1000), 1.0]], [2, 5, 1, 1, 4, 3], [(1, 0, math.ldexp(1.0, -1000),
                                                                                        (0.5, -0.25))]),
    ):
        made = arrays.counted_sums([arrays.value_table(table) for table in tables], counts, len(counts) // len(
            tables[0]), groups)
        want = _expected(tables, counts, len(counts) // len(tables[0]), groups)
        assert [_hexes(sums) for sums in made] == [_hexes(sums) for sums in want]


def test_the_counted_sums_refuse_what_they_cannot_read() -> None:
    table = arrays.value_table([1.0, 2.0])
    with pytest.raises(ValueError):
        arrays.value_table([1.0, math.nan])
    with pytest.raises(ValueError):
        arrays.counted_sums([table], [1, 2, 3], 1, [(0, -1, 1.0, None)])
    with pytest.raises(ValueError):
        arrays.counted_sums([table], [1, -2], 1, [(0, -1, 1.0, None)])
    with pytest.raises(ValueError):
        arrays.counted_sums([table], [1, 2, 3, 4], 2, [(0, 0, 1.0, None)])
    with pytest.raises(ValueError):
        arrays.counted_sums([table], [1, 2], 1, [(0, -1, math.inf, None)])
    with pytest.raises(ValueError):
        arrays.counted_sums([struct.pack("<2d", 1.0, math.inf)], [1, 2], 1, [(0, -1, 1.0, None)])
    assert arrays.counted_sums([], [], 1, [(0, -1, 1.0, None)]) == [[]]


def test_a_number_parent_is_grouped_in_one_or_two_bytes_a_row_and_not_past_its_bounds() -> None:
    rows = 3000
    r = random.Random("wide-grouped")
    states = [R.EMPTY if r.random() < 0.02 else R.PRESENT for _row in range(rows)]
    for distinct, wide, grouped in ((40, False, True), (900, True, True), (2400, True, False)):
        positions = [float(r.randrange(distinct)) for _row in range(rows)]
        frame = R.Frame(R.NUMBER, R.normal_scores(states, positions), states, [])
        main = R._main_block("x", frame)
        assert main is not None
        found = R._grouped_values(main, frame)
        assert (found is not None) == grouped
        if found is not None:
            assert bool(found.high) == wide and len(found.packed) == rows
            codes = [found.packed[row] + (256 * found.high[row] if found.high else 0) for row in range(rows)]
            table = list(struct.unpack(f"<{found.distinct}d", bytes(found.tables[0])))
            assert _hexes([table[code] for code in codes]) == _hexes(frame.scores)
        # ...and a second read gives the same answer from the frame.
        assert (R._grouped_values(main, frame) is not None) == grouped


@pytest.mark.parametrize("plain", [False, True])
def test_the_value_counts_are_a_pass_over_the_rows(plain: bool, monkeypatch: pytest.MonkeyPatch) -> None:
    if plain:
        monkeypatch.setattr(arrays, "_fast", lambda: False)
    r = random.Random(f"wide-value-counts-{plain}")
    for trial in range(40):
        rows = r.randrange(0, 3000)
        distinct = 1 + r.randrange(2000)
        kind_count = 1 + r.randrange(6)
        codes = [r.randrange(distinct) for _row in range(rows)]
        kinds = [r.randrange(kind_count) for _row in range(rows)] if trial % 3 else None
        held = bytes([1 if r.random() < 0.7 else 0 for _row in range(rows)]) if trial % 2 else None
        low = bytes([code & 255 for code in codes])
        high = bytes([code >> 8 for code in codes]) if distinct > 256 else b""
        want = [0 for _cell in range(distinct * kind_count)]
        for row in range(rows):
            if held is None or held[row]:
                cell = codes[row] * kind_count + (kinds[row] if kinds is not None else 0)
                want[cell] += 1
        made = arrays.value_counts(low, high, bytes(kinds) if kinds is not None else None, held, distinct, kind_count)
        assert made == want and all(type(count) is int for count in made), trial
    with pytest.raises(ValueError):
        arrays.value_counts(bytes([3]), b"", None, None, 3, 1)
    with pytest.raises(ValueError):
        arrays.value_counts(bytes([1, 2]), bytes([0]), None, None, 300, 1)
    with pytest.raises(ValueError):
        arrays.value_counts(bytes([1]), b"", bytes([2]), None, 3, 2)
    with pytest.raises(ValueError):
        arrays.value_counts(bytes([1]), b"", None, None, 1 << 13, 1 << 12)


# The scale harness's `dense` table at 300 rows by 60 columns, release 36's. ITS LARGEST NUMBERS ARE EACH SYSTEM'S
# OWN. Its numbers past about the twentieth feed on themselves (the harness's docstring): 504 of its 9,000 number
# cells are written with more than 20 characters and 23 are `inf`, so they show every bit of the noise drawn -- and
# `random.gauss` and `random.expovariate` draw it through `math.cos`, `math.sin` and `math.log`, the system's own
# library, which no standard requires to round correctly. Measured on the Mac: 345 of the table's 14,211 such calls
# differ from the correctly rounded value in the last bit, 28 cells of its 18,000 differ (every one a number written
# with 14 characters or more, from its 14th figure on), and with the correctly rounded three put in their place the
# Mac writes Linux's digest below. So every system asserts the cells no last bit reaches -- every cell but a
# number's figures, and which numbers are empty (`DENSE_KEPT_SHA256`) -- and the whole file is pinned on each system
# CI runs, as that system writes it: the Mac's taken on release 36's harness, Linux's and Windows' read from CI's
# first run of this case (the same on Python 3.11 to 3.14, Linux's on the declared floors too; the `dense` path is
# release 36's line for line). A test's input, never a twin: no synthtwin code writes it.
DENSE_SHA256 = {
    "darwin": "08b5e033a12094f8136a409c8e1272da60b5a2b664cb3bbadd3f6cd1c649c850",
    "linux": "408a614607d6d6e8e72f626e4abecfa092c899aa153a1e4bac1e7e63a4727d1f",
    "win32": "127fd32a517632e6d416cc464d069fe1626f19239dd0375ed5eff56714a0af26",
}
DENSE_KEPT_SHA256 = "45f5a2eefbdfa27da2c690446c0e07c8fe5079fb0e39a1a574328bb98dceb6e4"


def test_the_scale_harness_s_bounded_shape_holds_its_numbers_and_the_dense_shape_is_as_it_was(tmp_path) -> None:
    import csv
    import hashlib
    import pathlib
    import sys

    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools" / "measurements"))
    import kpi_inside_scale

    dense = tmp_path / "dense.csv"
    kpi_inside_scale.write_dense(300, 60, dense)
    with open(dense, newline="", encoding="utf-8") as handle:
        first = list(csv.reader(handle))
    figures = {at for at, name in enumerate(first[0]) if name[0] == "n" and name[1:].isdigit()}
    kept = "".join(",".join("x" if at in figures and cell else cell for at, cell in enumerate(line)) + "\n"
                   for line in first)
    # ...release 36's table: every cell no last bit of the system's library reaches, on every system...
    assert len(figures) == 30 and hashlib.sha256(kept.encode("utf-8")).hexdigest() == DENSE_KEPT_SHA256, (
        "the dense table's draws moved: a cell no system's library reaches is not release 36's")
    # ...and the whole file, byte for byte, on each system CI runs (one it does not run has no pin here).
    if sys.platform in DENSE_SHA256:
        assert hashlib.sha256(dense.read_bytes()).hexdigest() == DENSE_SHA256[sys.platform], (
            "the dense table's largest numbers moved on this system: the harness's arithmetic changed, or this "
            "system's math.cos, math.sin or math.log now round differently in the last bit")
    bounded = tmp_path / "bounded.csv"
    kpi_inside_scale.write("bounded", 600, 150, bounded)
    with open(bounded, newline="", encoding="utf-8") as handle:
        read = list(csv.reader(handle))
    numbers = [at for at, name in enumerate(read[0]) if name[0] == "n" and name[1:].isdigit()]
    cells = [line[at] for line in read[1:] for at in numbers if line[at]]
    assert cells and all(len(cell) <= 6 and 0.0 < float(cell) < 200.0 for cell in cells)
    assert kpi_inside_scale._declarations("bounded") == kpi_inside_scale._declarations("dense")
    assert first[0][:8] == read[0][:8]


@pytest.mark.parametrize("plain", [False, True])
def test_the_gathered_sums_are_math_fsum_of_the_rows_products(plain: bool, monkeypatch: pytest.MonkeyPatch) -> None:
    if plain:
        monkeypatch.setattr(arrays, "_fast", lambda: False)
    r = random.Random(f"wide-gathered-{plain}")
    for trial in range(30):
        rows = r.randrange(0, 2500)
        distinct = 1 + r.randrange(700)
        codes = [r.randrange(distinct) for _row in range(rows)]
        held = bytes([1 if r.random() < 0.8 else 0 for _row in range(rows)]) if trial % 2 else None
        kept = [row for row in range(rows) if held is None or held[row]]
        residuals = [r.gauss(0.0, 1.0) if r.random() > 0.05 else -0.0 for _row in kept]
        tables = [[r.gauss(0.0, 3.0) if r.random() > 0.1 else 0.0 for _v in range(distinct)] for _k in range(3)]
        made = arrays.gathered_sums([arrays.value_table(table) for table in tables], bytes([c & 255 for c in codes]),
                                    bytes([c >> 8 for c in codes]) if distinct > 256 else b"", held,
                                    arrays.value_table(residuals))
        want = [math.fsum([table[codes[row]] * residual for row, residual in zip(kept, residuals)]) for table in tables]
        assert _hexes(made) == _hexes(want), trial
    with pytest.raises(ValueError):
        arrays.gathered_sums([arrays.value_table([1.0])], bytes([0, 1]), b"", None, arrays.value_table([1.0, 2.0]))
    with pytest.raises(ValueError):
        arrays.gathered_sums([arrays.value_table([1.0, 2.0])], bytes([0, 1]), b"", None, arrays.value_table([1.0]))
