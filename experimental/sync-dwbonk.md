# 同步 DWBonk 的通用设计

适用于从本机 `~/dev/hardpixel-games/dwbonk-godot/` 的 `main` 审核可复用的工程设计。信任本项目的 Pi 会话可用 `/sync-dwbonk`，已打开的会话可用 `/reload` 加载[提示词](../.pi/prompts/sync-dwbonk.md)。

1. **固定审核范围**。运行 `bash scripts/sync-dwbonk.sh sync` 与 `bash scripts/sync-dwbonk.sh pending`。脚本读取源仓本地已提交的 `main`，将快照写入 `refs/dwbonk/main`。核对 GitHub 最新提交时运行 `bash scripts/sync-dwbonk.sh sync --remote`，再用 `pending` 固定审核范围。
2. **按骨架边界适配**。审查基线至目标的变化。迁移通用工程设计，保留源仓的玩法、资产和发版配置在其原仓。
3. **验证并记录目标**。按[检查与单测](../workflows/checks.md)验证改动。裁定完范围内的变化后，将固定 SHA 写入[审核记录](../scripts/dwbonk-reviewed.txt)。
