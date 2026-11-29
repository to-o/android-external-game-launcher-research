# AGENTS.md

## 项目目标

将 Galaxy Z Flip5（SM-F7310）打造为通过 USB-C/HDMI 独立外屏运行游戏的电视游戏主机。以 README.md 中的 P0 验收需求为准，不限制技术路线：允许 Android 原生 API、ADB、Root、Shizuku、Magisk/KernelSU、LSPosed/Xposed、DeX/LibreDeX、Framework/ROM 修改及现成项目复用。优先考虑实际体验、性能和稳定性，不为开发而开发。

## 设备与真机操作约定

- Remote Desktop Commander 的 localhost 是用户的三星手机（Termux/PRoot），不是 PC；连接前通过 list_devices 确认在线设备。
- 使用本机 ADB（先执行 adb devices -l）；当前 TCP transport 为 127.0.0.1:5555，如有多个 transport，使用 -s 指定目标，并核对型号。
- PRoot 的 uid=0 不代表 Android Root。遵守远程工具权限及 blockedCommands，不绕过限制。
- 每次连接、重启或热插拔后重新识别 HDMI Display ID（dumpsys display），不要将某次 ID 6 当成固定值；确认显示器名称、分辨率、刷新率以及游戏入口（cmd package resolve-activity）。
- 默认先做只读诊断。按用户明确要求执行启动等测试；安装、系统设置修改、模块变更或破坏性操作应有明确授权，备份与恢复方案。不得清除游戏存档或个人数据，不绕过工具权限。
- 优先使用已安装的马里奥游戏进行外屏启动基线测试：org.nx2a.supermarioodyssey/android.app.NativeActivity；如入口变更，以实际解析结果为准。
- 检查 activity/window/input 状态；需要确认游戏实际画面、手柄操作、音频或物理热插拔时，请用户配合或通过经授权的方式获取证据。

## 证据与文档维护

- 每轮真机测试完成后，将结果及时提交到 GitHub 本仓库。按日期在 docs/tests/ 下新增或更新测试记录，写明环境、应用版本（如已读取）、测试编号、操作命令、关键输出、PASS/FAIL/PARTIAL/NOT TESTED、结论和下一步。
- 同步更新 docs/validation-plan.md 的进度，必要时更新 README.md 和 docs/device-profile.md；保留历史记录，不能把未测能力描述为成功。
- 区分系统声明、ADB Shell 实测、普通 APK 实测、用户观察与社区文档声明；窗口大小不能证明游戏无黑边，Activity 启动时间不等于游戏加载时间，焦点不等于手柄实际可用。
- 公开仓库禁止提交设备序列号、账号、密钥、ADB 凭据、私人文件、未经授权的截图或不必要的设备唯一标识。仅记录脱敏关键输出。
- 优先直接使用可运行的成熟社区项目，按功能完整度、游戏体验、性能与延迟、稳定性、维护成本比较；必要时再进行二次开发。
- 不承诺后续自动执行：每次由当前会话触发测试和文档更新。

## 当前基线

见 [2026-11-29 真机验证](docs/tests/2026-11-29.md)。Extend 特权外屏投送、Jarn Apps 冷启动 Eden/马里奥、Eden 返回、原版 HDMI 拔插自动启动已通过；新版 Deck 自动切换已部署，真实重连待复测。物理手柄、全局返回、统一 ROM/APK 游戏库及重启存活待验证。

## HDMI 自动启动原型维护

- `scripts/hdmi_autolaunch.py` 为本地 ADB 监听原型；部署在手机 PRoot 的 `~/.local/share/hdmi-game-center/`，日志在 `~/.local/state/hdmi-game-center/watch.log`。执行测试前先查监听进程和日志，避免重复启动。
- 监听只在稳定 HDMI 连接边沿打开 Jarn Stage 并在必要时切换 Deck；不要在游戏运行期间循环强制切回桌面。动态 ID、实际前台组件、物理热插拔、重启存活必须分别验证。原型不等于正式 Android 自启动服务。Apps 由 Jarn 记忆最后标签页，并非强制锁定。
- 部署、停启及日志检查见 [docs/deployment.md](docs/deployment.md)。更新代码后必须核对 GitHub blob SHA 与实机 git hash-object，记录自测和实际设备结果；不要重复启动 watcher 或把 --once 与常驻监听同时运行。

- Home 返回原型 `scripts/hdmi_home_return.py` 与自动启动脚本同目录部署，独立 PID/日志 `home.pid`、`home.log`。仅观察 HOME 政策事件，不采集其他按键，不强停游戏；保留白名单与 HDMI/前台校验。实体按键复测前不得标记 PASS。
