# 在本地把视频变成动作参考

[返回首页](../README.md) · [工作区提示词](../prompts/astra.md) · [案例复盘](case-study.md)

下文以一个短片为例。建议先用自己拍摄的 3–6 秒双人排练，人物尽量完整入画，避免开头就互相遮挡。文件名可以换，路径里有空格时加引号。所有命令从仓库根目录执行。

## 环境准备

使用 Python 3.10 或更高版本，推荐 3.12。安装带 libx264 的 [FFmpeg](https://ffmpeg.org/download.html)，保证终端能找到 `ffmpeg` 和 `ffprobe`。示例在 macOS、Python 3.12、FFmpeg 9.0.1 上验证。

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**共同步骤**

```bash
ffmpeg -version
ffprobe -version
python -m pip install -r requirements.txt
python replay.py demo runs/demo
```

如果只有 3 秒的动作，四格视频应为 12 秒。右下角是故意推迟 6 帧的蓝衣搭档。这个示例用预设坐标，不加载识别模型，也不调用视频生成服务。所有输出都写到你指定的位置。重做请换一个目录名，程序会拒绝覆盖已有结果。

## 准备姿态模型

```bash
python -m pip install -r requirements-pose.txt
python -c "from pathlib import Path; [Path(p).mkdir(exist_ok=True) for p in ('input','models','runs')]"
```

1. **必需的 YOLOv8 Pose。** 准备可信来源的 `models/yolo.onnx`，采用 RGB、640 × 640、浮点 0–1 输入，输出 `[1,56,N]`。每个候选包含框、分数和 17 组关节点。普通物体检测权重缺少这些关节。
2. **可选的 RTMPose。** 对照 [MMPose 的 RTMPose 项目](https://github.com/open-mmlab/mmpose/tree/main/projects/rtmpose)，选择 17 点人体模型，输入为 256 高 × 192 宽，输出为 SimCC 的 X、Y 两个张量，末维分别为 384、512。将解压得到的 `end2end.onnx` 放成 `models/rtm.onnx`。本期用的是 RTMPose-m 的 body7 256×192 版本。不确定格式时，先只用 YOLO。
3. **不随仓库分发权重。** 在使用和再分发前核对所选模型的许可。不要加载来源不明的权重。

如果还没有 YOLO ONNX，可以在单独的导出环境参考 [YOLOv8 姿态模型列表](https://docs.ultralytics.com/models/yolov8/)和 [ONNX 导出说明](https://docs.ultralytics.com/modes/export/)自行导出。例如使用以下命令，首次运行可能下载权重及额外依赖。

```bash
python -m pip install ultralytics
yolo export model=yolov8m-pose.pt format=onnx imgsz=640 dynamic=False nms=False
```

将导出的 ONNX 重命名为 `models/yolo.onnx`，回到前面的运行环境。代码按输出形状校验，其他架构的输出即使同名也可能不兼容。本仓库测试用的是已有权重，未包含自动下载器。

## 第一次识别

将素材放到 `input/take.mp4`。用恒定帧率、方形像素、偶数宽高、旋转已实际应用的本地视频。脚本对旋转元数据和帧率差异做基础检查，不能识别所有可变帧率情况。手机可变帧率素材先转成单独的工作副本，再以副本为时间基准。以下示例统一到 24 fps，会改变原始帧号，已是恒定帧率的素材无需转换。

```bash
ffmpeg -n -i input/phone.mov -vf "fps=24,scale=trunc(iw/2)*2:trunc(ih/2)*2,setsar=1" -c:v libx264 -crf 16 -pix_fmt yuv420p -an input/take.mp4
```

单个连续镜头先运行这两行。

```bash
python replay.py extract input/take.mp4 runs/track --yolo models/yolo.onnx
python replay.py render input/take.mp4 runs/track/poses.json runs/check
```

| 文件 | 谁来看 | 怎么用 |
|---|---|---|
| `runs/track/poses.json` | 本地程序 | 每帧每个 ID 的 17 个点，格式为 x、y、分数 |
| `runs/check/source.mp4` | 剪辑者 | 所选帧段的无声工作副本，作为对照基准 |
| `runs/check/check.mp4` | 你 | 左上显示局部帧号，每人头部附近显示 ID |
| `runs/check/review.csv` | 你或工作区 | 对照原片帧号、局部秒数、可见 ID 和腕点疑问 |
| `runs/check/skeleton.mp4` | 视频模型 | 无文字黑底，先选定主角再使用 |

第一次故意不指定主角。打开 `check.mp4`，如果看到主角头上是 `#3`，重新渲染时写 `--hero 3`，不必再跑姿态识别。

```bash
python replay.py render input/take.mp4 runs/track/poses.json runs/final --hero 3
```

检查 `runs/final/check.mp4`，主角应变成青绿色，腕点有白色亮心。其余人物按编号奇偶交替用橙色或蓝色，多人可能同色。**编号只在当前跟踪片段里有效。** 如果主角在同一镜头里丢失后换了编号，也需要在变化处重新指定。

## 多镜头与手腕修正

在一次 24 fps 的本地回归测试里，我们截取了某条样片的第 48–83 帧。原视频第 68 帧换机位，换算到截取段是第 21 帧。下面用 `input/multi.mp4` 代称这条视频。请按自己的剪辑更改数字。

```bash
python replay.py extract input/multi.mp4 runs/multi --start 48 --end 83 --cuts 21 --yolo models/yolo.onnx --rtm models/rtm.onnx
python replay.py render input/multi.mp4 runs/multi/poses.json runs/multi-check
```

- `--start` 和 `--end` 是原视频中从 1 开始计数的帧号，含两端。默认从第 1 帧到结束。长视频按段运行，避免把所有轨迹都留在内存里。
- `--cuts 21 46` 指**局部第 21、46 帧已经是新镜头**。切镜会清掉上一镜的主角选择。切点由你或工作区提供，程序不会猜。多个切点用空格分隔。
- `--threshold` 默认 0.22，调低能保留更多候选，也可能增加误检。`--gamma` 默认 1.0，暗场可以比较 0.7。它只影响检测输入。
- 匹配只使用位置、速度趋势和大小，允许轨迹短时中断，不会自动填补缺失的帧。可见度低于 0.32 的点不画，分数是经验参考。

上面的测试里，主角先是 1 号，切镜后变成 17 号。对应的 [edits.json](../examples/edits.json) 如下。

```json
{
  "hero": {"1": 1, "21": 17},
  "points": []
}
```

```bash
python replay.py render input/multi.mp4 runs/multi/poses.json runs/multi-fixed --edits examples/edits.json
```

**怎么修一个点？** 复制这个文件到 `runs/edits.json`。把 `points` 改成类似 `[[12, 1, 9, 405, 188]]`。这是格式示例，五个数字依次为局部帧号、该帧人物 ID、关节编号、横坐标、纵坐标。原点在源画面的左上，单位是源视频像素。指定时使用 `--edits runs/edits.json`，换一个空输出目录。

| 关节 | 鼻 | 左 / 右肩 | 左 / 右肘 | 左 / 右腕 | 左 / 右髋 | 左 / 右膝 | 左 / 右踝 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 编号 | 0 | 5 / 6 | 7 / 8 | 9 / 10 | 11 / 12 | 13 / 14 | 15 / 16 |

左右均按演员自身区分。修订只影响指定帧的指定点，要求该人物在这一帧已经被检测到。原始 JSON 保持不变。整个人完全漏检时，应先检查光线和候选阈值，或单独处理这个镜头。

`review.csv` 中，`select_hero` 表示未选主角，`missing_hero` 表示已选编号在这一帧消失，`3_9_uncertain` 表示 3 号演员左腕不确定，`3_9_jump` 表示这一点相邻帧位移超过画面对角线的 13%。这些标记只提示复核，真实高速动作也会触发它们。

## 四格对照

使用[第二段提示词](../prompts/astra.md)或[手动生成模板](../prompts/video.md)取得两条样片。把它们保存为 `input/happywan.mp4` 和 `input/seedance.mp4`。不同服务的可选分辨率、时长、费用及审核结果以使用时为准。

```bash
python replay.py compare runs/final/source.mp4 runs/final/skeleton.mp4 input/happywan.mp4 input/seedance.mp4 runs/quad.mp4 --labels Source Pose HappyWan Seedance
```

四个输入按左上、右上、左下、右下排列。输出为 1280 × 816、24 fps、无声、0.25 倍速。标签请用简短英文，避免字体缺失。时间显示原始秒数，F 是该格局部帧号。比如播放器第 8 秒显示动作第 2 秒。各格按自身帧率选取该时刻已经出现的最后一帧。片尾较短的格子显示 HOLD，停留部分不要计入还原率。

如果样片有额外片头，先确认它是导出包装还是模型自己生成的停顿。只有前者适合统一移除，后者应保留在验收结果里。

## 半速实验

先把骨架的每一帧重复一次，保持帧率不变。

```bash
python replay.py half runs/final/skeleton.mp4 runs/half.mp4
```

用 `runs/half.mp4` 作新参考，提示词里的所有动作、切镜和总时长都乘二。生成模型允许的时长应覆盖整个动作。将生成结果存成 `input/slow-result.mp4`。下面把它的播放帧率翻倍，保留所有解码帧，随后做同步对照。

```bash
python replay.py restore input/slow-result.mp4 runs/restored.mp4
python replay.py compare runs/final/source.mp4 runs/final/skeleton.mp4 input/seedance.mp4 runs/restored.mp4 runs/speed-test.mp4 --labels Source Pose Normal Restored
```

半速参考和四倍慢放用途不同。前者用来试生成，后者只用来观察。所有脚本都输出无声视频，最终剪辑另保留原始声音。

## 复验

安装 `requirements-pose.txt` 后执行以下命令。测试创建临时文件，检查示例时长、音轨、帧数、半速和复速，以及切镜是否重置轨迹。测试不需要模型权重。

```bash
python -m unittest discover -s tests -v
```
