# ローリンガール / Rolling Girl

wowaka feat. 初音ミク《ローリンガール》的歌词 PV。所有版本共用音源；从 V2 开始沿用同一份三语词组时间，以《Unhappy Refrain》封面的纸白、浅灰与墨黑为配色参考。V5 在词组内进一步对齐到演唱中的日文字形。

这是非官方的粉丝二创 MV。原曲《ローリンガール》的词、曲和编曲为 **wowaka**，演唱为 **初音ミク**。原曲、录音、歌词与翻译、封面、角色、第三方扒谱等素材的版权及相关权益归各原作者和相应权利人所有。如有侵权或署名遗漏，请通过本仓库的 Issue 或发布本片的 B 站账号私信联系我，我会核实并按要求更正或删除。

欢迎在本片原创的画面、模型、镜头、动画和可视化编排上继续二创。再发布时请保留原曲与使用到的第三方素材署名、出处；这项邀请仅涉及本项目原创的 MV 部分。

**V7.2～V7.8 MIDI 扒谱：Akira Sora & Szistirra - Music Channel**。[作者发布页：Rolling Girl ローリンガール MIDI Version](https://www.youtube.com/watch?v=or-zAyh4eUg)（2014-01-09）。作者说明为 “Free for use with credit!”。从其视频简介下载的[原始 MIDI](midi/rollinggirl.mid)随项目保存；[文件、出处和对齐记录](midi/README.md)。这些版本在片头曲名旁和片尾都印有扒谱作者、MIDI 文件名及原发布视频的地址。

| 版本 | 画面 | 渲染入口 | 成片 |
| --- | --- | --- | --- |
| V1 | 黑底红字，日文和中文逐行显示 | `src/v1/render.cjs` | `output/v1/rolling-girl-pv.mp4` |
| V2 | 专辑封面的黑白灰、下行台阶与手绘少女，三种文字同步高亮 | `src/v2/render.py` | `output/v2/rolling-girl-v2.mp4` |
| V3 | 三个原创矢量姿势、分层运动与重画的台阶；三语分别选字，随唱词高亮 | `src/v3/render.py` | `output/v3/rolling-girl-v3.mp4` |
| V4A · 回字印刷 | 日文铅字、灰色错印和无限放大的「回」字孔，全片无人物 | [src/v4a/render.py](src/v4a/render.py) | [V4A 成片](output/v4a/rolling-girl-v4a.mp4) |
| V4B · 无人通道 | 镜头沿地下通道的四个转角前行，每拐一次，又见到同一个「07」 | [src/v4b/render.py](src/v4b/render.py) | [V4B 成片](output/v4b/rolling-girl-v4b.mp4) |
| V5 · 折纸台阶 | 左侧逐字跟唱；右侧墨黑纸球随鼓点回弹，在四级折纸台阶上滚动 | [src/v5/render.py](src/v5/render.py) | [V5 成片](output/v5/rolling-girl-v5.mp4) · [22 秒副歌](output/v5/rolling-girl-v5-preview.mp4) |
| V6.0 · 回转（样片） | 三种「回」字动作，各做平面墨印和薄纸字模；24 根短柱随原音跳动 | [src/v6/render.py](src/v6/render.py) | [六支 10 秒样片](#v60回转六支样片) |
| V6 重构 · 复写 | 在石墨拓印的琴键和自动钢琴纸卷上排词；每唱一次「もう一回」，纸上就多留一道字 | [src/v6/recut/render.py](src/v6/recut/render.py) | [25 秒副歌](output/v6/recut/rolling-girl-v6-carbon-chorus.mp4) · [全曲](output/v6/recut/rolling-girl-v6-carbon.mp4) |
| V6.1 · 踊り場（楼梯平台） | 绕方井折返的八段楼梯；同一扇门在两声「もう一回」之间从 01 变为 02 | [src/v6/v6.1/render.py](src/v6/v6.1/render.py) | [全曲](output/v6/v6.1/rolling-girl-v6.1-landing.mp4) · [22 秒副歌](output/v6/v6.1/rolling-girl-v6.1-landing-chorus.mp4) |
| V6.2 · 眩暈回廊 | 镜头在不同楼梯、回廊和天井中连续翻转 | [入口](src/v6/v6.2/render.py) | [全曲](output/v6/v6.2/rolling-girl-v6.2-revolutions.mp4) |
| V6.3 · 見通し | 镂空方形长廊、频谱和可弹奏的角落立式钢琴 | [入口](src/v6/v6.3/render.py) | [全曲](output/v6/v6.3/rolling-girl-v6.3-register.mp4) |
| V6.4 · 鍵路 | 音条从右侧滑到便携小琴的 25 个实体键 | [入口](src/v6/v6.4/render.py) | [全曲](output/v6/v6.4/rolling-girl-v6.4-keyway.mp4) |
| V6.5 · 全幅谱 | 左侧 152 柱占 38.2%，小琴与长谱面占 61.8% | [入口](src/v6/v6.5/render.py) | [全曲](output/v6/v6.5/rolling-girl-v6.5-wide-score.mp4) · [22 秒副歌](output/v6/v6.5/rolling-girl-v6.5-wide-score-chorus.mp4) |
| V7 · 折返 | 镜头穿行于纸折带、台阶和镂空印版之间；三语字幕随唱词从侧面或字心穿过镜头 | [src/v7/render.py](src/v7/render.py) | [完整正片](output/v7/rolling-girl-v7.mp4) · [22 秒副歌](output/v7/rolling-girl-v7-chorus.mp4) |
| V7 · 声紋 | 青绿色主唱音高跟着日文唱字走；五行伴奏谱显示贝斯、伴奏和鼓组 | [入口](src/v7/vocal-score/render.py) | [全曲](output/v7/vocal-score/rolling-girl-v7-vocal-score.mp4) · [20 秒分轨试听](output/v7/vocal-score/rolling-girl-v7-vocal-score-listen.mp4) |
| V7.2 · 折页出口 | 七行 MIDI 总谱和三语歌词居前；墨绿实唱线与扒谱旋律并读，尾声推开折纸方门 | [入口](src/v7/v7.2/render.py) | [全曲](output/v7/v7.2/rolling-girl-v7.2-folded-exit.mp4) · [19 秒看点](output/v7/v7.2/rolling-girl-v7.2-preview.mp4) · [完整尾声](output/v7/v7.2/rolling-girl-v7.2-ending.mp4) |
| V7.3 · 青蓝印记 | 白纸上的深青蓝、黑纸上的亮青蓝；谱面先退净，独立片尾卡在曲终后多停 5 秒 | [入口](src/v7/v7.3/render.py) | [全曲](output/v7/v7.3/rolling-girl-v7.3-blue-imprint.mp4) · [尾声预览](output/v7/v7.3/rolling-girl-v7.3-ending.mp4) · [片尾实帧](output/v7/v7.3/rolling-girl-v7.3-endcard.png) |
| V7.4 · 薄荷青 | 明亮的蓝绿色谱面与琴键，白纸上用墨字读行名；片尾标记 VERSION / 7.4 | [入口](src/v7/v7.4/render.py) | [全曲](output/v7/v7.4/rolling-girl-v7.4-miku-mint.mp4) · [9 秒副歌](output/v7/v7.4/rolling-girl-v7.4-chorus.mp4) · [片尾实帧](output/v7/v7.4/rolling-girl-v7.4-endcard.png) |
| V7.5 · 黑纸／白纸 | 两个固定底色；英文译词按日文词义高亮；休止音轨收起 | [入口](src/v7/v7.5/render.py) | [白版](output/v7/v7.5/rolling-girl-v7.5-white.mp4) · [黑版](output/v7/v7.5/rolling-girl-v7.5-black.mp4) |
| V7.6 · 分轨套色 | 人声薄荷青，七个声部各有墨色，小琴用琥珀金；四行歌词带阅读标签 | [入口](src/v7/v7.6/render.py) | [白版](output/v7/v7.6/rolling-girl-v7.6-white.mp4) · [黑版](output/v7/v7.6/rolling-girl-v7.6-black.mp4) |
| V7.7 · 开口时 | Miku 开口才出现右上人声谱；底部实体琴、音条和琴盖统一用人声蓝绿 | [入口](src/v7/v7.7/render.py) | [白版](output/v7/v7.7/rolling-girl-v7.7-white.mp4) · [黑版](output/v7/v7.7/rolling-girl-v7.7-black.mp4) |
| V7.8 · 对词 | 前奏只留一张署名卡；中文按日文词义跳亮；BPM 旁四格报拍 | [入口](src/v7/v7.8/render.py) | [白版](output/v7/v7.8/rolling-girl-v7.8-white.mp4) · [黑版](output/v7/v7.8/rolling-girl-v7.8-black.mp4) |

## V7.8：对词

[纸白正片](output/v7/v7.8/rolling-girl-v7.8-white.mp4) · [墨黑正片](output/v7/v7.8/rolling-girl-v7.8-black.mp4) · [两版实帧对照](output/v7/v7.8/rolling-girl-v7.8-reading.jpg)。[白版 15 秒预览](output/v7/v7.8/rolling-girl-v7.8-white-preview.mp4)和[黑版 15 秒预览](output/v7/v7.8/rolling-girl-v7.8-black-preview.mp4)都直接截自正片 **0:25.50–0:40.50**，可以连着看完标题退场和第一句歌词。

前奏在同一张卡上排下曲名、wowaka feat. 初音ミク、MIDI 扒谱者 **Akira Sora & Szistirra**、文件名和出处，镜头切换时文字不换。日文曲名和歌姬名沿用片尾与正片歌词的 M PLUS 1p ExtraBold；拉丁字使用片尾的 Archivo，`feat.` 和日文姓名分别按各自字形排版。第一声人声在 **0:29.52** 进入。尾部保留五秒署名，版本标为 **VERSION / 7.8**。

中文保留本地 LRC 的原文，把 28 句排为 37 个可读片段，手工标出 143 处有对应唱词的中文词组。中英文共用半透明蓝绿底纹；遇到中日语序不同，色块会跳到对应位置。例如 **0:36.624「夢」亮“梦”，0:37.844「見て」回到“做着”**；「問題ない」先亮“问题”再亮“没有”。标点、空拍和译者补出的意象保留在句中，不分配虚构的唱字时间。[可编辑的日中对应表](src/v7/v7.8/chinese.tsv) · [中文词组、日文原字和毫秒时标](output/v7/v7.8/rolling-girl-v7.8.zh.words.json) · [中文字幕 SRT](output/v7/v7.8/rolling-girl-v7.8.zh.srt) · [英文时标](output/v7/v7.8/rolling-girl-v7.8.en.words.json) · [英文 SRT](output/v7/v7.8/rolling-girl-v7.8.en.srt)。

**195 BPM** 右侧的四枚小刻度随总谱判定线逐拍点亮，常驻的方框标出小节第一拍。第一记钢琴和弦是影片零点，四分音符间隔 **307.692 毫秒**，与原 MIDI 共用同一个时钟；节拍器只改变画面，不混入点击声。

```powershell
uv run --no-project --python 3.13 src/v7/v7.8/render.py
uv run --no-project --python 3.13 src/v7/v7.8/review78.py
uv run --no-project --python 3.13 src/v7/v7.8/verify78.py
```

渲染入口支持 `--theme white` 或 `--theme black`。修改排字后可用 [make_cards78.py](src/v7/v7.8/make_cards78.py) 重建首尾字版；日常渲染直接使用随库保存的字版。

## V7.7：开口时

[纸白正片](output/v7/v7.7/rolling-girl-v7.7-white.mp4) · [墨黑正片](output/v7/v7.7/rolling-girl-v7.7-black.mp4) · [间奏与人声回归的两版实帧](output/v7/v7.7/rolling-girl-v7.7-voice-and-piano.jpg)。[白版预览](output/v7/v7.7/rolling-girl-v7.7-white-preview.mp4)和[黑版预览](output/v7/v7.7/rolling-girl-v7.7-black-preview.mp4)连续保留 **0:47.5–1:02.5**：先听到上一句收声，再看到小琴在间奏中击键，最后是 Miku 重新开口。

右上的标题、音名、格线、实唱曲线和 MIDI 对照只在唱段出现。用[实唱音高和日文唱字的交集](src/v7/v7.7/vocal77.py)确认入口：**0:29.52** 第一次开口，**0:49.25–0:59.06** 以及 **1:38.28–1:48.299** 两段间奏里只留下走廊。面板从起音后用 0.20 秒淡入，尾音最后 0.18 秒淡出；短于约 0.4 秒的换气保留面板，音高曲线仍在未测到人声的位置断开。

底部小琴与人声曲线共用蓝绿底色：白纸上是 **#2BB5A1**，黑纸上是 **#84EBD2**。琴盖镶边在休止时保留底色，键面、触点和滚动音条在实际 MIDI 击键时一起提亮。中间七个声部仍各用 V7.6 的颜色并随休止收放，四行歌词和英语按词义高亮也沿用上版。[英文字幕 SRT](output/v7/v7.7/rolling-girl-v7.7.en.srt) · [英文逐词对应 JSON](output/v7/v7.7/rolling-girl-v7.7.en.words.json)。两版均为 1080p60，原曲结束后保留 5 秒片尾署名。

```powershell
uv run --no-project --python 3.13 src/v7/v7.7/render.py
uv run --no-project --python 3.13 src/v7/v7.7/review77.py
uv run --no-project --python 3.13 src/v7/v7.7/verify77.py
```

单独重出其中一支时，在渲染命令后加 `--theme white` 或 `--theme black`。

## V7.6：分轨套色

[纸白正片](output/v7/v7.6/rolling-girl-v7.6-white.mp4) · [墨黑正片](output/v7/v7.6/rolling-girl-v7.6-black.mp4) · [两版在同一拍的画面与色卡](output/v7/v7.6/rolling-girl-v7.6-paper-carbon.jpg)。[白版副歌](output/v7/v7.6/rolling-girl-v7.6-white-preview.mp4)和[黑版副歌](output/v7/v7.6/rolling-girl-v7.6-black-preview.mp4)均从正片 1:16 连续剪到 1:28，包含两声「もう一回」和小琴击键。

右上实唱音高沿用 V7.5 的薄荷青。中间七行总谱的行标、判定线和音符对应同一声部：键盘钴蓝、和声紫罗兰、吉他铜橙、贝斯叶绿、底鼓胭脂红、军鼓莓紫、踩镲钢青。行标的细竖色条常亮，音符到拍时行标底色、局部判定线和音符一起加深或变亮；音轨收起再回来也保留原色。底部小琴的菱形镶边和两端细刻线带有固定的琥珀金，休止时也可辨认；按键和右侧音条在同一帧亮起。[可编辑配色](src/v7/v7.6/inks76.py)。

左上四行依次为 **RO｜罗马音、JA｜日文、ZH｜中文、EN｜英文**。前三个标签依据实际字形定位，英语继续按日语唱词的意思逐词点亮。英文[整句 SRT](output/v7/v7.6/rolling-girl-v7.6.en.srt)和[逐词时标 JSON](output/v7/v7.6/rolling-girl-v7.6.en.words.json)也单独导出。两支均为 1920 × 1080、60 fps，曲终后保留 5 秒署名。

```powershell
uv run --no-project --python 3.13 src/v7/v7.6/render.py
uv run --no-project --python 3.13 src/v7/v7.6/review76.py
uv run --no-project --python 3.13 src/v7/v7.6/verify76.py
```

默认渲染两个版本；只重出一支时在渲染命令后加 `--theme white` 或 `--theme black`。

## V7.5：固定纸色与英文对词

[纸白正片](output/v7/v7.5/rolling-girl-v7.5-white.mp4) · [墨黑正片](output/v7/v7.5/rolling-girl-v7.5-black.mp4) · [同帧对照](output/v7/v7.5/rolling-girl-v7.5-two-stocks.jpg)。[白版预览](output/v7/v7.5/rolling-girl-v7.5-white-preview.mp4)和[黑版预览](output/v7/v7.5/rolling-girl-v7.5-black-preview.mp4)从 0:28 连续剪到 0:42.5，可看到演唱开始以及音轨进场。两个版本都从第一帧到片尾保持各自的底色。

[英文意译与日文语义映射](src/v7/v7.5/english.tsv)覆盖 28 行歌词，分成 34 个显示片段、199 个英文词次。英语保留自然语序；例如第一声「もう一回」的英文写作 “One more time”，唱到「もう」时先点亮 **more**，再依次点亮 **One** 和 **time**。时标来自已有日文演唱对齐。[整句 SRT](output/v7/v7.5/rolling-girl-v7.5.en.srt) · [逐词时标 JSON](output/v7/v7.5/rolling-girl-v7.5.en.words.json)。

[音轨布局](src/v7/v7.5/rows75.py)读取 MIDI 音符的起止和延音。同轨间隔不超过 2.8 秒就保持展开，长休止渐收，下一次发声之前展开；腾出的高度按比例分给在场声部。约 0:02.5 只有键盘，0:35 有五行，0:40 七行全部出现。可从 [render.py](src/v7/v7.5/render.py) 重渲染，用 [review75.py](src/v7/v7.5/review75.py) 导出预览与字幕，再用 [verify75.py](src/v7/v7.5/verify75.py) 检查两支成片。

## V7.4：薄荷青

[Piapro 的初音ミク角色资料](https://piapro.net/pages/character/)把代表色写作「ブルーグリーン」（蓝绿色）。本版把该页的发色和[初音ミク V6 官方主视觉](https://www.crypton.co.jp/cfm/news/2026/03/09miku_v6)作为配色参考。以下色号是为这支 MV 的黑白纸面选的，并非官方指定色号。

白纸上的击中音符、判定线和琴键面使用 **#39C5B1**，细人声线稍收深至 **#2BB5A1**。黑纸上的高光是 **#84EBD2**，正在击中的行名始终用墨色压在亮色标签上。灰色参考旋律、黑白纸纹和建筑保持原色。片尾右上角改为 **VERSION / 7.4**；全片仍是 1080p60、11,692 帧，原音结束后完整停留 5 秒。

[两版同帧配色对照](output/v7/v7.4/rolling-girl-v7.4-ink-comparison.png)取自 V7.3 和 V7.4 正片同一帧的第一次副歌；[尾声预览](output/v7/v7.4/rolling-girl-v7.4-ending.mp4)连续保留最后一句、方门和完整署名。可以单独调整[谱面配色](src/v7/v7.4/palette74.py)或[片尾排字](src/v7/v7.4/make_card74.py)。

```powershell
uv run --no-project --python 3.13 src/v7/v7.4/render.py
uv run --no-project --python 3.13 src/v7/v7.4/review74.py
uv run --no-project --python 3.13 src/v7/v7.4/verify74.py
```

## V7.3：青蓝印记

这版沿用 V7.2 的演唱时标和同一份公开 MIDI。上方实唱曲线、当前音名、中间七行的判定线与击中音符，以及下方小琴键面和横条，都使用同一套青蓝墨色。纸页和走廊仍保留黑白原色。

**3:07.72**，七行乐谱、行名、小琴和歌词都已退净；**3:07.90** 起，左侧依次印出日／中／英三语曲名、歌姬初音ミク、P 主及词曲编曲 wowaka，以及扒谱作者 **Akira Sora & Szistirra**、文件名 `rollinggirl.mid` 和 YouTube 出处。右侧镜头稍微收远，六级纸阶、方门和完整投影停在同一张纸上。原录音从头播放至 **3:09.867**；此后双声道补静音，片尾卡保持完整 **5.000 秒**。正片共 **11,692 帧，1920 × 1080，60 fps，3:14.867**。尾声预览从正片 **2:57** 连续截到最后一帧。

从仓库根目录运行（沿用 V7.2 的本地原音及入库谱面，无需重新分轨或下载字体）：

```powershell
uv run --no-project --python 3.13 src/v7/v7.3/render.py
uv run --no-project --python 3.13 src/v7/v7.3/review.py
uv run --no-project --python 3.13 src/v7/v7.3/verify.py
```

[片尾排字源文件](src/v7/v7.3/make_card.py)和[三色印版](src/v7/v7.3/assets/endcard-inks.png)随源码保存。日文和拉丁字用项目自带字体，新增中文字用 Noto Sans SC。只有改片尾文字时，才需要用 Pillow 执行排字脚本；可传 `--cjk` 指定 Noto Sans SC 可变字体文件。

## V7.2 怎么读这张谱

左上是跟唱的日文、罗马音和中文译词。右上用青绿色画录音里实际唱出的音高，灰色虚线是扒谱的主旋律，能直接看到滑音和谱面台阶的区别。没有检测到人声就断线；人声停下后，谱面渐渐换成钢琴。中间七行依次是键盘、和声、吉他、贝斯、底鼓、军鼓和镲。和弦中的音符分别绘出；到达左侧判定线时，音符、竖线所在的一小段和对应的行名一起着色。底部小琴只弹第一钢琴声部里落在 C4–C6 的音，不移八度；横条与实体键同帧变色，持续音缓慢收弱。左下 152 根柱仍显示原录音的频谱。

音乐使用本地原录音，MIDI 只提供画面的谱面。对齐时去掉 MIDI 自带的两小节预备拍（2.461536 秒）；第一颗主旋律在原录音的 0:29.538。2:57.22 起，背景长廊过渡到六级折纸踏面和方门，最后一句唱完，留下门与真实投影。署名位置：约 0:05–0:14 与 3:06.5 至片尾。

从项目根目录运行；普通重渲无需联网或重新分轨。只有更换或重建扒谱数据时才需要第一条命令：

```sh
uv run --no-project --python 3.13 src/v7/v7.2/import_midi.py midi/rollinggirl.mid
uv run --no-project --python 3.13 src/v7/v7.2/render.py
uv run --no-project --python 3.13 src/v7/v7.2/review.py
uv run --no-project --python 3.13 src/v7/v7.2/verify.py
```

想先比较 V4，可以看 [28 秒有声同屏对照（左 A，右 B）](output/v4-compare/rolling-girl-v4a-v4b-compare.mp4)，或打开 [同一拍的对照图](output/v4-compare/rolling-girl-v4a-v4b-compare.jpg)。两版也有可单独播放的短片：[单看 A](output/v4a/rolling-girl-v4a-preview.mp4) · [单看 B](output/v4b/rolling-girl-v4b-preview.mp4)。短片从两部成片的同一帧切出，依次选取片头（0:03.20）、主歌错印（0:43.40）、第一遍副歌（1:18.50）、最后一遍副歌（2:46.70）和结尾（3:02.00）。播放器支持章节时可以直接跳段。

## 素材

在项目根目录运行以下命令，需要 Node.js 18 或更新版本。

```sh
node scripts/netease_fetch.cjs 22699098 --out .
node scripts/fetch_cover.cjs
```

下载的 MP3 在 `music/`，原文、中文、罗马音和三语合并 LRC 在 `lyric/`。V2 使用 `cover/unhappy-refrain.jpg` 的 1500 × 1500 原图，`src/v2/matte.png` 指定各个人物在方图中的轮廓。音频、歌词、封面原图及渲染成品保存在本机。

《不为人知的鹅妈妈童谣》中文字幕投稿的[镜头参考笔记](video/BV1WeZzYKEkQ-参考笔记.md)列出了时间码和下一版可试的做法。对应参考片与实帧索引保存在本机的 `video/`。

V3 渲染只需要本地音源、歌词和 `src/v3/`。封面仅供美术对照，人物和建筑全部由路径绘制，全片没有封面裁片。

## 渲染

V2、V3 使用 uv、FFmpeg 和 ffprobe。在项目根目录执行其中一条：

```sh
uv run --no-project --default-index https://pypi.org/simple --python 3.13 src/v2/render.py
uv run --no-project --default-index https://pypi.org/simple --python 3.13 src/v3/render.py
```

默认渲染 1920 × 1080、30 fps。画面优先通过离屏 OpenGL 绘制，视频优先使用 NVENC 编码；没有可用显卡时会回退到 CPU 绘制和 libx264。可用 `--renderer cpu --encoder libx264` 显式指定软件模式。字体和歌曲词组时间均随源码提供，日常渲染只需图形依赖。

试听第一遍副歌可以打开 `output/v2/rolling-girl-v2-chorus.mp4`。重新导出这段预览时，在 V2 命令后添加 `--start 78.38 --end 88.50 --width 1280 --out output/v2/rolling-girl-v2-chorus.mp4`。

V1 需要带 libass 与 libx264 的 FFmpeg，使用 `node src/v1/render.cjs` 生成 1280 × 720 版本。动态 ASS 文件和 MP4 一起写入 `output/v1/`。

## V7：声紋 / Vocal Score

[1080p60 正片](output/v7/vocal-score/rolling-girl-v7-vocal-score.mp4) · [22 秒原混副歌](output/v7/vocal-score/rolling-girl-v7-vocal-score-chorus.mp4) · [20 秒分轨试听](output/v7/vocal-score/rolling-girl-v7-vocal-score-listen.mp4) · [2:27 实帧](output/v7/vocal-score/rolling-girl-v7-vocal-score-frame.png)

青绿色实线是已经唱过的旋律，圆点落在正在唱的音上，浅虚线是随后要唱的部分。上方的日文字和罗马音使用正片同一份字音时间。前奏和无人声的间奏不显示声部；检测不到可信音高时曲线会断开。右下方的 BASS 表示贝斯音高和力度，INST 表示其余伴奏的响度；KICK 方点、SNARE 双划、HAT 叉号记录三种鼓组瞬态，抵达左侧竖线时加重。小琴仍是 V6.4 的混音音符估计，不代表主唱。

HTDemucs 从本地 MP3 估计四条分轨。主唱轨再由 Basic Pitch 选取连续的主要音符，以 Praat 基频补上细微滑音；叠唱处只显示一条估计的主旋律。底鼓、军鼓和镲击按鼓轨的低、中、高频瞬态区分，同拍或音色重叠时可能误分。它们都不是作者工程里的独立音轨或官方谱面。正片始终播放原曲；另附的试听片把原曲 1:18.30–1:22.30 的同组画面放五遍，依次播放人声、鼓、贝斯、其余伴奏和原混音。

左侧仍为 20 Hz–21 kHz、152 柱，改为所有频带使用 **−65 到 −10 dBFS 同一显示范围**。100 Hz 以下只排 15 柱，最低分析窗由 V6.5 的 1.37 秒缩至约 0.34 秒，弱低音不再被逐柱增益抬高。

```powershell
uv run --no-project --python 3.13 src/v7/vocal-score/render.py
uv run --no-project --python 3.13 src/v7/vocal-score/review7.py
uv run --no-project --python 3.13 src/v7/vocal-score/verify7.py
```

日常渲染只读取[已测出的时间序列](src/v7/vocal-score/assets/staves.npz)、[音源校验值与分析参数](src/v7/vocal-score/assets/analysis.json)、本地原音和唱词。重新测量见[四轨分离](src/v7/vocal-score/prepare_tracks.py)、[主旋律参考](src/v7/vocal-score/voice_guide.py)、[音高、鼓点和频谱计算](src/v7/vocal-score/features.py)。四轨 WAV 只用于准备和试听；如需重出试听片，在 review7.py 命令后加 `--stems <四轨目录>`。没有分轨文件时仍可重出原混副歌和实帧，或校验已发布的视频。

## V6.5：全幅谱 / Wide Score

[全曲](output/v6/v6.5/rolling-girl-v6.5-wide-score.mp4) · [22 秒原混副歌](output/v6/v6.5/rolling-girl-v6.5-wide-score-chorus.mp4) · [V6.4 与 V6.5 同拍布局](output/v6/v6.5/rolling-girl-v6.5-wide-score-layout.jpg) · [2:27 原音与成片柱高对照](output/v6/v6.5/rolling-girl-v6.5-bass-0227.png)

按 1280 设计宽度计算，两侧各留 24，频谱从 x=24 到约 495，音条最右到 x=1256。柱间距从 0.53 缩到 0.42，柱身从约 2.51 加宽到 2.68；小琴与音条共用原来的 2,842 个起音。频谱每秒更新 120 次。V6.5 为了突出各频带的变化，逐柱估计显示范围，因此柱高不能直接比较不同频带的绝对强弱。上图的上半取自 MP3，下半直接量自解码后的成片像素。

```powershell
uv run --no-project --python 3.13 src/v6/v6.5/render.py
uv run --no-project --python 3.13 src/v6/v6.5/review65.py
```

## V7：折返 / Afterimage

[全曲 1080p60](output/v7/rolling-girl-v7.mp4) · [连续副歌 720p60，原曲 1:14–1:36](output/v7/rolling-girl-v7-chorus.mp4) · [六格成片实帧](output/v7/rolling-girl-v7-frames.jpg)

V7 从《不为人知的鹅妈妈童谣》的[前后景交焦与灰色纸面](video/BV1WeZzYKEkQ-参考笔记.md)取材。JVKE《this is what winter feels like》V5.4 的侧穿和 V5.5 的正穿用于两种句尾动作；成片里的折带、镂空纸页、墨印与纸纹都由本版生成，没有使用两支参考片的画面。完整镜头表在 [camera.py](src/v7/camera.py)。

第一遍副歌原曲 **1:18.740** 落下第一枚「回」印，**1:19.827** 第二声「もう」唱起时，第一句从侧边放大失焦，下一句在中间读清。**1:20.574** 唱到第二个「回」，远处的印面进入焦距；句尾镜头穿过歌词中「回」的字孔。第二遍副歌在纸白上印黑，第三遍回到墨底。最后一句停在纸面中央。日文与罗马音沿用 V5 的 370 个字音时标；中文按语义对应，并在对应唱段内逐字推进。读词时保持三语可见，句尾才允许字面越过近裁面。

从仓库根目录运行，需要 OpenGL 3.3、FFmpeg / ffprobe、本地音源与三语 LRC。完整导出后，Windows 会打开资源管理器并选中实际的输出文件。

```powershell
uv run --no-project --python 3.13 src/v7/render.py
uv run --no-project --python 3.13 src/v7/review.py
uv run --no-project --python 3.13 src/v7/verify.py
```

渲染命令支持 `--start`、`--end`、`--out`、`--width`、`--fps`，以及 `--stills 目录 --at 78.94,79.91,81.24`。审核脚本从成片截取预览和实帧；校验脚本检查逐字时标、唱词边距、字面穿到镜头后方，以及成片与原音的对齐。

## V6.1：踊り場 / Landing

[1080p60 全曲](output/v6/v6.1/rolling-girl-v6.1-landing.mp4) · [连续 22 秒有声副歌](output/v6/v6.1/rolling-girl-v6.1-landing-chorus.mp4) · [九格成片实帧](output/v6/v6.1/rolling-girl-v6.1-landing-prints.jpg) · [可编辑楼梯井模型](src/v6/v6.1/assets/switchback.glb)

摄像机面对的是同一座建筑：近处能看到踏步和门牌，穿过两道门框是方窗，俯拍时楼梯环绕的天井读成「回」。八段楼梯依次下降；楼层、短廊、门牌和天井方孔都在[模型源文件](src/v6/v6.1/stairwell.py)里。石墨短线、纸张颗粒和水泥表面由程序绘制。全片无人，也没有使用旧版的钢琴、纸卷或参考视频画面。

三遍副歌都用楼层做同构剪辑：第一声「もう一回」在 **01**，第二声切到几乎相同位置的 **02**，纸白与墨黑对换，第一句在上方留下淡印。第一次切换在原曲 **1:19.827**，即副歌预览的 **0:05.827**。日文当前唱字用反白活字，罗马音共用它的 370 个起止时标，中文按对应唱段逐字点亮。尾句从 **3:02.250** 起，建筑和字的位置都停住。[镜头表](src/v6/v6.1/edit.py) · [排字与高亮](src/v6/v6.1/letterpress.py)。

在项目根目录运行（需要 FFmpeg、ffprobe、OpenGL 3.3 和本地音源/三语歌词）：

```powershell
uv run --no-project --python 3.13 src/v6/v6.1/render.py
uv run --no-project --python 3.13 src/v6/v6.1/review.py
uv run --no-project --python 3.13 src/v6/v6.1/verify.py
```

渲染支持 `--start`、`--end`、`--width`、`--fps` 和 `--out`；片段须另起文件名。`--stills 目录 --at 78.98,80.16` 导出指定实帧，`--model` 单独重导 GLB。在 Windows 上，完整成片写入并确认非空后，资源管理器会打开并选中实际输出路径；片段与静帧不触发。审核脚本从成片取样，校验脚本检查逐字时标、三次换层、全片解码、音轨同步及预览画面来源。

## V6 重构：复写 / Carbon Copy

[25 秒有声预览（原曲 1:12–1:37）](output/v6/recut/rolling-girl-v6-carbon-chorus.mp4) · [全曲 1080p60](output/v6/recut/rolling-girl-v6-carbon.mp4) · [六格成片实帧](output/v6/recut/rolling-girl-v6-carbon-prints.jpg)

这版把三组八度的琴键画成铅笔拓印。主歌的琴键靠纸边，间奏让带孔纸卷横过整个画面。纸卷的孔位由原音的 36 个音高频带和声音起音生成，用来看节奏，不是演奏谱。[琴键、纸纹和纸卷](src/v6/recut/plates.py)都是程序绘制的二维图形。

预览 **0:06.74** 是第一声「もう一回」，**0:07.83** 第二声在下一行落下，第一声留成灰印。第二遍副歌换成黑纸白墨，第三遍多留一道错开的旧印。到最后一句，字幕停下来，琴键退出，纸上只剩一笔很轻的铅痕。日文和罗马音共用 370 个字音时标；中文按对应词义逐字点亮。[歌词排版与段落](src/v6/recut/sequence.py)。

从项目根目录运行，需要 OpenGL 3.3、FFmpeg、ffprobe、本地音源和三语歌词。全曲渲染成功后，Windows 资源管理器会选中实际写入的成片。旧 V6 样片与这部正片分别存放。

```powershell
uv run --no-project --python 3.13 src/v6/recut/render.py
uv run --no-project --python 3.13 src/v6/recut/review.py
uv run --no-project --python 3.13 src/v6/recut/verify.py
```

第二条命令从成片导出预览和实帧，第三条核对字幕、完整解码成片与预览，并把音轨与本地原音比对。只改排版时可用 `verify.py --timing-only`；试渲染区间时给 `render.py` 传入 `--start`、`--end` 和单独的 `--out`。

## V6.0：回转（六支样片）

同一段 **1:17.500–1:27.500**，每条为 1920 × 1080、60 fps，内含完全相同的立体声 AAC 音轨。样片的 **1.24 秒**与 **2.33 秒**起唱两声「もう」，**3.07 秒**唱到第二个「回」，三种动作都在这个字上归位。甲的字形在纸面转动；乙在相同动作上增加轻微侧翻，能从字孔里看到灰色的切边，静止时两版归位到同一个轮廓。

| 动作 | 甲 · 平面墨印 | 乙 · 薄纸字模 |
| --- | --- | --- |
| a · 双回套转：内字穿过字孔，接替外字 | [V6.0a-甲](output/v6/V6.0a-甲.mp4) | [V6.0a-乙](output/v6/V6.0a-乙.mp4) |
| b · 双回接力：两枚字沿相反的弧线换位、换墨 | [V6.0b-甲](output/v6/V6.0b-甲.mp4) | [V6.0b-乙](output/v6/V6.0b-乙.mp4) |
| c · 拆字成形：外框转成菱形，内框拆为四笔再扣回 | [V6.0c-甲](output/v6/V6.0c-甲.mp4) | [V6.0c-乙](output/v6/V6.0c-乙.mp4) |

左栏共用 V5 的三语排版和逐字时标。右侧是[矢量字模与纸边](src/v6/cuts.py)；[动作](src/v6/motions.py)从同一组唱词取时。[频谱](src/v6/spectrum.py)以原音为输入，按对数分成 24 个频带，低频使用长窗，高频使用短窗，逐柱快起慢落。样片渲染在最后将同一条音轨直接封装进六个文件。

从仓库根目录运行，需要原音、三语歌词、随库字体、uv 及 FFmpeg：

```sh
uv run --no-project --default-index https://pypi.org/simple --python 3.13 src/v6/render.py
uv run --no-project --default-index https://pypi.org/simple --python 3.13 src/v6/verify_samples.py
```

单独重出一支时，例如在渲染命令后加 `--motif b --finish paper`。默认输出到 `output/v6/`；支持 `--outdir`、`--scratch`、`--renderer cpu` 和 `--encoder libx264`。这个入口只输出十秒样片。

## V5：折纸台阶

[完整正片](output/v5/rolling-girl-v5.mp4) 为 1920 × 1080、原生 60 fps。[连续 22 秒预览](output/v5/rolling-girl-v5-preview.mp4) 取自原曲 1:15–1:37，包含第一次副歌两声「もう一回」；另有 [1:20.05 的实帧](output/v5/rolling-girl-v5-frame.jpg)、[日文逐字 LRC](output/v5/rolling-girl-v5.ja.enhanced.lrc) 和[可编辑的 3D 模型](src/v5/assets/paper-steps.glb)。GLB 中纸阶、球身和露白的纸缝可分别选取，纸球的两部分共用一个父节点。

构图参考《翻转宇宙》的固定分栏、《夜纺》的纸面线刻和 TSAR《鏡面の波》的物体跟拍。用本曲封面的纸白 `#F0F0F0`、灰 `#CDCDCD`、墨黑 `#05090A` 组织明暗；没有使用任何参考成片像素、第三方模型或人物图。纸阶由一张有厚度的折面构成；纸球的弹起及转动分别取自原音轨低频和较高频瞬态，副歌的大步落阶另对齐到唱词。[建模](src/v5/models.py) · [灯光和运动](src/v5/sculpture.py) · [声音分析](src/v5/sound.py)。

左栏日文与罗马音按 28 句、137 个词组、370 个日文字形或拗音组合跟唱：当前字为墨黑，字下短线在唱音期间推进。中文译词按语义配对，再按该段实际发声时长顺序点亮。中文没有独立的中文演唱时标。日文时标由分离人声和 MMS 强制对齐得到；标点不占时间，`ちゃ` 等拗音合为一次。三遍副歌的长音用同一旋律的另外两遍校核。[字音映射](src/v5/readings.py) · [毫秒边界](src/v5/characters.json)。

从仓库根目录运行（平时渲染不需要语音模型，也不需要 Blender）：

```sh
uv run --no-project --default-index https://pypi.org/simple --python 3.13 src/v5/render.py
uv run --no-project --python 3.13 src/v5/review.py
uv run --no-project --default-index https://pypi.org/simple --python 3.13 src/v5/verify.py
```

单独重导模型可运行 `uv run --no-project --default-index https://pypi.org/simple --python 3.13 src/v5/export_model.py`。若主动修改读音并从头重算，在装有 HTDemucs 的环境用 `prepare_stem.py 原始音频 临时人声.wav`，再在 PyTorch/Torchaudio 2.7.1、NumPy 环境用 `align_chars.py 临时人声.wav` 更新时标；人声文件不进仓库。

## V4A 和 V4B

两部成片均为 1920 × 1080、30 fps。使用 V3 的日文 M PLUS 1p ExtraBold、中文 Noto Sans SC 和罗马音 Archivo 三套字体子集，以及同一份 28 行、137 个日文词组的对齐数据。中文按词义对应，罗马音下划线随当前词组时长推进。两版只读取 V3 的字库和唱词排版数据；不加载任何旧版场景、人物 SVG 或封面裁片。

- **A**：[press.py](src/v4a/press.py) 用真实字形的矢量轮廓制作印版。0:46 左右，第一次的灰色逗号留在第二次落印的句号后；1:19.83 进入前一枚「回」的字孔，迎面仍是同一枚字；3:02.25 字孔停止移动，纸面留白。
- **B**：[passage.py](src/v4b/passage.py) 把三次副歌的第二声「もう」分别放在转角上。[材料原画](src/v4b/materials.py) 绘制水泥分缝、卷帘、灯具和 07 路标，[场景着色器](src/v4b/gallery.sksl) 按真实的墙、地面、天花板和横梁交点绘制透视。3:02.25 摄影机完全停下，字幕继续唱完最后一句。

从仓库根目录重新渲染或导出对照（需要 uv、FFmpeg、ffprobe，以及 `music/` 和 `lyric/` 的本地素材）：

```sh
uv run --no-project --default-index https://pypi.org/simple --python 3.13 src/v4a/render.py
uv run --no-project --default-index https://pypi.org/simple --python 3.13 src/v4b/render.py
uv run --no-project --default-index https://pypi.org/simple --python 3.13 src/v4_common/review.py
```

两部可分别使用 `--start`、`--end`、`--width`、`--out` 渲染片段，或用 `--stills 目录 --at 46.7,79.9,183.3` 导出指定秒数的画面。片段必须另起文件名。对照脚本也可用 `--only v4a`、`--only v4b` 分别剪预览，已有两条预览时再用 `--only compare` 合成同屏。

## V3 的人物与字体

人物原画分别是[坠落伸手](src/v3/art/drift.svg)、[单脚平衡](src/v3/art/poise.svg)、[坐下抱膝](src/v3/art/fold.svg)。SVG 可以直接在浏览器或矢量编辑器中打开。每个顶层分组是一层原画；`artwork.py` 定义旋转支点，`stage.py` 安排镜头与运动。纸面为 `#F0F0F0`，浅灰为 `#CDCDCD`，墨黑为 `#05090A`。

| 文字 | 字体设置 | 画面里的处理 |
| --- | --- | --- |
| 日文 | M PLUS 1p ExtraBold · 800 | 方整的假名承担大字和落阶动作；当前唱词黑底反白，标点悬在字块外。 |
| 中文 | Noto Sans SC · 735 | 较小字号仍能辨认密集汉字，译文保持固定基线，按语义点亮对应译词。 |
| 罗马音 | Archivo · 720，宽度 92% | 略窄的小写字给长音节留空间；当前词加深，下划线随该词时长推进。 |

三套字都是随版附带的静态子集，无需在系统安装。原字体的 OFL 许可位于 [fonts/](src/v3/fonts)。[prepare_fonts.py](src/v3/prepare_fonts.py) 固定了原文件版本和校验值；若扩充歌词字符，可用 `uv run --no-project --python 3.13 src/v3/prepare_fonts.py <临时字体目录>` 重建子集。V3 使用自己的 `timing.json`、`phrasing.json`，共 28 行、137 个日文词组。换行和换页都等上一词的尾音结束；只有遇到空拍，下一句才会提前排上纸面。

有了 V3 完整成片后，用 `uv run --no-project --python 3.13 src/v3/review.py` 导出 [20 秒预览](output/v3/rolling-girl-v3-preview.mp4) 和 [0:46.700 的原尺寸画面](output/v3/rolling-girl-v3-frame.png)。预览依次取自 V3 成片的 0:43.4–0:49.4、1:18.6–1:27.6、3:02.0–3:07.0，能直接对比主歌重复、副歌下落和最后静止的字。成片和预览默认留在本机，源码可独立纳入 Git。

## V2 的词组和画面

`src/v2/phrasing.json` 将原始 LRC 切成日文词组和对应的罗马音，并把中文短语关联至这些词组。同一个日文词组可以点亮中文的不同位置，以适应译文语序。`src/v2/timing.json` 记录从音轨起点算起的每个词组的起止毫秒。时间来自分离人声和 MMS 强制对齐，结合音量收尾，并对三遍副歌的重复句做了节奏校正。网易云提供的是行时间。

普通编辑可以直接调整 `timing.json` 中的一对毫秒值，再重新渲染。若需要从头计算，使用同一首歌的、保留原始起点的完整人声 WAV，在装有 PyTorch / torchaudio 2.7.1 和 NumPy 的环境中运行 `python src/v2/align.py vocals.wav src/v2/timing.json`。模型使用 MMS_FA 的本地缓存或在首次运行时下载。

`stage.py` 编排镜头和人物，`lyrics.py` 控制排版与高亮。日文与罗马音使用 Zen Maru Gothic Black，中文使用 Noto Serif SC（思源宋体同源字形）的 610 字重子集。字体及其 OFL 许可位于 `src/v2/fonts/`。
