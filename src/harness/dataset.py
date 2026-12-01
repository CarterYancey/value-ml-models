"""Loader for a versioned dataset directory (`data/datasets/dataset_vX.Y/`).

Implements the contract in data/manual.md:

- column selection is manifest-driven (`manifest.json["columns"]`), never
  name-pattern-matched;
- split tags are applied, never constructed (data/splits.md);
- guardrails are errors, not conventions (see harness.errors).
"""

from __future__ import annotations

import json
import operator
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from eval.picks import outcome_column
from harness.derived_labels import (
    DerivedLabel,
    is_derived_label,
    label_slug,
    parse_label_expression,
)
from harness.errors import (
    DatasetValidationError,
    DiagnosticSchemeError,
    HoldoutAccessError,
    MissingSampleWeightError,
    SplitApplicationError,
)
from harness.families import (
    FEATURE_GROUPS,
    family_group_columns,
    parse_family_ref,
)
from harness.filters import apply_filters, filter_mask, validate_filter_columns

SNAPSHOT_KEY = ["permaticker", "snapshot_date", "snapshot_kind"]

COLUMN_GROUPS = (
    "key_meta",
    "features",
    "ranks",
    "sector_ranks",
    "labels",
    "sample_weights",
)

REQUIRED_FILES = (
    "dataset.parquet",
    "splits.parquet",
    "split_folds.parquet",
    "manifest.json",
)

#: The one scheme where model selection may happen.
SELECTION_SCHEME = "walkforward"
SEALED_SCHEMES = frozenset({"holdout"})
DIAGNOSTIC_SCHEMES = frozenset({"entity_holdout", "random_kfold"})
KNOWN_SCHEMES = frozenset({SELECTION_SCHEME}) | SEALED_SCHEMES | DIAGNOSTIC_SCHEMES


class SplitAccess(Enum):
    """Who is asking for a split.

    STANDARD is all ordinary model-selection work and permits only
    `walkforward`. FINAL_EVAL is granted solely by the dedicated
    final-eval script (one look per cell); REGISTERED_DIAGNOSTIC solely by
    the registered-experiment runner (data/manual.md §7).
    """

    STANDARD = "standard"
    FINAL_EVAL = "final_eval"
    REGISTERED_DIAGNOSTIC = "registered_diagnostic"


@dataclass(frozen=True)
class SplitFrames:
    """Train/test frames for one (scheme, fold, horizon)."""

    scheme: str
    fold: int
    horizon_years: int
    train: pd.DataFrame
    test: pd.DataFrame


def year_balanced_weights(weights, y, years) -> np.ndarray:
    """The fit's weights rescaled so that each snapshot year's weighted
    positive share equals the pooled share, each year keeping its total
    weight: positives of year g are multiplied by r / r_g and negatives
    by (1 - r) / (1 - r_g), where r_g is the year's weighted positive
    share and r the pooled one. A year with no positives or no negatives
    is left as it is (there is nothing to rescale).

    Why: a 3-year label's base rate is mostly the market's (0.16 to 0.59
    by entry year in cell C). Fitted on the raw mixture, a model's score
    level follows the share of good and bad years in its training window,
    which is years behind the test year (docs/notes/2026-11-23-
    calibration-plan.md). Balanced, every training year says the same
    about the prior, and what is left to learn is which stocks of a year
    do better than the others. A sample-weight scheme like class weights:
    the mandatory uniqueness weights stay inside it, and it changes no
    row's label or features."""
    w = np.asarray(weights, dtype=float)
    pos = np.asarray(y, dtype=bool)
    years = np.asarray(years)
    total = w.sum()
    if total <= 0:
        return w.copy()
    r = w[pos].sum() / total
    out = w.copy()
    for g in np.unique(years):
        m = years == g
        wg = w[m].sum()
        pg = w[m & pos].sum()
        if wg <= 0 or pg <= 0 or pg >= wg:
            continue
        rg = pg / wg
        out[m & pos] *= r / rg
        out[m & ~pos] *= (1 - r) / (1 - rg)
    return out


def emphasized_weights(weights, inside, factor: float) -> np.ndarray:
    """The fit's weights with the rows inside the emphasis region
    multiplied by `factor` (harness.config.EmphasisSpec). The uniqueness
    weights keep their ratios inside and outside the region; the
    region's share of the total weight changes from s to
    s·f / (s·f + 1 − s)."""
    w = np.asarray(weights, dtype=float)
    m = np.asarray(inside, dtype=bool)
    out = w.copy()
    out[m] *= float(factor)
    return out


@dataclass(frozen=True)
class FitData:
    """Arrays ready for a weighted fit on one labeled cell."""

    X: pd.DataFrame
    y: np.ndarray
    sample_weight: np.ndarray
    #: Σ sample_weight — the honest sample size to report.
    effective_size: float
    #: share of the mandatory training weight inside the emphasis region
    #: before the factor was applied (None when no emphasis)
    emphasis_share: float | None = None


def _is_boolean_values(vals: pd.Series) -> bool:
    """Whether a (NULL-filtered) label column holds boolean values —
    covers both real bool dtype and parquet's object-of-bools round-trip."""
    if pd.api.types.is_bool_dtype(vals.dtype):
        return True
    if vals.dtype == object:
        return bool(len(vals)) and all(
            isinstance(v, (bool, np.bool_)) for v in vals
        )
    return False


