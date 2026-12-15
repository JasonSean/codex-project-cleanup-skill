# Codex Project Cleanup Skill

English · [简体中文](README.zh-CN.md)

A safety-first Codex Skill for analyzing disk usage and cleaning project caches without risking source code or user data.

Start with a read-only inventory. Before you approve a cleanup, review what generated each file, how to restore it, and how much space it occupies. A directory called `build` could contain both disposable intermediates and the only copy of a signed release.

## What it checks

- Project boundaries, package managers, build settings, Git changes, running jobs and project-specific external caches.
- Source and assets, dependencies, compile and test caches, old builds, temporary files and logs. The helper counts hard-linked files once per run and skips symlink targets.
- Ownership and reproducibility. Source, design assets, documents, configuration, lockfiles, secrets, databases, user data, Git history, release archives, shared caches, SDKs and uncertain items stay protected.

Guidance covers iOS, Swift, SwiftUI, macOS, Xcode, Flutter, Dart, Node.js, TypeScript, React, Vue, Next.js, Web/PWA, WeChat Mini Programs, Figma plugins, browser extensions, Python, Rust, Electron and Tauri. Actual findings depend on the project’s manifests and build evidence. [Stack guide](skills/project-cleanup/references/stacks.md)

## Modes

| Mode | Scope | Approval |
| --- | --- | --- |
| `scan` (default) | Inventory, risk assessment and estimates | Ends with a report |
| `standard` | Verified, low-risk regenerable caches | Confirm the displayed list in a subsequent reply |
| `deep` | Also consider restorable dependencies, internal builds and exclusive external caches | Approve each target after reviewing download, configuration and rebuild costs |

Codex rechecks paths, metadata, Git state and activity before acting. Changed targets require another review. It checks integrity afterwards without starting a full build by default.

## Install v1.0.0

Use Codex with local skill support. The optional helper targets macOS with Python 3.9+ and uses the standard library. Git enables repository checks and cloning. The initial tests ran on Intel macOS. Apple Silicon, physical external SSDs and other operating systems have not been tested. The workflow defaults to Simplified Chinese.

Choose **one** installation method. Check for an existing `project-cleanup` in the skill selector and the destination first. Stop if a copy exists.

### Codex installer

Send this prompt to Codex. The bundled installer normally uses `$CODEX_HOME/skills` (default `~/.codex/skills`).

```text
Use $skill-installer to install skills/project-cleanup from JasonSean/codex-project-cleanup-skill at ref v1.0.0. Stop if project-cleanup already exists.
```

### Git clone or release ZIP

Clone into a new directory and enter it.

```sh
git clone --branch v1.0.0 --depth 1 https://github.com/JasonSean/codex-project-cleanup-skill.git
cd codex-project-cleanup-skill/skills
```

Alternatively, download **project-cleanup-v1.0.0.zip** from [Releases](https://github.com/JasonSean/codex-project-cleanup-skill/releases/tag/v1.0.0), extract into a new empty directory and open a terminal there. For GitHub’s automatic source archive, enter its `skills` directory. In either case, verify that `project-cleanup/SKILL.md` is present.

For a user-wide installation, run the following in that directory. For a project-only installation, first set `skill_base` to the absolute path of the target repository’s `.agents/skills` directory in the first line. The final directory must be new.

```sh
skill_base="$HOME/.agents/skills"
dest="$skill_base/project-cleanup"
if test -f project-cleanup/SKILL.md && mkdir -p "$skill_base" && mkdir "$dest"; then
  cp -R project-cleanup/. "$dest/"
fi
```

Open the target project, type `$` in Codex CLI and select `project-cleanup`. Restart Codex if discovery has not refreshed. [Official skill locations and installation](https://developers.openai.com/codex/skills/)

## Use

Send one prompt at a time in Codex. Add “Reply in English” for English output.

```text
$project-cleanup scan this project and reply in English.
$project-cleanup standard — show low-risk caches and recovery steps.
$project-cleanup deep — include old builds and explain each rebuild cost.
```

Natural language also works when Codex selects the skill, for example “Analyze project disk usage” or “扫描项目缓存”. Explicit invocation is the most direct option.

### Example scan report

Illustrative Python project at `/example/demo`. Git has a modified source file. No active test job was observed.

| Path | Allocated | Decision |
| --- | ---: | --- |
| `/example/demo/__pycache__` | 4 KiB | Low risk. Matching source exists. Regenerates on import. |
| `/example/demo/out/old-qa.pyz` | 4 KiB | Medium risk. Internal QA bundle. Rebuild with the verified packaging task. |
| `/example/demo/build/local.sqlite` | 4 KiB | Protected database. Keep. |

Project total including other files: 208 KiB. Standard estimate: 4 KiB. Deep estimate including the QA bundle: 8 KiB. No files deleted. Actual space reclaimed was not measured.

## Package layout

```text
skills/project-cleanup/
├── SKILL.md
├── agents/openai.yaml
├── references/stacks.md
├── references/verification.md
└── scripts/inventory.py
```

## FAQ and risks

**Does the Python script delete files?** It only inventories metadata. Codex follows the review instructions and may use other commands after authorization. Approval is an agent instruction, not an OS permission boundary. Review command scope and keep a backup.

**Why is the estimate different from free space?** Snapshots, shared blocks, open files and unrelated writes affect volume readings. Reports distinguish file allocation from observed free-space changes.

**Why was a cache skipped?** Shared ownership, active writers, missing recovery evidence or uncertain contents can block cleanup. See the [verification guide](skills/project-cleanup/references/verification.md).

**How do I update?** Review the [changelog](CHANGELOG.md), compare the new skill with your installed copy and back up local changes before explicitly replacing it. Keep one active copy.

[Security reports](SECURITY.md) · [Version history](CHANGELOG.md) · [MIT License](LICENSE)
