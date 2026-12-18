<!-- JIFUBAO_TOP_DESK:START -->
> **Overseas New Unitree / Event Rental (EXW-DDP, custom quote · `400-160-6010`)**: [**Wholesale Quote**](https://www.lllrobots.com/en/wholesale-quote.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-choreography-bpm-timeline-linter) | [**Event Rental**](https://www.lllrobots.com/en/services/robot-rental.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-choreography-bpm-timeline-linter) *(H1-2/H2/H2-X for research & static display only; stage choreography uses G1/R1)*
> **48-Pt Inspected Used Unitree Export (`400-110-1606`)**: [**JiFuBao (`robotandpet.com`)**](https://robotandpet.com/guides/brand-unitree.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-choreography-bpm-timeline-linter) — live Shanghai bench-test video & battery health logs
> **Custom Enterprise Dev & Shanghai Tech Tour**: [**G1/R1 Choreography & Motion Studio Dev**](https://www.lllrobots.com/motion-studio.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-choreography-bpm-timeline-linter) | [**Book Shanghai Showroom / Overseas Tech Tour**](https://www.lllrobots.com/en/shanghai-showroom.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-choreography-bpm-timeline-linter)
<!-- JIFUBAO_TOP_DESK:END -->

<!-- R49_2026_VISUAL_HERO:START -->
<div align="center">
  <table>
    <tr>
      <td width="50%" align="center"><img src="https://www.lllrobots.com/assets/media/real_20261218_fleet_choreography_sync.webp" alt="Unitree G1 synchronized stage choreography 2026"><br><sub><strong>2026 Real Hardware Field Clip</strong> · <a href="https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-choreography-bpm-timeline-linter">Robots Studio Sandbox</a></sub></td>
      <td width="50%" align="center"><img src="https://www.lllrobots.com/assets/media/real_20261218_yuyuan_taichi_g1.webp" alt="Unitree G1 dynamic stage motion verification 2026"><br><sub><strong>Export, Duty &amp; 48-Pt Used Guides</strong> · <a href="https://robotandpet.com/en/guides/eu-ce-vat-ddp-robot-import.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-choreography-bpm-timeline-linter">EU CE/DDP Guide</a> · <a href="https://robotandpet.com/guides/faq.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-choreography-bpm-timeline-linter">中文 FAQ</a></sub></td>
    </tr>
  </table>
  <p><strong>30-Second Quickstart:</strong> <code>git clone https://github.com/guma-robots/unitree-choreography-bpm-timeline-linter.git &amp;&amp; cd unitree-choreography-bpm-timeline-linter &amp;&amp; PYTHONPATH=src python3 -m unittest discover -s tests</code></p>
  <p><a href="https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-choreography-bpm-timeline-linter"><strong>DAQ Center (No Login)</strong></a> · <a href="https://www.lllrobots.com/motion-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-choreography-bpm-timeline-linter"><strong>Motion Studio Demo</strong></a> · <a href="https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-choreography-bpm-timeline-linter"><strong>GUMA Fleet Quote</strong></a> · <a href="https://robotandpet.com/en/guides/brand-unitree.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-choreography-bpm-timeline-linter"><strong>JiFuBao Unitree 48-Pt Guide</strong></a></p>
</div>
<!-- R49_2026_VISUAL_HERO:END -->

# unitree-choreography-bpm-timeline-linter

Zero-dependency Python 3.10+ CLI that statically lints exported `CSV` and `JSON` `50 Hz` choreography timelines for `Unitree G1` (`29-DoF` / `23-DoF`) and `Unitree R1` before live stage rehearsals: BPM beat quantization, `50 Hz` tick snapping, joint angular velocity and acceleration limits, multi-robot stage spacing, and hard H2 stage-dance blocking.

[中文文档](README_zh.md) · [Bilingual Linter Matrix (GitHub Pages)](https://guma-robots.github.io/unitree-choreography-bpm-timeline-linter/) · [Release v1.0.0](https://github.com/guma-robots/unitree-choreography-bpm-timeline-linter/releases/tag/v1.0.0)

## Why Event Teams Lint Choreography Files Offline

Stage rehearsals leave zero margin for slipped beat cues or arm swings that clip neighboring robots:

1. **H2 stage safety block**: `Unitree H2` is excluded from stage choreography shows (`REJECT` fail-closed); assign `G1` or `R1` fleets instead.
2. **BPM beat drift & `50 Hz` grid**: flags keyframe timestamps drifting `> 15 ms` (warn) or `> 35 ms` (reject) off the `60 / BPM` beat grid or off `20 ms` control frames.
3. **Joint velocity & acceleration spikes**: catches sharp keyframe steps exceeding `6.5–7.0 rad/s` or `45–50 rad/s^2`.
4. **Multi-robot formation clearance**: checks pairwise `stage_xy` stage floor distances (`< 1.20 m` warn, `< 0.85 m` collision reject).

## Quick Start

```bash
# 1. Built-in 2-robot 120 BPM 50 Hz lint demo
PYTHONPATH=src python3 -m unitree_bpm_linter.cli demo --profile g1-29dof --bpm 120

# 2. Lint a healthy G1 23-DoF duo timeline JSON
PYTHONPATH=src python3 -m unitree_bpm_linter.cli lint --input examples/g1_120bpm_show_healthy.json

# 3. Catch multi-robot collision (< 0.85 m) & beat drift (> 35 ms)
PYTHONPATH=src python3 -m unitree_bpm_linter.cli lint --input examples/multi_robot_collision_reject.json --format json

# 4. Enforce H2 stage-dance block (returns exit code 1)
PYTHONPATH=src python3 -m unitree_bpm_linter.cli lint --input examples/g1_120bpm_show_healthy.json --profile h2-humanoid
```

## Stage Safety Thresholds

| Profile | DoF | Max Vel / Acc | Beat Drift (Warn / Reject) | Stage Spacing (Warn / Reject) |
| :--- | :--- | :--- | :--- | :--- |
| `g1-29dof` | `29` | `6.5 rad/s` / `45 rad/s^2` | `15 ms` / `35 ms` | `1.20 m` / `0.85 m` |
| `g1-23dof` | `23` | `6.5 rad/s` / `45 rad/s^2` | `15 ms` / `35 ms` | `1.20 m` / `0.85 m` |
| `r1-a7` | `26` | `7.0 rad/s` / `50 rad/s^2` | `15 ms` / `35 ms` | `1.10 m` / `0.80 m` |
| `h2-humanoid` | — | Blocked (`REJECT`) | Not approved for stage dance | Assign `G1` or `R1` |

## Running Unit Tests

```bash
PYTHONPATH=src python3 -B -m unittest discover -s tests -v
```

All 12 unit tests rely on Python's standard library only (`0` third-party packages). No proprietary retargeting, inverse-kinematics, or `Motion Studio` / `Robots Studio` / `DAQ Center` internal source code is included.

## Related Open-Source Tools

- Show & rental fleet ROI CLI: [guma-robots/unitree-robot-show-roi-calculator](https://github.com/guma-robots/unitree-robot-show-roi-calculator)
- Joint torque & thermal budget CLI: [guma-robots/unitree-joint-torque-thermal-budget-sim](https://github.com/guma-robots/unitree-joint-torque-thermal-budget-sim)
- Curated Unitree index: [guma-robots/awesome-unitree-robotics](https://github.com/guma-robots/awesome-unitree-robotics)

## License

MIT — see [LICENSE](LICENSE).
