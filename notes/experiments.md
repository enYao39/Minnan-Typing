# 键位实验记录

下文按实验顺序保留早期方案。当前使用的 [E3 键表](scheme.md) 与这里的方案 C 键位图不同。命令均在仓库根目录执行。

## 泉腔台罗双拼 · 方案 C 试排 01

固定声母，每音两键，默认不打声调。试排以高频读音尽量分开、左右手均衡和减少同指连击为目标。当前提供编码表和离线优化工具。方案 C 仅留作对照，桌面插件使用 E3。

![键位图](../keyboard.svg)

首键沿用先前的约定。单字母声母直接打，ph、th、kh、ng、ts、tsh 分别用 F、D、Q、W、Z、C，零声母用 O。独立成音的 m、ng 用零声母，ngia 的 ng 是声母。入声保持原声母。次键共 85 个韵母，覆盖本次《當代泉州音字彙》有字头的 766 种无调音节。编码器检查声韵拆分，不检查每种组合在当地是否存在。

## 使用

Python 3.10 及以上版本，仅依赖标准库。在项目目录内运行。编码和单元测试无需联网。

```bash
python3 design.py --encode tsuan5-tsiu1 lai5-khir3 lai6-kher1 tsiah8-perng7
python3 -m unittest -v
```

依次输出 ZL ZK、LS QI、LS QP、ZP PL。当前只接受无调或数字调台罗，音节用连字符或空格隔开。

```bash
python3 design.py --fetch
python3 design.py --search candidate.json --seed 51 --steps 80000
python3 design.py --layout candidate.json
python3 draw.py
```

首次评测使用 --fetch 下载下面列出的四份 CSV 到 .data，逐一校验 SHA-256。可用 --data 指定已有数据目录。上游文件有变化时脚本停止，避免悄悄改变基准。--search 以 baseline.json 为初始排布，创建新文件并显示评测，不覆盖已有文件。draw.py 使用 layout.json 重绘 keyboard.svg。

## 改用本地词频

准备 UTF-8 的 personal.tsv，每行依次填汉字、数字式台罗、使用次数，用制表符分开。下面的次数仅作格式演示。

```text
來去	lai5-khir3	100
內科	lai6-kher1	3
汝	lir2	60
汝	li2	20
```

```bash
python3 design.py --personal personal.tsv --fetch --search mine.json
python3 design.py --personal personal.tsv --layout mine.json
```

个人数据只在本地使用，替换起引样本。词频表越接近使用者的分词习惯、方言点和常用表达，结果越有参考价值。用另一个时间段的记录评测新排布，能检查对新词的适应性。

## 如何计分

- 每组编码按词频排，取最常用的候选作为首选。同一汉字词在同一码下有多个读音时先合计频次。用无调全拼的首选命中次数减去双拼的首选命中次数，除以总次数。这样可以扣掉原本就同音的竞争。两词使用次数 1000 和 3，原本可区分，合键只损失 3 次。
- 起引频次对应罗马字输入串。脚本近似转为台罗，去调合并，采用读音串作为候选标识。实际汉字首选率还受同音词、同词异读、上下文和用户学习影响。个人 TSV 则按汉字计。
- 搜索采用模拟退火，尝试移动韵母、交换两个韵母或整组交换。用仅一个韵位不同的词对估计重码代价，多音节项乘 3，额外考虑泉腔和多腔词表的冲突。最后重新枚举全部候选，能计入多处韵母同时合键的影响。默认种子 51，试跑多组后选出这版，未证明全局最优。
- 键位负担用泉州例词等权 60%、起引频次 40% 分别评估再加权。以标准 QWERTY、B 归左手为假设。左右手各 50%、八根字母手指各 12.5% 是软目标，单键超过 8.5% 加罚。拇指不参与字母输入。词内相邻击键计同指、同键、同手上下排直跳及换手，包含跨音节边界，未计跨词、选字和空格。
- 比较基准是前面讨论的固定首键试排，关闭入声换首键。两版均未按实际用户按键记录验证。统计中的前 100 按无调读音频次降序排列，同频按字母序取舍。

