# ローリンガール / 翻滚少女

[![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)](src/v7/v7.8/render.py)
[![ModernGL + GLSL](https://img.shields.io/badge/ModernGL%20%2B%20GLSL-405E6B?style=flat&logo=opengl&logoColor=white)](src/v7/v7.8/film78.py)
[![NumPy](https://img.shields.io/badge/NumPy-244B66?style=flat&logo=numpy&logoColor=white)](src/v7/vocal-score/prepare_tracks.py)
[![MIDI](https://img.shields.io/badge/MIDI-49595C?style=flat&logo=midi&logoColor=white)](src/v7/v7.2/import_midi.py)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-276442?style=flat&logo=ffmpeg&logoColor=white)](src/v6/v6.1/render.py)
[![Node.js](https://img.shields.io/badge/Node.js-376741?style=flat&logo=nodedotjs&logoColor=white)](scripts/netease_fetch.cjs)

<table>
  <tr>
    <td><a href="https://www.bilibili.com/video/BV12tCozaEeo/"><img src="docs/images/bilibili-v7.8.png" width="680" alt="《翻滚少女》可视化编曲 PV 的 B 站播放页截图"></a></td>
    <td align="center"><a href="https://www.bilibili.com/video/BV12tCozaEeo/"><img src="https://img.shields.io/badge/在_B_站观看-FB7299?style=for-the-badge&amp;logo=bilibili&amp;logoColor=white" alt="在 B 站观看《翻滚少女》"></a></td>
  </tr>
</table>

**这支 PV 是怎么做的？** Python 编排时间轴，NumPy 处理音频数据；MIDI 扒谱驱动七行总谱和琴键，ModernGL 与 GLSL 把回廊、音条和节拍器逐帧画出来。Pillow 排版歌词与片头片尾，FFmpeg 将画面和原音合成 1080p60 成片。Node.js 脚本负责获取音源与歌词。点击徽章可查看对应源码。

## 封面候选

点击缩略图可下载对应原图；[封面合集](https://github.com/SomeVincentZyuMaths/rolling-girl-wowaka-pv/releases/tag/v7.8-covers) 另附两张对照图。

| 01 · 纸白阶梯 | 02 · 墨黑回环 | 03 · MIDI 总谱 |
| :---: | :---: | :---: |
| [![01 · 纸白阶梯](docs/images/covers/01-paper-stairs.jpg)](https://github.com/SomeVincentZyuMaths/rolling-girl-wowaka-pv/releases/download/v7.8-covers/01-paper-stairs.jpg) | [![02 · 墨黑回环](docs/images/covers/02-carbon-repeat.jpg)](https://github.com/SomeVincentZyuMaths/rolling-girl-wowaka-pv/releases/download/v7.8-covers/02-carbon-repeat.jpg) | [![03 · MIDI 总谱](docs/images/covers/03-midi-score.jpg)](https://github.com/SomeVincentZyuMaths/rolling-girl-wowaka-pv/releases/download/v7.8-covers/03-midi-score.jpg) |
| 04 · 坠落少女 | 05 · 再来一次 | 04 · 坠落少女（4:3） |
| [![04 · 坠落少女](docs/images/covers/04-jacket-freefall.jpg)](https://github.com/SomeVincentZyuMaths/rolling-girl-wowaka-pv/releases/download/v7.8-covers/04-jacket-freefall.jpg) | [![05 · 再来一次](docs/images/covers/05-jacket-once-more.jpg)](https://github.com/SomeVincentZyuMaths/rolling-girl-wowaka-pv/releases/download/v7.8-covers/05-jacket-once-more.jpg) | [![04 · 坠落少女（4:3）](docs/images/covers/04-jacket-freefall-4x3.jpg)](https://github.com/SomeVincentZyuMaths/rolling-girl-wowaka-pv/releases/download/v7.8-covers/04-jacket-freefall-4x3.jpg) |

## B 站投稿简介（可直接复制）

```text
初音唱到「夢」，中文就亮起“梦”；唱到「見て」，高亮又跳回前面的“做着”。这支《翻滚少女》粉丝歌词 PV 做了纸白、墨黑两版：跟着四语字幕听初音，也可以盯住七行 MIDI 总谱，看副歌里哪些声部在同一拍撞到一起。

原曲：《ローリンガール》（Rolling Girl／翻滚少女）
原曲艺人：wowaka feat. 初音ミク
演唱／歌姬：初音ミク（初音未来）
P 主／作词／作曲／编曲：wowaka

MIDI 扒谱：Akira Sora & Szistirra - Music Channel
扒谱文件：rollinggirl.mid，来自作者发布的《Rolling Girl ローリンガール MIDI Version》视频简介：
https://www.youtube.com/watch?v=or-zAyh4eUg

GitHub 仓库：https://github.com/SomeVincentZyuMaths/rolling-girl-wowaka-pv

本片为非官方粉丝二创，原曲及第三方素材权益归各自权利人。欢迎基于本片原创画面继续二创，请保留署名；如有侵权，请私信联系删除。
```

wowaka feat. 初音ミク · 非官方粉丝二创歌词 PV。V7.8 用纸白和墨黑两种固定底色呈现同一首歌：实唱音高、逐词歌词、七个 MIDI 声部、四拍节拍器和随音条按下的 3D 小琴。

**[V7.8 Release：两支 1080p60 完整成片、三张投稿封面和渲染依赖包](https://github.com/SomeVincentZyuMaths/rolling-girl-wowaka-pv/releases/tag/v7.8)**。主仓库保存生成与下载脚本、着色器、对词时间、可编辑图形和文档。原始录音、LRC、参考视频、专辑封面与 MIDI 不随 Git 分发。[本地历代版本与设计说明](HISTORY.md)中的 output 链接是原工作目录的路径。

## 画面细读：同一首歌的五种读法

以下细节由 V7.8 场景按歌曲时间轴重新绘制，使用纸白和墨黑两版，可以点开图片看原尺寸。

**01 · 歌词｜为什么中文高亮会往回走？** 对照下面两张图：日文从「夢」往右唱到「見て」，中文却从句尾的“梦”跳回前面的“做着”。罗马音用来跟唱，中英文底纹用来跟意思；译文保留自己的语序。

| 00:36.75 · 夢 → 梦 | 00:38.05 · 見て → 做着 |
| :---: | :---: |
| ![纸白版，高亮句尾的“梦”](docs/preview/lyrics-yume.webp) | ![同一句稍后，高亮回到“做着”](docs/preview/lyrics-mite.webp) |

**02 · 人声｜初音唱到哪个音？** 同在 00:36.75，墨黑版把「夢 / yume」和音名 D5 放在曲线上方。蓝绿色实线是从演唱中估计的音高，MIDI 线提供参考。听到人声时，这块面板才会渐显。

![墨黑版人声面板：「夢」的音高轨迹经过中央标记](docs/preview/vocal.webp)

**03 · 编曲｜哪些乐器在同一拍落下？** 01:19.25 的七行从上到下是键盘、和声、吉他、贝斯、底鼓、军鼓和踩镲。沿同一条竖线往下看，能读出和弦、低音和鼓的配合；横向的音条越长，音符持续越久。这里的音符来自公开 MIDI 扒谱。

![七行彩色 MIDI 总谱：上方是旋律与和声，下方是三行打击乐](docs/preview/arrangement.webp)

**节拍器放大** · 下面四格依次是同一小节的四拍。空心方框始终标记第一拍，蓝绿色亮块逐拍右移；195 BPM 下，每格相隔约 0.308 秒。

![连续四拍，亮块从第一个位置移到第四个](docs/preview/four-beats.webp)

**04 · 频谱｜录音里哪些频段更响？** 横轴从左侧 20 Hz 延伸到右侧 21 kHz。152 根柱子按对数频率排列，高度来自原录音的频带能量，因此即使 MIDI 音符没变，柱形也会随音色和衰减起伏。

![墨黑版实时频谱，低频在左，高频在右](docs/preview/spectrum.webp)

**05 · 小钢琴｜下一个音会落在哪个键？** 还是 01:19.25，把视线移到右下角：音条从右向左靠近小钢琴，越近越向目标琴键弯折；到达时，音条和按下的琴键一起亮起蓝绿色。

![音条向左汇入立体小钢琴，触键处同步高亮](docs/preview/keys.webp)

复现这些图：按下节准备好运行包、原音和歌词后，在仓库根目录执行 `uv run --no-project --python 3.13 scripts/render_detail_previews.py`。[独立脚本](scripts/render_detail_previews.py) 直接调用场景渲染器，以 2560 × 1440 绘制指定时刻，再将对应板块写入 [docs/preview](docs/preview/)，无需成片 MP4。

## B 站双语字幕

纸白版和墨黑版共用时间轴。下载所需的 SRT 原文件，在投稿字幕管理中分别导入：

- [中文 + 英文](subtitles/v7.8/rolling-girl-v7.8.zh-en.srt)：上行中文，下行英文。
- [日文 + 罗马音](subtitles/v7.8/rolling-girl-v7.8.ja-romaji.srt)：上行原词，下行跟唱读音。

两轨按演唱分句同步，间奏和片尾留白。已有本项目的日文、罗马音和中文 LRC 时，从根目录运行 `uv run --no-project scripts/export_bilibili_srt.py` 即可重新生成，不需要渲染视频。

## 本地重现 V7.8

需要 Node.js、uv、FFmpeg/ffprobe 和支持 OpenGL 3.3 的桌面环境。从项目根目录运行。先从 Release 下载 `render-runtime-v7.8.zip` 并解压到根目录，保留包内的 `src/` 路径。包中是字体及其 OFL 许可、分析数据和片头片尾字版，没有原音或参考视频。

```powershell
node scripts/netease_fetch.cjs 22699098 --out .
uv run --no-project --python 3.13 src/v7/v7.8/render.py
uv run --no-project --python 3.13 src/v7/v7.8/review78.py
uv run --no-project --python 3.13 src/v7/v7.8/verify78.py
uv run --no-project --python 3.13 scripts/make_thumbnails.py
```

第一条命令将原音写入 `music/`，各语种歌词写入 `lyric/`；仅下载歌词可加 `--no-audio`。若当地平台不可用，可用有权使用的同版本素材补齐这两个目录。渲染依赖原录音的时间轴与原 LRC 的换行。只渲染白版可加 `--theme white`。完整 MP4 位于 `output/v7/v7.8/`，封面在其 `covers/` 下。

如需原始参考资料，按需运行：

```powershell
node scripts/fetch_cover.cjs
uv run --no-project --python 3.13 scripts/fetch_reference.py midi
uv run --no-project --python 3.13 scripts/fetch_reference.py video
```

视频入口调用 yt-dlp（或 uvx），下载[参考投稿 BV1WeZzYKEkQ](https://www.bilibili.com/video/BV1WeZzYKEkQ/)。MIDI 取自作者发布的文件，使用 SHA-256 核对；参考视频和原始 MIDI 均不是渲染 V7.8 的前置条件。

## 版权和署名

原曲《ローリンガール》作词、作曲、编曲：**wowaka**；演唱：**初音ミク**。MIDI 扒谱：**Akira Sora & Szistirra - Music Channel**，[原发布视频](https://www.youtube.com/watch?v=or-zAyh4eUg)，文件名 `rollinggirl.mid`。[来源及对齐记录](midi/README.md)。片头和片尾保留扒谱署名与出处。

原曲、录音、歌词及翻译、封面、角色、参考影像和第三方扒谱的版权及相关权益均归各原作者或相应权利人所有。欢迎以本项目原创的 MV 画面、镜头、动画和可视化编排继续二创，请保留署名；这不代表对第三方素材再授权。如有侵权或署名遗漏，请通过本仓库 Issue 或发布本片的 B 站账号私信联系，我会核实并更正或删除。
