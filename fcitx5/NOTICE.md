# 闽南语混拼的许可和署名

作者对项目原创代码、网页程序、方案说明和原创练习文本采用 [GNU GPL 第 3 版](https://www.gnu.org/licenses/gpl-3.0.html)（`GPL-3.0-only`）。完整条款见仓库的 `LICENSE` 或网页包中的 `LICENSE.txt`。许可文本及第三方资料各自沿用原许可。

## 改编词表

网页中 id 为 `lexicon` 的内嵌数据和 Fcitx 5 的 `data/words.tsv` 是同一份改编词表的不同表示。改编词表依 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 共享。再分发时请保留署名、来源、许可链接和改动说明。

- 黄晋波原著，东苑实验室重新数字化的[《當代泉州音字彙》](https://github.com/TongUanLab/zuanlui)，CC BY-SA 4.0。选取汉字和台罗读音，过滤附注，部分例词读音由所在字头和另一字的唯一无调读音推定。
- 郑良伟、杨允言及志工整理的[台華線頂對照典](https://github.com/ChhoeTaigi/ChhoeTaigiDatabase)，CC BY-SA 4.0。保留可按汉字拆分的读音，按 E3 可编码范围筛选。
- iTaigi 团队及贡献者的 [iTaigi 爱台语](https://github.com/ChhoeTaigi/ChhoeTaigiDatabase)，采用 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)，原始资料仍可按 CC0 使用。

项目合并同字词的同一无调读音，补充试打词，调整排序。网页索引保留部分声调数据，桌面词表转换为 E3 键码和汉字。两端均按无调台罗输入。上游未对本方案作背书。

桌面端的 `daily.txt` 和 `data/priority.tsv` 随改编词表按 CC BY-SA 4.0 分享。项目从上述词表选出日常用词，从已有多字词补出部分单字读音，按字音组合少量试读词，参考词表内的读音分布并手工调整排序和相邻词搭配，并提取两篇自编寓言的分词读音和相邻词。桌面包不含网页练习原文、外部测试句库或用户选词记录。

## 歌曲文字

`songs.json` 和离线页面内置的《無眠》《牽成阮的愛》《繁華攏是夢》歌词来自用户提供的练习稿。前两首的台罗随稿提供，第三首按用户提供的 LRC 排序并补充了无调试读。未收录录音、曲谱或伴奏。歌词和来稿台罗不在上述 GPL 或词表许可范围内，原有权利归各权利人。公开分发前请先核对相应授权。

## 练习和实验

《北風佮日頭》《守株待兔》分别根据伊索寓言及《韩非子·五蠹》改写。试读稿还需母语者校订。优化实验使用的 Khí-ín 词频和普通话对话语料不随仓库及体验页分发，使用这些资料需遵循各自的许可。

## 繁简对照

`fcitx5/data/simplified.tsv` 和网页内嵌的 `simplified` 数据取自 [OpenCC 1.2.0](https://github.com/BYVoid/OpenCC)（BYVoid 及贡献者）的 TSCharacters 字典，采用 Apache-2.0 许可（见随包的 `OpenCC-LICENSE.txt`）。本项目只保留单字转换的首选结果，去除同形项，按码位排序，转为 TSV 和 JSON。未采用词组替换。