| 指标 | 基准 | 试排 01 |
|---|---:|---:|
| 起引单音前 100 种读音占用的编码数 | 88 | 100 |
| 起引双音前 100 种读音占用的编码数 | 97 | 100 |
| 起引全部 679,841 次读音的首选损失 | 7.920% | 2.177% |
| 起引双音 182,737 次读音的首选损失 | 2.181% | 0.177% |
| 泉州例词左手占比 | 54.01% | 50.69% |
| 泉州例词同指连击 | 14.19% | 9.84% |
| 泉州例词同手跨两排 | 8.79% | 4.97% |
| 泉州例词因合键多出候选 | 115 / 2,877 | 93 / 2,877 |
| 台华对照典因合键多出候选 | 10,045 / 36,731 | 6,924 / 36,731 |
| iTaigi 去重样本因合键多出候选 | 188 / 4,172 | 122 / 4,172 |

最后三行按汉字词和无调读音组合等权，分别在每个词表内计数。有新增候选也可能仍排第一。iTaigi 排除前两表已有的汉字词形，仅作补充对照。频次样本参与了排键，不宜把结果当成真实打字测试。

| 泉州例词 | 左小指 | 左无名指 | 左中指 | 左食指 | 右食指 | 右中指 | 右无名指 | 右小指 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 基准 | 13.03% | 11.84% | 9.88% | 19.26% | 16.60% | 11.17% | 14.37% | 3.84% |
| 试排 01 | 12.75% | 11.13% | 11.70% | 15.10% | 15.11% | 11.70% | 14.22% | 8.29% |

## 数据与方法来源

