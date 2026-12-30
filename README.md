> **声明**　方案设计主要由 astra6.3 完成，人类参与讨论。README 及仓库内其他项目说明文档均由 AI 生成，暂未精修。

# 闽南语混拼 E3 · Minnan Typing

Minnan Typing（仓库名 `Minnan-Typing`）希望让不同腔口的使用者都能按自己习惯的读音打闽南语。E3 用两到三键拼出一个无调台罗音节。输入行实时显示台罗，候选栏只列汉字。键位和词库仍在试用中，欢迎带上自己的腔口和例句来核对。

| 想做什么 | 从这里开始 |
| --- | --- |
| 先试手感 | [在线试打](https://enyao39.github.io/Minnan-Typing/) · [直接跟打《天烏烏》](https://enyao39.github.io/Minnan-Typing/#thinn-oo-oo)。离线使用可下载仓库并打开 [docs/index.html](docs/index.html)。 |
| 学习键位 | [E3 方案说明](notes/scheme.md) · [键表 JSON](mixed-columns.json) |
| 在桌面输入 | [Fcitx 5 安装和使用说明](fcitx5/README.md) · [插件源码及现成词表](fcitx5/) |
| 跟打或准备发布 | [文章练习和 GitHub Pages](notes/pages.md) · [文章源文件](articles.json) |
| 查看设计过程 | [双拼、三拼与混拼对照实验](notes/experiments.md) |

## 用「泉州」试手

在网页中切换到「汉字选词」，连续按下列小写字母。每多按一个键，输入行都会重新拼出读音。

| 已按的键 | z | zc | zcx | zcxz | zcxzh |
| --- | --- | --- | --- | --- | --- |
| 输入行 | ts | tsua | tsuan | tsuan-ts | tsuan-tsiu |

![闽南语混拼网页试打，输入行显示 tsuan-tsiu，候选栏只列汉字](notes/preedit.png)

按空格选中「泉州」。如果想直接写台罗，输完同一串键后按 Enter，即可上屏 `tsuan-tsiu`。再试试 `zcxzhlyqkzdyplu`，连续按三次空格选出「泉州來去食飯」。

网页的「文章跟打」分为「寓言」「童谣」「歌曲」。寓言有《北風佮日頭》和《守株待兔》。童谣收录泉州南岸记忆版《天烏烏》。歌曲内置来稿版《無眠》《牽成阮的愛》《繁華攏是夢》，选中即可逐行练习。点「键码提示」看每个音节的按键。练选词时会优先显示目标词，排序只用于跟打练习。

网页和离线体验包内置的歌词与随稿台罗不属于项目的 GPL 授权范围，再分发前请核对相应授权。详见 [许可和署名](NOTICE.md)。

## 不同腔口怎样共用一套键位

同一个词可以收录不同读音，不必先选一个标准腔。例如现有词库的「來去」可用 `lai-khir`（`lyqk`）或 `lai-khi`（`lyqi`）输入。不同读音直接按各自的声母、韵母和韵尾编码。泉州、漳州、厦门、台湾各地的读音都欢迎补充。提交例词时请尽量标明具体地区、字词、读音和例句，方便其他人核对。

## 词表与维护

桌面端和网页共用 88,069 条字词与无调读音的配对。泉州资料优先，另收部分台湾读音。部分读音来自字头推断，尚未逐片区核音，也未建立独立的腔口切换模式。词表排序未用泉州日常聊天语料验证。

桌面插件另带一份[日常用词和搭配](fcitx5/daily.txt)，支持末尾补全、连续组句和本地选词学习。试打 `zcxz` 可选「泉州」，`kixoalivlkouoiubo` 可一次选出「今仔日汝有閒無」。网页自由输入仍需分段选词。各地语料出处、许可和试打结果见[日常语料与词表测试](notes/corpora.md)。

在仓库根目录用 Python 3.10 或更新版本执行下列命令。已附可用的页面和词表，普通试用无需重建。

```sh
python3 build_pages.py
python3 build_fcitx5.py
python3 -m unittest
```

若要从上游重新生成网页内嵌词表，先运行 `python3 build_candidates.py --fetch`，再执行上述命令。脚本会核对原始数据的校验值。实验用外部语料放在本地 `.data/`，不随仓库分发。

## 许可

原创程序、项目说明和练习文本采用 [GNU GPL 第 3 版](LICENSE)（`GPL-3.0-only`）。改编词表按 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 共享。各上游数据、改动与署名见 [NOTICE.md](NOTICE.md)。
