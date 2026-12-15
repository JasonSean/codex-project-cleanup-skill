# Security · 安全说明

## Reporting a vulnerability

For accidental deletion, path escapes, data exposure or approval bypasses, use **Security → Report a vulnerability** on GitHub when available. Otherwise open an issue titled “Private security contact requested” with no technical details. Wait for the maintainer to arrange a private channel. Share only a synthetic reproducer, affected version, operating system, expected behavior and observed impact. Never attach credentials, real project files, full paths or unredacted logs.

## 安全反馈

如果发现误删、路径越界、数据泄露或确认流程被绕过，请优先使用 GitHub 仓库 Security 下的 Report a vulnerability。若入口不可用，只提交标题为“请求私密安全联系方式”的空白 Issue，等维护者提供私密渠道。请用虚构数据复现，附版本、系统、预期行为和影响。请勿提交凭证、真实项目文件、本机完整路径或未脱敏日志。

## Operating boundaries · 使用边界

The inventory helper reads metadata and emits paths, sizes and fingerprints. Treat its output as private. Codex applies the approval workflow and may run tools after confirmation. A tool or build hook can affect more files than its name suggests. Review exact targets and recovery steps, keep backups and stop if the inventory changes. Reproduce security issues only in disposable projects.

计量脚本只读元数据，输出中的路径、大小和指纹可能涉及隐私。确认流程由 Codex 执行，授权后可能调用外部工具。请核对命令及构建钩子的实际范围、恢复方式和备份，清单变化时停止操作。仅在临时项目中复现安全问题。
