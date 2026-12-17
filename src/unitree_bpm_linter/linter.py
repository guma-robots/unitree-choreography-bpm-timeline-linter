"""Static linter for 50 Hz BPM stage choreography timelines."""

from __future__ import annotations

import csv
from dataclasses import asdict, dataclass, field
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .profiles import H2_BLOCKED_NAMES, StageRobotProfile, get_show_profile


@dataclass
class LintReport:
    show_id: str
    robot_profile: str
    bpm: float
    robot_count: int
    keyframe_count: int
    max_beat_drift_ms: float
    peak_joint_vel_rad_s: float
    peak_joint_acc_rad_s2: float
    min_stage_spacing_m: Optional[float]
    non_monotonic_timestamps: int
    status: str  # PASS | WARN | REJECT
    warnings: List[str] = field(default_factory=list)
    reject_reasons: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_text(self) -> str:
        spacing = f"{self.min_stage_spacing_m:.3f} m" if self.min_stage_spacing_m is not None else "n/a (solo)"
        lines = [
            f"Unitree 50 Hz Choreography Timeline Lint [{self.status}]",
            f"  Show / Profile   : {self.show_id} | {self.robot_profile} | BPM={self.bpm:.1f} | robots={self.robot_count} | keyframes={self.keyframe_count}",
            f"  Beat / Spacing   : max beat drift={self.max_beat_drift_ms:.2f} ms | min stage spacing={spacing}",
            f"  Joint Kinematics : peak vel={self.peak_joint_vel_rad_s:.2f} rad/s | peak acc={self.peak_joint_acc_rad_s2:.2f} rad/s^2 | non_mono={self.non_monotonic_timestamps}",
        ]
        for w in self.warnings:
            lines.append(f"  [WARN]   {w}")
        for r in self.reject_reasons:
            lines.append(f"  [REJECT] {r}")
        return "\n".join(lines)


def _check_finite_vec(vec: List[float], label: str) -> None:
    if any(not math.isfinite(float(v)) for v in vec):
        raise ValueError(f"Non-finite NaN/Inf value in {label} (fail-closed).")


def load_timeline_file(path: str | Path) -> Dict[str, Any]:
    """Load choreography timeline JSON or CSV into a canonical dict."""
    p = Path(path)
    if p.suffix.lower() == ".json":
        return json.loads(p.read_text(encoding="utf-8"))

    rows = [l for l in p.read_text(encoding="utf-8").splitlines() if l.strip() and not l.strip().startswith("#")]
    if not rows:
        raise ValueError(f"CSV file '{p.name}' has no keyframes.")
    reader = csv.DictReader(rows)
    keyframes: List[Dict[str, Any]] = []
    for row in reader:
        j_cols = [k for k in (reader.fieldnames or []) if k.startswith("j")]
        joints = [float(row[c]) for c in j_cols]
        kf: Dict[str, Any] = {"t_sec": float(row["t_sec"]), "joint_rad": joints}
        if "x_m" in row and "y_m" in row and row["x_m"].strip() and row["y_m"].strip():
            kf["stage_xy"] = [[float(row["x_m"]), float(row["y_m"])]]
        keyframes.append(kf)

    return {
        "show_id": p.stem,
        "robot_profile": "r1-a7",
        "bpm": 120.0,
        "robot_count": 1,
        "keyframes": keyframes,
    }


