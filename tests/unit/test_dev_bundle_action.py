"""Unit tests for unren.actions.dev_bundle (`unren dev`)."""

from __future__ import annotations

from pathlib import Path

from unren.actions import dev_bundle
from unren.core.context import GameContext, PythonRuntime, RenPyVersionInfo
from unren.detection.renpy import RenPyGeneration

EXPECTED_FILES = {
    "unren-console.rpy",
    "unren-debug.rpy",
    "unren-skipall.rpy",
    "unren-rollback.rpy",
    "unren-quicksave.rpy",
}


def _ctx(root: Path, game_dir: Path | None) -> GameContext:
    return GameContext(
        root=root,
        game_dir=game_dir,
        renpy_dir=None,
        runtime=PythonRuntime(executable=None, version=None, source="unknown"),
        renpy_version=RenPyVersionInfo(generation=RenPyGeneration.CURRENT, major=None, method=None),
        archives=[],
    )


def test_dev_writes_bundle_only_and_is_idempotent(tmp_path: Path) -> None:
    game_dir = tmp_path / "game"
    game_dir.mkdir()
    ctx = _ctx(tmp_path, game_dir)

    first = dev_bundle.run_dev(ctx=ctx)
    assert first.total_failed == 0
    assert {p.name for p in game_dir.iterdir()} == EXPECTED_FILES
    # No redundant plain-skip, quickmenu or nosync patches.
    assert not (game_dir / "unren-skip.rpy").exists()

    second = dev_bundle.run_dev(ctx=ctx)
    assert second.total_failed == 0
    assert {p.name for p in game_dir.iterdir()} == EXPECTED_FILES


def test_dev_dry_run_writes_nothing(tmp_path: Path) -> None:
    game_dir = tmp_path / "game"
    game_dir.mkdir()

    report = dev_bundle.run_dev(ctx=_ctx(tmp_path, game_dir), dry_run=True)

    assert report.total_ok == len(dev_bundle.DEV_STAGES)
    assert list(game_dir.iterdir()) == []


def test_dev_without_game_dir_skips_every_stage(tmp_path: Path) -> None:
    report = dev_bundle.run_dev(ctx=_ctx(tmp_path, None))

    assert all(s.skipped for s in report.stages)
    assert len(report.stages) == len(dev_bundle.DEV_STAGES)