#: Classification columns a model may take as an input, each with the
#: fixed vocabulary it is one-hot encoded against (Sharadar's sector
#: scheme, data/features.md "Classification"). A fixed list keeps
#: `feature_matrix` stateless: the train frame, every test frame, a
#: backtest cross-section and an inference frame all get the same
#: indicator columns in the same order, and a value outside the list is
#: an error (an upstream scheme change must be noticed, not zeroed).
#:
#: Only `sector`. The other classification columns stay out on purpose:
#: `scalemarketcap` is *today's* size bucket stamped on a firm's whole
#: history, so it tells a 2005 row how large the company became;
#: `industry` and `famaindustry` are the same current-state labels at a
#: grain fine enough to name single companies. `sector` carries the
#: caveat too (a reclassified firm's history has today's sector; a
#: delisted firm's froze at delisting) and every report that uses it
#: says so.
CATEGORICAL_FEATURES: dict[str, tuple[str, ...]] = {
    "sector": (
        "Basic Materials",
        "Communication Services",
        "Consumer Cyclical",
        "Consumer Defensive",
        "Energy",
        "Financial Services",
        "Healthcare",
        "Industrials",
        "Real Estate",
        "Technology",
        "Utilities",
    ),
}

#: classification columns that are never model inputs, and why
_REFUSED_CLASSIFICATION = {
    "scalemarketcap": (
        "today's size bucket stamped on the whole history: it tells a "
        "past row how large the company became"
    ),
    "industry": "a current-state label fine enough to name companies",
    "famaindustry": "a current-state label fine enough to name companies",
}


def manifest_data_sha256(manifest: dict) -> str:
    """`manifest["provenance"]["files"]["dataset.parquet"]["sha256"]`, or
    "" when the manifest has no provenance block (builds before upstream
    decision 0021). Works for dataset and inference manifests alike."""
    prov = manifest.get("provenance") or {}
    files = prov.get("files") or {}
    entry = files.get("dataset.parquet") or {}
    return str(entry.get("sha256") or "")


def indicator_name(column: str, value: str) -> str:
    """The model-input column for one value of a categorical feature."""
    return f"{column}={value}"


def model_input_columns(feature_cols: Sequence[str]) -> list[str]:
    """The columns `feature_matrix` hands a model for a feature
    selection: each categorical feature replaced by its indicators,
    everything else by name. What a fitted estimator's importances,
    rules and diagrams are indexed by."""
    out: list[str] = []
    for c in feature_cols:
        if c in CATEGORICAL_FEATURES:
            out.extend(indicator_name(c, v) for v in CATEGORICAL_FEATURES[c])
        else:
            out.append(c)
    return out


def feature_matrix(frame: pd.DataFrame, feature_cols: Sequence[str]) -> pd.DataFrame:
    """The feature columns of `frame` as a model input.

    Boolean feature columns (the upstream flags: `negative_equity`,
    `two_year_loss`, the nine `piotroski_*` signals, ...) are returned
    as floats, True 1.0 and False 0.0, with NULL kept as NaN. A flag
    with NULLs reaches pandas as an object column of True/False/None,
    which no estimator here accepts, and the NULL is information
    ("unknown", e.g. no prior-year filing; data/features.md) that a cast
    to bool would turn into False. This changes how a value is stored,
    row by row; it derives nothing from other rows or columns.

    A categorical feature (`CATEGORICAL_FEATURES`: `sector`) is replaced,
    in place, by one 0/1 indicator column per value of its fixed
    vocabulary (`sector=Technology`, ...), NULL kept as NaN in every
    indicator. The same per-row recoding: a row's indicators read that
    row's value and nothing else, and no vocabulary is learned from the
    frame, so every frame of one feature selection has the same columns.

    Every other column is passed through as it is; with neither kind
    selected the frame's own columns are returned unchanged.
    """
    X = frame[list(feature_cols)]
    refused = [c for c in X.columns if c in _REFUSED_CLASSIFICATION]
    if refused:
        raise DatasetValidationError(
            "classification columns that are not model inputs: "
            + "; ".join(
                f"{c} ({_REFUSED_CLASSIFICATION[c]})" for c in refused
            )
        )
    categorical = [c for c in X.columns if c in CATEGORICAL_FEATURES]
    flags = [
        c
        for c in X.columns
        if c not in CATEGORICAL_FEATURES
        and (
            pd.api.types.is_bool_dtype(X[c].dtype)
            or (
                X[c].dtype == object
                and pd.api.types.infer_dtype(X[c], skipna=True) == "boolean"
            )
        )
    ]
    if not flags and not categorical:
        return X
    X = X.copy()
    for c in flags:
        X[c] = X[c].astype("boolean").astype("float64")
    if not categorical:
        return X
    parts: list[pd.DataFrame | pd.Series] = []
    for c in X.columns:
        if c not in CATEGORICAL_FEATURES:
            parts.append(X[c])
            continue
        vocabulary = CATEGORICAL_FEATURES[c]
        values = X[c]
        known = values.isna() | values.isin(vocabulary)
        if not known.all():
            unknown = sorted(set(values[~known].astype(str)))
            raise DatasetValidationError(
                f"feature {c!r} has values outside its vocabulary "
                f"{list(vocabulary)}: {unknown[:10]} (an upstream scheme "
                "change: update harness.dataset.CATEGORICAL_FEATURES)"
            )
        missing = values.isna().to_numpy()
        indicators = {}
        for v in vocabulary:
            col = (values == v).to_numpy(dtype="float64")
            col[missing] = np.nan
            indicators[indicator_name(c, v)] = col
        parts.append(pd.DataFrame(indicators, index=X.index))
    return pd.concat(parts, axis=1)


