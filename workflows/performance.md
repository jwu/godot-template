# 性能诊断与优化

诊断热点或验证优化时，按此流程用相同口径测量基线和候选。

1. **建立基线**。明确指标、负载和退出条件。派 `worker` 按[性能测量](../specs/coding.md#性能测量)重复测量并记录基线。
2. **定位热点**。派 `worker` 用 Godot Profiler、Monitors、Playtest 计数或已有追踪定位热点，按需派 `scout` 对应到系统和调用。只做诊断时，交付热点、证据和复跑方法。
3. **验证优化**。按[交付开工](../.agents/skills/lead/SKILL.md#交付开工)核对，再派 `coder` 每次实现并验证一项假设对应的改动。派 `worker` 按[性能测量](../specs/coding.md#性能测量)复测并验证功能，派 `reviewer` 审查留下的改动。
4. **交付结果**。按[交付与进度](../specs/reporting.md#交付与进度)汇报前后样本、测量限制和剩余开销。检查和评审通过后按任务授权转[研发 PR](pull-request.md)或[本地交付](../specs/pr.md#本地交付)。
