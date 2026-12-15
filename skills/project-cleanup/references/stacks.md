# 技术栈与归属核查

同一项目可匹配多项。先看当前包或工作区的配置、锁文件和构建输出配置；只读取识别所需字段，避免输出密钥或环境值。以下路径均为调查入口。

| 技术栈 | 识别与再生证据 | 候选及保护重点 |
| --- | --- | --- |
| iOS、Swift、SwiftUI、macOS | `.xcodeproj/project.pbxproj`、有效 `.xcworkspace`、scheme/build settings、`Package.swift`/锁文件，检查实际输出位置 | 调查明确归属的 DerivedData、`Build/Intermediates.noindex`、`Index.noindex` 和项目专属 SwiftPM 构建区。SwiftUI 用项目目标或源码引用识别。保留归档、符号、签名、配置、模拟器和共享 module/package 缓存。 |
| Flutter、Dart | `pubspec.yaml`、锁文件、平台工程和当前工具版本；用依赖来源及构建设置确认可恢复 | 调查 `build`、`.dart_tool` 及生成的临时工件。对 `flutter clean` 核实当前版本实际影响的所有平台目录和配置；缺依赖、离线生成或完整重建纳入 deep。保留 SDK、全局 pub cache、签名及正式包。 |
| React、Vue、Next.js、Node.js、TypeScript、Web、PWA | `package.json`、锁文件、workspaces、脚本与 Next/Vite/Vue/webpack/TS/测试配置，检查自定义 outDir | 调查 `.next/cache`、Vite、Jest 或打包缓存、`.tsbuildinfo` 及临时测试输出。`dist`、`out`、`.next` 整体可能是发布产物或混合目录。确认 PWA 静态资源和 service worker 的源/产物关系。依赖树仅在 deep 考虑，并验证锁文件、workspace 链接、补丁、本地和私有依赖、离线恢复条件。共享 pnpm/Yarn/npm store 不清。 |
| 微信小程序 | `project.config.json`、`app.json`、`miniprogramRoot` 与工具生成配置 | 检查指定输出路径和可重建依赖；`miniprogram_npm` 可能含手改内容。保留私有配置、用户数据、真实小程序资源和开发者工具全局缓存。 |
| Figma 插件、浏览器扩展 | `manifest.json` 与源码、构建配置交叉确认，识别 manifest 引用的入口和资源 | 确认脚本/UI bundle 是否可再生。保留 manifest、设计资产、签名、已打包发布扩展、浏览器 profile 与扩展本地数据。 |
| Python | `pyproject.toml`、requirements / uv / Poetry 锁文件、测试配置；存在时区分各虚拟环境 | 调查 `__pycache__`、`.pytest_cache`、lint/类型检查缓存。确认 pyc 有对应可恢复源码；独立虚拟环境在依赖可复现且无用户文件时才纳入 deep。禁止全局 pip 缓存清理。 |
| Rust | `Cargo.toml`、`Cargo.lock`、workspace、`.cargo/config*` 及 `CARGO_TARGET_DIR` 指向 | 确认 `target` 中的 profile、增量缓存、测试结果与最终产物。先证实 `cargo clean` 在当前参数和版本下的实际范围，避免波及同 workspace 其他包或共享 target。 |
| Electron、Tauri | 应用的包依赖、打包配置、`src-tauri`、`tauri.conf.*` 与 Cargo 配置 | 分别检查前端打包缓存、原生中间物和发布 bundle，保留签名、安装包、应用支持目录与用户 profile。 |
| 通用 | 用配置、日志写入者、测试报告元数据、构建系统记录或运行目录证明归属 | 文件后缀、年龄、忽略规则和目录名均不足以确认。保留诊断、审计及用户数据；未知或可能混用的产物保留。 |

## 项目专属外部目录

- 只探测从项目配置解析出的具体目录，或已知缓存位置内可用元数据验证的候选。不递归盘点主目录、系统缓存、整个 DerivedData、模拟器或工具链目录。
- Xcode DerivedData 先只读检查各直接候选的 `info.plist`（例如 `WorkspacePath`）、活动工作区的规范化真实路径和自定义 DerivedData 位置。哈希/项目名相似不足以关联；仅当元数据一致且不存在其他工作区/构建使用迹象时计入。仅纳入证明独占的子路径。
- 外置 SSD 同样按真实路径和设备识别。记录卷和身份，防止同名重挂载或路径指向其他盘。外部候选即使可分析，也只有 deep 并单独授权后才可清理。归属冲突或不明的默认保留。
- 版本工具输出或仓库自定义脚本可能执行配置、写缓存或调用下载。用已安装版本的文档、实现或经核实的无副作用查询确认范围，别运行解释不清的 `clean` 脚本、清理整个包管理器缓存或启动构建来找输出路径。