def _target_array(label: str, vals: pd.Series, target: str) -> np.ndarray:
    """A label column as a fit target, refusing kind mismatches.

    A continuous column under a classifier used to cast via
    `astype(bool)`, turning almost every nonzero return into True — a
    silent result-inflating bug; the reverse (a boolean column under a
    regressor) degenerates to 0/1 regression. Both now fail loudly.
    """
    if target == "continuous":
        if _is_boolean_values(vals):
            raise DatasetValidationError(
                f"label {label!r} is boolean; continuous-target models "
                "train on the continuous outcome columns (fwd_*), with "
                "the binary cell named in eval_label instead"
            )
        # copied for the same reason as the weights (_weights_for)
        return np.array(vals.to_numpy(dtype=float), dtype=float, copy=True)
    if _is_boolean_values(vals):
        return vals.astype(bool).to_numpy()
    try:
        arr = vals.to_numpy(dtype=float)
    except (TypeError, ValueError) as exc:
        raise DatasetValidationError(
            f"label {label!r} is not usable as a binary target: {exc}"
        ) from exc
    uniq = np.unique(arr)
    if not np.isin(uniq, (0.0, 1.0)).all():
        raise DatasetValidationError(
            f"label {label!r} has non-binary values (e.g. "
            f"{[float(v) for v in uniq[:3]]}); a classifier would "
            "silently cast them to True — continuous columns belong to a "
            "continuous-target model (with the binary cell in eval_label)"
        )
    return arr.astype(bool)


_COMPARE = {
    ">=": operator.ge,
    ">": operator.gt,
    "<=": operator.le,
    "<": operator.lt,
    "==": operator.eq,
    "!=": operator.ne,
}


def evaluate_derived_label(label: DerivedLabel, data: pd.DataFrame) -> pd.Series:
    """A derived label's values over `data` (which must carry the source
    columns): nullable boolean, NULL wherever any referenced column is
    NULL — under `|` too (harness.derived_labels). Row-wise — a row's
    label never depends on other rows."""
    unobservable = pd.Series(False, index=data.index)
    hits: dict[str, pd.Series] = {}
    for cond in label.conditions:
        col = data[cond.column]
        unobservable |= col.isna()
        observed = col.dropna()
        if cond.other_column is not None:
            other = data[cond.other_column]
            unobservable |= other.isna()
            for name, series in ((cond.column, observed),
                                 (cond.other_column, other.dropna())):
                if len(series) and _is_boolean_values(series):
                    raise DatasetValidationError(
                        f"label expression {label.name!r}: {name!r} is a "
                        "boolean column; a column is compared with another "
                        "column only when both are numeric"
                    )
            vals = pd.to_numeric(col, errors="raise").astype(float)
            rhs = pd.to_numeric(other, errors="raise").astype(float)
            hit = _COMPARE[cond.op](vals, rhs)
            hits[cond.canonical()] = (
                pd.Series(hit, index=data.index).fillna(False).astype(bool)
            )
            continue
        if isinstance(cond.value, bool):
            if not _is_boolean_values(observed):
                raise DatasetValidationError(
                    f"label expression {label.name!r}: {cond.column!r} is "
                    "not a boolean column; compare it to a number"
                )
            vals = col.where(col.notna(), False).astype(bool)
        else:
            if len(observed) and _is_boolean_values(observed):
                raise DatasetValidationError(
                    f"label expression {label.name!r}: {cond.column!r} is "
                    "a boolean column; compare it with == true / == false"
                )
            vals = pd.to_numeric(col, errors="raise").astype(float)
        hit = _COMPARE[cond.op](vals, cond.value)
        hits[cond.canonical()] = (
            pd.Series(hit, index=data.index).fillna(False).astype(bool)
        )
    result = pd.Series(False, index=data.index)
    for clause in label.clauses:
        conj = pd.Series(True, index=data.index)
        for cond in clause:
            conj &= hits[cond.canonical()]
        result |= conj
    result = result.astype("boolean")
    result[unobservable] = pd.NA
    return result


