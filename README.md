> **声明**　方案设计主要由 astra6.3 完成，人类参与讨论。README 及仓库内其他项目说明文档均由 AI 生成，暂未精修。

# 泉罗 Tsuanlo · 闽南语台罗混拼 E3

「泉」取泉州的 tsuan，「罗」取台罗的 lo。泉罗以泉腔为起点，用两到三键拼出一个无调台罗音节。输入行实时显示台罗，候选栏只列汉字。键位和词库仍在试用中，欢迎带上自己的腔口和例句来核对。

| 想做什么 | 从这里开始 |
| --- | --- |
| 先试手感 | 下载仓库后用浏览器打开 [docs/index.html](docs/index.html)，切换到英文键盘。也可以直接点键位图。 |
| 学习键位 | [E3 方案说明](notes/scheme.md) · [键表 JSON](mixed-columns.json) |
| 在桌面输入 | [Fcitx 5 安装和使用说明](fcitx5/README.md) · [插件源码及现成词表](fcitx5/) |
| 跟打或准备发布 | [文章练习和 GitHub Pages](notes/pages.md) · [文章源文件](articles.json) |
| 查看设计过程 | [双拼、三拼与混拼对照实验](notes/experiments.md) |

## 用「泉州」试手

在网页中切换到「汉字选词」，连续按下列小写字母。每多按一个键，输入行都会重新拼出读音。

| 已按的键 | z | zc | zcx | zcxz | zcxzh |
| --- | --- | --- | --- | --- | --- |
| 输入行 | ts | tsua | tsuan | tsuan-ts | tsuan-tsiu |

![泉罗网页试打，输入行显示 tsuan-tsiu，候选栏只列汉字](notes/preedit.png)

按空格选中「泉州」。如果想直接写台罗，输完同一串键后按 Enter，即可上屏 `tsuan-tsiu`。再试试 `zcxzhlyqkzdyplu`，连续按三次空格选出「泉州來去食飯」。

网页默认打开《北風佮日頭》，还可切换到《守株待兔》。练选词时课文目标会优先显示。自由输入和桌面插件按静态词表排序，尚无上下文预测或个人词频学习。

## 词表与维护

桌面端和网页共用 88,069 条字词与无调读音的配对。泉州资料优先，另收部分台湾读音。部分读音来自字头推断，尚未逐片区核音，也未建立独立的腔口切换模式。词表排序未用泉州日常聊天语料验证。

在仓库根目录用 Python 3.10 或更新版本执行下列命令。已附可用的页面和词表，普通试用无需重建。

```sh
python3 build_pages.py
python3 build_fcitx5.py
python3 -m unittest
```

若要从上游重新生成网页内嵌词表，先运行 `python3 build_candidates.py --fetch`，再执行上述命令。脚本会核对原始数据的校验值。实验用外部语料放在本地 `.data/`，不随仓库分发。

## 许可

原创程序、项目说明和练习文本采用 [GNU GPL 第 3 版](LICENSE)（`GPL-3.0-only`）。改编词表按 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 共享。各上游数据、改动与署名见 [NOTICE.md](NOTICE.md)。
