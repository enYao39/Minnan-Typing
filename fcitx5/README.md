# 闽南语混拼 E3 · Fcitx 5

这是 Linux 上的 Fcitx 5 原生插件。输入法和插件内部标识沿用 `tsuanlo`，以便旧配置继续使用。这个目录已带 E3 音节表、汉字词表、源码和许可，可以单独复制。无需 Rime、Python、网络词库或额外的拼音引擎。当前版本在 Fedora x86_64 的 Fcitx 5.1.25 上做过隔离加载、模拟按键和重启测试。

## 使用本机预编译包

如果拿到的是 `minnan-typing-fcitx5-fedora45-x86_64.tar.gz`，包内 `usr/` 是已编译的安装目录，`source/` 是配套源码。它面向 Fedora 45 x86_64、Fcitx 5.1.25。其他环境请按下一节从源码构建。

解压后进入含有 `usr/` 和 `source/` 的目录。先用 `find usr -type f` 核对安装清单。以下命令安装到系统目录，会覆盖相同名称的旧版本。安装完成后按下文「安装和启用」的第 2 步继续。卸载时可对照清单中的路径。

```sh
sudo install -Dm755 usr/lib64/fcitx5/libtsuanlo.so /usr/lib64/fcitx5/libtsuanlo.so
for file in usr/share/fcitx5/*/tsuanlo.conf usr/share/fcitx5/tsuanlo/*; do
    sudo install -Dm644 "$file" "/$file"
done
```

## 编译并试运行

需要 CMake 3.16 以上、支持 C++20 的编译器、Fcitx 5.1 系列的核心开发文件，以及正在使用的 Fcitx 5。Fedora 可使用 `cmake`、`gcc-c++`、`make`、`fcitx5-devel`。请确保开发包与桌面使用的 Fcitx 5 版本一致。

在本说明所在的 `fcitx5/` 目录运行以下命令。

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DFCITX_INSTALL_USE_FCITX_SYS_PATHS=ON
cmake --build build
sh test.sh build
```

测试会在临时目录安装并加载插件，通过模拟客户端检查逐键预编辑、末尾补全、长句、翻页、选词、退格、取消、台罗上屏、敏感输入和重启后的学习结果。测试进程只启用闽南语混拼，可能提示找不到 `keyboard-us`。最后应看到 `smoke test passed` 和 `restart test passed`。测试结束后自动移除临时目录，不写入你的桌面配置。

## 安装和启用

1. 确认构建成功后，在同一目录执行 `sudo cmake --install build`。这会在当前 Fcitx 5 系统目录安装共享库、两份配置、词表和许可。保留构建目录下的 `install_manifest.txt` 供卸载时核对。
2. 重启 Fcitx 5 或重新登录。运行 `fcitx5-configtool`，添加「闽南语混拼 E3」或「Minnan Typing E3」。若搜索不到，取消「只显示当前语言」，再检查插件和数据是否安装在同一套 Fcitx 5 目录下。
3. 切换到闽南语混拼后，在文本编辑器中输入 `zcxzh`。支持行内预编辑的应用会在光标处显示 `tsuan-tsiu`，否则由输入面板显示。候选文字只含汉字。按空格应得到「泉州」。

## 常用按键

| 操作 | 按键 |
| --- | --- |
| 输入键码 | 英文小写字母，连续输入即可 |
| 切换繁体和简体 | Ctrl+Alt+S，或输入法状态菜单中的「简体字」 |
| 选本页首项 | 空格 |
| 选本页指定项 | 1 至 5，或点选候选 |
| 上一页、下一页 | 减号、等号，或 PageUp、PageDown |
| 删除最后一键 | Backspace |
| 取消本次输入 | Esc |
| 直接上屏已拼完整的无调台罗 | Enter |

## 繁简切换

默认使用繁体。输入 `zcxzhlyqkzdyplu` 后按 `Ctrl+Alt+S`，首选会在「泉州來去食飯」和「泉州来去食饭」之间切换，按空格上屏当前字形。切换会刷新候选，保留未选的键码，不修改已经发送给应用的文字。两种字形共用学习记录。

`data/simplified.tsv` 每行用制表符分隔原字和简体字，未列出的字原样输出。插件只做单字替换，不需要安装 OpenCC。字形偏好保存在个人词表目录的 `script` 文件中。

## 试打日常对话

| 按键 | 新用户可试的首选 |
| --- | --- |
| `zcxz` | 泉州（末音节只打了声母） |
| `gcsizcxzhlau` | 我是泉州人 |
| `lkkntdetlucu` | 汝幾點轉厝 |
| `kixoalivoeloyh` | 今仔日會落雨（末音节只打了声母） |
| `kixoalivlkouoiubo` | 今仔日汝有閒無 |
| `kixoalivgclyqkzdyplu` | 今仔日我來去食飯 |

试打 `zcxzhlyqkzdyplu`，按一次空格可选整串「泉州來去食飯」。如果整句不对，选较短的「泉州」即可留下 `lai-khir-tsiah-perng` 继续选。Ø 表示零声母，方括号表示未识别的编码。Enter 只提交拼写完整的无调台罗。

插件在当前输入串内补全最后一个音节或词，用本地词表、相邻词搭配和选词次数给多种切分排序。遇到同音词、未收录的读音或陌生长句，首选可能有误。暂不支持每个音节都只敲声母、上屏后自动续写、文章提示或专用中文标点转换。

## 个人词表和本地学习

默认目录为 `~/.local/share/fcitx5/tsuanlo/`。如自定义了 Fcitx 数据目录，请在对应的 `tsuanlo/` 子目录中查找。

- `personal.tsv` 可选，每行用制表符分隔完整 E3 键串和汉字，一音节对应一字，最多 96 键。例如 `zcxzhlau` 和「泉州人」。修改后重启 Fcitx 5。
- `user.history.tsv` 在 Fcitx 5 保存数据时写入。每个选中的词记录完整键码、汉字和累计次数，最高 255。选择组句时分别计入组成它的词，不另存整句、输入顺序或取消的按键。该文件为仅当前用户可读写的明文，可能包含私人用词。要清空学习记录，先退出 Fcitx 5，再删除此文件并重新启动。
- 应用将输入框标为密码或敏感时，插件不使用个人词表和历史，也不学习本次选择。所有计算留在本机。

## 卸载

先在 Fcitx 5 配置中移除闽南语混拼。核对 `build/install_manifest.txt`，只删除这次安装的 `libtsuanlo.so`、`addon/tsuanlo.conf`、`inputmethod/tsuanlo.conf` 以及 `share/fcitx5/tsuanlo/` 中清单列出的文件。重启 Fcitx 5。不要删除其他输入法或整个配置目录。

## 数据

`data/syllables.tsv` 保存键串到台罗的映射，单键行用于显示未完成的声母。`data/words.tsv` 保存键串和汉字，同码行保留基础顺序。`data/priority.tsv` 保存键串、汉字、初始权重和可选的前词列表。权重由项目设置，不代表实际使用次数。

用完整仓库维护日常词时，先编辑 [daily.txt](daily.txt)，再在仓库根目录执行 `python3 build_fcitx5.py` 并重新安装数据。每行第一个词是目标，后面列出常见前词。可直接填基础词表已有的词，也可以用 `欲/beh` 或 `轉厝/terng-tshu` 指定读音。导出时逐字检查读音是否有词表依据。组合试读仍需本地核音。`!` 前缀用于优先显示某个同音词。构建插件无需重新生成词表。

代码许可见 [LICENSE](LICENSE)，词表署名及许可见 [NOTICE.md](NOTICE.md)。