class Dataset:
    """A pinned, immutable `dataset_vX.Y` directory."""

    def __init__(self, root: str | Path):
        self.root = Path(root)
        self._validate_files()
        with open(self.root / "manifest.json") as fh:
            self.manifest: dict = json.load(fh)
        self._data: pd.DataFrame | None = None
        self._splits: pd.DataFrame | None = None
        self._split_folds: pd.DataFrame | None = None
        #: column-projected reads of dataset.parquet, keyed by the
        #: requested column tuple (see `frame`)
        self._projections: dict[tuple[str, ...], pd.DataFrame] = {}
        #: split tags filtered per (scheme, horizon) — splits.parquet
        #: covers every scheme x fold x horizon and can dwarf the
        #: dataset itself in pandas
        self._tag_cache: dict[tuple[str, int], pd.DataFrame] = {}
        self._validate_manifest()

    # ------------------------------------------------------------- loading

    def _validate_files(self) -> None:
        if not self.root.is_dir():
            raise DatasetValidationError(f"dataset directory not found: {self.root}")
        missing = [f for f in REQUIRED_FILES if not (self.root / f).exists()]
        if missing:
            raise DatasetValidationError(
                f"{self.root} is missing required files: {missing}"
            )

    def _validate_manifest(self) -> None:
        for field in ("dataset_version", "horizons_years", "rows", "columns"):
            if field not in self.manifest:
                raise DatasetValidationError(f"manifest.json lacks field {field!r}")
        cols = self.manifest["columns"]
        missing_groups = [g for g in COLUMN_GROUPS if g not in cols]
        if missing_groups:
            raise DatasetValidationError(
                f"manifest columns lack groups: {missing_groups}"
            )
        # validated against the parquet metadata, not a full load — a
        # multi-GB dataset must not be materialized just to count rows
        meta = pq.ParquetFile(self.root / "dataset.parquet")
        n_rows = meta.metadata.num_rows
        if n_rows != self.manifest["rows"]:
            raise DatasetValidationError(
                f"manifest declares {self.manifest['rows']} rows but "
                f"dataset.parquet has {n_rows}"
            )
        declared = [c for g in COLUMN_GROUPS for c in cols[g]]
        absent = sorted(set(declared) - set(meta.schema_arrow.names))
        if absent:
            raise DatasetValidationError(
                f"manifest declares columns absent from dataset.parquet: {absent}"
            )

    @property
    def version(self) -> str:
        return self.manifest["dataset_version"]

    @property
    def data_sha256(self) -> str:
        """The sha256 of `dataset.parquet` from the manifest's provenance
        block (upstream decision 0021), or "" for a manifest written
        before that decision. Every result records it beside the version
        string, because two builds can share a version label (decision
        54 of the decision log)."""
        return manifest_data_sha256(self.manifest)

    @property
    def horizons_years(self) -> list[int]:
        return list(self.manifest["horizons_years"])

    @property
    def data(self) -> pd.DataFrame:
        """The full dataset frame — every column, object-dtype strings
        included. Multi-GB on real data: harness code paths that know
        their columns use `frame`/`apply_split(columns=...)` instead."""
        if self._data is None:
            self._data = pd.read_parquet(self.root / "dataset.parquet")
        return self._data

    def frame(self, columns: Sequence[str]) -> pd.DataFrame:
        """A column projection of dataset.parquet (snapshot key always
        included). Reads only the requested columns — the string-heavy
        metadata columns are what make full-width frames cost tens of
        GB on real data — and caches per projection.

        A requested column may be a label expression
        (harness.derived_labels): it is evaluated over the full dataset
        from its manifest source columns and returned under the name
        requested, so every caller that projects its label column gets
        derived labels for free."""
        cols = tuple(dict.fromkeys(list(SNAPSHOT_KEY) + list(columns)))
        if cols in self._projections:
            return self._projections[cols]
        derived = {c: self.derived_label(c) for c in cols if is_derived_label(c)}
        if not derived:
            projected = self._read_columns(cols)
        else:
            stored = [c for c in cols if c not in derived]
            extra = [c for spec in derived.values() for c in spec.source_columns]
            base = self._read_columns(tuple(dict.fromkeys(stored + extra)))
            projected = base[stored].copy()
            for name, spec in derived.items():
                projected[name] = evaluate_derived_label(spec, base)
            projected = projected[list(cols)]
        self._projections[cols] = projected
        return projected

    def median_frame(self, columns: Sequence[str]) -> pd.DataFrame:
        """The median-kind rows of a column projection, filtered while
        reading and not cached: a third of the rows, for callers that
        build their own frame from them (portfolio.crosssection)."""
        cols = list(dict.fromkeys(list(SNAPSHOT_KEY) + list(columns)))
        if self._data is not None:
            data = self._data
            return data.loc[data["snapshot_kind"] == "median", cols].copy()
        frame = pd.read_parquet(
            self.root / "dataset.parquet",
            columns=cols,
            filters=[("snapshot_kind", "==", "median")],
        )
        return frame.reset_index(drop=True)

    def release_frames(self) -> None:
        """Drop the cached column projections. A backtest calls this once
        its refits are done: each bundle's training frame is over a
        gigabyte and none is read again."""
        self._projections.clear()

    def _read_columns(self, cols: Sequence[str]) -> pd.DataFrame:
        if self._data is not None:  # already paid for the full load
            return self._data[list(cols)]
        try:
            return pd.read_parquet(
                self.root / "dataset.parquet", columns=list(cols)
            )
        except (KeyError, ValueError) as exc:
            raise DatasetValidationError(
                f"dataset.parquet lacks requested columns: {exc}"
            ) from exc

    @property
    def splits(self) -> pd.DataFrame:
        if self._splits is None:
            self._splits = pd.read_parquet(self.root / "splits.parquet")
        return self._splits

    def _split_tags(self, scheme: str, horizon_years: int) -> pd.DataFrame:
        """Split tags for one (scheme, horizon), read with a parquet
        filter so the full tag table (every scheme x fold x horizon —
        it can dwarf the dataset) is never materialized in pandas."""
        key = (scheme, int(horizon_years))
        if key in self._tag_cache:
            return self._tag_cache[key]
        if self._splits is not None:  # already paid for the full load
            tags = self._splits[
                (self._splits["scheme"] == scheme)
                & (self._splits["horizon_years"] == horizon_years)
            ]
        else:
            tags = pd.read_parquet(
                self.root / "splits.parquet",
                filters=[
                    ("scheme", "==", scheme),
                    ("horizon_years", "==", int(horizon_years)),
                ],
            )
        self._tag_cache[key] = tags
        return tags

    @property
    def split_folds(self) -> pd.DataFrame:
        if self._split_folds is None:
            self._split_folds = pd.read_parquet(self.root / "split_folds.parquet")
        return self._split_folds

    # ------------------------------------------------------------- columns

    def columns(self, group: str) -> list[str]:
        """Column names of one manifest group, in manifest order."""
        if group not in COLUMN_GROUPS:
            raise DatasetValidationError(
                f"unknown column group {group!r}; expected one of {COLUMN_GROUPS}"
            )
        return list(self.manifest["columns"][group])

    def feature_columns(
        self,
        groups: Sequence[str],
        subset: Sequence[str] | None = None,
        exclude: Sequence[str] = (),
    ) -> list[str]:
        """Feature columns from manifest groups, optionally narrowed to an
        explicit `subset` (whitelist) and/or stripped of `exclude`
        (blacklist, applied after the whitelist). Both must reference
        columns actually present in the selection so far — naming columns
        the manifest doesn't declare is refused, which is what keeps
        name-pattern selection out of the codebase, and it also catches
        typos in an exclusion list (a silently ignored exclusion would
        leave an unwanted column in the model). The blacklist is the tool
        for "a whole group minus its unusable columns" — e.g. `features`
        minus the raw string categoricals and date fields no tree model
        can consume."""
        allowed_groups = {"features", "ranks", "sector_ranks"}
        bad = [g for g in groups if g not in allowed_groups]
        if bad:
            raise DatasetValidationError(
                f"feature groups must be within {sorted(allowed_groups)}, got {bad}"
            )
        cols = [c for g in groups for c in self.columns(g)]
        if subset is not None:
            unknown = sorted(set(subset) - set(cols))
            if unknown:
                raise DatasetValidationError(
                    f"requested feature columns not in selected manifest "
                    f"groups {list(groups)}: {unknown}"
                )
            cols = [c for c in cols if c in set(subset)]
        if exclude:
            unknown = sorted(set(exclude) - set(cols))
            if unknown:
                raise DatasetValidationError(
                    f"excluded feature columns not in the selected columns "
                    f"(groups {list(groups)}): {unknown}"
                )
            cols = [c for c in cols if c not in set(exclude)]
        if groups and not cols:
            raise DatasetValidationError(
                f"feature selection over groups {list(groups)} left no "
                "columns (whitelist/blacklist removed everything)"
            )
        return cols

    def select_features(self, spec) -> list[str]:
        """Resolve a hierarchical `FeatureSpec` (harness.config) against
        the manifest: union of the named groups, families, and columns,
        minus the exclusions. Family membership comes from the registry
        copy in harness.families, but a column enters the selection only
        if the manifest declares it — the manifest stays the sole
        authority on what exists. Every exclusion must remove something
        actually selected: blacklisting a child whose parent was never
        selected is an error, not a no-op."""
        bad = [g for g in spec.groups if g not in FEATURE_GROUPS]
        if bad:
            raise DatasetValidationError(
                f"feature groups must be within {list(FEATURE_GROUPS)}, got {bad}"
            )
        selected: set[str] = set()
        for g in spec.groups:
            selected.update(self.columns(g))
        for ref in spec.families:
            cols = self._family_columns(ref)
            if not cols:
                raise DatasetValidationError(
                    f"feature family {ref!r} has no columns in the "
                    f"{self.version} manifest"
                )
            selected.update(cols)
        declared = {c for g in FEATURE_GROUPS for c in self.columns(g)}
        unknown = sorted(set(spec.columns) - declared)
        if unknown:
            raise DatasetValidationError(
                f"requested feature columns not declared by the manifest's "
                f"feature groups {list(FEATURE_GROUPS)}: {unknown}"
            )
        selected.update(spec.columns)

        for ref in spec.exclude_families:
            cols = set(self._family_columns(ref))
            if not cols:
                raise DatasetValidationError(
                    f"exclude_families entry {ref!r} removes nothing: the "
                    f"{self.version} manifest declares no columns for that "
                    "family, so this dataset version does not provide it "
                    "(see data/versions.md) — drop the entry, or use a "
                    "dataset version that has it"
                )
            if not cols & selected:
                raise DatasetValidationError(
                    f"exclude_families entry {ref!r} removes nothing: no "
                    "selected group or family contains it (blacklisting a "
                    "child whose parent was never selected)"
                )
            selected -= cols
        missing = sorted(set(spec.exclude_columns) - selected)
        if missing:
            raise DatasetValidationError(
                f"exclude_columns entries not in the selection: {missing} "
                "(blacklisting a child whose parent was never selected, "
                "or a typo)"
            )
        selected -= set(spec.exclude_columns)

        ordered = [
            c for g in FEATURE_GROUPS for c in self.columns(g) if c in selected
        ]
        if not ordered:
            raise DatasetValidationError(
                "feature selection left no columns (exclusions removed "
                "everything)"
            )
        return ordered

    def _family_columns(self, ref: str) -> list[str]:
        """A family reference's columns as declared by this manifest —
        registry candidates intersected with the manifest groups."""
        group, family = parse_family_ref(ref)
        groups = [group] if group else list(FEATURE_GROUPS)
        cols: list[str] = []
        for g in groups:
            present = set(self.columns(g))
            cols += [c for c in family_group_columns(family, g) if c in present]
        return cols

    def derived_label(self, expr: str) -> DerivedLabel:
        """Parse a label expression and validate it against the manifest:
        every column must be declared in the `labels` group (derived
        labels re-threshold outcomes, never features) and its horizon
        must be one this dataset carries."""
        spec = parse_label_expression(expr)
        labels = set(self.columns("labels"))
        missing = [c for c in spec.source_columns if c not in labels]
        if missing:
            raise DatasetValidationError(
                f"label expression {spec.name!r} references columns not in "
                f"the {self.version} manifest labels group: {missing} (see "
                "data/versions.md for which version provides them)"
            )
        self._check_horizon(spec.horizon_years)
        return spec

    def check_label(self, label: str) -> None:
        """Refuse a label that is neither a manifest `labels` column nor
        a valid label expression over them."""
        if is_derived_label(label):
            self.derived_label(label)
        elif label not in self.columns("labels"):
            raise DatasetValidationError(
                f"label {label!r} is not in the manifest labels group"
            )

    def check_pick_outcomes(
        self, outcomes: Sequence[str], feature_cols: Sequence[str]
    ) -> None:
        """Refuse pick outcomes (eval.picks) that are not label columns
        or label expressions of this dataset, and any whose source
        column is also a model input: an outcome is what happened after
        the snapshot, so it can describe the picks and never feed them."""
        features = set(feature_cols)
        for outcome in outcomes:
            self.check_label(outcome)
            sources = (
                self.derived_label(outcome).source_columns
                if is_derived_label(outcome)
                else (outcome,)
            )
            leaked = sorted(set(sources) & features)
            if leaked:
                raise DatasetValidationError(
                    f"pick outcome {outcome!r} reads {leaked}, which the "
                    "run also uses as features"
                )

    def pick_outcome_values(
        self, frame: pd.DataFrame, outcomes: Sequence[str]
    ) -> dict[str, np.ndarray]:
        """The pick outcomes of `frame`'s rows as float arrays (NULL ->
        NaN), keyed by the predictions-frame column eval.picks reads:
        the key says whether the outcome is binary (a stored boolean
        label or a label expression: reported as a hit rate) or
        continuous (reported as mean and median)."""
        values: dict[str, np.ndarray] = {}
        for outcome in outcomes:
            if outcome not in frame.columns:
                raise DatasetValidationError(
                    f"pick outcome {outcome!r} is not a column of the "
                    "frame; project it with apply_split(columns=...)"
                )
            col = frame[outcome]
            binary = is_derived_label(outcome) or _is_boolean_values(
                col.dropna()
            )
            arr = np.full(len(col), np.nan)
            seen = col.notna().to_numpy()
            if binary:
                arr[seen] = col[seen].astype(bool).to_numpy(dtype=float)
            else:
                arr[seen] = pd.to_numeric(col[seen], errors="raise").to_numpy(
                    dtype=float
                )
            values[outcome_column(label_slug(outcome), binary)] = arr
        return values

    def check_universe(self, universe) -> None:
        """Refuse a `[[universe]]` that screens on anything but a
        feature column the manifest declares (never a label or a
        weight: a universe is what was known at the snapshot)."""
        validate_filter_columns(universe, self, "[[universe]]")

    def check_emphasis(self, emphasis) -> None:
        """Refuse an `[emphasis]` whose region reads anything but a
        feature column the manifest declares: the weight a training row
        gets may depend on what was known at the snapshot, never on its
        outcome."""
        if emphasis is not None:
            validate_filter_columns(emphasis.region, self, "[emphasis] region")

    def apply_universe(self, frame: pd.DataFrame, universe) -> pd.DataFrame:
        """The rows of `frame` inside a config's universe (every filter
        passed; NULL fails). A row filter on feature columns: it builds
        no split and moves no row between train and test, so the
        upstream purge and embargo hold for the rows that remain."""
        if not universe:
            return frame
        missing = [f.column for f in universe if f.column not in frame.columns]
        if missing:
            raise DatasetValidationError(
                f"universe columns {missing} are not columns of the frame; "
                "project them with apply_split(columns=...)"
            )
        return apply_filters(frame, tuple(universe))

    def sample_weight_column(self, horizon_years: int) -> str:
        """The `sample_weight_{H}y` column for a horizon, verified against
        the manifest's sample_weights group."""
        self._check_horizon(horizon_years)
        name = f"sample_weight_{horizon_years}y"
        if name not in self.columns("sample_weights"):
            raise MissingSampleWeightError(
                f"manifest sample_weights group has no {name!r}; refusing to "
                "fit without the horizon's uniqueness weight"
            )
        return name

    def _check_horizon(self, horizon_years: int) -> None:
        if horizon_years not in self.horizons_years:
            raise DatasetValidationError(
                f"horizon {horizon_years} not in manifest horizons_years "
                f"{self.horizons_years}"
            )

    def manifest_effective_rows(self, horizon_years: int) -> float | None:
        """Σ sample_weight over the whole dataset, as recorded at build time."""
        eff = self.manifest.get("effective_rows", {})
        return eff.get(f"{horizon_years}y", eff.get(str(horizon_years)))

    # -------------------------------------------------------------- splits

    def folds(self, scheme: str, horizon_years: int) -> list[int]:
        """Fold identifiers for (scheme, horizon), from the frozen manifest."""
        sf = self.split_folds
        sel = sf[(sf["scheme"] == scheme) & (sf["horizon_years"] == horizon_years)]
        return sorted(int(f) for f in sel["fold"].unique())

    def apply_split(
        self,
        scheme: str,
        fold: int,
        horizon_years: int,
        access: SplitAccess = SplitAccess.STANDARD,
        columns: Sequence[str] | None = None,
    ) -> SplitFrames:
        """Join split tags for (scheme, fold, horizon) and return train/test.

        Enforced here, as errors:
        - scheme access (sealed holdout, diagnostic-only schemes);
        - train rows are `role='train'` only — purged/embargoed rows exist
          to make the boundary cost measurable, not to be trained on;
        - test rows come only from the tags, and are verified to be
          median-kind and label-observable (defense against a malformed
          upstream artifact).

        `columns` narrows the returned frames to the snapshot key plus
        the named columns (the horizon's label-observability column is
        always included so test-row validation cannot be projected
        away). Callers that know their columns should pass them: the
        default full-width frames copy every string metadata column per
        fold and cost tens of GB on real data.
        """
        self._check_scheme_access(scheme, access)
        self._check_horizon(horizon_years)

        tags = self._split_tags(scheme, horizon_years)
        sel = tags[tags["fold"] == fold]
        if sel.empty:
            raise SplitApplicationError(
                f"no split tags for scheme={scheme!r} fold={fold} "
                f"horizon={horizon_years}; folds available: "
                f"{self.folds(scheme, horizon_years)}"
            )

        if columns is None:
            source = self.data
        else:
            observable = f"delisted_in_window_{horizon_years}y"
            extra = (
                [observable]
                if observable in self.columns("labels")
                else []
            )
            source = self.frame(list(columns) + extra)

        key = SNAPSHOT_KEY
        train_keys = sel.loc[sel["role"] == "train", key]
        test_keys = sel.loc[sel["role"] == "test", key]
        train = source.merge(train_keys, on=key, how="inner")
        test = source.merge(test_keys, on=key, how="inner")
        if len(train) != len(train_keys) or len(test) != len(test_keys):
            raise SplitApplicationError(
                f"split tags reference snapshots missing from dataset.parquet "
                f"(train {len(train)}/{len(train_keys)}, "
                f"test {len(test)}/{len(test_keys)})"
            )

        self._validate_test_rows(test, horizon_years, scheme, fold)
        return SplitFrames(
            scheme=scheme,
            fold=int(fold),
            horizon_years=horizon_years,
            train=train,
            test=test,
        )

    def _check_scheme_access(self, scheme: str, access: SplitAccess) -> None:
        if scheme not in KNOWN_SCHEMES:
            raise SplitApplicationError(f"unknown split scheme {scheme!r}")
        if scheme in SEALED_SCHEMES and access is not SplitAccess.FINAL_EVAL:
            raise HoldoutAccessError(
                "the `holdout` scheme is sealed: it is evaluated by the "
                "dedicated final-eval script (one look per cell, further "
                "looks disclosed), never during development or model "
                "selection"
            )
        if scheme in DIAGNOSTIC_SCHEMES and access is not SplitAccess.REGISTERED_DIAGNOSTIC:
            raise DiagnosticSchemeError(
                f"scheme {scheme!r} is diagnostic-only (deliberately leaky in "
                "the random_kfold case) and may only be used by the "
                "registered-experiment runner, never for model selection or "
                "reported performance"
            )

    def _validate_test_rows(
        self, test: pd.DataFrame, horizon_years: int, scheme: str, fold: int
    ) -> None:
        if test.empty:
            return
        non_median = (test["snapshot_kind"] != "median").sum()
        if non_median:
            raise SplitApplicationError(
                f"{non_median} test rows for ({scheme}, {fold}, "
                f"{horizon_years}) are not median-kind; refusing to evaluate "
                "on low/high entry prices"
            )
        observable = f"delisted_in_window_{horizon_years}y"
        if observable in test.columns and test[observable].isna().any():
            raise SplitApplicationError(
                f"test rows for ({scheme}, {fold}, {horizon_years}) include "
                "label-unobservable snapshots"
            )

    # ----------------------------------------------------------------- fit

    def fit_data(
        self,
        frame: pd.DataFrame,
        label: str,
        feature_cols: Sequence[str],
        horizon_years: int,
        target: str = "binary",
        year_balance: bool = False,
        emphasis=None,
    ) -> FitData:
        """Assemble (X, y, w) for a weighted fit.

        `year_balance` rescales the mandatory weights so that every
        snapshot year carries the pooled positive share
        (`year_balanced_weights`); `effective_size` is unchanged by it.
        `emphasis` (harness.config.EmphasisSpec) multiplies the weights
        of the rows inside its region by its factor (`emphasized_weights`),
        after the year balance; `effective_size` is unchanged by it too,
        and `emphasis_share` records the region's share of the mandatory
        weight. Both are training-time schemes: a caller assembling test
        rows passes neither.

        Rows whose label is NULL (horizon unobservable) carry no target and
        are excluded from the fit — note this is *not* a delisting filter;
        delisted rows are labeled rows like any other and stay in.
        Fitting without the horizon's weight is refused.

        `target` declares what kind of label column the caller expects:
        `"binary"` (the default — the `label_*` matrix) refuses continuous
        columns instead of silently casting nearly everything to True;
        `"continuous"` (the regression reframe's `fwd_*` return columns)
        keeps float targets and refuses boolean columns. Both directions
        are errors, not coercions.
        """
        if target not in ("binary", "continuous"):
            raise ValueError(f"target must be 'binary' or 'continuous', got {target!r}")
        self.check_label(label)
        if label not in frame.columns:
            raise DatasetValidationError(
                f"label {label!r} is not a column of the frame; project it "
                "with Dataset.frame / apply_split(columns=...), which "
                "evaluate label expressions"
            )
        labeled = frame[frame[label].notna()]
        w = self._weights_for(labeled, horizon_years)
        y = _target_array(label, labeled[label], target)
        effective = float(w.sum())
        if year_balance:
            if target != "binary":
                raise DatasetValidationError(
                    "year_balance needs a binary label: a continuous "
                    "target has no positive share to equalize"
                )
            years = pd.to_datetime(labeled["snapshot_date"]).dt.year.to_numpy()
            w = year_balanced_weights(w, y, years)
        emphasis_share = None
        if emphasis is not None:
            missing = [
                f.column for f in emphasis.region
                if f.column not in labeled.columns
            ]
            if missing:
                raise DatasetValidationError(
                    f"emphasis region columns {missing} are not columns of "
                    "the frame; project them with apply_split(columns=...)"
                )
            inside = filter_mask(labeled, tuple(emphasis.region)).to_numpy()
            emphasis_share = (
                float(w[inside].sum() / w.sum()) if w.sum() > 0 else 0.0
            )
            w = emphasized_weights(w, inside, emphasis.factor)
        return FitData(
            X=feature_matrix(labeled, feature_cols),
            y=y,
            sample_weight=w,
            effective_size=effective,
            emphasis_share=emphasis_share,
        )

    def observable_fit_rows(
        self, frame: pd.DataFrame, horizon_years: int
    ) -> tuple[pd.DataFrame, np.ndarray]:
        """Rows whose horizon-H label window is observable
        (`delisted_in_window_{H}y` not NULL — the marker
        `_validate_test_rows` uses), with their mandatory weights.

        This is the row set `fit_data` keeps for any H-horizon label,
        without naming a label: for targets derived from `key_meta`
        rather than the label matrix (the registered era probe predicts
        `year(snapshot_date)`). The weight guardrail is the same one.
        """
        marker = f"delisted_in_window_{horizon_years}y"
        if marker not in self.columns("labels"):
            raise DatasetValidationError(
                f"{marker!r} is not in the manifest labels group; cannot "
                f"determine label observability for horizon {horizon_years}"
            )
        rows = frame[frame[marker].notna()]
        return rows, self._weights_for(rows, horizon_years)

    def _weights_for(self, rows: pd.DataFrame, horizon_years: int) -> np.ndarray:
        """The horizon's `sample_weight_{H}y` for rows that must all carry
        one (label-observable rows); a NULL anywhere is refused."""
        weight_col = self.sample_weight_column(horizon_years)
        w = rows[weight_col]
        if w.isna().any():
            raise MissingSampleWeightError(
                f"{int(w.isna().sum())} labeled rows have NULL {weight_col}; "
                "upstream guarantees weights exactly where the label is "
                "observable — refusing to fit"
            )
        # a copy, never a view: a view keeps the whole block of the frame
        # it was cut from alive for as long as anything holds the weights,
        # and a fitted scikit-learn forest holds them (`_sample_weight`).
        # With fold models kept for the bundle that was one training
        # frame, about 1 GB, retained per fold: 18 GB over 16 folds.
        return np.array(w.to_numpy(dtype=float), dtype=float, copy=True)
