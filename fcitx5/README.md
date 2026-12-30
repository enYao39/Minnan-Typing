# 泉罗混拼 E3 · Fcitx 5

这是 Linux 上的 Fcitx 5 原生插件。这个目录已带 E3 音节表、汉字词表、源码和许可，可以单独复制。无需 Rime、Python、网络词库或额外的拼音引擎。当前版本在 Fedora x86_64 的 Fcitx 5.1.25 上做过隔离加载和模拟按键测试，尚未在真实桌面应用中验证。

## 使用本机预编译包

如果拿到的是 `tsuanlo-fcitx5-fedora45-x86_64.tar.gz`，包内 `usr/` 是已编译的安装目录，`source/` 是配套源码。它面向 Fedora 45 x86_64、Fcitx 5.1.25。其他环境请按下一节从源码构建。

解压后进入含有 `usr/` 和 `source/` 的目录。先用 `find usr -type f` 核对七个文件。以下命令安装到系统目录，会覆盖相同名称的旧版本。安装完成后按下文「安装和启用」的第 2 步继续。卸载时可对照这七个文件的路径。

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

测试会在临时目录安装并加载插件，通过模拟客户端检查逐键预编辑、翻页、选词、退格、取消和台罗上屏。测试进程只启用泉罗，可能提示找不到 `keyboard-us`。最后应显示 `Tsuanlo E3 smoke test passed`。测试结束后自动移除临时目录，不写入你的桌面配置。

## 安装和启用

1. 确认构建成功后，在同一目录执行 `sudo cmake --install build`。这会在当前 Fcitx 5 系统目录安装共享库、两份配置、词表和许可。保留构建目录下的 `install_manifest.txt` 供卸载时核对。
2. 重启 Fcitx 5 或重新登录。运行 `fcitx5-configtool`，添加「泉罗混拼 E3」或「Tsuanlo E3」。若搜索不到，取消「只显示当前语言」，再检查插件和数据是否安装在同一套 Fcitx 5 目录下。
3. 切换到泉罗后，在文本编辑器中输入 `zcxzh`。支持行内预编辑的应用会在光标处显示 `tsuan-tsiu`，否则由输入面板显示。候选文字只含汉字。按空格应得到「泉州」。

## 常用按键

| 操作 | 按键 |
| --- | --- |
| 输入键码 | 英文小写字母，连续输入即可 |
| 选本页首项 | 空格 |
| 选本页指定项 | 1 至 5，或点选候选 |
| 上一页、下一页 | 减号、等号，或 PageUp、PageDown |
| 删除最后一键 | Backspace |
| 取消本次输入 | Esc |
| 直接上屏已拼完整的无调台罗 | Enter |

试打 `zcxzhlyqkzdyplu`，依次选「泉州」「來去」「食飯」。每选一次只消耗对应的开头部分。没有候选时可退格修改，或在拼写完整时用 Enter 输入台罗。预编辑中的 Ø 表示零声母，方括号表示未识别的编码。

词表按固定顺序返回最长匹配和较短候选。桌面端目前不支持个人学习、文章提示、自动组句或专用的中文标点转换。上屏后请用应用本身的撤销和编辑功能。

## 卸载

先在 Fcitx 5 配置中移除泉罗。核对 `build/install_manifest.txt`，只删除这次安装的 `libtsuanlo.so`、`addon/tsuanlo.conf`、`inputmethod/tsuanlo.conf` 以及 `share/fcitx5/tsuanlo/` 中清单列出的文件。重启 Fcitx 5。不要删除其他输入法或整个配置目录。

## 数据

`data/syllables.tsv` 保存键串到台罗的映射，单键行用于显示未完成的声母。`data/words.tsv` 保存键串和汉字，同码行按候选顺序排列。若持有完整仓库，在根目录执行 `python3 build_fcitx5.py` 即可从网页词表重新导出。代码许可见 [LICENSE](LICENSE)，词表署名及许可见 [NOTICE.md](NOTICE.md)。
