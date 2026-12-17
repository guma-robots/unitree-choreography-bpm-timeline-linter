# Unitree 50 Hz Choreography Linter Gates (EN / ZH)

Reference thresholds for `guma-robots/unitree-choreography-bpm-timeline-linter` (`v1.0.0`, MIT).

| Gate / 检查项 | Pass / 通过 | Warn / 警告 | Reject / 拦截 |
| :--- | :--- | :--- | :--- |
| Robot Stage Policy | `g1-29dof`, `g1-23dof`, `r1-a7` | — | `h2` / `h2-humanoid` (`REJECT` fail-closed) |
| BPM Beat Quantization | `drift <= 15.0 ms` on `50 Hz` ticks | `15 < drift <= 35 ms` or off 20 ms tick | `drift > 35.0 ms` or non-monotonic timestamps |
| Joint Kinematics | `vel <= 6.5–7.0 rad/s` & `acc <= 45–50` | — | Exceeds velocity or acceleration limit |
| Stage Spacing (`>=2` robots) | `spacing >= 1.10–1.20 m` | `0.85 <= spacing < 1.20 m` | `spacing < 0.80–0.85 m` or missing coords |

## Stage Choreography & Fleet Links

- Choreography & Workflow Demos: [Motion Studio](https://www.lllrobots.com/motion-demo/?utm_source=github&utm_medium=pages_doc&utm_campaign=unitree_bpm_linter) · [Robots Studio](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=pages_doc&utm_campaign=unitree_bpm_linter)
- Pre-Owned 48-Pt Inspected Stage Fleet: [JiFuBao (`robotandpet.com`)](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=pages_doc&utm_campaign=unitree_bpm_linter) · `400-110-1606` · WhatsApp `+86 199 0379 9558` · `hello@info.robotandpet.com`
- New Unitree Export Desk: [GUMA Robots (`lllrobots.com`)](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=pages_doc&utm_campaign=unitree_bpm_linter) · `400-160-6010` · `hi@lllrobots.com`