def lint_timeline(payload: Dict[str, Any], profile_override: Optional[str] = None, bpm_override: Optional[float] = None) -> LintReport:
    """Validate BPM beat alignment, joint velocity/acceleration, formation spacing, and H2 block."""
    show_id = str(payload.get("show_id") or "show_timeline")
    raw_profile = str(profile_override or payload.get("robot_profile") or "g1-29dof")
    bpm = float(bpm_override if bpm_override is not None else payload.get("bpm", 120.0))
    robot_count = int(payload.get("robot_count", 1))
    keyframes = payload.get("keyframes") or []

    if raw_profile.strip().lower() in H2_BLOCKED_NAMES:
        return LintReport(
            show_id=show_id,
            robot_profile=raw_profile.strip().lower(),
            bpm=round(bpm, 2),
            robot_count=robot_count,
            keyframe_count=len(keyframes),
            max_beat_drift_ms=0.0,
            peak_joint_vel_rad_s=0.0,
            peak_joint_acc_rad_s2=0.0,
            min_stage_spacing_m=None,
            non_monotonic_timestamps=0,
            status="REJECT",
            reject_reasons=[
                "H2 stage choreography policy block: Unitree H2 is strictly excluded from stage dance timelines; assign G1 or R1 instead."
            ],
        )

    prof: StageRobotProfile = get_show_profile(raw_profile)
    if not math.isfinite(bpm) or bpm < 40.0 or bpm > 240.0:
        raise ValueError(f"bpm must be finite in 40..240 (got {bpm}).")
    if len(keyframes) < 2:
        raise ValueError("Timeline must contain at least 2 keyframes.")
    if robot_count < 1:
        raise ValueError("robot_count must be >= 1.")

    beat_period_s = 60.0 / bpm
    frame_dt = 1.0 / prof.nominal_hz

    warnings: List[str] = []
    rejects: List[str] = []

    times: List[float] = []
    poses: List[List[float]] = []
    max_beat_drift_ms = 0.0
    non_mono = 0
    min_spacing: Optional[float] = None
    off_grid_50hz = 0

    for idx, kf in enumerate(keyframes):
        t = float(kf["t_sec"])
        if not math.isfinite(t) or t < 0.0:
            raise ValueError(f"Keyframe {idx} has invalid t_sec={t}.")
        if times and t <= times[-1]:
            non_mono += 1
        times.append(t)

        # Beat quantization drift (ms from nearest half-beat / beat step)
        nearest_beat = round(t / beat_period_s) * beat_period_s
        beat_drift_ms = abs(t - nearest_beat) * 1000.0
        if beat_drift_ms > max_beat_drift_ms:
            max_beat_drift_ms = beat_drift_ms

        # Check 50 Hz frame grid alignment (0.02 s ticks)
        grid_err_ms = abs(t - round(t / frame_dt) * frame_dt) * 1000.0
        if grid_err_ms > 2.5:
            off_grid_50hz += 1

        j_vec = [float(x) for x in kf["joint_rad"]]
        _check_finite_vec(j_vec, f"keyframe[{idx}].joint_rad")
        if len(j_vec) != prof.dof:
            raise ValueError(f"Keyframe {idx} has {len(j_vec)} joints, expected {prof.dof} for {prof.name}.")
        poses.append(j_vec)

        stage_xy = kf.get("stage_xy") or []
        if robot_count >= 2:
            if len(stage_xy) != robot_count:
                rejects.append(f"Keyframe {idx} defines {len(stage_xy)} stage_xy coordinates for robot_count={robot_count}.")
            else:
                coords: List[Tuple[float, float]] = []
                for pos in stage_xy:
                    _check_finite_vec(pos, f"keyframe[{idx}].stage_xy")
                    coords.append((float(pos[0]), float(pos[1])))
                for a in range(len(coords)):
                    for b in range(a + 1, len(coords)):
                        d = math.hypot(coords[a][0] - coords[b][0], coords[a][1] - coords[b][1])
                        if min_spacing is None or d < min_spacing:
                            min_spacing = d

    if non_mono > 0:
        rejects.append(f"Found {non_mono} non-monotonic keyframe timestamp(s).")

    if off_grid_50hz > 0:
        warnings.append(f"{off_grid_50hz} keyframe(s) are not snapped to 50 Hz (20 ms) frame ticks.")

    if max_beat_drift_ms > prof.reject_beat_drift_ms:
        rejects.append(f"Beat alignment drift {max_beat_drift_ms:.1f} ms > {prof.reject_beat_drift_ms:.1f} ms reject ceiling.")
    elif max_beat_drift_ms > prof.warn_beat_drift_ms:
        warnings.append(f"Beat alignment drift {max_beat_drift_ms:.1f} ms > {prof.warn_beat_drift_ms:.1f} ms target.")

    # Joint angular velocity & acceleration ceilings
    peak_vel = 0.0
    peak_acc = 0.0
    seg_vels: List[Tuple[float, List[float]]] = []
    for i in range(1, len(times)):
        dt = times[i] - times[i - 1]
        if dt <= 0.0:
            continue
        vels = [abs(poses[i][j] - poses[i - 1][j]) / dt for j in range(prof.dof)]
        seg_max = max(vels)
        if seg_max > peak_vel:
            peak_vel = seg_max
        seg_vels.append((dt, [((poses[i][j] - poses[i - 1][j]) / dt) for j in range(prof.dof)]))

    for i in range(1, len(seg_vels)):
        dt_prev, v0 = seg_vels[i - 1]
        dt_curr, v1 = seg_vels[i]
        dt_mid = 0.5 * (dt_prev + dt_curr)
        if dt_mid <= 0.0:
            continue
        acc_max = max(abs(v1[j] - v0[j]) / dt_mid for j in range(prof.dof))
        if acc_max > peak_acc:
            peak_acc = acc_max

    if peak_vel > prof.max_joint_vel_rad_s:
        rejects.append(f"Peak joint angular velocity {peak_vel:.2f} rad/s > {prof.max_joint_vel_rad_s:.1f} rad/s limit.")
    if peak_acc > prof.max_joint_acc_rad_s2:
        rejects.append(f"Peak joint angular acceleration {peak_acc:.2f} rad/s^2 > {prof.max_joint_acc_rad_s2:.1f} rad/s^2 limit.")

    if min_spacing is not None:
        if min_spacing < prof.reject_spacing_m:
            rejects.append(
                f"Multi-robot stage clearance {min_spacing:.2f} m < {prof.reject_spacing_m:.2f} m hard collision margin."
            )
        elif min_spacing < prof.warn_spacing_m:
            warnings.append(
                f"Multi-robot stage clearance {min_spacing:.2f} m < {prof.warn_spacing_m:.2f} m comfort margin."
            )

    status = "REJECT" if rejects else ("WARN" if warnings else "PASS")
    return LintReport(
        show_id=show_id,
        robot_profile=prof.name,
        bpm=round(bpm, 2),
        robot_count=robot_count,
        keyframe_count=len(keyframes),
        max_beat_drift_ms=round(max_beat_drift_ms, 2),
        peak_joint_vel_rad_s=round(peak_vel, 3),
        peak_joint_acc_rad_s2=round(peak_acc, 3),
        min_stage_spacing_m=round(min_spacing, 3) if min_spacing is not None else None,
        non_monotonic_timestamps=non_mono,
        status=status,
        warnings=warnings,
        reject_reasons=rejects,
    )


def build_demo_timeline(profile_name: str = "g1-29dof", bpm: float = 120.0) -> Dict[str, Any]:
    """Generate a healthy 2-robot 120 BPM 50 Hz choreography timeline."""
    prof = get_show_profile(profile_name)
    beat = 60.0 / bpm
    kfs: List[Dict[str, Any]] = []
    for k in range(5):
        t = round(k * beat, 4)
        joints = [round(0.25 * math.sin(k * 0.8 + (j * 0.05)), 4) for j in range(prof.dof)]
        kfs.append({"t_sec": t, "joint_rad": joints, "stage_xy": [[0.0, 0.0], [1.6, 0.0]]})
    return {
        "show_id": f"demo_{prof.name}_{int(bpm)}bpm",
        "robot_profile": prof.name,
        "bpm": bpm,
        "robot_count": 2,
        "keyframes": kfs,
    }
