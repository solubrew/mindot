# MindOT — Remediation Plan

> **Status:** Planning Phase | **Last Updated:** 2026-06-30 11:45 EDT | **Branch:** `gamma`

---

## 🚨 CRITICAL FINDINGS (Must Fix Before Commit)

The codebase has **5 critical architectural bugs** that will cause runtime failures. The original TODO was based on incorrect file size assumptions.

---

## Critical Issue #1: Triple-Duplicate `Decision` Class

| Location | Class | Canonical? |
|----------|-------|-----------|
| `mindot/mindot.py` | `Decision` | ✅ **YES — canonical source** |
| `mindot/schema.py` | `Decision` | ❌ Duplicate — must be deleted |
| `mindot/decisions.py` | `Decision` | ❌ Duplicate — must be deleted |

**Impact:** Code importing `Decision` from different paths treats them as **different classes**. `isinstance(result, Decision)` checks **will fail** across module boundaries.

**Action:** Delete `schema.py` and `decisions.py`; update all imports to `from mindot.mindot import Decision`.

---

## Critical Issue #2: `DecisionCriterion` Defined Twice with Different Implementations

| Location | Type | Canonical? |
|----------|------|-----------|
| `mindot/mindot.py` | `@dataclass` | ✅ **YES** |
| `mindot/decisions.py` | `class` with methods | ❌ Duplicate |

**Action:** `bayesian.py` imports `DecisionCriterion` from `mindot.decisions`. Fix to import from `mindot.mindot`.

---

## Critical Issue #3: `Method` ABC Defined Twice

| Location | Canonical? |
|----------|-----------|
| `mindot/mindot.py` | ✅ **YES** |
| `mindot/models.py` | ❌ Duplicate |

**Impact:** `OptionWeigher` in `mcda.py` extends `Method` from `mindot.mindot`. But `MLMethod` in `models.py` extends `Method` from its own local `models.py` import. **These are different classes.**

**Action:** Delete duplicate `Method` and `Model` ABCs from `models.py`; add `from mindot.mindot import Method, Model`.

---

## Critical Issue #4: `rules.py` — `logger` Never Defined (Runtime Crash)

**Current code:**
```python
logma = Logma(__name__)  # ← Created as 'logma'
...
logger.warning(f"...")  # ← References undefined 'logger'
logger.error(f"...")      # ← NameError at runtime
```

**Action:** Add `logger = logging.getLogger(__name__)` after the `import logging` line, or replace all `logger.` calls with `logma.`.

---

## Critical Issue #5: `rules.py` — Triple-Duplicate Function Definitions

**6 definitions of 2 functions — only the last 2 survive:**

| Line | Function | Status |
|------|----------|--------|
| ~880 | `check_trigger_ingest()` | ❌ Shadowed |
| ~890 | `check_trigger_search()` | ❌ Shadowed |
| ~900 | `check_trigger_ingest()` | ❌ Shadowed |
| ~910 | `check_trigger_search()` | ❌ Shadowed |
| ~920 | `check_trigger_ingest()` | ✅ ACTIVE |
| ~930 | `check_trigger_search()` | ✅ ACTIVE |

**Action:** Remove the first 4 duplicate definitions (lines ~880-~910).

---

## Critical Issue #6: `engines.py` — Multiple Undefined/Broken References

| Issue | Detail | Severity |
|-------|--------|----------|
| `PANDAS_TA_AVAILABLE` | Referenced in `MetrologicModel.calculate_indicators()` but **never defined** | 🔴 CRASH |
| `MLMethod` | Referenced in `AdvancedDecisionMethod.__init__` — looks like it should be imported from `models.py`, but `models.py`'s `MLMethod` extends the wrong `Method` | 🔴 CONFLICT |
| `StatisticalAnalyzer` | Referenced in `AdvancedDecisionMethod.__init__` but **doesn't exist anywhere** | 🔴 CRASH |
| `DecisionEngine.__init__` | Doesn't initialize `self.methods`, `self._last_context`, `self._on_reevaluation_callbacks` | 🟡 BROKEN |
| `DecisionRouterEngine.__init__` | Calls `self.config.override(...)` but `self.config` is never set (parent `__init__` not called) | 🔴 CRASH |
| `MetrologicMethod` | Extends `Method` from `models.py` — **different class** from `mindot.mindot.Method` | 🔴 CONFLICT |

---

## High Priority: Broken Test Suite

**Every test file imports non-existent modules:**

| Test File | Broken Import | Fix |
|-----------|---------------|-----|
| `test_core.py` | `from mindot.core import analyze, decompose` | ❌ No `core.py` — remove or rewrite |
| `test_core.py` | `from mindot_cli import main` | ❌ No `mindot_cli` — remove |
| `test_decomposition.py` | `from src.mindot import decompose` | ❌ No `src/` package |
| `test_decomposition.py` | `from mindot.logging_config import setup_logging` | ❌ No `logging_config.py` |
| `test_evaluation.py` | `from src.mindot import evaluate` | ❌ No `src/` package |
| `test_logging.py` | `from mindot.decompose import decompose_task` | ❌ No `decompose.py` |

