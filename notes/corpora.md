# 日常语料与词表测试

输入「今仔日汝有閒無」时，词表只需识别「今仔日」「汝」「有閒」「無」。用户还可以把「今仔日」换成「明仔載」。这种组合能省掉收集每一句话的工作。首选不对时，先检查目标读音能否逐词拼出，再看同音词的排序。

## 插件带哪些数据

- [基础词表](../fcitx5/data/words.tsv)有 88,069 组字词与无调读音。泉州读音和其他腔口读音并存。
- [日常用词](../fcitx5/daily.txt)挑出 1,611 个不同字词，覆盖问候、家庭、饮食、购物、约时间、上班和出行等场景。有些单字读音只在基础词表的多字词里出现，如「我欲」中的「欲」读 beh。导出脚本会检查这些读音的出处。
- [排序表](../fcitx5/data/priority.tsv)合并了日常词、原有常用字与试打词、两篇自编寓言的词和相邻关系。共 2,493 组字词与读音，其中 76 组补充了基础词表没有单列的读法，另含 1,263 对不重复的相邻词。整份排序表约 41 KB。未指定读音的单字会参考基础词表中含该读音的多字词条数，其余偏好由项目设置。
- 个人词和选词次数留在用户自己的设备上。[桌面端说明](../fcitx5/README.md)列出了存放位置和清除方法。

