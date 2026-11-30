# 性能

1. 明确指标、负载和退出条件。派 `worker` 记录基线 SHA、场景、机器、Godot 构建和采样设置，重复测量波动。
2. 派 `worker` 用 Godot Profiler、Monitors、Playtest 计数或已有追踪定位热点，按需派 `scout` 对应到系统和调用。只做诊断时，交付热点、证据和复跑方法。
3. 派 `coder` 每次验证一个假设。派 `worker` 按相同负载和方法复测并验证功能，派 `reviewer` 审查留下的改动。汇报前后样本、测量限制和剩余开销。需要 PR 时接 [PR 剧本](pull-request.md)。
