# GitHub Actions 已停用

本项目的唯一主仓是 Gitee，GitHub 只作为 Gitee 仓库镜像管理推送的只读镜像。

原先的两个工作流会直接写 GitHub，与镜像主线冲突，因此已改名为 `*.yml.disabled` 保留备查，GitHub 不会加载它们：

- `snake.yml.disabled`：定时生成贡献蛇并用 `GITHUB_TOKEN` 推送到 GitHub 的 `output` 分支。
- `stats.yml.disabled`：定时生成数据卡并直接提交、推送到 GitHub 的 `main` 分支。

`output` 分支上已生成的蛇动画仍然保留；`assets/stats-*.svg` 的最新快照随主仓提交。后续需要刷新这些展示素材时，应在 Gitee 主仓侧更新并提交到 Gitee，再等待镜像同步到 GitHub；不要在 GitHub 上重新启用会回写仓库的 Actions。
