# 泉罗混拼 · E3 试打

用浏览器打开 [index.html](../docs/index.html) 即可离线试打。网页内置 [E3 键表](../mixed-columns.json)，不依赖 Python、服务器或网络。使用英文输入状态，或直接点击键位。网页只在当前页面处理输入，刷新后清空。

## 文章跟打

默认打开《北風佮日頭》，标题处可以换到《守株待兔》。两篇分别根据伊索寓言和《韩非子·五蠹》的故事改写，未转载现代译本。开篇用字和读音参考《當代泉州音字彙》，全篇是试读稿，部分读法可能与本地片区不同。也可以在 [HokkienLang 读另一版《北風佮日頭》](https://hokkienlang.org/zh-hant/stories/the-north-wind-and-the-sun/)。

- 练键码时按台罗连续输入，无需标点，打开「键码提示」可看逐字按键。第一句「有一工，北風佮日頭相爭。」对应 `ou ziv kau pai hcu kay liv dt saa zia`。
- 练选词时，课文中的目标词会提前到首位，需选对汉字。按空格选首项，选错可按「撤回」。此处的首选表现不反映自由输入的排序质量。
- 每句完成后按 Enter。用「看全文」查看普通话大意或跳到某句。同一次打开页面时，两篇文章、两种练法各自保留进度。「重练」仅清除当前文章当前练法。
- [articles.json](../articles.json) 的每句依次为汉字、无调台罗、普通话大意。台罗用连字符连接词内音节，用空格分词，每个汉字对应一个音节。

## 汉字选词

切到「汉字选词」。用 `zcxzh` 试打泉州，或连打 `zcxzhlyqkzdyplu`，按三次空格依次选出「泉州」「來去」「食飯」。

- 空格选本页第一项，数字或点击选其他候选。用减号、等号或 PageUp、PageDown 翻页。优先匹配开头最长的词，选词后保留剩余编码。
- 编码区退格改码，Esc 清码。没有编码时按退格可撤回上次选词。Enter 直接上屏无调台罗。Shift + 空格在编码中分词。已上屏的文字可单独复制、撤回或清空。
- 「台罗试打」保留原来的无调预览，空格分词。「短句练习」有 10 题，可显示键码、关闭下一键提示。切换模式分别保留各自的输入。
- 键帽右上角蓝字为声母，橙字为可选尾码。下方绿字为第二键。F、J 在第二键时分别引导 nnh、元音后的 ngh，第三键再打基础韵母。虚线为未完成拼写，红色为无法解码的组合。

页面内置字词索引，按汉字和无调读音去重。用 `python3 build_candidates.py --fetch` 可从[列明来源](../NOTICE.md)的《當代泉州音字彙》、台華線頂對照典与 iTaigi 重建。优先试打词和泉州条目，部分字音由字头推断，输入行显示无调台罗，候选只列汉字。使用静态排序和手工补词，尚无整句语境模型。词表的来源、改动和 CC BY-SA 4.0 许可也在网页使用说明内。起引频次未嵌入页面。

## 准备 GitHub Pages

从仓库根目录运行 `python3 build_pages.py`，脚本离线校验篇章和词表，更新 `docs/` 并生成 `tsuanlo-pages.zip`。解压后打开 `index.html` 即可试打。压缩包还带有 `.nojekyll`、许可全文与署名。个人词频、开发缓存和插件不会打包。

决定公开时，在 GitHub 仓库的 **Settings → Pages** 中选择 **Deploy from a branch**，来源选 `main` 和 `/docs`，再保存。详见 [GitHub Pages 发布来源说明](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)。本地生成压缩包不会启用发布。
