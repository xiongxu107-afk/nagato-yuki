# 长门有希 · 饥荒联机版模组

日常修改在这个仓库进行。游戏安装目录里的模组用于试玩，发布或测试时把仓库的 `nagato_yuki` 目录同步到游戏的 `mods` 目录。

- `nagato_yuki/` 包含可直接运行的模组、Lua 脚本及编译后的贴图和动画。游戏内的玩法见[模组说明](nagato_yuki/README.md)。
- 根目录的 Python 脚本用于生成和检查美术资源。`concept.png` 是人物美术的输入。

## 版本管理

当前版本为 **v0.7.1**，对应 Git 标签 `v0.7.1`；历史起点 `v0.6.21` 保留。
本仓库是后续开发的源码目录：先在这里修改、验证并提交，再同步到游戏安装目录。游戏里的副本用于试玩。

日常查看和保存改动：

```powershell
git status
git diff
git add <本次修改的文件>
git commit -m "说明本次修改"
```

发布新版本时更新 `nagato_yuki/modinfo.lua` 的版本号，提交代码、构建脚本和对应资源，再创建同名版本标签。测试存档、日志及临时预览不纳入版本管理。

`art_sources/parka/` 保存棉大衣的美术源图、生成说明和参考来源，`parka_art.py` 负责裁切和骨架适配。

## 本地生成资源

生成脚本需要 Python、Pillow、NumPy，以及本机已安装的《饥荒联机版》。将环境变量 `NAGATO_DST` 指向包含 `data/anim` 的游戏安装目录。

```powershell
python -m pip install Pillow numpy
$env:NAGATO_DST = "D:/mine/steam/steamapps/common/Don't Starve Together"
python build_assets.py
python build_guitar.py
python build_read.py
```

`build_assets.py` 会使用仓库中已有的鬼魂套装资源更新头像和帽子。调整动作时可单独运行对应脚本。提交美术改动时，将生成脚本和对应的游戏资源一起提交。

回归脚本 `tests/library_smoke.lua` 可放入独立的本机测试模组中，验证书柜储存、修复、存档、绑定及阅读中断。
