<!-- JIFUBAO_TOP_DESK:START -->
> **商业舞台多机编舞排练、50 Hz 音乐同步或二手演出机队对接**：
> - **鼓马机器人商演编舞与出口**：[Motion Studio 演示](https://www.lllrobots.com/motion-demo/?utm_source=github&utm_medium=readme_zh_top8&utm_campaign=unitree_bpm_linter) · [Robots Studio 演示](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_zh_top8&utm_campaign=unitree_bpm_linter) · `400-160-6010` · `hi@lllrobots.com`
> - **机复宝 48 项验机二手演出机**：[48 项视频验机标准](https://robotandpet.com/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_zh_top8&utm_campaign=unitree_bpm_linter) · 热线 `400-110-1606` · WhatsApp `+86 199 0379 9558` · `hello@info.robotandpet.com`
<!-- JIFUBAO_TOP_DESK:END -->

# unitree-choreography-bpm-timeline-linter（宇树 50 Hz 商演编舞 BPM 时间轴预检 CLI）

零第三方依赖的 Python 3.10+ 命令行工具，用于在宇树 `G1`（`29-DoF` / `23-DoF`）与 `R1` 多机商演上台前，离线静态检查 `CSV / JSON` 编舞关键帧的 BPM 节拍对齐、50 Hz 帧格、关节角速度与角加速度门限、多机舞台安全站位间距，以及 `H2` 禁止编舞硬拦截。

[English README](README.md) · [中英双语编舞安全矩阵 (GitHub Pages)](https://guma-robots.github.io/unitree-choreography-bpm-timeline-linter/)

## 上台前为什么先跑时间轴静态检查

大型发布会和巡演彩排时间紧，把关键帧脚本导出来先跑一遍规则检查，能提前挡掉四类事故：

1. **`H2` 禁止编舞硬拦截**：明确将 `H2` 设为科研工业展示专用，任何传入 `h2` 配置的编舞时间轴直接拦截，仅放行 `G1` 与 `R1`。
2. **BPM 节拍与 50 Hz 帧漂移**：核对关键帧是否落在 `60 / BPM` 拍点与 `20 ms` 控制周期上（超 `15 ms` 警告，超 `35 ms` 拦截）。
3. **关节角速度与冲击峰值**：算出相邻关键帧各关节的 `rad/s` 与 `rad/s^2`，提前拦住导致电机过流保护的生硬跳变。
4. **多机站位碰撞预警**：检查每台机器人的舞台二维坐标间距，低于 `1.20 m` 提示收窄风险，低于 `0.85 m` 直接拦截。

## 快速上手

```bash
# 1. 运行内置双机 120 BPM 50 Hz 编舞预检演示
PYTHONPATH=src python3 -m unitree_bpm_linter.cli demo --profile g1-29dof --bpm 120

# 2. 检查健康的 G1 23-DoF 双机 JSON 编舞时间轴
PYTHONPATH=src python3 -m unitree_bpm_linter.cli lint --input examples/g1_120bpm_show_healthy.json

# 3. 拦截双机间距过近（< 0.85 m）与拍点漂移超限故障样例
PYTHONPATH=src python3 -m unitree_bpm_linter.cli lint --input examples/multi_robot_collision_reject.json --format json

# 4. 验证 H2 机型传入编舞时间轴直接返回退出码 1 拦截
PYTHONPATH=src python3 -m unitree_bpm_linter.cli lint --input examples/g1_120bpm_show_healthy.json --profile h2-humanoid
```

## 机型与安全门限表

| 机型配置 | 自由度 | 角速度 / 角加速度上限 | 拍点漂移（警告 / 拦截） | 多机站位间距（警告 / 拦截） |
| :--- | :--- | :--- | :--- | :--- |
| `g1-29dof` | `29` | `6.5 rad/s` / `45 rad/s^2` | `15 ms` / `35 ms` | `1.20 m` / `0.85 m` |
| `g1-23dof` | `23` | `6.5 rad/s` / `45 rad/s^2` | `15 ms` / `35 ms` | `1.20 m` / `0.85 m` |
| `r1-a7` | `26` | `7.0 rad/s` / `50 rad/s^2` | `15 ms` / `35 ms` | `1.10 m` / `0.80 m` |
| `h2-humanoid` | — | 硬拦截（`REJECT`） | 禁用于商业舞台舞蹈 | 请改用 `G1` 或 `R1` |

## 运行单元测试

```bash
PYTHONPATH=src python3 -B -m unittest discover -s tests -v
```

全部 12 项单元测试仅使用 Python 标准库，不含任何 `Motion Studio`、`Robots Studio` 或 `DAQ Center` 专有内部源码。开源协议为 MIT。
