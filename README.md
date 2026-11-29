# Android External Game Launcher — Research

> 调研项目：评估在 Samsung Galaxy Z Flip5 上通过 USB-C/HDMI 使用电视或显示器玩 Android 游戏，不依赖 LibreDeX。
>
> Research-only repository. It currently contains notes and a plan, not an Android app.

## 目标体验

1. 手机连接电视/显示器后，外接屏显示一个适合大屏和手柄操作的游戏列表。
2. 用户从列表选择已安装的游戏。
3. 游戏在外接屏全屏运行；手机内屏保留系统桌面或其他合适界面。
4. 断开外接屏后，手机恢复正常使用。
5. 不依赖 LibreDeX、LSPosed/Xposed 模块或修改系统分辨率。

## 目前结论

- Android 提供 `ActivityOptions.setLaunchDisplayId()`，可请求把 Activity 启动到指定显示器；实际能否使用受设备能力、显示器类型、应用 Activity 和系统策略影响。
- 社区已有外接显示器应用启动器 ExtLaunch，也有 ES-DE Android 前端将游戏启动到另一块屏幕的功能。它们证明关键环节有先例，但尚未验证哪一个能在这台三星设备上完整满足本项目的交互要求。
- 这台手机曾经通过系统命令把游戏启动到 HDMI 外屏并显示完整画面；那次检查时 LibreDeX 模块仍安装，但投屏会话未启动。LibreDeX 移除之后的外屏启动结果还需要复测。
- 本仓库当前只记录调研和验证计划，尚未编写、构建或安装应用。

## 设备与测试环境

| 项目 | 记录 |
|---|---|
| 手机 | Samsung Galaxy Z Flip5，型号 SM-F7310 |
| Android | Android 16（本地读取的系统版本） |
| 内屏逻辑分辨率 | 1080 × 2640，密度 480 dpi |
| 最近一次读取到的外接屏 | AOC Q24G4，2560 × 1440，60 Hz 模式可用 |
| 连接方式 | USB-C 转 HDMI（此前测试） |
| LibreDeX | 用户要求移除；前次检查已移除应用/模块。移除后外屏游戏流程待复测 |

屏幕 ID 会随连接和重启变化，因此不把某次 ID 当作固定值。仓库不记录设备序列号、ADB 凭据或账户信息。

## 文档

- [设备现状与证据边界](docs/device-profile.md)
- [社区方案调研](docs/community-research.md)
- [验证计划](docs/validation-plan.md)

## 范围

本仓库先作为公开调研记录，后续是否实现独立启动器另行决定。此阶段不改系统、不启用 LibreDeX，也不承诺所有 Android 游戏都允许在外接屏运行。

## 参考资料

- [Android Developers: Support connected displays](https://developer.android.com/develop/adaptive-apps/guides/support-connected-displays)
- [ExtLaunch (GitHub)](https://github.com/tytydraco/ExtLaunch)
- [ES-DE Android FAQ](https://gitlab.com/es-de/emulationstation-de/-/blob/master/FAQ-ANDROID.md)
