> **声明**　方案设计主要由 astra6.3 完成，人类参与讨论。README 及仓库内其他项目说明文档均由 AI 生成，暂未精修。

# 闽南语混拼 E3

[在线试打](https://enyao39.github.io/Minnan-Typing/) · [键位与编码规则](notes/scheme.md) · [Fcitx 5 安装与使用](fcitx5/README.md)

E3 是一套基于台罗拼音的闽南语输入方案。每个音节用两个或三个字母键输入，不标声调。输入时显示无调台罗，候选栏显示汉字。

## 编码示例

一般按声母、基础韵母、韵尾的顺序输入。没有韵尾时只按两键。以「泉州」为例，`tsuan` 用三键，`tsiu` 用两键。

| 字 | 台罗 | 声母 | 基础韵母 | 韵尾 | 键码 |
| --- | --- | --- | --- | --- | --- |
| 泉 | tsuan | ts → z | ua → c | n → x | `zcx` |
| 州 | tsiu | ts → z | iu → h | — | `zh` |

连续输入 `zcxzh`，预编辑行显示 `tsuan-tsiu`。按空格选中「泉州」，按 Enter 则输入 `tsuan-tsiu`。音节之间无需手动分隔。

![网页选词示例，预编辑行显示 tsuan-tsiu，首选为泉州](notes/preedit.png)

## 网页与桌面插件

**繁简切换**　网页右上角点「繁 / 简」，Fcitx 5 按 `Ctrl+Alt+S` 或在输入法状态菜单勾选「简体字」。两端默认繁体，各自记住选择。输入 `lyqkzdyplu` 可试「來去食飯 / 来去食饭」。切换不改台罗、键码和词频，网页会同步更新跟打原文和已选文字。

两端共用[单字对照表](fcitx5/data/simplified.tsv)。简体模式按字替换，不改词汇或语法。「佮」「袂」「囝」等无对应项的字保留原样。多个字可能简化为同一字，例如「麵」和「面」都显示为「面」。切回繁体时按原词表或练习原文恢复，不反推简体字的读音或写法。

- **网页版**支持台罗输入、汉字选词和文章跟打。下载仓库后直接打开 [docs/index.html](docs/index.html) 即可离线使用。跟打时可显示逐字键码，练习目标词优先排列。自由输入时按词选择候选。
- **[Fcitx 5 插件](fcitx5/)** 支持末尾补全、连续组句和本地词频学习。例如输入 `zcxzhlyqkzdyplu`，插件可整句选出「泉州來去食飯」，网页端需依次选出「泉州」「來去」「食飯」。

[跟打篇目](notes/pages.md)包括两篇寓言《北風佮日頭》《守株待兔》、泉州南岸记忆版童谣[《天烏烏》](https://enyao39.github.io/Minnan-Typing/#thinn-oo-oo)，以及《無眠》《牽成阮的愛》《繁華攏是夢》三首歌的歌词。

## 词表与读音

网页和插件共用一份基础词表，含 88,069 组字词与无调读音。词表以泉州资料为主，另收部分台湾读音。不同腔口的读音并列收录，无需切换输入模式。例如「來去」可按 `lai-khir`（`lyqk`）或 `lai-khi`（`lyqi`）输入。

部分词音由字头读音推定，尚未逐地区核对。候选排序未用泉州日常对话语料验证。数据来源和测试方法见[日常语料与词表测试](notes/corpora.md)。提交读音修订时，请注明地区、字词、台罗和例句。

## 构建与测试

仓库已包含生成的网页和插件词表。修改练习文本或词表后，在仓库根目录使用 Python 3.10 或更高版本运行以下命令。

```sh
python3 build_pages.py
python3 build_fcitx5.py
python3 -m unittest
```

修改繁简对照表后，用 `python3 build_pages.py` 更新离线页面，并重新安装插件数据。装有 Node.js 和 jsdom 时，可用 `node test_scripts.cjs` 测试网页繁简切换。

从上游数据重建基础词表时，先运行 `python3 build_candidates.py --fetch`。键位设计和对照实验见 [E3 键表](mixed-columns.json)和[双拼、三拼与混拼对照实验](notes/experiments.md)。

## 许可

项目原创代码、文档和原创练习文本采用 [GPL-3.0-only](LICENSE)。改编词表采用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。内置歌词及随稿台罗不在上述许可范围内。来源与署名见 [NOTICE.md](NOTICE.md)。
