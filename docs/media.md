# 本期素材库 · 从动作分析到真人样片

[返回教程](../README.md) · [案例复盘](case-study.md) · [GitHub Release](https://github.com/zhgarylu/astra-action-replay/releases/tag/episode-01) · [SHA-256 校验表](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/SHA256SUMS.txt)

点表格第一列可下载对应文件。想快速看懂方法，先看 **[2 分 12 秒成片](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/episode-1080p.mp4)**，再把 **[第 8 段四格](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/08-quad.mp4)** 拖到 12 秒。对比左下和右下，看看哪一边先切到俯拍。

[![本期封面，原片、纯骨骼和 HappyWan 复刻](../assets/episode-01/cover.jpg)](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/episode-1080p.mp4)

## 成片与配套资料

| 点击下载 | 时长 | 画幅 | 大小 |
|---|---:|---:|---:|
| [本期完整视频](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/episode-1080p.mp4) | 132.17 秒 | 1920×1080 | 68.1 MB |
| [中文字幕](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/episode-zh.srt) | — | SRT | 4.1 KB |
| [四版封面、讲稿、提示词卡和五份实测提示词](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/extras.zip) | — | ZIP | 3.1 MB |

成片保留旁白。若播放器没有自动加载，手动选择 `episode-zh.srt`。配套包内有 16∶9、4∶3、3∶4、9∶16 四版封面。

## 原片分析与叠加检查

| 点击下载 | 时长 | 画幅 | 大小 |
|---|---:|---:|---:|
| [全员动作分析 · 原速](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/analysis-normal.mp4) | 59.98 秒 | 1920×1080 | 47.9 MB |
| [全员动作分析 · 半速](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/analysis-half.mp4) | 119.91 秒 | 1920×1080 | 49.8 MB |
| [全员动态骨骼 · 原速](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/overlay-normal.mp4) | 59.98 秒 | 1920×1080 | 67.9 MB |
| [全员动态骨骼 · 半速](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/overlay-half.mp4) | 119.91 秒 | 1920×1080 | 69.8 MB |
| [全片纯骨骼](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/pose-full.mp4) | 59.98 秒 | 1920×1080 | 30.6 MB |

配合[动作时间表](episode-01-timeline.md)看分析版，按 18 个动作段落查找场面。叠加版用来查关节有没有跟错人。传给视频模型的是黑底、无字、无声的纯骨骼。分析和对照画面保留了原片内容，未单独提供无标注的电影源文件。

## 十段纯骨骼

**[打包下载 10 段 MP4](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/pose-01-10.zip)**（30.6 MB）。也可以逐段下载。帧号从 1 开始，包含首尾帧。所有片段都是 1920 × 1080，帧率 24000/1001。以下 10 段按生成参考的长度划分，多段动作可放在同一个参考视频中。

| 片段 | 原片帧号 | 帧数 | 时长 | 大小 |
|---|---:|---:|---:|---:|
| [01　开场与腾空](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/pose-01.mp4) | 1–151 | 151 | 6.298 秒 | 3.9 MB |
| [02　连续换向](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/pose-02.mp4) | 152–322 | 171 | 7.132 秒 | 3.5 MB |
| [03　翻滚与起身](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/pose-03.mp4) | 323–494 | 172 | 7.174 秒 | 5.2 MB |
| [04　腾身与转向](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/pose-04.mp4) | 495–628 | 134 | 5.589 秒 | 3.2 MB |
| [05　地面连拳](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/pose-05.mp4) | 629–757 | 129 | 5.380 秒 | 1.3 MB |
| [06　起身与环视](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/pose-06.mp4) | 758–887 | 130 | 5.422 秒 | 1.3 MB |
| [07　翻身与落地](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/pose-07.mp4) | 888–1075 | 188 | 7.841 秒 | 4.3 MB |
| [08　俯身与四面合围](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/pose-08.mp4) | 1076–1188 | 113 | 4.713 秒 | 3.7 MB |
| [09　左右换位](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/pose-09.mp4) | 1189–1301 | 113 | 4.713 秒 | 2.4 MB |
| [10　连续挥拳与收势](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/pose-10.mp4) | 1302–1438 | 137 | 5.714 秒 | 1.8 MB |

## 从检测数据到骨骼线

| 点击下载 | 时长 | 画幅 | 大小 |
|---|---:|---:|---:|
| [逐帧关节检测、复核数据与关键帧记录](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/tracking-data.zip) | — | ZIP | 3.3 MB |
| [校准后的骨骼绘制坐标（10 段 JSONL）](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/skeleton-frames.zip) | — | ZIP | 464.7 KB |

- **检测与复核**　`yolo.jsonl` 和 `rtm.jsonl` 各有 1,438 行。包内还收录了关键帧修订与位置标注。坐标换算见压缩包里的 `README.txt`。
- **校准后的绘制坐标**　每段一个 JSONL，每行一帧。按主角、搭档、背景三组记录线段、头部圆圈和手部亮点。分组不保证身份跨镜头连续。坐标相对 1920 × 816 可见区域，叠回 1080p 时纵坐标加 132。
- 两套数据分别用于研究识别过程和重画骨骼。它们与通用提取脚本的 `poses.json` 格式不同。

安装[基础依赖](local.md)，把 `skeleton-frames.zip` 放在仓库根目录。在这里运行下面两条命令，无需解压、原片、模型权重或服务密钥。脚本会保留已存在的输出文件，重复测试请换文件名。

```bash
python redraw.py skeleton-frames.zip 8 runs/08.mp4
python redraw.py skeleton-frames.zip 10 runs/10.mp4
```

## 实测提示词

| 段号 | HappyWan | Seedance |
|---|---|---|
| 08 | [HappyWan](../prompts/episode-01/08-happywan.txt) | [Seedance 2.5](../prompts/episode-01/08-seedance.txt) |
| 10 | [HappyWan](../prompts/episode-01/10-happywan.txt) | [Seedance 2.5](../prompts/episode-01/10-seedance.txt) |

半速版另用[第 10 段双倍时间提示词](../prompts/episode-01/10-seedance-half.txt)。这是本期实际使用的文本。想换成自己的演员和场景，可从[通用模板](../prompts/video.md)开始。

## 第 8 段 · 俯身与四面合围

先看同一起点的四格，衡量切镜时间。逐镜对齐版调整过时间，只用来比较同一机位内的姿势。

| 点击下载 | 时长 | 画幅 | 大小 |
|---|---:|---:|---:|
| [HappyWan 真人样片](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/08-happywan.mp4) | 5.00 秒 | 854×480 | 3.0 MB |
| [HappyWan 静音版](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/08-happywan-silent.mp4) | 5.00 秒 | 854×480 | 2.9 MB |
| [Seedance 2.5 真人样片](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/08-seedance.mp4) | 5.04 秒 | 854×480 | 3.5 MB |
| [双模型四格慢放](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/08-quad.mp4) | 20.17 秒 | 1728×1188 | 11.2 MB |
| [HappyWan 三栏慢放](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/08-trio-happywan.mp4) | 20.00 秒 | 2592×638 | 7.7 MB |
| [Seedance 原片与样片同步对照](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/08-compare-seedance.mp4) | 5.04 秒 | 1720×560 | 4.1 MB |
| [Seedance 逐镜对齐三栏](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/08-trio-seedance-aligned.mp4) | 16.12 秒 | 1920×480 | 4.9 MB |

<details>
<summary>展开原片、骨骼与 Seedance 的七个时点</summary>

![第 8 段逐时点对照](../assets/episode-01/08-seedance.jpg)

</details>

## 第 10 段 · 连续挥拳与收势

在四格慢放约 **7.33 秒** 暂停，对应片段内约 1.83 秒。看搭档的头部是后仰还是已经低下。

| 点击下载 | 时长 | 画幅 | 大小 |
|---|---:|---:|---:|
| [原片与骨骼叠加四倍慢放](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/10-overlay.mp4) | 22.86 秒 | 2592×672 | 6.5 MB |
| [HappyWan 真人样片](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/10-happywan.mp4) | 6.00 秒 | 854×480 | 3.4 MB |
| [HappyWan 静音版](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/10-happywan-silent.mp4) | 6.00 秒 | 854×480 | 3.3 MB |
| [Seedance 2.5 真人样片](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/10-seedance.mp4) | 6.04 秒 | 854×480 | 3.2 MB |
| [双模型四格慢放](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/10-quad.mp4) | 24.17 秒 | 1728×1200 | 9.7 MB |
| [Seedance 同秒三栏慢放](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/10-trio-seedance.mp4) | 24.17 秒 | 2592×672 | 7.7 MB |
| [Seedance 逐镜对齐三栏](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/10-trio-seedance-aligned.mp4) | 24.50 秒 | 2592×672 | 7.8 MB |

![同一时刻看原片、HappyWan 与 Seedance 的六个动作](../assets/episode-01/10-beats.jpg)

## 第 10 段 · 半速输入再复速

把 137 帧参考放慢到 274 帧，提示词时间同步乘二。模型返回 289 帧，再按 48 fps 播放。四格保留相同时钟，便于检查复速后有没有跟上。

| 点击下载 | 时长 | 画幅 | 大小 |
|---|---:|---:|---:|
| [纯骨骼半速输入](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/10-pose-half.mp4) | 11.43 秒 | 1920×1080 | 2.5 MB |
| [Seedance 半速生成原始结果](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/10-seedance-slow.mp4) | 12.04 秒 | 854×480 | 5.3 MB |
| [Seedance 复速 48 fps](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/10-seedance-restored.mp4) | 6.02 秒 | 854×480 | 3.4 MB |
| [两种输入速度四格慢放](https://github.com/zhgarylu/astra-action-replay/releases/download/episode-01/10-speed-quad.mp4) | 24.17 秒 | 1728×1200 | 10.6 MB |

![原片、原速输入与半速输入复速的六个时点](../assets/episode-01/10-speed.jpg)

[回到教程](../README.md) · [阅读实验局限](case-study.md#能说到哪里)
