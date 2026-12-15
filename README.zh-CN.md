# Codex项目安全清理助手 · Codex Project Cleanup Skill

[English](README.md) · 简体中文

一个用于分析项目磁盘占用、安全清理缓存的 Codex Skill。默认只读，使用简体中文输出。它先核实文件由谁生成、能否恢复、占用多少空间，再请你确认清单。例如，`build` 里可能同时有编译中间文件和唯一的签名发布包。

## 主要功能

- 结合项目边界、依赖管理器、构建配置、Git 改动和运行任务判断文件归属，单列项目专属外部缓存。
- 统计源码和资源、依赖、编译与测试缓存、历史构建、临时文件和日志。计量脚本在单次扫描中对硬链接去重，跳过符号链接目标。
- 保护源代码、设计资源、文档、配置和锁文件、密钥、数据库、用户数据、Git 历史、发布归档、共享缓存、SDK 和用途不明的文件。

技术栈指南涵盖 iOS、Swift、SwiftUI、macOS、Xcode、Flutter、Dart、Node.js、TypeScript、React、Vue、Next.js、Web/PWA、微信小程序、Figma 插件、浏览器扩展、Python、Rust、Electron 和 Tauri。实际判断取决于项目清单和构建证据。[技术栈指南](skills/project-cleanup/references/stacks.md)

## 三种模式

| 模式 | 范围 | 确认要求 |
| --- | --- | --- |
| `scan` 默认 | 统计占用、评估风险、估算空间 | 输出报告后结束 |
| `standard` | 仅推荐确认可再生的低风险缓存 | 看过清单后，在下一条回复中确认 |
| `deep` | 额外评估可重装依赖、内部构建和项目专属外部缓存 | 了解下载、重配和重编成本后逐项授权 |

执行前复核路径、文件状态、Git 和运行任务。目标有变化就停止相关操作，重新确认。完成后检查完整性，默认不做全量构建。

## 安装 v1.0.0

需要支持本地 Skill 的 Codex。可选计量脚本面向 macOS，建议使用 Python 3.9 或更高版本，仅依赖标准库。Git 用于克隆和仓库检查。首版在 Intel macOS 上测试，Apple Silicon、实体外置 SSD 和其他操作系统尚未实测。

**任选一种方式。** 先检查技能选择器和目标目录，已有同名安装时停止。

### 使用 Codex 安装工具

在 Codex 中发送以下内容。内置安装工具通常写入 `$CODEX_HOME/skills`，默认路径为 `~/.codex/skills`。

```text
请用 $skill-installer 从 JasonSean/codex-project-cleanup-skill 的 v1.0.0 标签安装 skills/project-cleanup，已有同名 Skill 时停止。
```

### Git 克隆或下载 ZIP

克隆到新目录，进入其中的 `skills` 目录。

```sh
git clone --branch v1.0.0 --depth 1 https://github.com/JasonSean/codex-project-cleanup-skill.git
cd codex-project-cleanup-skill/skills
```

也可从 [Release 页面](https://github.com/JasonSean/codex-project-cleanup-skill/releases/tag/v1.0.0) 下载 **project-cleanup-v1.0.0.zip**，解压到新的空目录，在那里打开终端。如果下载的是 GitHub 自动生成的源码压缩包，请进入解压后的 `skills` 目录。确认当前目录下有 `project-cleanup/SKILL.md`。

下方命令用于用户级全局安装。如只在一个项目使用，请将第一行的 `skill_base` 改为目标仓库根目录下 `.agents/skills` 的绝对路径。只有成功新建目标目录后才会复制。

```sh
skill_base="$HOME/.agents/skills"
dest="$skill_base/project-cleanup"
if test -f project-cleanup/SKILL.md && mkdir -p "$skill_base" && mkdir "$dest"; then
  cp -R project-cleanup/. "$dest/"
fi
```

打开目标项目，在 Codex CLI 输入 `$` 查找 `project-cleanup`。若列表尚未刷新，可重启 Codex。[官方安装与发现规则](https://developers.openai.com/codex/skills/)

## 使用示例

在目标项目中按需发送一条指令。

```text
$project-cleanup 扫描当前项目
$project-cleanup standard 列出低风险缓存和恢复方式
$project-cleanup deep 评估旧构建、依赖及重建成本
```

也可以说「扫描项目缓存」「分析项目磁盘占用」或「清理项目缓存」。需要确保选中本技能时，直接使用 `$project-cleanup`。

### 扫描报告示例

虚构的 Python 项目位于 `/example/demo`。Git 有一处未提交的源码改动，未观察到运行中的测试任务。

| 路径 | 已分配空间 | 判断 |
| --- | ---: | --- |
| `/example/demo/__pycache__` | 4 KiB | 低风险，已找到对应源码，可在导入时再生 |
| `/example/demo/out/old-qa.pyz` | 4 KiB | 中风险，内部 QA 包，可用已核实的打包任务重建 |
| `/example/demo/build/local.sqlite` | 4 KiB | 受保护的数据库，保留 |

含其他文件在内，项目总占用 208 KiB。标准模式估算 4 KiB，深度模式若包含 QA 包则合计 8 KiB。本次只扫描，未删除文件，未测量实际释放空间。

## 安装包结构

```text
skills/project-cleanup/
├── SKILL.md
├── agents/openai.yaml
├── references/stacks.md
├── references/verification.md
└── scripts/inventory.py
```

## 常见问题与风险

**脚本会删除文件吗？** 计量脚本只读元数据。授权后 Codex 可以运行其他命令。确认流程由技能指令约束，操作系统权限由运行环境控制。请检查命令范围，保留重要数据备份。

**为什么可用空间的变化和估算不同？** 快照、共享块、打开的文件和并发写入都会影响卷读数。报告分别展示文件占用和卷可用空间变化。

**为什么跳过某个缓存？** 共享目录、活跃写入、恢复依据不足或内容不明都会影响判断。[检查与执行说明](skills/project-cleanup/references/verification.md)

**如何升级？** 先阅读[更新记录](CHANGELOG.md)，比较新旧版本，备份本地改动并明确确认替换。只保留一个生效的安装副本。

[安全反馈](SECURITY.md) · [版本记录](CHANGELOG.md) · [MIT 许可证](LICENSE)
