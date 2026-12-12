# 连点器（AutoClicker）

一个给 Windows 用的轻量连点器：单文件 exe，双击就能用，不用装 Python。界面默认竖屏，可以一键切成横屏。

![界面预览](docs/screenshot.png)

## 功能

- **点击频率**：0.1 ~ 50 次/秒，可输入任意数值，自动显示每次间隔毫秒
- **点击按键**：左键 / 右键 / 中键 / 左右交替
- **点击次数**：单击 / 双击 / 三击
- **触发方式**：按一下开始再按停，或按住时才连点
- **点击位置**：跟随鼠标，或固定坐标（可拾取当前鼠标位置）
- **运行时间**：设定秒数后自动停止（0 = 一直点）
- **启动快捷键**：默认 F6，可改成任意键，支持 Ctrl / Alt / Shift 组合；改完记住，重启不丢
- **外观**：6 套主题（自动跟随系统 / 午夜 / 石墨 / 森林 / 樱花 / 浅色）、窗口透明度、按键透明度
- **背景壁纸**：图片或视频都能当背景，支持直接拖进窗口
- **窗口置顶 / 关窗后台运行**：关掉窗口后进程留在托盘里，快捷键照样生效
- **横竖屏切换**：默认竖屏，点「其他 → 切换为横屏」即可换成两栏横屏，选择会被记住

## 用法

1. 到 [Releases](https://github.com/zxxxxxxGG/AutoClicker/releases) 页面下载 `AutoClicker.exe`（单文件，免安装）
2. 双击运行
3. 设好频率、按键、触发方式
4. 按 `F6`（或你自定义的快捷键）开始/停止；也可以直接点「开始」
5. 鼠标停在自己的窗口上时不会点击，方便随时切回界面

> 配置文件保存在 exe 同目录的 `autoclicker_config.json`；如果那个目录不可写，会退到 `%APPDATA%\AutoClicker\`。

## 从源码运行

```bat
pip install pillow av pystray
pythonw AutoClicker.pyw
```

- `pillow`：处理壁纸图片
- `av`（PyAV）：从视频壁纸抽帧（不装也能用，只是视频壁纸会退化成静态图）
- `pystray`：托盘后台运行

## 自己打包成单文件 exe

```bat
pip install pyinstaller
pyinstaller --noconfirm --clean --onefile --windowed --name "连点器" ^
  --hidden-import pystray._win32 --collect-submodules pystray ^
  --exclude-module numpy --exclude-module scipy --exclude-module pandas ^
  --exclude-module matplotlib --exclude-module IPython ^
  AutoClicker.pyw
```

## 说明

- 只支持 Windows（用 `SendInput` 发点击、`GetAsyncKeyState` 轮询快捷键）
- 点击逻辑全部走系统 API，不注入进程、不改游戏内存
- 严禁用于任何违反游戏用户协议或法律法规的用途，风险自负

## 许可

MIT License，见 [LICENSE](LICENSE)。