Fcitx 5 拼音也会组合未逐句收录的表达。libime 的[拼音词表](https://github.com/fcitx/libime/blob/master/src/libime/pinyin/pinyindictionary-text-format_zh.md)包含词、分音节的拼音和可选权重。[构建脚本](https://github.com/fcitx/libime/blob/master/data/CMakeLists.txt)分别编译系统词典和语言模型。其[读音匹配](https://github.com/fcitx/libime/blob/master/src/libime/pinyin/pinyindictionary.cpp)、[整句解码](https://github.com/fcitx/libime/blob/master/src/libime/pinyin/pinyincontext.cpp)和[本地用户词典与历史](https://github.com/fcitx/fcitx5-chinese-addons/blob/master/im/pinyin/pinyin.cpp)分别处理拼写、组合和个人偏好。E3 桌面插件目前只做末尾补全、按相邻词打分的组句和个人词频学习。

## 可以用来核音和试打的材料

| 来源 | 适合的用途 | 使用范围 |
| --- | --- | --- |
| 黄晋波、东苑实验室[《當代泉州音字彙》](https://github.com/TongUanLab/zuanlui) | 首选的泉州字音资料，可对照例词。字头出现次数不能代表聊天词频。 | 资料按 CC BY-SA 4.0 共享，已用于基础词表。 |
| [泉腔鲤音](https://www.qzlc.gov.cn/xxgk/gzdt/lcxw/202212/t20221215_2826537.htm) | 按词核听泉州发音，适合校对疑难读音。 | 介绍页未确认批量提取或再发布许可。 |
| [MozTW 台语句库](https://github.com/moztw/cc0-sentences/tree/master/nan-TW) | 第一批口语试打。汉字后附台罗，部分词句有多种读音。 | [逐文件来源说明](https://raw.githubusercontent.com/moztw/cc0-sentences/master/nan-TW/README.md)明确 common-voice 为 CC0。教材文件标注为未有已知版权限制。这里只作本地测试。 |
| 高积焕、陈邦镇[《台灣白話基礎語句》](https://github.com/Taiwanese-Corpus/Ko-Chek-hoan-Tan-Pang-tin_1956_Basic-Vocabulary-for-Colloquial-Taiwanese) | 1956 年的口语材料。5,429 条中 1,745 条的白话字例句字段有内容。白话字转台罗还需核音。 | [ChhoeTaigi 数字化版本](https://github.com/ChhoeTaigi/ChhoeTaigiDatabase#8-1956-台灣白話基礎語句)标注 CC BY-SA 4.0。同一仓库中其他书的许可各不相同。 |
| [iCorpus 汉字台罗版](https://github.com/Taiwanese-Corpus/icorpus_ka1_han3-ji7) | 检查过人工修订的 64,110 行汉字和对应台罗。新闻长句可用来发现切分错误，口语排序应另测。 | 薛丞宏的整理版标 CC BY 4.0，[上游](https://github.com/sih4sing5hong5/icorpus#語料授權)标 CC BY-NC-SA 4.0。两者授权关系待确认，未导入桌面词表。 |
| [Magic Data 闽南话日常用语](https://magichub.com/cn/datasets/minnan-text-corpus-parallel-corpus/) | 福建闽南话资料线索，项目页列 535,270 句。 | 未确认开放下载、细分腔口和再分发条件，未使用。 |

## 试打结果

[自编试打稿](daily-check.tsv)的 42 句用于回归测试。它们按项目现有字音编写，部分读音混用不同腔口，仍待母语者核音。试打稿与词表导出分开，未用作词频。首选命中从 33 句提高到 42 句，少打最后一键仍在前五项的从 23 句提高到 42 句。开发中根据这些例句调整过搭配，不能用它们估计用户实际输入的准确率。

用 [MozTW 固定版本](https://github.com/moztw/cc0-sentences/tree/b473f2a3ee52920dce26d86cc02117479e257c18/nan-TW) 在空白个人词表和历史下测试。每一列为符合条件的行数，包括重复的行和单个词。选第一种台罗，去掉标点和声调，只测能按一字一音节对齐且能用 E3 编码的材料。

| 材料 | 可编码 | 仅基础词表可拼出 | 加排序表后可拼出 | 首选完全命中 | 前五项命中 | 少打最后一键仍在前五项 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Common Voice 直接投稿 | 685 | 469 | 554 | 183 | 239 | 158 |
| 《咱來學臺灣閩南語》两份文件合计 | 1,091 | 637 | 987 | 309 | 433 | 262 |

「可拼出」只检查能否用一个或多个已知字词读音完整覆盖目标。候选命中还要求消耗全部按键，汉字逐字相同。「汝」与「你」按不同字计算。与 122 词版本相比，Common Voice 的首选从 165 行提高到 183 行，教材从 126 行提高到 309 行。教材中还有 678 行可以逐词拼出但首选不对。已参考这些材料暴露的缺词来调整日常读音。这是开发时的台湾闽南语测试结果，不能据此估计泉州聊天的首选率。

在仓库根目录运行下列命令即可复查。首次使用 `--fetch` 仅下载上述三个 MozTW 文件到本地 `.data/corpora/`，校验通过后可以离线重复运行。省略 `--decoder` 可只测词表覆盖。

```sh
cmake -S fcitx5 -B build -DCMAKE_BUILD_TYPE=Release -DFCITX_INSTALL_USE_FCITX_SYS_PATHS=ON
cmake --build build --target tsuanlo-evaluate
python3 audit_corpus.py --daily-only --decoder build/tsuanlo-evaluate
python3 audit_corpus.py --fetch --decoder build/tsuanlo-evaluate
```

## 怎么继续补日常用词

1. 以泉州说话者自写或明确授权的短对话为主，记录地区、汉字、实际读音、可接受的异写和使用许可。另留一批没有参与调词的句子作验收。
2. 缺读音时先在已有多字词里核对。能逐段打出却总是排错时，只补相邻搭配。个人姓名、地址及私人常用语可留在本机。
3. 可以请大模型给获准处理的句子建议分词，标出不确定的读音。生成的例句标为待核音，单独存放，不计入自然词频。不要把用户选词历史发给模型。

[项目许可和署名](../NOTICE.md)分别列出了 GPLv3 代码和 CC BY-SA 4.0 改编词表。[GPLv3 第 5 节](https://gcc.gnu.org/onlinedocs/libstdc%2B%2B/manual/appendix_gpl.html)说明了独立作品一起分发时的许可范围。[CC BY-SA 4.0 第 3、4 条](https://creativecommons.org/licenses/by-sa/4.0/legalcode.zh-hans)说明了署名、标注修改、相同方式共享及数据库特别权利适用时的条件。

对新增来源，先确认取得和分析资料的权限，再看计划发布的内容。[Creative Commons 数据挖掘指引](https://wiki.creativecommons.org/TDM)区分了统计结论和对原数据集的改编。按[《中华人民共和国著作权法》第 3、15、24 条](https://www.ncac.gov.cn/xxfb/flfg/flfg_532/202103/t20210309_50530.html)，原材料的独创性、选编方式和用途均可能影响判断。个人研究的例外有条件，免费发布和只选少数条目都不能自动免除许可义务。
