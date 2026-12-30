# 闽南语混拼 · E3 试打

可以[在线试打](https://enyao39.github.io/Minnan-Typing/)，也可以下载后用浏览器打开 [index.html](../docs/index.html) 离线试打。网页内置 [E3 键表](../mixed-columns.json)，不依赖 Python、服务器或网络。使用英文输入状态，或直接点击键位。网页只在当前页面处理输入，刷新后清空。

## 文章跟打

默认打开《北風佮日頭》，标题处可以换到《守株待兔》。两篇分别根据伊索寓言和《韩非子·五蠹》的故事改写，未转载现代译本。开篇用字和读音参考《當代泉州音字彙》，全篇是试读稿，部分读法可能与本地片区不同。也可以在 [HokkienLang 读另一版《北風佮日頭》](https://hokkienlang.org/zh-hant/stories/the-north-wind-and-the-sun/)。

- 练键码时按台罗连续输入，无需标点，打开「键码提示」可看逐字按键。第一句「有一工，北風佮日頭相爭。」对应 `ou ziv kau pai hcu kay liv dt saa zia`。
- 练选词时，课文中的目标词会提前到首位，需选对汉字。按空格选首项，选错可按「撤回」。此处的首选表现不反映自由输入的排序质量。
- 每句完成后按 Enter。用「看全文」查看普通话大意或跳到某句。同一次打开页面时，各个篇目、两种练法各自保留进度。「重练」仅清除当前文章当前练法。
- [articles.json](../articles.json) 的每句依次为汉字、无调台罗、普通话大意。台罗用连字符连接词内音节，用空格分词，每个汉字对应一个音节。

## 童谣跟打

选择「童谣 → 天烏烏」。[泉州南岸记忆版](../rhymes.json) 参照[《美丽晋江古厝缘》第 64 页](https://www.mnwhstq.com/szzy/mnwk/shkxzj/201804/P020180418347455602095.pdf#page=64)，按个人记忆整理。全篇七句，两遍「掘啊掘」各打一次 `kuvoaykuv`，以「兩人相拍弄破鼎」收尾。打开页面时在网址末尾加 `#thinn-oo-oo` 可直达这一篇。

## 歌词全文跟打

点「文章跟打」左上方的篇名，在「歌曲」分组选择任意一首。网页已内置 [来稿文本](../songs.json)，无需另外查找或导入。点击「键码提示」逐字看按键。拼完整句后按 Enter 换行。「练选词」会优先显示当前歌词里的词，只有确认上屏后才能换行。

| 曲目 | 行数 | 读音与处理 |
| --- | ---: | --- |
| 蘇打綠《無眠》 | 47 | 按来稿的左右两栏依次分行，保留原字、台罗和重复段落，未补写其他版本的内容。 |
| 鳳飛飛《牽成阮的愛》 | 45 | 保留结尾的三句重唱。「今仔日」按来稿的 `kia̋nn-ji̍t` 读两音节，「今仔」共用一组按键。 |
| 江蕙《繁華攏是夢》 | 39 | 来稿中 18 行非空歌词按各自的 LRC 时间戳展开。无调台罗为试读，尚未由母语者校订。 |

「看全文」可查看前两首的原始带调台罗，以及第三首各行的时间标记。键码使用无调拼写。需要校订时，修改仓库里的 `songs.json` 并重新生成网页。

## 汉字选词

切到「汉字选词」。用 `zcxzh` 试打泉州，或连打 `zcxzhlyqkzdyplu`，按三次空格依次选出「泉州」「來去」「食飯」。

- 空格选本页第一项，数字或点击选其他候选。用减号、等号或 PageUp、PageDown 翻页。优先匹配开头最长的词，选词后保留剩余编码。
- 编码区退格改码，Esc 清码。没有编码时按退格可撤回上次选词。Enter 直接上屏无调台罗。Shift + 空格在编码中分词。已上屏的文字可单独复制、撤回或清空。
- 「台罗试打」保留原来的无调预览，空格分词。「短句练习」有 10 题，可显示键码、关闭下一键提示。切换模式分别保留各自的输入。
- 键帽右上角蓝字为声母，橙字为可选尾码。下方绿字为第二键。F、J 在第二键时分别引导 nnh、元音后的 ngh，第三键再打基础韵母。虚线为未完成拼写，红色为无法解码的组合。

页面内置字词索引，按汉字和无调读音去重。用 `python3 build_candidates.py --fetch` 可从[列明来源](../NOTICE.md)的《當代泉州音字彙》、台華線頂對照典与 iTaigi 重建。优先试打词和泉州条目，部分字音由字头推断，输入行显示无调台罗，候选只列汉字。使用静态排序和手工补词，尚无整句语境模型。词表的来源、改动和 CC BY-SA 4.0 许可也在网页使用说明内。起引频次未嵌入页面。

## 更新 GitHub Pages

从仓库根目录运行 `python3 build_pages.py`，脚本离线校验篇章和词表，更新 `docs/` 并生成 `minnan-typing-pages.zip`。解压后打开 `index.html` 即可试打。压缩包还带有 `.nojekyll`、许可全文与署名。个人词频、开发缓存和插件不会打包。

本仓库从 `gh-pages` 分支的根目录发布。这个分支只包含 `main` 中 `docs/` 的内容。更新 `main` 不会自动替换线上页面。发布前请核对内置文本的分发授权。

维护者在 `main` 上重新生成页面、通过测试并提交推送后，可以在仓库根目录执行以下命令，把已提交的网页同步到发布分支。推送后可查看 [Pages 部署状态](https://github.com/enYao39/Minnan-Typing/actions/workflows/pages/pages-build-deployment)。

```sh
git fetch origin gh-pages &&
site=$(git commit-tree main:docs -p origin/gh-pages -m "更新试打页 $(git rev-parse --short main)") &&
git push origin "$site:refs/heads/gh-pages"
```

若要手动配置，打开 **Settings → Pages**，选择 **Deploy from a branch**，分支选 `gh-pages`，目录选 `/(root)`。详见 [GitHub Pages 发布来源说明](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)。
