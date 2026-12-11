# 项目约定

每次在 Windows 11 上成功渲染一部完整 PV，确认最终视频已写入且非空后，立即打开文件资源管理器，用该视频的绝对路径选中它，无需等用户提醒。在交付回复中也给出成片的绝对路径。

路径取自本次渲染的实际输出（包括自定义 `--out`），不要写死版本号，也不要按修改时间猜测。同一次任务渲染多部成片时，每部完成就定位一次。临时试渲染、抽帧和渲染失败时不触发。

PowerShell 示例（`$outputVideo` 为本次渲染的实际输出路径）：

```powershell
$video = Get-Item -LiteralPath $outputVideo -ErrorAction Stop
if ($video.PSIsContainer -or $video.Length -eq 0) { throw "无有效成片：$outputVideo" }
Start-Process -FilePath explorer.exe -ArgumentList ('/select,"{0}"' -f $video.FullName) -ErrorAction Stop
$video.FullName
```
