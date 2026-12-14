# prguard

**零依赖的开源项目 PR 风险分析与发版就绪检查工具。**

[English README](./README.md)

`prguard` 专为开源项目维护者设计，用于在 PR 评审和发版前自动完成“第一道防线”检查：分析 `git diff` 的影响面与风险信号（敏感路径变更、潜在密钥泄露、缺少配套测试、超大 PR），并对仓库的开源规范完整度进行体检。支持输出终端报告、供自动化/AI Agent 消费的 JSON，以及可直接用于 GitHub PR 评论的 Markdown。

## 核心特性

- **零第三方运行时依赖**：仅使用 Python 3.10+ 标准库，CI 环境下秒级启动。
- **PR Diff 风险评分（`prguard analyze`）**：
  - 识别新增代码中的疑似密钥与凭据（AWS Key、GitHub Token、OpenAI Key、私钥头等）。
  - 标记高敏感路径变更（`.github/workflows/`、`Dockerfile`、`pyproject.toml`、`package.json`、鉴权/安全相关文件）。
  - 检查是否修改了源码但未同步更新测试文件。
  - 识别改动文件过多或行数过大的高审查负担 PR。
- **开源规范与发版体检（`prguard audit`）**：
  - 自动核查 `LICENSE`、`README.md`、`CONTRIBUTING.md`、`SECURITY.md`、`CHANGELOG.md`、CI 工作流及测试目录。
- **CI 与自动化友好**：支持 `--format text|json|markdown`，提供 `--fail-on` 与 `--strict` 退出码控制。

## 快速开始

```bash
pip install -e .
```

### 分析 PR Diff

```bash
# 分析 diff 文件并输出 Markdown 报告
prguard analyze --diff-file pr.diff --format markdown

# 直接对比 git 分支并在高风险时返回非零退出码
prguard analyze --git-range origin/main...HEAD --fail-on high

# 通过管道输入
git diff main...HEAD | prguard analyze --stdin --format json
```

### 开源仓库健康检查

```bash
prguard audit .
prguard audit . --strict --format markdown
```

## 参与贡献

欢迎提交 Issue 和 Pull Request！提交前请先阅读 [CONTRIBUTING.md](./CONTRIBUTING.md)。

## 开源协议

基于 MIT 协议发布，详情见 [LICENSE](./LICENSE)。