- 黄晋波原著，东苑实验室重新数字化的[《當代泉州音字彙》](https://github.com/TongUanLab/zuanlui)，数据 CC BY-SA 4.0。使用 lomaji_ascii，排除曲音附注。从例词所在字头推定其读音，另一字缺少词例标注时仅取无调读音唯一者。具体片区读音仍需核对。
- 郑良伟、杨允言和志工整理的[台華線頂對照典及 iTaigi](https://github.com/ChhoeTaigi/ChhoeTaigiDatabase)，分别为 CC BY-SA 4.0 和 CC0。取双字汉字词对应的两音节读音，过滤无法拆分的记录。
- 台字社 [Khí-ín 读音频次](https://github.com/aiongg/khiin-data/blob/master/data/frequency.csv)，依其[数据许可](https://github.com/aiongg/khiin-data/blob/master/LICENSE)限非商业使用及禁止改作分享。这里只在本地作统计，未随项目分发词表。词频可映射的加权音节数为 899,515 / 899,671。
- 方法参考[小鹤双拼](https://flypy.cc/)、[双拼评测与优化](https://github.com/macroxue/shuangpin)、[libchai](https://github.com/hanzi-chai/libchai)和[宇浩动态选重率说明](https://shurufa.app/zht/docs/technical)。此处的权重与键位均是本项目试验设定。

## 三拼与两三键混拼实验

保留 layout.json 的首键和双拼方案，另外试排两种方案。按台罗拼写将 85 个韵母拆成基础拼法和尾部标记。复元音整体取键，成音节的 m 和 ng 也占一个基础键。nn 表鼻化。拆分服务于打字，不假设每个键对应一个音素。

| 基础拼法 | a | e | i | o | u | oo | er | ir | m | ng |
|---|---|---|---|---|---|---|---|---|---|---|
| 第二键 | A | E | I | O | U | C | Z | N | H | K |
| 基础拼法 | ai | au | ia | iau | io | iu | ua | uai | ue | ui |
| 第二键 | S | W | P | Y | D | V | L | T | X | G |

| 尾部 | 无 | m | n | ng | p | t | k | h | nn |
|---|---|---|---|---|---|---|---|---|---|
| 固定三拼 | J 或 F | M | N | G | P | T | K | H | V |
| 混拼 | 省略 | V | X | U | R | E | I | Y | A |

固定三拼遇到无尾音节，第二键用左手就补 J，右手就补 F。混拼的八种常规尾键都不能作声母。因此连续输入时，第二键后如果遇到声母键，就从下个音节开始。输入法可在两键时显示候选，等用户选词或继续键入，再更新切分。

少数叠加标记单独处理。固定三拼的 nnh、元音后的 ngh 分别用 X、R 收尾。混拼遇到这两类时，第二键分别用 F、J，基础拼法移到第三键。例如 sannh 为 SFA，perngh 为 PJZ（仅演示拆分）。单独的 ngh 始终按成音节的 ng 加 h 处理。

```bash
python3 sanpin.py --encode ka kan kat tsuan5-tsiu1 tsiah8-perng7
python3 sanpin.py --decode zlxzv
python3 sanpin.py --fetch
```

| 泉州例词 | 每音节字母键数 | 左手占比 | 每百音节同指连击次数 | 766 种无调音节使用的不同编码 |
|---|---:|---:|---:|---:|
| 方案 C 双拼 | 2.000 | 50.69% | 14.75 | 384 |
| 固定三拼 | 3.000 | 47.28% | 22.00 | 766 |
| 混拼 | 2.536 | 50.49% | 17.24 | 766 |

两种新方案能还原无调读音。声调、同音汉字、选词和改错未计。混拼保留 a e i o u 原键，其他键位按上述两批样本试排，固定三拼借用同一基础键表。统计反映这几套排布的差异，实际学习时间和打字速度需通过试打测量。

## 混拼键位试排

固定结构为声母、基础拼法、可选尾码。保留 18 个首键、第二键的 A E I O U、第二键特殊标记 F J 以及独立的八键尾码集合。无调连续输入无需分隔。原版仍为默认值，两张备选表都使用 20 个基础键，85 个韵母的拆分一致。

| 基础拼法 | a e i o u | oo | er ir | ai au | ia ua | iu ui | iau uai | io ue | m ng |
|---|---|---|---|---|---|---|---|---|---|
| mixed-row | 原键 | W | K M | X S | P L | V G | Y T | D C | H B |
| mixed-aei | 原键 | D | N H | K M | P L | V G | C X | Y S | T R |

| 尾码 | m p | n t | ng k | nn | h |
|---|---|---|---|---|---|
| mixed-row | E R | X V | U I | A | Y |
| mixed-aei | U A | X E | V I | Y | R |

row 将三组鼻音和对应的塞音排在同一行，每组的鼻音在左，塞音在右，X 与 V 中间隔着 C。aei 将 -p -t -k 依次排到 A E I。两版都鼓励 ai/au、er/ir、ia/ua、iu/ui、iau/uai 和成音节 m/ng 在键盘上靠近，属于助记安排。两版同时改变基础键和尾键，整表比较无法单独归因于某个键。

| 泉州例词 | 左手 | 两小指 | 左食指 | 同指 | 同键 | 同手跨两排 | 换手 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 原版 | 50.49% | 18.92% | 12.97% | 8.47% | 1.57% | 3.80% | 52.74% |
| row | 49.26% | 17.61% | 13.48% | 8.48% | 1.46% | 3.24% | 52.81% |
| aei | 49.06% | 16.64% | 17.34% | 8.35% | 1.54% | 3.31% | 56.15% |

混拼搜索沿用泉州例词 60% 与起引 40% 的样本权重。参考[小鹤官网](https://flypy.cc/)对强弱指的区分，取消原双拼实验中每指 12.5% 的目标。混拼给小指、无名指、中指、食指分别试设 11.5%、14%、16%、19% 的软上限，单键软上限 10%，只对超出部分加罚。另计小指总占比、双手偏差、同指、同键、同手和同手跨两排。所有数值均为本项目试验参数。起引样本里原版、row、aei 同指率分别为 5.93%、6.42%、6.48%。两批样本都参与了搜索，未测个人速度与学习难度。

```bash
python3 sanpin.py --mixed mixed-row.json --encode lai5-khir3 tsiah8-perng7
python3 sanpin.py --mixed mixed-aei.json --decode lkqhzprpnv
python3 mixed_search.py --fetch --compare mixed-row.json mixed-aei.json
python3 mixed_search.py --tail row --seed 51 --save new-row.json
python3 mixed_search.py --tail aei --seed 37 --save new-aei.json
```

搜索使用模拟退火，两个候选均从多次运行中选出。--personal personal.tsv 可替换起引样本。--tail keep 固定原尾码，free 允许尾键自由交换，inner 另试 XA、RE、UI 三组内侧鼻音配外侧塞音。--grouping 0 关闭基础拼法的距离惩罚。

## E3 按规律记忆的混拼试排

规则先行，小鹤指频只供对照。固定 E1 尾码和五个元音原键。标准 QWERTY 上从中排向右下移动一键，就从每列第一行到达第二行。

| 起始元音 | S ↘ X | D ↘ C | G ↘ B | H ↘ N |
|---|---|---|---|---|
| i | io | ia | iau | iu |
| u | ue | ua | uai | ui |

io 和 ue 仅为方便记忆放到一列。台罗的正确读音和拼写仍须区分。其余键按以下方式记忆。

- A E I O U 直接输入。oo 在 O 右边的 P。
- 左上角 Q W 为独立成音节的 m ng。独立输入加零声母，分别是 OQ、OW。
- T Y 为 au ai，K L 为 ir er。
- 尾码 E R 为 m p，X V 为 n t，U I 为 ng k。每对左鼻音、右塞音。A 为鼻化 nn，Y 为 h。保留特殊第二键 F J。
- 一个例子是 kian → KDX，kuan → KCX，kiat → KDV，kuat → KCV。只换中间键，或只换尾键。

试打时先遮住下面的答案，按同一套规则从读音写出键串。

| 词 | 本次示例读音 | E3 |
|---|---|---|
| 泉州 | tsuan5-tsiu1 | ZCX ZH |
| 來去 | lai5-khir3 | LY QK |
| 食飯 | tsiah8-perng7 | ZDY PLU |

在四对斜键的 24 种排列中，再试 ai/au 和 er/ir 占用 RT、TY、KL 中两组不重叠的相邻键，均可反向，共 384 种布局。只在这个范围内用混拼手指及动作评分选出 E3。原版混拼仍是 sanpin.py 的默认值。

| 方案 | 泉州左手 | 泉州两小指 | 泉州同指 | 起引同指 | 起引前 100 同指 | 起引前 100 同手跨两排 |
|---|---:|---:|---:|---:|---:|---:|
| E1 | 49.26% | 17.61% | 8.48% | 6.42% | 2.66% | 3.60% |
| E2 | 49.06% | 16.64% | 8.35% | 6.48% | 3.52% | 4.07% |
| E3 | 50.53% | 15.59% | 9.71% | 7.16% | 2.56% | 5.56% |

起引前 100 取合并后的无调读音串，按原始次数加权，占可用输入次数的 391171 / 679841，即 57.54%。泉州例词等权，起引来源说明未确认场景分布，两者均不能代表泉州日常聊天频率。上述结果没有测量人的回忆和输错次数。

```bash
python3 sanpin.py --mixed mixed-columns.json --encode kian kuan kiat kuat
python3 sanpin.py --mixed mixed-columns.json --decode zcxzhlyqkzdyplu
python3 mixed_search.py --fetch --columns --top 100
python3 mixed_search.py --compare mixed-row.json mixed-aei.json mixed-columns.json --top 100 --reference flypy-counts.json
```

### 普通话小鹤对照

用 [LCCC-base 微博对话](https://github.com/thu-coai/CDial-GPT)的[测试集镜像](https://huggingface.co/datasets/silver/lccc)和 [CrossWOZ 任务对话](https://github.com/thu-coai/CrossWOZ)测试集双方的发言，按出现次数累计。连续汉字交给 pypinyin 0.55.0 转为普通话拼音，按 [Rime 小鹤双拼](https://github.com/rime/rime-double-pinyin/blob/master/double_pinyin_flypy.schema.yaml)编码。零声母两字母拼音直接输入，ju/qu/xu/yu 选 U。多音字由软件估计。忽略标点、数字、英文、空格、候选、简拼和纠错。按 B 归左手的标准指法统计，仅模拟输入普通话文本的字母键分布。

| 样本 | 对话数 | 可编码音节 | 跳过单独 n | 左小指 | 左无名 | 左中 | 左食 | 右食 | 右中 | 右无名 | 右小指 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 微博 | 10000 | 311570 | 540 | 10.38% | 8.77% | 16.20% | 15.84% | 28.90% | 11.64% | 7.09% | 1.19% |
| 任务 | 500 | 173641 | 233 | 8.88% | 8.93% | 16.60% | 18.35% | 30.39% | 11.10% | 4.03% | 1.72% |

仅重算普通话报告需要 pypinyin。--reference 显示与微博或本地文本八指比例的平均绝对差，不参与排键。--text 可直接读取本地 UTF-8 文本，输出只含汇总计数。

```bash
uv run --with pypinyin==0.55.0 python flypy_bench.py --fetch --save check-counts.json
uv run --with pypinyin==0.55.0 python flypy_bench.py --text local.txt --save local-counts.json
```
