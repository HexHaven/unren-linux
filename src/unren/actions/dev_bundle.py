"""`unren dev` command: apply the in-game developer tooling bundle in one step.

Bundle (all idempotent additive `.rpy` patches, no extract/decompile):
console, devmode, skipall, rollback, quicksave. `skipall` is the only skip
variant shipped: it is a strict superset of `skip` (same settings plus
`_preferences.transitions = 0`), so applying both would be redundant.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from unren.actions import enable_console, enable_devmode, game_patches
from unren.actions.run_all import AllReport, StageResult
from unren.core.errors import UnrenError
from unren.detection.game import GameContext

# Single source of truth for the bundle contents and order.
DEV_STAGES: tuple[tuple[str, Callable[..., Any]], ...] = (
    ("console_enable", enable_console.enable),
    ("devmode_enable", enable_devmode.enable),
    ("skipall_enable", game_patches.enable_skip_all),
    ("rollback_enable", game_patches.enable_rollback),
    ("quicksave_enable", game_patches.enable_quicksave),
)


def run_dev(*, ctx: GameContext, dry_run: bool = False) -> AllReport:
    report = AllReport(game_root=str(ctx.root), dry_run=dry_run)
    if ctx.game_dir is None:
        for stage, _ in DEV_STAGES:
            report.stages.append(
                StageResult(stage=stage, ok=False, skipped=True, reason="No game/ directory found to patch.")
            )
        return report
    for stage, fn in DEV_STAGES:
        try:
            result = fn(game_dir=ctx.game_dir, dry_run=dry_run)
            report.stages.append(StageResult(stage=stage, ok=True, detail=result))
        except UnrenError as exc:
            report.stages.append(StageResult(stage=stage, ok=False, reason=exc.message))
    return report
