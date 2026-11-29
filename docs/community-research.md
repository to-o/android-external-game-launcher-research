# 社区方案调研

检索日期：2026-11-29

## Android 平台能力

Android 官方文档说明，连接显示器时可以通过 `ActivityOptions` 指定 Activity 的目标显示器。该 API 从 Android 8 起可用，但设备必须支持在第二显示器启动 Activity；无效、私有或不允许的显示器可能导致启动失败。三星设备的实际策略需要单独验证。

来源：[Support connected displays](https://developer.android.com/develop/adaptive-apps/guides/support-connected-displays)、[ActivityOptions API](https://developer.android.com/reference/android/app/ActivityOptions#setLaunchDisplayId(int))

## 已找到的社区先例

### ExtLaunch

[tytydraco/ExtLaunch](https://github.com/tytydraco/ExtLaunch) 是外接显示器启动器，项目文档列出 HDMI、USB-C/MHI 等连接方式，流程是连接屏幕后打开启动器并选择应用。它适合作为“外屏应用列表并启动”的先例。

项目作者记录了输入限制：Android 默认会限制指针在主显示器上的行为，且同一时刻需要让目标应用处于焦点。需要在本机确认手柄导航和游戏输入，不可假定体验完善。

### ES-DE Android

[ES-DE Android FAQ](https://gitlab.com/es-de/emulationstation-de/-/blob/master/FAQ-ANDROID.md) 记载了在另一块屏幕启动游戏的设置；项目讨论也明确提到双屏设备和外接显示器场景。ES-DE 是游戏前端，尤其适合模拟器游戏库。

它不等同于已经验证过的三星 HDMI 原生游戏中心：ES-DE 的游戏配置/启动器集成方式与普通已安装 Android 游戏可能不同，外屏主界面、手柄导航和三星系统兼容性仍需实测。

## 扩展调研方向

项目不再限制技术路线。除普通应用和游戏前端外，也应评估 LibreDeX/DeX、Root/Shizuku、多显示器及输入管理工具、Magisk/KernelSU、LSPosed/Xposed、Framework/系统服务修改等方案。允许直接使用成熟方案、整合多个项目或二次开发。

评价维度依次为功能完整度、实际游戏体验、性能与延迟、稳定性、开发维护成本。候选方案需在 Galaxy Z Flip5 上验证独立外屏、全屏游戏、统一游戏库、手柄全流程、内外屏分离、性能及热插拔恢复。

## 评估

社区已经实现了关键构件：外接屏应用启动器、游戏前端，以及 Android 的定向显示启动接口。目前没有证据表明存在一个现成方案，已在 SM-F7310 上验证了完整的“电视显示游戏库 → 手柄选择 → 游戏全屏启动 → 返回/拔线恢复”流程。

此前无 LibreDeX 的验证条件仅作为原生能力基线；使用 LibreDeX 或其他系统级手段同样可以满足项目验收要求。尚未完成目标设备的端到端实测。

## 真机方案对照（2026-11-29）

| 项目 | 版本 | 实机结论 |
|---|---|---|
| [Argosy](https://github.com/rommapp/argosy-launcher) | v3.1.1 | 安装通过，首次启动落内屏，本地模式在源码禁用，暂不采用（T002） |
| [Extend](https://github.com/jqssun/android-display-extend) | v0.0.27 | Root Shizuku 与无障碍授权环境下 HDMI 投送 Eden/马里奥通过，Switch Pro 路由日志已确认（T003） |
| [Jarngreipr](https://github.com/BrianJr03/Jarngreipr) | v4.3.0 | 显式启动 Stage 后切 Deck Apps，模拟按键选择并冷启动两款应用成功；Eden 返回通过，马里奥全局返回待解决（T004/T005） |

当前选择 Extend + Jarn + 自有 ADB 连接监听原型。真实拔插自动启动 Stage 已验证，新版 Deck 优先逻辑已部署但须复测。XDesk、FlipEx、LibreDeX 等仍为备选，未完成本轮对照测试。完整闭环仍未验收。参见 [测试记录](tests/2026-11-29.md) 与 [部署说明](deployment.md)。
