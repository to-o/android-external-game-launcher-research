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

## 评估

社区已经实现了关键构件：外接屏应用启动器、游戏前端，以及 Android 的定向显示启动接口。目前没有证据表明存在一个现成方案，已在 SM-F7310 + LibreDeX 移除状态下验证了完整的“电视显示游戏库 → 手柄选择 → 游戏全屏启动 → 返回/拔线恢复”流程。
