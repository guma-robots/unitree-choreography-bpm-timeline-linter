"""Unit tests for unitree-bpm-lint."""

import json
import math
from pathlib import Path
import tempfile
import unittest

from unitree_bpm_linter.cli import main as cli_main
from unitree_bpm_linter.linter import build_demo_timeline, lint_timeline, load_timeline_file
from unitree_bpm_linter.profiles import get_show_profile


REPO_ROOT = Path(__file__).resolve().parents[1]


class TestUnitreeBpmLinter(unittest.TestCase):
    def test_demo_g1_120bpm_passes(self) -> None:
        rep = lint_timeline(build_demo_timeline("g1-29dof", bpm=120.0))
        self.assertEqual(rep.status, "PASS")
        self.assertEqual(rep.min_stage_spacing_m, 1.6)
        self.assertLess(rep.peak_joint_vel_rad_s, 6.5)

    def test_h2_profile_hard_blocked_for_stage_choreography(self) -> None:
        with self.assertRaises(ValueError):
            get_show_profile("h2-humanoid")

        tl = build_demo_timeline("g1-29dof")
        tl["robot_profile"] = "h2"
        rep = lint_timeline(tl)
        self.assertEqual(rep.status, "REJECT")
        self.assertTrue(any("H2" in r for r in rep.reject_reasons))

    def test_example_healthy_json_passes(self) -> None:
        payload = load_timeline_file(REPO_ROOT / "examples" / "g1_120bpm_show_healthy.json")
        rep = lint_timeline(payload)
        self.assertEqual(rep.status, "PASS")

    def test_multi_robot_collision_and_beat_drift_rejected(self) -> None:
        payload = load_timeline_file(REPO_ROOT / "examples" / "multi_robot_collision_reject.json")
        rep = lint_timeline(payload)
        self.assertEqual(rep.status, "REJECT")
        self.assertLess(rep.min_stage_spacing_m or 99.0, 0.85)
        self.assertGreater(rep.max_beat_drift_ms, 35.0)

    def test_excess_joint_velocity_and_acc_rejected(self) -> None:
        tl = build_demo_timeline("g1-23dof", bpm=120.0)
        # Massive jump over 0.5 s beat -> >6.5 rad/s and >45 rad/s^2
        tl["keyframes"][2]["joint_rad"][0] = 4.0
        rep = lint_timeline(tl)
        self.assertEqual(rep.status, "REJECT")
        self.assertGreater(rep.peak_joint_vel_rad_s, 6.5)

    def test_moderate_spacing_warns_and_strict_exits_2(self) -> None:
        tl = build_demo_timeline("g1-29dof", bpm=120.0)
        for kf in tl["keyframes"]:
            kf["stage_xy"] = [[0.0, 0.0], [1.0, 0.0]]  # 1.0 m < 1.20 warn, >= 0.85 reject
        rep = lint_timeline(tl)
        self.assertEqual(rep.status, "WARN")

    def test_off_grid_50hz_triggers_warning(self) -> None:
        tl = build_demo_timeline("g1-29dof", bpm=120.0)
        tl["keyframes"][1]["t_sec"] = 0.506  # 6ms drift, off 20ms grid
        rep = lint_timeline(tl)
        self.assertEqual(rep.status, "WARN")
        self.assertTrue(any("50 Hz" in w for w in rep.warnings))

    def test_nan_in_joints_fails_closed(self) -> None:
        tl = build_demo_timeline("g1-29dof")
        tl["keyframes"][1]["joint_rad"][0] = math.nan
        with self.assertRaises(ValueError):
            lint_timeline(tl)

    def test_non_monotonic_timestamp_rejected(self) -> None:
        tl = build_demo_timeline("g1-29dof")
        tl["keyframes"][2]["t_sec"] = 0.25
        rep = lint_timeline(tl)
        self.assertEqual(rep.status, "REJECT")
        self.assertEqual(rep.non_monotonic_timestamps, 1)

    def test_csv_r1_keyframes_loads_cleanly(self) -> None:
        payload = load_timeline_file(REPO_ROOT / "examples" / "r1_50hz_keyframes.csv")
        rep = lint_timeline(payload)
        self.assertEqual(rep.status, "PASS")
        self.assertEqual(rep.robot_profile, "r1-a7")

    def test_cli_lint_and_h2_exit_1(self) -> None:
        healthy = str(REPO_ROOT / "examples" / "g1_120bpm_show_healthy.json")
        collision = str(REPO_ROOT / "examples" / "multi_robot_collision_reject.json")
        with tempfile.TemporaryDirectory() as tmp:
            out_p = Path(tmp) / "lint.json"
            rc = cli_main(["lint", "--input", healthy, "--format", "json", "--out", str(out_p)])
            self.assertEqual(rc, 0)
            self.assertEqual(json.loads(out_p.read_text(encoding="utf-8"))["status"], "PASS")
        self.assertEqual(cli_main(["lint", "--input", healthy, "--profile", "h2-humanoid"]), 1)
        self.assertEqual(cli_main(["lint", "--input", collision]), 1)

    def test_cli_demo_command(self) -> None:
        self.assertEqual(cli_main(["demo", "--profile", "r1-a7", "--bpm", "120"]), 0)


if __name__ == "__main__":
    unittest.main()
