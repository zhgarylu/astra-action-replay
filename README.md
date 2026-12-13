# 用 Astra 6.3 复刻《叶问》打戏

**把一场打戏拆成每个人的骨骼动作，再换一批演员、换一个场景，看原来的节奏能留下多少。**

以《叶问》“我要打十个”片段为例。我们把约一分钟的片段拆成 10 段，选其中两段交给 HappyWan 和 Seedance 2.5。四人合围时，HappyWan 的切镜更接近原片。连续挥拳时，能看出差距的却是搭档低头的那一刻。

**[下载本期成片 · 1080p · 2 分 12 秒](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/episode-1080p.mp4)**　·　[全部 34 条视频与中间数据](docs/media.md)　·　[打包下载 10 段纯骨骼](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/pose-01-10.zip)

[![第 8 段，从左到右是原片叠加、纯骨骼和 HappyWan 真人样片](assets/episode-01/process.gif)](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/08-trio-happywan.mp4)

**左看骨架有没有跟错人，中间看模型收到的动作，右看 HappyWan 的复刻。** 这是第 8 段从侧面切到俯拍的慢放节选。点击动图可下载完整三栏慢放。

| 跟着这期做 | 输入与中间产物 | 查看结果 |
|---|---|---|
| ① 读懂走位 | [18 段动作时间表](docs/episode-01-timeline.md) | [全员动作分析](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/analysis-normal.mp4) |
| ② 检查腕点 | [叠加检查 · 半速](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/overlay-half.mp4) · [逐帧数据](docs/media.md#从检测数据到骨骼线) | [全片纯骨骼](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/pose-full.mp4) |
| ③ 看四人合围 | [第 8 段骨骼](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/pose-08.mp4) · [实测提示词](docs/media.md#实测提示词) | [HappyWan](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/08-happywan.mp4) · [Seedance](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/08-seedance.mp4) · [四格慢放](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/08-quad.mp4) |
| ④ 看连续挥拳 | [第 10 段骨骼](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/pose-10.mp4) · [半速输入](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/10-pose-half.mp4) | [双模型四格](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/10-quad.mp4) · [复速实验](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/10-speed-quad.mp4) |

[复制两段提示词](prompts/astra.md) · [本地运行](docs/local.md) · [看第 8、10 段实测](docs/case-study.md) · [打开验收表](examples/review.csv)

## 先选一种做法

| 你现在想做什么 | 从哪里开始 | 能得到什么 |
|---|---|---|
| 直接让 Astra 6.3 帮忙 | 在能读写文件、运行 Python 和 FFmpeg 的工作区，依次使用[两段提示词](prompts/astra.md) | 第一段产出骨骼和检查视频，第二段安排生成与对比 |
| 先看看什么叫“跟上了” | 跑下方 3 秒双人示例，无需权重或 API 密钥 | 一段故意错开 6 帧的四格慢放 |
| 用自己的排练录像 | 看[本地教程](docs/local.md)，从一个 3–6 秒的镜头开始 | 可修改的关节坐标、检查表、黑底 MP4 |
| 已有骨骼视频 | 直接改[视频模型提示词](prompts/video.md) | 角色、反应、镜头和时间点都有示例 |

**工具怎么分工？** 这期用 Astra 6.3 编排任务，YOLOv8 Pose 检测人物与关节，RTMPose 复核局部姿态，脚本跟踪和绘制骨架。遮挡和快速换手处另做了关键帧校准。HappyWan 和 Seedance 2.5 负责生成真人样片。

仓库里的程序只处理本地文件。视频生成需要你自己的服务或已接入模型的工作区。没有接入时，照样能完成骨骼提取，再把黑底视频和提示词带到生成界面。无需把账户密钥写进提示词。

## 跑一个不用模型的例子

![原创双人排练示意，从左到右依次为原始动作、骨骼叠加检查和黑底纯骨骼](assets/workflow.gif)

*上图用原创双人排练示意整个提取流程。左边是输入，中间用来查错，右边才交给视频模型。动作来自预设坐标，图中没有电影画面或模型生成结果。*

需要 Python 3.10+、FFmpeg 和 ffprobe。以下命令从仓库根目录执行，Windows 激活方式见[环境准备](docs/local.md)。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python replay.py demo runs/demo
```

打开 `runs/demo/quad.mp4`。左上是原动作，右上是纯骨骼，左下是叠加检查，右下故意把蓝衣演员的回应推迟了 6 帧。把播放器停在 **第 4 秒**，也就是动作时间 1 秒。红衣演员的手已经举起来了，对照右下角，看看蓝衣演员的手还差多少。

这一步只验证绘制、同步和导出。要从真实视频识别人，需要另装姿态推理依赖和权重。

### 用本期数据直接重画第 8 段

下载[校准后的骨骼坐标](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/skeleton-frames.zip)，将 ZIP 放到仓库根目录。装好上面的基础依赖后，运行下面这行就能画出 113 帧纯骨骼。把编号改为 `10` 并更换输出文件名，就能看连续挥拳。整个过程无需电影源文件或模型权重。

```bash
python redraw.py skeleton-frames.zip 8 runs/08.mp4
```

想知道每条线从哪里来，可以对照[原始检测、姿态复核与绘制坐标说明](docs/media.md#从检测数据到骨骼线)。

## 用自己的片段做一次

### 1. 给每段动作留一个结尾

先选一段自己拍摄或获准使用的双人排练。保留准备、动作、搭档反应和收势。主角刚抬手就把片段剪断，模型得到的参考里也就没有搭档之后的反应。

在第 8 段里，我们把跨步、四人靠近和切俯拍留在同一个片段里。**分段和切镜是两回事。** 一段可以包含多个机位，每次硬切都要重新确认人物。

### 2. 先看骨架有没有跟错人

复制[第一段提示词](prompts/astra.md)，或按照[本地命令](docs/local.md)提取。先打开 `check.mp4`，暂停在两人手臂交叉的地方。

- 盯住青绿色骨架的一个亮点，往前倒几帧，确认它原来属于谁。
- 走到手伸得最远、开始折返、收回身前这三个位置。亮点如果跳到搭档身上，先修这一段。
- 切镜后重新核对主角。看不见的关节可以留空，别用长距离插值把两只手连起来。

确认后只取 `skeleton.mp4`。保持原片画幅和帧率，黑底、无字、无声。颜色用来分角色，手腕亮点表示位置。握拳、张手、视线和前后遮挡要靠文字补充。

### 3. 把“谁先动、谁回应、何时切镜”写清楚

把纯骨骼 MP4 放进视频模型的参考视频栏。先指定骨架和演员的对应关系，再按**片段内时间**描述动作。下面是第 10 段的写法。

> 青绿色骨架对应红衣演员，搭档穿蓝衣。两名成年特技演员在明亮的排练厅做无接触表演。约 0.92 秒，红衣向左挥手后收回，蓝衣先后仰再低头。2.17 秒切到俯拍。始终呈现真人，不显示骨骼线、圆点和文字。

换片段时，连同人物位置和时间一起改。可以先出 480p 短样片。详细的[多人版、双人版、半速版](prompts/video.md)可以直接改写。

### 4. 用同一个时钟验收

两条样片从各自第一帧开始，统一四分之一速度播放。先看人数、走位和切镜，再看主角换手与搭档反应。把每个动作分别拉伸到对齐，会把想测的误差也一起消掉。

[![第 10 段四格慢放，左上原片，右上纯骨骼，左下 HappyWan，右下 Seedance 2.5](assets/episode-01/quad.gif)](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/10-quad.mp4)

**先看左上角搭档低头的时刻，再对照下面两格。** 在[完整四格慢放](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/10-quad.mp4)的第 7.33 秒暂停，或打开[六个动作时点大图](assets/episode-01/10-beats.jpg)。想看放慢骨骼输入的效果，可以对照[复速前后关键帧](assets/episode-01/10-speed.jpg)。

| 观察点 | 本次结果 | 下次怎么查 |
|---|---|---|
| 第 8 段，切到俯拍 | 原片 2.84 秒，HappyWan 2.79 秒，Seedance 3.42 秒 | 找到新机位出现的第一帧 |
| 第 10 段，搭档低头 | 约 1.83 秒，Seedance 更接近原片 | 同时看主角手腕和搭档头部 |
| 第 10 段，半速输入再复速 | 扬手更像，另一只手仍没完全跟上 | 比较伸出、折返和收回，分别记结果 |

这次我更喜欢 HappyWan 的整体打戏节奏，但没有证据说明它能还原每一拳。每种条件只观察了一条交付样片，提示词也提供了动作和切镜信息。[完整记录](docs/case-study.md)列出了我们测了什么、没测什么。

## 出问题先看哪一层

| 现象 | 先做什么 |
|---|---|
| 检查版已经串手了 | 修正主角编号和腕点，再重新渲染，不用重跑检测 |
| 骨架正确，生成结果出现彩色线条 | 确认传的是纯骨骼文件，提示词明确从首帧开始显示真人 |
| 主角动作像，搭档在等 | 单独写搭档的起始姿态、反应时刻和结束位置 |
| 快速动作被合并 | 先检查原始腕点，再试[半速输入和两倍复速](docs/local.md#半速实验) |
| 两边越播越偏 | 查帧率、起点和是否有可变帧率素材，不要先改动作速度 |

## 仓库范围

代码、实测提示词和预览图在仓库里。[本期素材库](docs/media.md)按步骤列出了成片、中文字幕、动作分析、纯骨骼分段、模型样片、对照视频、坐标数据和四版封面。大文件放在 [GitHub Release](https://github.com/zhgarylu/astra-action-replay/releases/tag/episode-01)，可按需下载。

电影画面用于本期分析对照。未单独提供无标注的电影源文件、配音干声、模型权重或服务凭据。练习请使用有权处理的素材和原创角色，上传或公开前核对素材的使用范围。

[本地教程](docs/local.md) · [案例复盘](docs/case-study.md) · [动作时间表模板](examples/beats.csv) · [双模型验收表](examples/review.csv)
