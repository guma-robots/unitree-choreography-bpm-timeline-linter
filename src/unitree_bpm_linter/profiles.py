"""Stage choreography safety profiles and H2 hard-block policy."""

from dataclasses import dataclass
from typing import Dict


H2_BLOCKED_NAMES = {"h2", "h2-humanoid", "unitree-h2"}


@dataclass(frozen=True)
class StageRobotProfile:
    name: str
    dof: int
    nominal_hz: float
    max_joint_vel_rad_s: float
    max_joint_acc_rad_s2: float
    warn_spacing_m: float
    reject_spacing_m: float
    warn_beat_drift_ms: float
    reject_beat_drift_ms: float
    notes: str


SHOW_PROFILES: Dict[str, StageRobotProfile] = {
    "g1-29dof": StageRobotProfile(
        name="g1-29dof",
        dof=29,
        nominal_hz=50.0,
        max_joint_vel_rad_s=6.5,
        max_joint_acc_rad_s2=45.0,
        warn_spacing_m=1.20,
        reject_spacing_m=0.85,
        warn_beat_drift_ms=15.0,
        reject_beat_drift_ms=35.0,
        notes="Unitree G1 29-DoF approved for 50 Hz multi-robot stage choreography.",
    ),
    "g1-23dof": StageRobotProfile(
        name="g1-23dof",
        dof=23,
        nominal_hz=50.0,
        max_joint_vel_rad_s=6.5,
        max_joint_acc_rad_s2=45.0,
        warn_spacing_m=1.20,
        reject_spacing_m=0.85,
        warn_beat_drift_ms=15.0,
        reject_beat_drift_ms=35.0,
        notes="Unitree G1 23-DoF stage choreography profile.",
    ),
    "r1-a7": StageRobotProfile(
        name="r1-a7",
        dof=26,
        nominal_hz=50.0,
        max_joint_vel_rad_s=7.0,
        max_joint_acc_rad_s2=50.0,
        warn_spacing_m=1.10,
        reject_spacing_m=0.80,
        warn_beat_drift_ms=15.0,
        reject_beat_drift_ms=35.0,
        notes="Unitree R1 compact stage choreography profile (50 Hz timeline).",
    ),
}


def get_show_profile(name: str) -> StageRobotProfile:
    key = name.strip().lower()
    if key in H2_BLOCKED_NAMES:
        raise ValueError(
            f"Profile '{name}' is blocked for stage choreography: H2 is restricted to industrial/research demos, never stage dance shows."
        )
    if key not in SHOW_PROFILES:
        valid = ", ".join(sorted(SHOW_PROFILES.keys()))
        raise ValueError(f"Unknown stage profile '{name}'. Choose from: {valid}")
    return SHOW_PROFILES[key]