**Impact:** `pytest` will fail on import for every test file.

**Action:** Delete or completely rewrite all 6 test files.

---

## Corrected File Sizes

| File | Lines | Status |
|------|-------|--------|
| `engines.py` | **965** | ❌ LARGEST — keep separate, fix bugs |
| `rules.py` | **960** | ❌ 2nd largest — keep separate, fix bugs |
| `models.py` | **475** | ⚠️ Refactor — remove duplicate ABCs |
| `simulation.py` | **149** | ✅ Keep |
| `mcda.py` | **129** | ✅ Keep |
| `bayesian.py` | **186** | ⚠️ Fix import |
| `learning.py` | **76** | ✅ Keep |
| `schema.py` | **75** | ❌ Delete (duplicate) |
| `trees.py` | **85** | ✅ Keep |
| `stakeholder.py` | **67** | ✅ Keep |
| `decisions.py` | **114** | ❌ Delete (duplicate) |
| `cli.py` | **168** | ✅ Keep |
| `mindot.py` | **200** | ✅ Canonical source |
| `__init__.py` | **5** | ⚠️ Expand exports |

---

## Recommended Execution Plan

### Phase 1: Critical Bug Fixes (Do First)

| Step | Action | Files |
|------|--------|-------|
| 1.1 | Fix `rules.py` — add `logger` definition | `mindot/rules.py` |
| 1.2 | Fix `rules.py` — remove 4 duplicate function defs | `mindot/rules.py` |
| 1.3 | Fix `engines.py` — define `PANDAS_TA_AVAILABLE`, import `MLMethod`, remove `StatisticalAnalyzer` | `mindot/engines.py` |
| 1.4 | Fix `engines.py` — complete `DecisionEngine.__init__` | `mindot/engines.py` |
| 1.5 | Fix `engines.py` — fix `DecisionRouterEngine.__init__` | `mindot/engines.py` |
| 1.6 | Fix `engines.py` — import `Method` from `mindot.mindot` | `mindot/engines.py` |
| 1.7 | Fix `models.py` — import `Method, Model, Decision` from `mindot.mindot` | `mindot/models.py` |
| 1.8 | Fix `bayesian.py` — import `DecisionCriterion` from `mindot.mindot` | `mindot/bayesian.py` |
| 1.9 | Delete duplicate files `schema.py` and `decisions.py` | `mindot/schema.py`, `mindot/decisions.py` |
| 1.10 | Update all remaining import references | All files |

### Phase 2: Structural Consolidation (Do Second)

| Step | Action | Files |
|------|--------|-------|
| 2.1 | Expand `__init__.py` with proper public API exports | `mindot/__init__.py` |
| 2.2 | Keep small files (`stakeholder.py`, `trees.py`) as-is — they're appropriate sizes | — |
| 2.3 | Rename `engines.py` → `decision_engines.py` for clarity | `mindot/engines.py` |
| 2.4 | Rename `rules.py` → `trigger_rules.py` for clarity | `mindot/rules.py` |

### Phase 3: Test Suite (Do Third)

| Step | Action | Files |
|------|--------|-------|
| 3.1 | Delete all 6 broken test files | `tests/*.py` |
| 3.2 | Write 3 working tests: `test_mindot_core`, `test_decision_methods`, `test_decision_engines` | `tests/` |

### Phase 4: Polish (Do Last)

| Step | Action | Files |
|------|--------|-------|
| 4.1 | Update `__all__` exports in all modules | All `.py` |
| 4.2 | Verify with `python -c "import mindot; print('OK')"` | — |
| 4.3 | Run `pytest` | — |
| 4.4 | Update `TODO.md` to reflect completed state | `TODO.md` |
| 4.5 | Commit and push | — |

---

## Duplicate `OptionWeigher` — Two Definitions

| File | Base Class | Note |
|------|-----------|------|
| `mindot/mcda.py` | `mindot.mindot.Method` | ✅ Correct |
| `mindot/bayesian.py` | `mindot.decisions.DecisionCriterion` | ❌ Wrong base — rename to `BayesianOptionWeigher` |

---

## Import Path Audit (Current Broken State)

```
stakeholder.py  → from .mindot import Method, Decision              ✅ Correct
trees.py         → from .mindot import Method, Decision              ✅ Correct
mcda.py          → from mindot.mindot import Method, Decision        ✅ Correct
bayesian.py      → from mindot.decisions import Decision             ❌ WRONG (decisions.py = duplicate)
bayesian.py      → from mindot.decisions import DecisionCriterion     ❌ WRONG
global rules.py  → from mindot.mindot import Method, Decision        ✅ Correct
engines.py       → from mindot.schema import Decision                ❌ WRONG (schema.py = duplicate)
engines.py       → from mindot.decisions import DecisionCriterion    ❌ WRONG
global models.py → from mindot.schema import Decision                ❌ WRONG
global models.py → from mindot.schema import DecisionCriterion        ❌ WRONG
models.py        → from mindot.mindot import Method                  ❌ No — it's local in models.py
```

---

*Generated: 2026-06-30 11:45 EDT*
*Last Updated: 2026-06-30 11:45 EDT*
