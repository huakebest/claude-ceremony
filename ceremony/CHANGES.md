# 相对上游的改动

上游：[wynneceles/ai-boot-animations](https://github.com/wynneceles/ai-boot-animations) 的 `claude/windows`。
改动都在 `src/ClaudeBootAnimation.cs` 里，共四处（第三处是 BGM，第四处是联动；第一、二处是上游之后加的）。

## 1. 任务栏自动隐藏失效

上游把浮层窗口铺满整块显示器，系统会判定为「全屏应用」（`SHQueryUserNotificationState` = 2），
任务栏自动隐藏因此被抑制，鼠标探到底也不弹。

改动：`Follow()` 里 `Native.InsetFromMonitor(..., 2)`，把浮层裁进显示器范围再往里收 2 像素。
实测浮层矩形 2,2,2047,1279，状态回到 5，任务栏恢复正常。副作用是画面小 2 像素，肉眼不可见。

## 2. 独立 BGM 音轨

上游只有开屏视频自带的音效。本机在开屏视频之外，用**另一个 `MediaPlayer`** 播 `assets\bgm.m4a`，
生命周期独立于开屏播放器：开屏 12 秒进入循环背景后，BGM 继续响到曲末（约 17.4 秒）。

- 新增 `Config.Bgm`，默认 `true`；设置窗口、托盘都能开关
- 起播时机跟 `intro.MediaOpened`（第一帧出来才响），和画面同步
- 跳过开屏 / 关掉动画 / Claude 关闭 → 0.3–0.6 秒淡出或立即停
- 音量跟「开屏音量」滑块联动

## 3. 音轨降"沙"（**素材本身不再改动，改为提供脚本**）

上游 `assets/intro.mp4` 的原音效在开头有很响的宽频噪声，听着像"沙"。

素材按 CC BY-NC-ND 4.0 授权，不能修改后再发布，所以**本仓库和 Releases 里的
`intro.mp4` 是上游原件，一字节未改**（视频流 md5 `7d61b2c6…`、音轨 md5 `16048a0a…`）。

想要降噪效果的用户在自己电脑上跑仓库 `tools/` 里的脚本处理自己的副本：

- 前 0.9 秒静音，0.9 秒处 50 ms 淡入接回
- 0.9–2.55 秒做稳态噪声门控（1.8 kHz 以上，降 15–20 dB，钟声主体不动）

脚本：`tools/denoise.py`（门控）、`tools/limit.py`（限幅）。用 ffmpeg 把音轨拆出来再合回去，
视频流 `-c:v copy` 原样搬运。这一步是**用户在自己机器上的本地操作**，不涉及再发布素材。

## 4. 与工作音乐的联动

开屏 BGM 起播时把命名事件 `Local\ClaudeBgm.BootIntro` 置位，收尾/关闭时复位：

```csharp
static EventWaitHandle bootSignal;
static void SignalBoot(bool on) { ... new EventWaitHandle(false, EventResetMode.ManualReset, @"Local\ClaudeBgm.BootIntro") ... }
```

`work-music/` 每秒读一次，置位期间把音量归零，避免两层钟声打架。
没装 `work-music` 时这个事件没人读，无任何副作用。
