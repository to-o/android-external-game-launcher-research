# Android External Game Launcher — Research

> 调研项目：将 Samsung Galaxy Z Flip5 打造成类似 Nintendo Switch 的电视游戏主机，通过 USB-C/HDMI 在外接显示器上独立运行 Android 游戏与模拟器。
>
> Research and working Python/ADB prototype; no custom Android APK yet. Implementation choices are unrestricted.

## 项目目标与核心需求（P0）

1. **独立外屏**：连接电视或显示器后，外屏独立显示游戏启动器，不是简单镜像手机屏幕。
2. **全屏游戏**：游戏在外屏独立运行，适配电视宽高比，尽可能消除非游戏内容本身造成的黑边，避免拉伸和裁切。
3. **统一游戏中心**：识别已安装的 Android 原生游戏及模拟器（如 Eden、Dolphin），提供适合电视的大屏游戏列表及启动能力。
4. **手柄全流程操作**：使用蓝牙手柄浏览、选择、启动、操作及退出游戏，退出后回到外屏游戏列表。
5. **内外屏分离**：游戏在外屏运行时，手机内屏可独立保留桌面或正常使用；不要求两屏同时获得同一输入设备焦点。
6. **高性能、低延迟**：尽可能采用原生渲染，减少额外渲染、编码、传输及输入延迟。
7. **稳定性**：正确处理 HDMI 连接、断开、重连、显示器 ID 变化及游戏异常退出；支持长时间游戏。
8. **设备兼容性**：优先保证 Galaxy Z Flip5（SM-F7310）的实际使用体验。

## 扩展需求

| 优先级 | 功能 |
|---|---|
| P1 | 手机息屏或折叠后保持外屏游戏运行 |
| P1 | 多手柄及本地多人游戏、手柄快捷键返回游戏列表 |
| P1 | 外屏分辨率、刷新率、DPI 及 HDMI 音频输出 |
| P2 | 游戏封面、分类、收藏及最近运行 |
| P2 | 手柄陀螺仪数据传递（取决于游戏及模拟器支持） |
| P2 | FPS、CPU/GPU 使用率及温度等性能信息 |

P0 为核心验收需求；P1/P2 为建议的体验增强项，后续按实际效果调整。

## 技术路线：不设限制

不限定权限级别、系统组件、架构或实现手段，以最终游戏体验为准。允许：

- Android 原生多显示器 API、隐藏 API、系统服务及 ADB。
- Root、Shizuku、Magisk/KernelSU、LSPosed/Xposed Hook。
- LibreDeX、三星 DeX 及其移植、二次开发。
- Android Framework 修改、系统组件或自定义 ROM。
- VirtualDisplay、SurfaceControl/SurfaceFlinger、显示参数调整及系统级输入管理。
- 直接复用成熟社区项目，或整合、修改多个开源项目。

上述手段均为可评估的候选方案，不代表已在目标设备上验证可用。涉及系统修改的测试应有备份与恢复路径。

方案评价顺序：功能完整度 > 实际游戏体验 > 性能与延迟 > 稳定性 > 开发维护成本。优先验证可直接使用的成熟方案，若不能满足需求，再考虑组合、二次开发或自行实现。

## 目前结论

- Android 提供 `ActivityOptions.setLaunchDisplayId()`，可请求把 Activity 启动到指定显示器；实际能力受设备、显示器类型、应用 Activity 和系统策略影响。
- 社区已有 ExtLaunch、ES-DE 等外屏启动或游戏前端先例，完整体验仍需在目标设备验证。
- 此前通过系统命令成功将游戏启动到 HDMI 外屏，内屏保留手机界面。该次测试 LibreDeX 模块仍安装，但会话未启动；移除模块后的完整流程尚未复测。
- 2026-11-29 真机复测：当前环境下通过 ADB Shell 启动马里奥至 HDMI Display 6 成功，窗口覆盖 2560×1440，手机内屏保留桌面，外屏获得输入焦点。普通 APK 权限、实际游戏画面及手柄操作仍待验证；未核实所有系统模块状态。详见 [真机测试记录](docs/tests/2026-11-29.md)。
- LibreDeX 移除后的测试仅用于识别系统原生能力，并非方案必须满足的限制。
- 已实现并部署 Python/ADB HDMI 自动启动原型；未构建自有 Android APK。
- Extend v0.0.27 + Root Shizuku + Jarngreipr v4.3.0 是当前验证组合：Eden 和独立马里奥 APK 可从 Jarn Apps 冷启动至 HDMI，Eden 返回 Jarn；马里奥全局返回仍待实现。
- 原版脚本已通过真实拔插（23→断开→31），新版偏向 Deck 并恢复最后标签页（当前 Apps），已部署且当前 Deck 检测通过；新版连接边沿切换待复测。

## 设备与测试环境

| 项目 | 记录 |
|---|---|
| 手机 | Samsung Galaxy Z Flip5，型号 SM-F7310 |
| Android | Android 16（本地读取的系统版本） |
| 内屏逻辑分辨率 | 1080 × 2640，密度 480 dpi |
| 最近一次读取到的外接屏 | AOC Q24G4，2560 × 1440，60 Hz 模式可用 |
| 连接方式 | USB-C 转 HDMI（此前测试） |
| LibreDeX | 前次检查已移除应用/模块；允许后续重新评估及使用 |

显示器 ID 会随连接和重启变化，不应写死。仓库不记录设备序列号、ADB 凭据或账户信息。

## 文档

- [设备现状与证据边界](docs/device-profile.md)
- [社区方案调研](docs/community-research.md)
- [验证计划](docs/validation-plan.md)
- [真机测试记录（2026-11-29）](docs/tests/2026-11-29.md)
- [部署与操作说明](docs/deployment.md)
- [Agent 协作与测试约定](AGENTS.md)

## 参考资料

- [Android Developers: Support connected displays](https://developer.android.com/develop/adaptive-apps/guides/support-connected-displays)
- [ExtLaunch (GitHub)](https://github.com/tytydraco/ExtLaunch)
- [ES-DE Android FAQ](https://gitlab.com/es-de/emulationstation-de/-/blob/master/FAQ-ANDROID.md)

## HDMI 自动进入游戏中心（原型）

新增 [监听脚本](scripts/hdmi_autolaunch.py)，在手机现有本地 ADB 环境运行：

```bash
python3 scripts/hdmi_autolaunch.py --self-test
python3 scripts/hdmi_autolaunch.py --once
python3 scripts/hdmi_autolaunch.py
```

原型只在连接边沿启动 Jarn，必要时从 Stage 切到 Deck，恢复 Jarn 记忆的最后一个标签页，避免游戏中途被抢占。真实拔插已通过原版 Stage 启动验证；新版自动切换 Deck、重启持久化仍待验收。运行常驻监听时不要同时执行 --once。详见 [部署说明](docs/deployment.md) 与 T006。

## HDMI Home 返回补偿（实验原型）

新增 [hdmi_home_return.py](scripts/hdmi_home_return.py)，在 One UI 的 HDMI HOME 系统路由失效时对当前白名单游戏显式恢复 Jarn，不强停游戏。已部署并自测通过；实体按键补偿待验证，详见 T007-R3 与部署文档。
