# HDMI 游戏中心部署与操作说明

## 当前可用方案（2026-11-29）

Galaxy Z Flip5（SM-F7310） / Android 16 / One UI 8.0，使用 Extend v0.0.27、Root Shizuku 和 Jarngreipr v4.3.0。自有实现为 Python 本地 ADB 监听原型，不是 Android APK。无需把 Jarn 设为手机默认桌面。

- [Extend Release](https://github.com/jqssun/android-display-extend/releases/tag/v0.0.27)
- [Jarngreipr Release](https://github.com/BrianJr03/Jarngreipr/releases/tag/v4.3.0)
- [脚本](../scripts/hdmi_autolaunch.py)
- [测试记录](tests/2026-11-29.md)

安装上游 APK 前检查来源和 Release 校验值。Extend 需要由用户明确授权 Shizuku；当前实测环境也已启用其无障碍服务，尚未分离两项权限的必要性。Jarn 首次向导可以跳过。进入 Stage 后按 X 切换 Deck，选择 Apps（必要时 R2 切换标签），Jarn 会记忆最后的 Deck 标签页。若选择了 Now 或 Canvas，下次可能恢复该页。

## 本地环境与部署

在手机现有 Termux/PRoot 的本地 ADB 主机环境执行，确认 Python 3、adb、当前已授权的本机 ADB transport。不要在外网暴露 ADB，也不要新增未授权连接。

```bash
adb devices -l
adb -s 127.0.0.1:5555 shell getprop ro.product.model
python3 scripts/hdmi_autolaunch.py --self-test

DIR="$HOME/.local/share/hdmi-game-center"
STATE="$HOME/.local/state/hdmi-game-center"
mkdir -p "$DIR" "$STATE"
# 先按下文停止旧监听；从仓库根目录复制已核对的源码。
cp scripts/hdmi_autolaunch.py "$DIR/hdmi_autolaunch.py"
python3 "$DIR/hdmi_autolaunch.py" --self-test
nohup python3 "$DIR/hdmi_autolaunch.py" >> "$STATE/watch.log" 2>&1 </dev/null &
echo $! > "$STATE/watch.pid"
```

检查运行情况：

```bash
STATE="$HOME/.local/state/hdmi-game-center"
ps -p "$(cat "$STATE/watch.pid")" -o pid,stat,args
tail -20 "$STATE/watch.log"
adb -s 127.0.0.1:5555 shell dumpsys activity activities | grep -E '^Display #|topResumedActivity'
```

停止监听（先核实 PID 确实对应本脚本，不停止其他进程）：

```bash
DIR="$HOME/.local/share/hdmi-game-center"
STATE="$HOME/.local/state/hdmi-game-center"
if [ -r "$STATE/watch.pid" ]; then
    P=$(cat "$STATE/watch.pid")
    case "$P" in ''|*[!0-9]*) echo "invalid PID";; *)
        if ps -p "$P" -o args= | grep -Fq "$DIR/hdmi_autolaunch.py"; then
            kill "$P"
        fi;;
    esac
fi
```

停止旧监听后可用 `python3 "$DIR/hdmi_autolaunch.py" --once` 单次测试；该命令与常驻监听共用锁，不能同时运行。脚本不会清除游戏数据、修改默认桌面或系统配置。不需要时停止监听即可。

## 实现机制与证据边界

1. 每 3 秒通过 adb dumpsys display 查询逻辑显示器，连续两次一致才确认变化；筛选名称含 HDMI、可信且具有 presentation 标记的显示器，排除 ID 0/1。设备命名不同可能需要调整筛选规则。
2. 仅在初次检测或连接边沿启动公开的 JarnStageActivity，指定动态 Display ID 与 fullscreen 模式；同一连接期间不周期性强制切回游戏中心。
3. 若前台是 Stage，则向该显示器发送一次 Android KEYCODE_BUTTON_X（99），并检查 Deck 前台；已是 Deck 则不重复切换。Deck 自身未导出，不直接启动其私有组件。
4. Apps 标签页依赖 Jarn 自身的页面记忆，不是脚本强制锁定。切换失败只记录，不重复注入输入。
5. ADB 查询失败不会直接认定 HDMI 断开；使用文件锁防止重复监听。进程被 Android 回收、重启或 ADB 断开时的长期恢复能力仍未验收。

已验证：原版 Stage 自动启动真实拔插（23→断开→31）、独立外屏、手机内屏桌面、Eden 和独立马里奥 APK 冷启动、Eden 返回 Jarn；新版脚本已在实机运行，检测当前 Deck 后正确跳过重复切换。新版自动 Stage→Deck 连接边沿尚需真实拔插复测。手柄操作目前主要为 ADB 模拟及输入路由日志，不代表物理手柄全部通过。

## 下一轮验收

- 先停留 Deck Apps，拔掉 HDMI 至少 8 秒，重新插入后确认动态 ID、日志、实际外屏 Apps 画面和手机内屏。
- 用真实 Switch Pro 手柄验证方向键、确认、返回、游戏操作；不要将模拟按键等同于实测。
- 验证马里奥的全局快捷返回、ROM 与 APK 统一游戏库、折叠/息屏、HDMI 音频、多手柄、异常恢复和持续性能。
- 正式版考虑 Extend 的 DisplayListener 与 Shizuku 启动机制、可配置目标 Activity、全局返回机制及受控生命周期，避免长期依赖 ADB 轮询。

所有截图默认留在本机，不向公开仓库上传个人应用列表或敏感数据。

## Home 返回补偿原型

`hdmi_home_return.py` 与 `hdmi_autolaunch.py` 放在同一目录。运行 `python3 scripts/hdmi_home_return.py --self-test` 后复制至部署目录。使用 `nohup python3 "$DIR/hdmi_home_return.py" >> "$STATE/home.log" 2>&1 </dev/null &` 并保存 PID 至 `home.pid`。停止前核实 PID 对应此脚本。默认仅允许马里奥和 Eden，重复 `--game 包名` 可配置白名单（替换默认列表）。仅在 HDMI 上的白名单游戏仍在前台时，响应三星 HOME 短按日志并恢复 Jarn，不结束游戏。依赖 Samsung 日志格式，不能替代正式事件接口，真实键测试待完成。
