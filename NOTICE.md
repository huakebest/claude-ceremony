# 声明 / Notice

## 上游

`ceremony/` 基于 [wynneceles/ai-boot-animations](https://github.com/wynneceles/ai-boot-animations)
的 `claude/windows` 部分（GPL-3.0），在本地做了四处改动，改动清单见
[`ceremony/CHANGES.md`](ceremony/CHANGES.md)。
按 GPL-3.0 要求，本目录同样以 GPL-3.0 发布并提供完整源码，
修改处已在 `ceremony/src/ClaudeBootAnimation.cs` 文件头标注（`Modified by huakebest`）。
上游作者很厉害，这个开屏的点子、动画和大部分代码都是他的。

## 动画素材

`ceremony/assets/` 里的动画素材（`intro.mp4`、`loop.mp4`、字体）
版权归原作者，按上游 `assets/LICENSE.md` 的说明使用（CC BY-NC-ND 4.0：可安装分享，不可商用、不可修改后再发布）。

**仓库和 Releases 里分发的 `intro.mp4` 与 `loop.mp4` 均为上游原件，一字节未改**
（`intro.mp4` 视频流 md5 `7d61b2c64fa69ee1044fb9935cae7858`、音轨 md5 `16048a0a7fbbc07823a425644b2c3124`）。
降噪 / 静音的处理脚本放在 `tools/`，由使用者在本机对自己的副本运行，本仓库不再分发处理后的素材。

开屏音效的素材来源见 [`ceremony/CREDITS.md`](ceremony/CREDITS.md)（全部为 Freesound 的 CC0 素材）。

## 音乐

`ceremony/assets/bgm.m4a` 与 `work-music/assets/loop.wav` 由一段公开直播的音频剪辑而成，
**仅作个人使用与学习分享**。版权归原权利人，若权利人认为不妥，请提 issue，会立即移除。
请勿将它们用于任何商业用途。

## 商标

Claude 是 Anthropic 的商标，ChatGPT、Codex 是 OpenAI 的商标。
本项目是**非官方同人项目**，与上述公司无关，**未使用任何官方商标、图标或 logo**。

## 代码许可

| 路径 | 许可 |
|---|---|
| `ceremony/` | GPL-3.0（衍生自上游，见 `ceremony/LICENSE`） |
| `work-music/` | MIT（独立实现，见 `work-music/LICENSE`） |
| `tools/` | MIT（独立实现，见 `tools/LICENSE`） |

仓库根目录的 `LICENSE` 是 GPL-3.0，因为 `ceremony/` 是仓库的主要部分；
MIT 的两个子目录各自目录内有独立的 `LICENSE` 文件。
