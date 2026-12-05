---
name: xiaowu-live-clips
display_name: 小屋直播切片
display_name_en: Xiaowu Live Clips
description: 把直播录像剪为有完整问答或连续唱段的 MP4，适用于讲话与现场弹唱。支持 TS、MP4、原片字幕和独立 SRT。
description_zh: 为大冰的小屋课堂制作讲话和歌手切片，保留同期声，支持字幕和精确导出。
description_en: Select a complete conversational exchange or live performance from local footage and render a captioned MP4.
version: 1.0.0
author: 大冰的小屋课堂作业
---

# 小屋直播切片

课程标签：#大冰的小屋

使用 Python 3 和带 libass、libx264 的 FFmpeg，将 ffmpeg 和 ffprobe 放入 PATH。脚本路径相对本技能目录。

1. 用 `python3 scripts/clip.py scan 输入录像 预览目录` 生成时间索引、分镜图和单声道试听文件。结合原声和画面字幕判断起落点；分镜编号从左至右、从上至下，对应索引秒数。长录像按每小时一页抽样，细查候选附近的原片。
2. 讲话取一个能独立理解的问答，从问题或主语清楚的句子开始，结束在回应的落点。歌手保留一段连续现场声，听清首句起音、末句尾音与间奏。已有同源剪辑表时复核画面和时间再使用。用户委托自动选段时按完整度挑选，指定时间段时按指定范围。记录理由和源片时间。
3. 有清晰画面字幕可直接保留。新字幕写成 UTF-8 SRT，时间相对选段开头。未核定的歌词或人名留空。
4. 用 `python3 scripts/clip.py cut 输入录像 起始秒 结束秒 成片.mp4` 导出；需要烧录字幕时追加 `--srt 字幕.srt`。起止均相对源片开头。工具保留原构图与同期声，输出适合发布的 H.264/AAC MP4。
5. 检查首尾、同步、字幕遮挡及实际时长。需要交发布材料时，从成片抽取清楚的人物帧制作横竖封面，文案带 #大冰的小屋。
