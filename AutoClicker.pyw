# -*- coding: utf-8 -*-
"""
连点器 AutoClicker v3.0
- 自绘 Windows 10 扁平标题栏（无系统边框）+ 圆角
- 横屏双栏 / 竖屏单栏，多套主题（可跟随系统）
- 随机抖动：频率 ±N%、坐标 ±N 像素
- 延时启动、点满 N 次自动停、实时 CPS
- 只在绑定窗口生效（切走自动暂停）
- 多套方案预设，一键切换
- 图片、视频壁纸（视频抽帧播放，低内存）
- 左键/右键/中键/左右交替，单击/双击/三击
- 托盘后台、全局快捷键、防误点自身窗口
单文件、零第三方运行环境，双击即用。
"""
import base64
import ctypes
import io
import json
import os
import random
import sys
import threading
import time
import tkinter as tk
from ctypes import wintypes as wt

# ---------------------------------------------------------------- 可选依赖
try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except Exception:
    HAS_PIL = False

try:
    import pystray
    HAS_TRAY = True
except Exception:
    HAS_TRAY = False

TRAY_PNG_B64 = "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"

if getattr(sys, "frozen", False):
    APP_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

u32 = ctypes.WinDLL("user32", use_last_error=True)
shell32 = ctypes.WinDLL("shell32", use_last_error=True)
gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)
u32.GetForegroundWindow.restype = wt.HWND
u32.GetWindowThreadProcessId.argtypes = (wt.HWND, ctypes.POINTER(wt.DWORD))
u32.GetWindowThreadProcessId.restype = wt.DWORD
ULONG_PTR = ctypes.c_ulonglong if ctypes.sizeof(ctypes.c_void_p) == 8 else ctypes.c_ulong


# ---------------------------------------------------------------- Win32
class MOUSEINPUT(ctypes.Structure):
    _fields_ = [("dx", wt.LONG), ("dy", wt.LONG), ("mouseData", wt.DWORD),
                ("dwFlags", wt.DWORD), ("time", wt.DWORD), ("dwExtraInfo", ULONG_PTR)]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", wt.WORD), ("wScan", wt.WORD), ("dwFlags", wt.DWORD),
                ("time", wt.DWORD), ("dwExtraInfo", ULONG_PTR)]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [("uMsg", wt.DWORD), ("wParamL", wt.WORD), ("wParamH", wt.WORD)]


class _INPUTUNION(ctypes.Union):
    _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT), ("hi", HARDWAREINPUT)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wt.DWORD), ("u", _INPUTUNION)]


u32.SendInput.argtypes = (wt.UINT, ctypes.POINTER(INPUT), ctypes.c_int)
u32.SendInput.restype = wt.UINT
u32.GetAsyncKeyState.argtypes = (ctypes.c_int,)
u32.GetAsyncKeyState.restype = wt.WORD
u32.GetCursorPos.argtypes = (ctypes.POINTER(wt.POINT),)
u32.SetCursorPos.argtypes = (ctypes.c_int, ctypes.c_int)

BTN_FLAGS = {"left": (0x0002, 0x0004), "right": (0x0008, 0x0010), "middle": (0x0020, 0x0040)}


def send_click(button, fixed_pos=None):
    if fixed_pos is not None:
        u32.SetCursorPos(int(fixed_pos[0]), int(fixed_pos[1]))
    down, up = BTN_FLAGS[button]
    arr = (INPUT * 2)()
    arr[0].type = 0
    arr[0].u.mi.dwFlags = down
    arr[1].type = 0
    arr[1].u.mi.dwFlags = up
    u32.SendInput(2, arr, ctypes.sizeof(INPUT))


def key_down(vk):
    return bool(u32.GetAsyncKeyState(vk) & 0x8000)


kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
kernel32.CreateMutexW.restype = ctypes.c_void_p
kernel32.CreateMutexW.argtypes = (ctypes.c_void_p, wt.BOOL, wt.LPCWSTR)
u32.FindWindowW.restype = ctypes.c_void_p
u32.FindWindowW.argtypes = (wt.LPCWSTR, wt.LPCWSTR)
u32.ShowWindow.argtypes = (ctypes.c_void_p, ctypes.c_int)
u32.SetForegroundWindow.argtypes = (ctypes.c_void_p,)
_MUTEX = None


def acquire_single_instance():
    global _MUTEX
    try:
        _MUTEX = kernel32.CreateMutexW(None, True, "Local\\AutoClicker_Single_v1")
        if ctypes.get_last_error() == 183:
            return False
        return True
    except Exception:
        return True


SHOW_EVENT = "Local\\AutoClicker_Show_v1"

kernel32.CreateEventW.restype = ctypes.c_void_p
kernel32.CreateEventW.argtypes = (ctypes.c_void_p, wt.BOOL, wt.BOOL, wt.LPCWSTR)
kernel32.OpenEventW.restype = ctypes.c_void_p
kernel32.OpenEventW.argtypes = (wt.DWORD, wt.BOOL, wt.LPCWSTR)
kernel32.SetEvent.argtypes = (ctypes.c_void_p,)
kernel32.ResetEvent.argtypes = (ctypes.c_void_p,)
kernel32.WaitForSingleObject.argtypes = (ctypes.c_void_p, wt.DWORD)
kernel32.CloseHandle.argtypes = (ctypes.c_void_p,)
kernel32.OpenProcess.restype = ctypes.c_void_p
kernel32.OpenProcess.argtypes = (wt.DWORD, wt.BOOL, wt.DWORD)
kernel32.TerminateProcess.argtypes = (ctypes.c_void_p, wt.UINT)


def create_show_event():
    """正在运行的那一份用这个事件接收"请把窗口显示出来"的请求。"""
    try:
        return kernel32.CreateEventW(None, True, False, SHOW_EVENT)
    except Exception:
        return None


def signal_show():
    """通知已开着的实例把自己的窗口露出来。"""
    try:
        h = kernel32.OpenEventW(0x0002, False, SHOW_EVENT)   # EVENT_MODIFY_STATE
        if not h:
            return False
        kernel32.SetEvent(h)
        kernel32.CloseHandle(h)
        return True
    except Exception:
        return False


def kill_running_instance(hwnd):
    """万一旧实例连事件都不响应（界面卡死），结束它，让新实例顶上来。"""
    try:
        pid = wt.DWORD()
        u32.GetWindowThreadProcessId(wt.HWND(hwnd), ctypes.byref(pid))
        h = kernel32.OpenProcess(0x0001, False, pid.value)   # PROCESS_TERMINATE
        if h:
            kernel32.TerminateProcess(h, 0)
            kernel32.CloseHandle(h)
            return True
    except Exception:
        pass
    return False


def focus_running_instance():
    """让已经开着的那一份把窗口显示出来。

    以前是直接对窗口调 ShowWindow：如果那一份刚才是"收进托盘"（界面库认为窗口是隐藏的），
    外部强行显示会被界面库下一次刷新改回去，用户看到的就是"双击了完全没反应"。
    现在改成用命名事件通知它自己 deiconify，窗口状态才真正一致。
    """
    hwnd = None
    for _ in range(14):
        hwnd = u32.FindWindowW(None, "连点器")
        if hwnd:
            break
        time.sleep(0.2)
    if not hwnd:
        return None                     # 压根没有在跑的实例

    signal_show()
    deadline = time.time() + 3.5
    while time.time() < deadline:
        if u32.IsWindowVisible(wt.HWND(hwnd)):
            u32.SetForegroundWindow(wt.HWND(hwnd))
            return True
        time.sleep(0.15)

    # 事件没被响应（比如跑的是老版本），退一步用系统接口硬来
    try:
        u32.ShowWindow(wt.HWND(hwnd), 5)
        u32.SetWindowPos(wt.HWND(hwnd), wt.HWND(-1), 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0040)
        u32.SetWindowPos(wt.HWND(hwnd), wt.HWND(-2), 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0040)
        u32.SetForegroundWindow(wt.HWND(hwnd))
        time.sleep(0.6)
        if u32.IsWindowVisible(wt.HWND(hwnd)):
            return True
    except Exception:
        pass
    return False


# ---------------------------------------------------------------- 键名
VK_NAMES = {
    0x08: "Backspace", 0x09: "Tab", 0x0D: "Enter", 0x13: "Pause", 0x14: "CapsLock",
    0x1B: "Esc", 0x20: "Space", 0x21: "PageUp", 0x22: "PageDown", 0x23: "End",
    0x24: "Home", 0x25: "←", 0x26: "↑", 0x27: "→", 0x28: "↓", 0x2C: "PrtSc",
    0x2D: "Insert", 0x2E: "Delete", 0x5B: "Win", 0x5C: "Win", 0x5D: "Menu",
    0x90: "NumLock", 0x91: "ScrollLock", 0xA0: "LShift", 0xA1: "RShift",
    0xA2: "LCtrl", 0xA3: "RCtrl", 0xA4: "LAlt", 0xA5: "RAlt",
    0xBA: ";", 0xBB: "=", 0xBC: ",", 0xBD: "-", 0xBE: ".", 0xBF: "/", 0xC0: "`",
    0xDB: "[", 0xDC: "\\", 0xDD: "]", 0xDE: "'",
    0x04: "鼠标中键", 0x05: "鼠标侧键1", 0x06: "鼠标侧键2",
}
for _i in range(0x70, 0x88):
    VK_NAMES[_i] = "F%d" % (_i - 0x6F)
for _i in range(0x30, 0x3A):
    VK_NAMES[_i] = chr(_i)
for _i in range(0x41, 0x5B):
    VK_NAMES[_i] = chr(_i)
for _i in range(0x60, 0x6A):
    VK_NAMES[_i] = "Num%d" % (_i - 0x60)

MOD_MAIN = {"ctrl": 0x11, "alt": 0x12, "shift": 0x10}
MOD_ORDER = ("ctrl", "alt", "shift")
MOD_LABEL = {"ctrl": "Ctrl", "alt": "Alt", "shift": "Shift"}
PURE_MOD_VKS = {0x10, 0x11, 0x12, 0xA0, 0xA1, 0xA2, 0xA3, 0xA4, 0xA5, 0x5B, 0x5C}


def vk_label(vk):
    return VK_NAMES.get(vk, "VK_0x%02X" % vk)


def combo_down(mods, vk):
    if not key_down(vk):
        return False
    for m in mods:
        if not key_down(MOD_MAIN[m]):
            return False
    return True


def hotkey_text(mods, vk):
    return " + ".join([MOD_LABEL[m] for m in MOD_ORDER if m in mods] + [vk_label(vk)])


# ---------------------------------------------------------------- 主题
THEMES = {
    "midnight": dict(label="午夜", bg="#131418", card="#1c1e24", chip="#282b34", hover="#333741",
                     fg="#e9ecf1", sub="#8b93a1", chip_fg="#c3c9d4", accent="#3b82f6",
                     accent_d="#2563eb", on_accent="#ffffff", ok="#22c55e",
                     warn="#f59e0b", danger="#ef4444"),
    "graphite": dict(label="石墨", bg="#0b0b0d", card="#17171b", chip="#24242b", hover="#2f2f38",
                     fg="#f1f1f4", sub="#8b8b95", chip_fg="#c7c7d1", accent="#a855f7",
                     accent_d="#9333ea", on_accent="#ffffff", ok="#22c55e",
                     warn="#f59e0b", danger="#ef4444"),
    "forest": dict(label="森林", bg="#0e1512", card="#172019", chip="#1f2b23", hover="#293a2e",
                   fg="#e6f0e8", sub="#87a090", chip_fg="#bcd0c2", accent="#22c55e",
                   accent_d="#16a34a", on_accent="#08130c", ok="#22c55e",
                   warn="#f59e0b", danger="#ef4444"),
    "sakura": dict(label="樱花", bg="#1a1216", card="#241820", chip="#2f1f29", hover="#3d2a36",
                   fg="#f7e9ef", sub="#b39aa6", chip_fg="#dcc3ce", accent="#ec4899",
                   accent_d="#db2777", on_accent="#ffffff", ok="#22c55e",
                   warn="#f59e0b", danger="#ef4444"),
    "light": dict(label="浅色", bg="#eef1f6", card="#ffffff", chip="#eceff4", hover="#e0e5ee",
                  fg="#1b2026", sub="#6b7480", chip_fg="#4b5563", accent="#2563eb",
                  accent_d="#1d4ed8", on_accent="#ffffff", ok="#16a34a",
                  warn="#d97706", danger="#dc2626"),
    "glass": dict(label="液态玻璃", bg="#e8eef7", card="#f4f8ff", chip="#e2ebf7",
                  hover="#d3e2f5", fg="#1b2532", sub="#5d6b7d", chip_fg="#35465c",
                  accent="#38bdf8", accent_d="#0ea5e9", on_accent="#062a3d", ok="#10b981",
                  warn="#f59e0b", danger="#ef4444"),
}
# 卡片描边色：亮主题用浅灰，暗主题用略亮的边，玻璃主题用白色高光
_THEME_LINE = {"midnight": "#2b2f39", "graphite": "#26262e", "forest": "#26352b",
               "sakura": "#3a2733", "light": "#e3e8f1", "glass": "#ffffff"}
for _k, _v in THEMES.items():
    _v["line"] = _THEME_LINE.get(_k, _v["card"])
THEME_CHOICES = [("auto", "自动"), ("midnight", "午夜"), ("graphite", "石墨"),
                 ("forest", "森林"), ("sakura", "樱花"), ("light", "浅色")]


def system_is_light():
    try:
        import winreg
        k = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                           r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")
        v, _ = winreg.QueryValueEx(k, "AppsUseLightTheme")
        winreg.CloseKey(k)
        return bool(v)
    except Exception:
        return False


# ---------------------------------------------------------------- 窗口质感
class _ACCENT(ctypes.Structure):
    _fields_ = [("AccentState", ctypes.c_int), ("AccentFlags", ctypes.c_int),
                ("GradientColor", ctypes.c_uint), ("AnimationId", ctypes.c_int)]


class _WCAD(ctypes.Structure):
    _fields_ = [("Attribute", ctypes.c_int), ("Data", ctypes.c_void_p),
                ("SizeOfData", ctypes.c_size_t)]


def _top_hwnd(root):
    try:
        h = int(root.winfo_id())
        top = u32.GetAncestor(wt.HWND(h), 2)     # GA_ROOT
        if top:
            return int(top)
        parent = u32.GetParent(wt.HWND(h))
        return int(parent) if parent else h
    except Exception:
        return 0


def _is_win11():
    try:
        return sys.getwindowsversion().build >= 22000
    except Exception:
        return False


def set_blur_behind(hwnd, on, tint=0x99FFFFFF):
    """窗口背后加一层模糊（Win10/11），配合半透明就是磨砂玻璃。"""
    try:
        fn = u32.SetWindowCompositionAttribute
        fn.argtypes = (wt.HWND, ctypes.POINTER(_WCAD))
        fn.restype = wt.BOOL
        acc = _ACCENT()
        acc.AccentState = 4 if on else 0
        acc.AccentFlags = 2
        acc.GradientColor = tint
        blob = _WCAD(19, ctypes.cast(ctypes.byref(acc), ctypes.c_void_p),
                     ctypes.sizeof(acc))
        fn(wt.HWND(hwnd), ctypes.byref(blob))
        return True
    except Exception:
        return False


def set_round_corner(hwnd, on=True):
    """Win11 圆角 + 柔和外阴影。"""
    ok = False
    try:
        dwm = ctypes.WinDLL("dwmapi")
        pref = ctypes.c_int(2 if on else 1)          # 2=圆角 1=不圆角
        dwm.DwmSetWindowAttribute(wt.HWND(hwnd), 33, ctypes.byref(pref),
                                  ctypes.sizeof(pref))
        shadow = ctypes.c_int(1)                     # 保留系统阴影，边缘更柔
        dwm.DwmSetWindowAttribute(wt.HWND(hwnd), 2, ctypes.byref(shadow),
                                  ctypes.sizeof(shadow))
        ok = True
    except Exception:
        pass
    return ok


def set_round_region(hwnd, w, h, radius, on=True):
    """无边框窗口的圆角（Win10/11 通用），靠 SetWindowRgn 裁切。"""
    try:
        if not on or radius <= 0:
            u32.SetWindowRgn(wt.HWND(hwnd), None, True)
            return True
        rgn = gdi32.CreateRoundRectRgn(0, 0, int(w) + 1, int(h) + 1,
                                       int(radius) * 2, int(radius) * 2)
        u32.SetWindowRgn(wt.HWND(hwnd), rgn, True)
        return True
    except Exception:
        return False


def set_app_window(hwnd):
    """让无边框窗口仍然出现在任务栏 / Alt+Tab 里。"""
    try:
        GWL_EXSTYLE = -20
        WS_EX_APPWINDOW = 0x00040000
        WS_EX_TOOLWINDOW = 0x00000080
        ex = u32.GetWindowLongW(wt.HWND(hwnd), GWL_EXSTYLE) & 0xFFFFFFFF
        ex = (ex | WS_EX_APPWINDOW) & ~WS_EX_TOOLWINDOW
        u32.SetWindowLongW(wt.HWND(hwnd), GWL_EXSTYLE, ctypes.c_long(ex))
        return True
    except Exception:
        return False


# ---------------------------------------------------------------- 配置
DEFAULT_CFG = {"cps": 10.0, "target": "left", "click_type": 1, "mode": "toggle",
               "vk": 0x75, "mods": [], "pos_mode": "cursor", "x": 0, "y": 0,
               "topmost": True, "min_to_tray": True, "theme": "auto",
               "wall": "", "wall_kind": "", "run_limit": 0,
               "alpha": 1.0, "btn_alpha": 0.72, "orient": "portrait", "round_corner": True,
               # v2.1 新增
               "jitter": 0, "jitter_pos": 0, "delay": 0, "max_clicks": 0,
               "bind_pid": 0, "bind_title": "",
               "profiles": {}, "profile": "", "zoom": 1.0}

LAST_SAVE_ERROR = ""
CONFIG_PATH = os.path.join(APP_DIR, "autoclicker_config.json")


def _fallback_dir():
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    d = os.path.join(base, "AutoClicker")
    try:
        os.makedirs(d, exist_ok=True)
    except Exception:
        pass
    return d


def _writable(d):
    try:
        p = os.path.join(d, ".ac_write_test")
        with open(p, "wb") as f:
            f.write(b"1")
        os.remove(p)
        return True
    except Exception:
        return False


if not os.path.exists(CONFIG_PATH) and not _writable(APP_DIR):
    CONFIG_PATH = os.path.join(_fallback_dir(), "autoclicker_config.json")


def load_config():
    cfg = dict(DEFAULT_CFG)
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            cfg.update({k: v for k, v in data.items() if k in DEFAULT_CFG})
    except Exception:
        pass
    return cfg


def save_config(cfg):
    global CONFIG_PATH, LAST_SAVE_ERROR
    for target in (CONFIG_PATH, os.path.join(_fallback_dir(), "autoclicker_config.json")):
        try:
            d = os.path.dirname(target)
            if d and not os.path.isdir(d):
                os.makedirs(d, exist_ok=True)
            tmp = target + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(cfg, f, ensure_ascii=False, indent=2)
            os.replace(tmp, target)
            CONFIG_PATH = target
            LAST_SAVE_ERROR = ""
            return True
        except Exception as e:
            LAST_SAVE_ERROR = "%s (%s)" % (target, e)
    return False


def verify_saved(key, value):
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f).get(key) == value
    except Exception:
        return False


def fmt_num(v):
    return str(int(v)) if abs(v - round(v)) < 1e-9 else ("%g" % round(v, 2))


def _hex2rgb(c):
    c = c.strip()
    if c.startswith("#") and len(c) == 7:
        return (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    return (255, 255, 255)


def _mixc(c1, c2, t):
    """把 c1 往 c2 混 t（0..1），用于模拟半透明。"""
    r1, g1, b1 = _hex2rgb(c1)
    r2, g2, b2 = _hex2rgb(c2)
    t = max(0.0, min(1.0, t))
    return "#%02x%02x%02x" % (int(round(r1 + (r2 - r1) * t)),
                              int(round(g1 + (g2 - g1) * t)),
                              int(round(b1 + (b2 - b1) * t)))


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


# ---------------------------------------------------------------- 布局常量
FONT = "Microsoft YaHei UI"
MARGIN = 14
GAP = 10
COL_W = 560      # 单栏宽度
PORT_W = MARGIN * 2 + COL_W                    # 竖屏总宽
LAND_W = MARGIN * 2 + COL_W * 2 + GAP          # 横屏总宽
DESIGN_W = PORT_W
DESIGN_H = 1160  # 预估总高（用于自动等比缩放）
HEAD_H = 52          # 顶栏高度
TITLE_H = 42         # 自绘标题栏高度（替代系统边框）
SEG_H = 34           # 分段按钮高度
CARD_PAD = 12        # 卡片内左右留白
WALL_DIR = os.path.join(os.environ.get("TEMP", os.path.expanduser("~")), "AutoClicker_wall")


# ---------------------------------------------------------------- 拖放
class _Slider(tk.Canvas):
    """细圆角滑轨 + 圆点滑块，纯 Canvas 画，配色随主题。"""

    def __init__(self, parent, lo, hi, value, on_change, w, h):
        tk.Canvas.__init__(self, parent, width=w, height=h, highlightthickness=0, bd=0)
        self.lo, self.hi = lo, hi
        self.val = value
        self.on_change = on_change
        self.colors = {"track": "#cccccc", "fill": "#3b82f6", "knob": "#2563eb"}
        self.pad = max(9, h // 3)
        self.bind("<Button-1>", self._pick)
        self.bind("<B1-Motion>", self._pick)
        self.bind("<Configure>", lambda e: self.redraw())

    def set_colors(self, colors):
        self.colors = colors
        self.redraw()

    def set(self, v):
        self.val = v
        self.redraw()

    def _pick(self, ev):
        w = self.winfo_width() or 1
        r = (ev.x - self.pad) / max(1, (w - 2 * self.pad))
        r = max(0.0, min(1.0, r))
        self.val = self.lo + r * (self.hi - self.lo)
        self.redraw()
        self.on_change(self.val)

    def redraw(self):
        self.delete("all")
        w = self.winfo_width() or int(self["width"])
        h = self.winfo_height() or int(self["height"])
        cy = h / 2.0
        x0, x1 = self.pad, max(self.pad + 4, w - self.pad)
        self.create_line(x0, cy, x1, cy, width=6, capstyle="round",
                         fill=self.colors["track"])
        r = (self.val - self.lo) / float(self.hi - self.lo)
        kx = x0 + r * (x1 - x0)
        self.create_line(x0, cy, kx, cy, width=6, capstyle="round",
                         fill=self.colors["fill"])
        self.create_oval(kx - 8, cy - 8, kx + 8, cy + 8, fill=self.colors["knob"],
                         outline=self.colors["track"], width=1)


class DropFiles:
    """接收窗口内拖入的文件（WM_DROPFILES）。"""

    WM_DROPFILES = 0x0233

    def __init__(self, root, callback):
        self.callback = callback
        self.queue = []                     # 只在这里记路径，Tk 的事交给主线程做
        self.ok = False
        try:
            hwnd = int(root.winfo_id())
            parent = u32.GetParent(hwnd)
            if parent:
                hwnd = parent
            self.hwnd = hwnd
            proto = ctypes.WINFUNCTYPE(ctypes.c_size_t, wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM)
            self._proto = proto
            self._wndproc = proto(self._handle)
            u32.SetWindowLongPtrW.restype = ctypes.c_size_t
            u32.SetWindowLongPtrW.argtypes = (wt.HWND, ctypes.c_int, ctypes.c_size_t)
            u32.CallWindowProcW.restype = ctypes.c_size_t
            u32.CallWindowProcW.argtypes = (ctypes.c_size_t, wt.HWND, wt.UINT,
                                            wt.WPARAM, wt.LPARAM)
            self._old = u32.SetWindowLongPtrW(hwnd, -4,
                                              ctypes.cast(self._wndproc, ctypes.c_void_p).value)
            shell32.DragAcceptFiles.argtypes = (wt.HWND, wt.BOOL)
            shell32.DragAcceptFiles(wt.HWND(hwnd), True)
            shell32.DragQueryFileW.argtypes = (wt.HANDLE, wt.UINT, wt.LPWSTR, wt.UINT)
            shell32.DragQueryFileW.restype = wt.UINT
            shell32.DragFinish.argtypes = (wt.HANDLE,)
            self.ok = True
        except Exception:
            self.ok = False

    def _handle(self, hwnd, msg, wparam, lparam):
        try:
            if msg == self.WM_DROPFILES:
                n = shell32.DragQueryFileW(wparam, 0xFFFFFFFF, None, 0)
                if n > 0:
                    buf = ctypes.create_unicode_buffer(1024)
                    if shell32.DragQueryFileW(wparam, 0, buf, 1024):
                        # 关键：回调运行在 Windows 消息分发里，绝不能碰 Tk
                        if len(self.queue) < 8:
                            self.queue.append(buf.value)
                shell32.DragFinish(wparam)
                return 0
            return u32.CallWindowProcW(self._old, hwnd, msg, wparam, lparam)
        except Exception:
            try:
                return u32.CallWindowProcW(self._old, hwnd, msg, wparam, lparam)
            except Exception:
                return 0


def cover_image(img, w, h):
    """等比裁剪填满目标尺寸。"""
    w = max(1, int(w))
    h = max(1, int(h))
    iw, ih = img.size
    scale = max(w / iw, h / ih)
    nw, nh = max(1, int(iw * scale + 0.5)), max(1, int(ih * scale + 0.5))
    img = img.resize((nw, nh), Image.BILINEAR)
    left = (nw - w) // 2
    top = (nh - h) // 2
    return img.crop((left, top, left + w, top + h))


VIDEO_EXT = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".m4v", ".wmv", ".gif"}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".jfif"}


# ---------------------------------------------------------------- 主程序
class App:
    MIN_CPS, MAX_CPS = 0.1, 500.0

    def __init__(self, root):
        self.root = root
        cfg = load_config()
        self.theme_mode = cfg.get("theme", "auto")
        if self.theme_mode not in [k for k, _ in THEME_CHOICES]:
            self.theme_mode = "auto"
        self.T = THEMES["midnight"]

        self.cps = clamp(float(cfg["cps"]), self.MIN_CPS, self.MAX_CPS)
        self.target = cfg["target"] if cfg["target"] in ("left", "right", "middle", "alt") else "left"
        self.click_type = int(cfg["click_type"]) if int(cfg["click_type"]) in (1, 2, 3) else 1
        self.mode = cfg["mode"] if cfg["mode"] in ("toggle", "hold") else "toggle"
        self.vk = int(cfg["vk"])
        mods = cfg.get("mods") or []
        self.mods = [m for m in MOD_ORDER if m in mods] if isinstance(mods, list) else []
        self.pos_mode = cfg["pos_mode"] if cfg["pos_mode"] in ("cursor", "fixed") else "cursor"
        self.pos = (int(cfg["x"]), int(cfg["y"]))
        self.topmost = bool(cfg["topmost"])
        self.min_to_tray = bool(cfg.get("min_to_tray", True))
        self.run_limit = max(0, int(cfg.get("run_limit", 0)))
        self.alpha = clamp(float(cfg.get("alpha", 1.0)), 0.6, 1.0)
        self.btn_alpha = clamp(float(cfg.get("btn_alpha", 0.72)), 0.15, 1.0)
        self.round_corner = bool(cfg.get("round_corner", True))
        self.orient = cfg.get("orient", "portrait")
        if self.orient not in ("portrait", "landscape"):
            self.orient = "portrait"
        # v2.1
        self.jitter = clamp(float(cfg.get("jitter", 0) or 0), 0.0, 60.0)
        self.jitter_pos = clamp(int(cfg.get("jitter_pos", 0) or 0), 0, 20)
        self.delay = clamp(float(cfg.get("delay", 0) or 0), 0.0, 60.0)
        self.max_clicks = max(0, int(cfg.get("max_clicks", 0) or 0))
        self.bind_pid = int(cfg.get("bind_pid", 0) or 0)
        self.bind_title = str(cfg.get("bind_title", "") or "")
        self.profiles = cfg.get("profiles") if isinstance(cfg.get("profiles"), dict) else {}
        self.profile = str(cfg.get("profile", "") or "")
        self._cps_marks = []
        self._cps_now = 0.0
        self._delay_until = 0.0
        self.zoom = clamp(float(cfg.get("zoom", 1.0) or 1.0), 0.65, 1.8)
        self._zoom_job = None
        self._show_evt = create_show_event()
        # 窗口手动尺寸（拖拽边缘 / 最大化后），None 表示按屏幕自适应
        self._user_size = None
        self._maximized = False
        self._restore_size = None
        self._oxd = 0.0          # 内容水平居中偏移（设计单位）
        self._resize = None       # 正在拖动边缘时记录起点
        self._win_w = 0
        self.design_w = LAND_W if self.orient == "landscape" else PORT_W
        self.design_h = 820 if self.orient == "landscape" else 1508
        self.cur_h = self.design_h
        self.wall_path = cfg.get("wall", "")
        self.wall_kind = cfg.get("wall_kind", "")

        self.running = False
        self.alive = True
        self.count = 0
        self.recording = False
        self.tray = None
        self.drop = None
        self.run_evt = threading.Event()
        self.warmup_deadline = 0.0
        self._ui_queue = []
        self._paint = []
        self._segs = {}
        self._toast_win = None
        self._last_running = False
        self._win_rect = None
        self._alt_state = False
        self._started_at = 0.0
        self._blocked = False
        self._last_sys_light = None
        self._last_theme_check = 0.0

        self.wall_photo = None
        self.wall_frames = []
        self.wall_idx = 0
        self._wall_cache = {}
        self._wall_token = 0
        self._loading_wall = False

        self.S = self._compute_scale()
        self.bg_item = None
        self._build_all()
        self.apply_theme(initial=True)
        self.refresh_segments()
        self.update_hotkey_label()
        self.update_pos_label()
        self.update_primary_button()
        self.root.attributes("-topmost", self.topmost)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.bind("<Map>", self._on_map)
        try:
            self.root.bind_all("<Control-MouseWheel>", self.on_zoom)
            self.root.bind_all("<MouseWheel>", self.on_wheel)
        except Exception:
            pass
        self.root.after(90, self.apply_window_look)

        threading.Thread(target=self.click_loop, daemon=True).start()
        threading.Thread(target=self.hotkey_loop, daemon=True).start()
        self.root.after(60, self.ui_tick)
        self.root.after(300, self._init_wallpaper)

    # ------------------------------------------------------------ 尺寸
    def _compute_scale(self):
        # 用户拖过边缘或最大化过：比例由窗口尺寸决定
        if getattr(self, "_user_size", None):
            uw, uh = self._user_size
            if self._maximized:
                # 铺满屏幕切了两栏，宽高都要放得下，一屏看完
                base = min(uw / float(max(1, self.design_w)),
                           uh / float(self.design_h + TITLE_H))
            else:
                # 手动拖宽就是想看得更大，放不下就往下滚
                base = uw / float(max(1, self.design_w))
            return clamp(base, 0.5, 2.2)
        try:
            base = float(self.root.tk.call("tk", "scaling")) / (96.0 / 72.0)
        except Exception:
            base = 1.0
        base = max(1.0, base)
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        # 用户手动缩放：Ctrl + 滚轮
        base *= self.zoom
        # 未放大时按屏幕自适应（预留自绘标题栏高度）；放大后超出部分用滚轮滚动查看
        if self.zoom <= 1.001:
            for _ in range(14):
                if ((self.design_h + TITLE_H) * base <= sh * 0.96
                        and self.design_w * base <= sw * 0.96):
                    break
                base *= 0.96
        # 宽度始终不超出屏幕
        max_w = sw * 0.94 / max(1, self.design_w)
        if base > max_w:
            base = max_w
        return base

    def px(self, n):
        return int(round(n * self.S))

    def fn(self, size, bold=False):
        # size 按磅给，换算成像素，随缩放系数变化
        return (FONT, -max(9, int(round(size * 1.333 * self.S))), "bold" if bold else "normal")

    # ------------------------------------------------------------ 构建
    def _build_all(self):
        T = self.T
        self.root.configure(bg=T["bg"])
        self.root.title("连点器")
        # 去掉系统标题栏与老式外框，改由自己画的扁平标题栏
        try:
            self.root.overrideredirect(True)
        except Exception:
            pass
        self._build_titlebar()
        # 视口（固定不动）
        self.canvas = tk.Canvas(self.root, highlightthickness=0, bd=0, bg=T["bg"])
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)
        th = self.px(TITLE_H)
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        # 用户手动定过窗口尺寸（拖边缘/最大化），否则按屏幕自适应
        if self._user_size:
            win_w = int(max(self.px(340), min(self._user_size[0], sw)))
            win_h = int(max(self.px(320), min(self._user_size[1], sh)))
            self._oxd = max(0.0, (win_w / self.S - self.design_w) / 2.0)
        else:
            win_w, win_h = None, None
            self._oxd = 0.0
        # 内容层（可滚动）：所有卡片都放这里面
        self.content = tk.Canvas(self.canvas, highlightthickness=0, bd=0, bg=T["bg"])
        self.bg_item = self.content.create_image(0, 0, anchor="nw")
        if self.orient == "landscape":
            self._build_landscape()
        else:
            self._build_portrait()
        w, h = self.px(self.design_w), self.px(self.cur_h)
        if win_w:
            content_w, total_h, view_h = win_w, win_h, win_h - th
            if self._maximized:
                _aw, _ah, ax, ay = self._work_area()
                x, y = ax, ay
            else:
                x, y = self.root.winfo_x(), self.root.winfo_y()
        else:
            # 窗口最多占到屏幕 94% 高，超出的内容靠滚轮滚动查看
            content_w = w
            view_h = max(self.px(200), min(h, int(sh * 0.94) - th))
            total_h = view_h + th
            x = max(0, (sw - content_w) // 2)
            y = max(0, (sh - total_h) // 2 - self.px(6))
        # 无边框窗口下 Tk 有时只应用尺寸、不应用坐标，稍后再用 Win32 定一次
        self.root.geometry("%dx%d" % (content_w, total_h))
        self.root.geometry("+%d+%d" % (x, y))
        try:
            self.root.after(20, lambda: self._force_pos(x, y))
        except Exception:
            pass
        # relheight 必须显式归零，否则会和 height 叠加
        self.canvas.place(x=0, y=th, relwidth=1, relheight=0, height=view_h)
        self.canvas.configure(scrollregion=(0, 0, content_w, h),
                              yscrollincrement=max(10, self.px(26)))
        self._content_item = self.canvas.create_window(
            0, 0, window=self.content, anchor="nw", width=content_w, height=h)
        # 注意：不要调用 resizable(False, False)。
        # 它会把 wm 的 min/max 尺寸钉在当时的窗口大小上，
        # 之后最大化 / 拖边缘再改尺寸会被 Tk 悄悄挡回去（界面看着没放大）。
        self._win_size = (content_w, total_h)
        self._win_w = content_w
        self._scrollable = h > view_h + 2
        if self._scrollable:
            try:
                self.canvas.yview_moveto(0)
            except Exception:
                pass
        self._bind_edge_resize()
        try:
            self.root.after(30, self.apply_window_look)
        except Exception:
            pass

    # ---------------- 自绘标题栏（Windows 10 扁平风）
    def _build_titlebar(self):
        th = self.px(TITLE_H)
        tb = tk.Frame(self.root, bd=0, highlightthickness=0)
        self._reg(tb, "titlebar")
        tb.place(x=0, y=0, relwidth=1, height=th)
        self.titlebar = tb

        # 左侧：应用色块 + 名称 + 版本
        dot = tk.Canvas(tb, width=self.px(9), height=self.px(9),
                        bd=0, highlightthickness=0)
        self._reg(dot, "titledot")
        dot.place(x=self.px(16), rely=0.5, anchor="w")
        dot.create_oval(0, 0, self.px(9), self.px(9), fill=self.T["accent"], outline="")

        t = tk.Label(tb, text="连点器", bd=0, anchor="w")
        self._reg(t, "titletxt")
        t.place(x=self.px(31), y=0, height=th)

        v = tk.Label(tb, text="v3.0", bd=0, anchor="w")
        self._reg(v, "titlever")
        v.place(x=self.px(88), y=0, height=th)

        au = tk.Label(tb, text="作者 zxxxxxx　·　AI 豆包", bd=0, anchor="w")
        self._reg(au, "titlesub")
        au.place(x=self.px(124), y=0, height=th)

        # 右侧：最大化 / 最小化 / 关闭
        for txt, wid, right_pad, role, cmd in (
                ("□", 44, 88, "titlebtn", self.toggle_maximize),
                ("─", 44, 44, "titlebtn", self.win_minimize),
                ("✕", 44, 0, "titleclose", self.on_close)):
            b = tk.Label(tb, text=txt, bd=0, anchor="center", cursor="hand2")
            self._reg(b, role)
            b.place(relx=1.0, x=-self.px(wid + right_pad), y=0,
                    width=self.px(wid), height=th)
            b.bind("<Button-1>", lambda e, c=cmd: c())
            b.bind("<Enter>", lambda e, w=b, r=role: self._tb_hover(w, r, True))
            b.bind("<Leave>", lambda e, w=b, r=role: self._tb_hover(w, r, False))
            if role == "titlebtn":
                self.tb_min = b
            else:
                self.tb_close = b

        # 底部一条细分隔线
        line = tk.Frame(self.root, bd=0, highlightthickness=0)
        self._reg(line, "titleline")
        line.place(x=0, y=th - 1, relwidth=1, height=1)
        self._titleline = line

        # 拖动
        for w in (tb, t, v, au):
            w.bind("<Button-1>", self._drag_start)
            w.bind("<B1-Motion>", self._drag_move)

    def _tb_hover(self, w, role, on):
        T = self.T
        try:
            if role == "titleclose":
                w.configure(bg=T["danger"] if on else T["bg"],
                            fg="#ffffff" if on else T["sub"])
            else:
                w.configure(bg=T["hover"] if on else T["bg"],
                            fg=T["fg"] if on else T["sub"])
        except Exception:
            pass

    def _drag_start(self, ev):
        self._drag = (ev.x_root, ev.y_root,
                      self.root.winfo_x(), self.root.winfo_y())

    def _drag_move(self, ev):
        d = getattr(self, "_drag", None)
        if not d:
            return
        x0, y0, wx, wy = d
        self.root.geometry("+%d+%d" % (wx + ev.x_root - x0,
                                       wy + ev.y_root - y0))

    # ---------------- 最大化 / 边缘拖拽改大小
    _EDGE_CURSOR = {"n": "size_ns", "s": "size_ns", "w": "size_we", "e": "size_we",
                    "nw": "size_nwse", "se": "size_nwse",
                    "ne": "size_nesw", "sw": "size_nesw"}

    def _ensure_visible(self):
        """启动自检：万一窗口没能显示（例如上次收进托盘就退了），强制显形。

        只显示、不抢焦点，免得打断正在做的事。
        """
        hwnd = _top_hwnd(self.root)
        if not hwnd:
            return
        try:
            if not u32.IsWindowVisible(wt.HWND(hwnd)):
                self.root.deiconify()
                u32.ShowWindow(wt.HWND(hwnd), 5)
                u32.SetWindowPos(wt.HWND(hwnd), None, 0, 0, 0, 0,
                                 0x0001 | 0x0002 | 0x0004 | 0x0010 | 0x0040)
        except Exception:
            pass

    def _force_pos(self, x, y):
        """无边框窗口改尺寸后 Tk 常常不应用坐标，这里只补位置。

        只改位置、不改尺寸（SWP_NOSIZE）：尺寸交给 Tk 自己设，
        否则 Tk 内部尺寸停在旧值，界面会整块空白。
        """
        hwnd = _top_hwnd(self.root)
        if not hwnd:
            return
        try:
            u32.SetWindowPos(wt.HWND(hwnd), None, int(x), int(y), 0, 0,
                             0x0001 | 0x0004 | 0x0010)   # NOSIZE|NOZORDER|NOACTIVATE
        except Exception:
            pass

    def _work_area(self):
        """任务栏以外的可用区域，返回 (宽, 高, 左, 上)。"""
        try:
            class _R(ctypes.Structure):
                _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long),
                            ("right", ctypes.c_long), ("bottom", ctypes.c_long)]
            r = _R()
            if u32.SystemParametersInfoW(0x0030, 0, ctypes.byref(r), 0):
                return (r.right - r.left, r.bottom - r.top, r.left, r.top)
        except Exception:
            pass
        return (self.root.winfo_screenwidth(), self.root.winfo_screenheight(), 0, 0)

    def toggle_maximize(self):
        if self._maximized:
            self._maximized = False
            self._user_size = self._restore_size or None
            self.orient = getattr(self, "_restore_orient", None) or "portrait"
        else:
            self._restore_size = (self.root.winfo_width(), self.root.winfo_height())
            self._restore_orient = self.orient
            self._restore_pos = (self.root.winfo_x(), self.root.winfo_y())
            aw, ah, ax, ay = self._work_area()
            self._maximized = True
            self._user_size = (aw, ah)
            # 铺满屏幕时切成两栏横屏，字号能放大又不至于要滚很久
            self.orient = "landscape"
        self.design_w = LAND_W if self.orient == "landscape" else PORT_W
        self.design_h = 820 if self.orient == "landscape" else 1508
        try:
            if not self._maximized:
                pos = getattr(self, "_restore_pos", None)
                if pos:
                    self.root.geometry("+%d+%d" % pos)
                    self.root.update_idletasks()
            self.S = self._compute_scale()
            self.rebuild()
            self.root.after(30, self.apply_window_look)
        except Exception:
            pass

    def _bind_edge_resize(self):
        if getattr(self, "_edge_bound", False):
            return
        self._edge_bound = True
        for ev, fn in (("<Motion>", self._motion_edge),
                       ("<Button-1>", self._resize_press),
                       ("<B1-Motion>", self._resize_drag),
                       ("<ButtonRelease-1>", self._resize_release),
                       ("<Configure>", self._on_root_configure)):
            try:
                self.root.bind(ev, fn, add="+")
            except Exception:
                pass

    def _edge_at(self, x, y):
        """鼠标在窗口的哪条边/哪个角上。"""
        w = self.root.winfo_width() or 1
        h = self.root.winfo_height() or 1
        e = max(4, self.px(7))
        L, R = x <= e, x >= w - e
        Tp, Bm = y <= e, y >= h - e
        if Tp and L:
            return "nw"
        if Tp and R:
            return "ne"
        if Bm and L:
            return "sw"
        if Bm and R:
            return "se"
        if L:
            return "w"
        if R:
            return "e"
        if Tp:
            return "n"
        if Bm:
            return "s"
        return ""

    def _motion_edge(self, ev):
        if self._resize:
            return
        try:
            d = self._edge_at(ev.x_root - self.root.winfo_rootx(),
                              ev.y_root - self.root.winfo_rooty())
            cur = self._EDGE_CURSOR.get(d, "")
            if cur != getattr(self, "_cur_cursor", None):
                self._cur_cursor = cur
                self.root.configure(cursor=cur)
                self.canvas.configure(cursor=cur)
        except Exception:
            pass

    def _resize_press(self, ev):
        try:
            x = ev.x_root - self.root.winfo_rootx()
            y = ev.y_root - self.root.winfo_rooty()
            d = self._edge_at(x, y)
        except Exception:
            return
        if not d:
            return
        self._resize = {"dir": d, "x0": ev.x_root, "y0": ev.y_root,
                        "w": self.root.winfo_width(), "h": self.root.winfo_height(),
                        "wx": self.root.winfo_x(), "wy": self.root.winfo_y()}
        return "break"

    def _resize_drag(self, ev):
        r = self._resize
        if not r:
            return
        dx, dy = ev.x_root - r["x0"], ev.y_root - r["y0"]
        x, y, w, h = r["wx"], r["wy"], r["w"], r["h"]
        d = r["dir"]
        if "e" in d:
            w = r["w"] + dx
        if "s" in d:
            h = r["h"] + dy
        if "w" in d:
            w = r["w"] - dx
            x = r["wx"] + dx
        if "n" in d:
            h = r["h"] - dy
            y = r["wy"] + dy
        w = max(self.px(340), w)
        h = max(self.px(320), h)
        self.root.geometry("%dx%d+%d+%d" % (w, h, x, y))

    def _resize_release(self, ev):
        r = self._resize
        if not r:
            return
        self._resize = None
        w = max(self.px(340), self.root.winfo_width())
        h = max(self.px(320), self.root.winfo_height())
        if abs(w - r["w"]) < 2 and abs(h - r["h"]) < 2:
            return          # 只是点了一下边缘，没拖动
        self._user_size = (w, h)
        self._maximized = False
        try:
            self.S = self._compute_scale()
            self.rebuild()
            self.root.after(30, self.apply_window_look)
        except Exception:
            pass

    def _on_root_configure(self, ev):
        """拖动边缘时让视口高度跟着窗口长，松手后再重排内容。"""
        if ev.widget is not self.root:
            return
        cv = getattr(self, "canvas", None)
        if not cv:
            return
        try:
            th = self.px(TITLE_H)
            hh = max(self.px(80), self.root.winfo_height() - th)
            cv.place_configure(height=hh)
        except Exception:
            pass

    def win_minimize(self):
        """最小化按钮：装了托盘就收进托盘，否则走系统最小化。"""
        try:
            if self.min_to_tray and HAS_TRAY:
                self.hide_to_tray()
                return
            self.root.overrideredirect(False)
            self.root.iconify()
        except Exception:
            pass

    def _restore_borderless(self):
        try:
            if not self.root.overrideredirect():
                self.root.overrideredirect(True)
                self.apply_window_look()
        except Exception:
            pass

    def _on_map(self, ev=None):
        if ev is not None and ev.widget is not self.root:
            return
        try:
            if self.root.state() == "normal":
                self.root.after(10, self._restore_borderless)
        except Exception:
            pass

    # ---------------- 竖屏：单栏往下排
    def _build_portrait(self):
        lx, W = MARGIN + self._oxd, COL_W
        y = MARGIN
        self._card_head(lx, y, W)
        y += 46 + GAP
        for fn, h in ((self._card_freq, 74), (self._card_keys, 138)):
            fn(lx, y, W)
            y += h + GAP
        self._main_button(lx, y, W)
        y += 76 + GAP
        for fn, h in ((self._card_trigger, 142), (self._card_time, 136),
                      (self._card_jitter, 158), (self._card_win, 112),
                      (self._card_hotkey, 92), (self._card_theme, 210),
                      (self._card_wall, 84), (self._card_other, 92)):
            fn(lx, y, W)
            y += h + GAP
        self.cur_h = y - GAP + MARGIN

    # ---------------- 横屏：两栏并排
    def _build_landscape(self):
        lx, W = MARGIN + self._oxd, COL_W
        rx = lx + W + GAP
        self._card_head(lx, MARGIN, W * 2 + GAP)
        y = MARGIN + 46 + GAP
        for fn, h in ((self._card_freq, 74), (self._card_keys, 138)):
            fn(lx, y, W)
            y += h + GAP
        self._main_button(lx, y, W)
        y += 76 + GAP
        self._card_trigger(lx, y, W)
        y += 142 + GAP
        self._card_jitter(lx, y, W)
        y += 132 + GAP
        self._card_win(lx, y, W)
        left_h = y + 112

        y = MARGIN + 46 + GAP
        for fn, h in ((self._card_time, 136), (self._card_hotkey, 92),
                      (self._card_theme, 210), (self._card_wall, 84)):
            fn(rx, y, W)
            y += h + GAP
        self._card_other(rx, y, W)
        right_h = y + 92
        self.cur_h = max(left_h, right_h) + MARGIN

    # ---------------- 各张卡片
    def _card_head(self, x, y, W):
        head = self._panel(x, y, W, 46)
        self._text(head, "控制面板", 16, 9, size=13, bold=True, role="text")
        self.status_lbl = self._text(head, "● 待机", 16, 10, size=10, right=True)
        return head

    def _card_freq(self, x, y, W):
        inner = W - CARD_PAD * 2
        c = self._panel(x, y, W, 74)
        self._text(c, "点击频率", CARD_PAD, 6, size=9)
        self._btn(c, "−", lambda: self.step_cps(-1), CARD_PAD, 26, 32, 32)
        self.cps_var = tk.StringVar(value=fmt_num(self.cps))
        self.entry = self._entry(c, self.cps_var, CARD_PAD + 36, 26, 84, 32)
        self._btn(c, "+", lambda: self.step_cps(1), CARD_PAD + 124, 26, 32, 32)
        self._text(c, "次 / 秒", CARD_PAD + 164, 34, size=9)
        self.interval_lbl = self._text(c, "", CARD_PAD, 34, size=8, right=True)
        self.cps_var.trace_add("write", lambda *_: self.update_interval_label())
        return c

    def _card_keys(self, x, y, W):
        inner = W - CARD_PAD * 2
        c = self._panel(x, y, W, 138)
        self._text(c, "点击按键", CARD_PAD, 6, size=9)
        self.btn_targets = self._seg(c, "target", [("left", "左键"), ("right", "右键"),
                                                   ("middle", "中键"), ("alt", "左右交替")],
                                     self.pick_target, lambda: self.target, 26, inner)
        self._text(c, "点击次数", CARD_PAD, 74, size=8)
        self.btn_ctype = self._seg(c, "ctype", [("1", "单击"), ("2", "双击"), ("3", "三击")],
                                   self.pick_ctype, lambda: str(self.click_type), 94, inner)
        return c

    def _main_button(self, x, y, W):
        self.main_btn = tk.Button(self.content, text="开始", command=self.toggle, relief="flat",
                                  bd=0, highlightthickness=0, cursor="hand2",
                                  font=self.fn(14, True))
        self._reg(self.main_btn, "accent")
        self.main_btn.place(x=self.px(x), y=self.px(y), width=self.px(W), height=self.px(50))
        self.count_lbl = tk.Label(self.content, text="已点击 0 次", font=self.fn(9), bd=0)
        self._reg(self.count_lbl, "floating_sub")
        self.count_lbl.place(x=self.px(x), y=self.px(y + 56))

    def _card_trigger(self, x, y, W):
        inner = W - CARD_PAD * 2
        c = self._panel(x, y, W, 142)
        self._text(c, "触发方式", CARD_PAD, 6, size=9)
        self.btn_mode = self._seg(c, "mode", [("toggle", "按一下开始，再按停"),
                                              ("hold", "按住时才连点")],
                                  self.pick_mode, lambda: self.mode, 26, inner)
        self._text(c, "点击位置", CARD_PAD, 66, size=8)
        self.btn_pos = self._seg(c, "pos", [("cursor", "跟随鼠标"), ("fixed", "固定坐标")],
                                 self.pick_pos_mode, lambda: self.pos_mode, 84, inner)
        self.pos_lbl = self._text(c, "", CARD_PAD, 124, size=8)
        self.pick_btn = self._btn(c, "拾取坐标", self.pick_coords, W - CARD_PAD - 78, 112, 78, 26)
        return c

    def _card_time(self, x, y, W):
        c = self._panel(x, y, W, 136)
        self._text(c, "运行控制", CARD_PAD, 6, size=9)

        self.limit_var = tk.StringVar(value=str(self.run_limit))
        self.limit_entry = self._entry(c, self.limit_var, CARD_PAD, 26, 64, 30)
        self.limit_entry.bind("<FocusOut>", lambda e: self.apply_run_limit())
        self.limit_entry.bind("<Return>", lambda e: self.apply_run_limit())
        self._text(c, "秒后自动停（0 = 一直点）", CARD_PAD + 72, 33, size=8)

        self.max_var = tk.StringVar(value=str(self.max_clicks))
        self.max_entry = self._entry(c, self.max_var, CARD_PAD, 60, 64, 30)
        self.max_entry.bind("<FocusOut>", lambda e: self.apply_max_clicks())
        self.max_entry.bind("<Return>", lambda e: self.apply_max_clicks())
        self._text(c, "次后自动停（0 = 不限次数）", CARD_PAD + 72, 67, size=8)

        self.delay_var = tk.StringVar(value=fmt_num(self.delay))
        self.delay_entry = self._entry(c, self.delay_var, CARD_PAD, 94, 64, 30)
        self.delay_entry.bind("<FocusOut>", lambda e: self.apply_delay())
        self.delay_entry.bind("<Return>", lambda e: self.apply_delay())
        self._text(c, "秒后开始点（给你切窗口的时间）", CARD_PAD + 72, 101, size=8)
        return c

    def _card_jitter(self, x, y, W):
        inner = W - CARD_PAD * 2
        c = self._panel(x, y, W, 158)
        self._text(c, "随机抖动", CARD_PAD, 6, size=9)
        self._text(c, "让点击节奏和落点不那么机械", CARD_PAD, 26, size=8)
        self._text(c, "频率抖动", CARD_PAD, 52, size=8)
        self.jit_lbl = self._text(c, "", CARD_PAD, 52, size=8, right=True)
        self.jit_scale = _Slider(c, 0, 50, int(round(self.jitter)),
                                 self.on_jitter, self.px(inner), self.px(26))
        self._reg(self.jit_scale, "slider")
        self.jit_scale.place(x=self.px(CARD_PAD), y=self.px(75),
                             width=self.px(inner), height=self.px(26))
        self._text(c, "坐标偏移", CARD_PAD, 104, size=8)
        self.jp_lbl = self._text(c, "", CARD_PAD, 104, size=8, right=True)
        self.jp_scale = _Slider(c, 0, 10, int(round(self.jitter_pos)),
                                self.on_jitter_pos, self.px(inner), self.px(26))
        self._reg(self.jp_scale, "slider")
        self.jp_scale.place(x=self.px(CARD_PAD), y=self.px(128),
                            width=self.px(inner), height=self.px(26))
        self.update_jitter_labels()
        return c

    def _card_win(self, x, y, W):
        c = self._panel(x, y, W, 112)
        self._text(c, "窗口与方案", CARD_PAD, 6, size=9)
        self.bind_btn = self._btn(c, "绑定窗口", self.bind_window,
                                  CARD_PAD, 28, 88, 28, role="chip")
        self.bind_lbl = self._text(c, "", CARD_PAD + 96, 34, size=8)
        self._text(c, "切换方案", CARD_PAD, 66, size=8)
        self.prof_btn = self._btn(c, "无", self.show_profile_menu,
                                  CARD_PAD + 60, 62, W - CARD_PAD * 2 - 60 - 130, 28)
        self._btn(c, "保存方案", self.save_profile, W - CARD_PAD - 122, 62, 58, 28)
        self._btn(c, "删除", self.del_profile, W - CARD_PAD - 60, 62, 60, 28)
        self.update_bind_label()
        self.update_profile_label()
        return c


    def _card_hotkey(self, x, y, W):
        inner = W - CARD_PAD * 2
        c = self._panel(x, y, W, 92)
        self._text(c, "启动快捷键", CARD_PAD, 6, size=9)
        self.hotkey_lbl = tk.Label(c, text="", font=self.fn(11, True), bd=0)
        self._reg(self.hotkey_lbl, "chip_static")
        self.hotkey_lbl.place(x=self.px(CARD_PAD), y=self.px(26),
                              width=self.px(inner - 72), height=self.px(32))
        self.rec_btn = self._btn(c, "修改", self.start_record, W - CARD_PAD - 62, 26, 62, 32)
        self._text(c, "点「修改」后按下新键，可配合 Ctrl / Alt / Shift", CARD_PAD, 66, size=8)
        return c

    def _card_theme(self, x, y, W):
        inner = W - CARD_PAD * 2
        c = self._panel(x, y, W, 210)
        self._text(c, "外观与主题", CARD_PAD, 6, size=9)
        self.btn_theme = self._seg(c, "theme", THEME_CHOICES, self.pick_theme,
                                   lambda: self.theme_mode, 26, inner,
                                   cols=3, h=30, vgap=4)
        self._text(c, "窗口透明度", CARD_PAD, 100, size=8)
        self.alpha_lbl = self._text(c, "", CARD_PAD, 100, size=8, right=True)
        self.alpha_scale = _Slider(c, 65, 100, int(round(self.alpha * 100)),
                                   self.on_alpha, self.px(inner), self.px(26))
        self._reg(self.alpha_scale, "slider")
        self.alpha_scale.place(x=self.px(CARD_PAD), y=self.px(118),
                               width=self.px(inner), height=self.px(26))
        self.update_alpha_label()
        self._text(c, "按键透明度", CARD_PAD, 152, size=8)
        self.btn_alpha_lbl = self._text(c, "", CARD_PAD, 152, size=8, right=True)
        self.btn_scale = _Slider(c, 15, 100, int(round(self.btn_alpha * 100)),
                                 self.on_btn_alpha, self.px(inner), self.px(26))
        self._reg(self.btn_scale, "slider")
        self.btn_scale.place(x=self.px(CARD_PAD), y=self.px(170),
                             width=self.px(inner), height=self.px(26))
        self.update_btn_alpha_label()
        return c

    def _card_wall(self, x, y, W):
        c = self._panel(x, y, W, 84)
        self._text(c, "背景壁纸", CARD_PAD, 6, size=9)
        self.wall_lbl = self._text(c, "", CARD_PAD, 32, size=8)
        self._btn(c, "清除", self.clear_wall, W - CARD_PAD - 56, 28, 56, 28)
        self._btn(c, "选择文件", self.pick_wall, W - CARD_PAD - 150, 28, 84, 28)
        self._text(c, "图片或视频可以直接拖进这个窗口", CARD_PAD, 60, size=8)
        return c

    def _card_other(self, x, y, W):
        c = self._panel(x, y, W, 92)
        self._text(c, "其他", CARD_PAD, 6, size=9)
        self.top_var = tk.BooleanVar(value=self.topmost)
        chk = tk.Checkbutton(c, text="窗口置顶", variable=self.top_var,
                             command=self.toggle_topmost, font=self.fn(9), bd=0,
                             highlightthickness=0, takefocus=0, cursor="hand2")
        self._reg(chk, "check")
        chk.place(x=self.px(CARD_PAD - 2), y=self.px(28))
        self.tray_var = tk.BooleanVar(value=self.min_to_tray)
        self.tray_chk = tk.Checkbutton(c, text="关窗后台运行", variable=self.tray_var,
                                       command=self.toggle_tray_opt, font=self.fn(9), bd=0,
                                       highlightthickness=0, takefocus=0, cursor="hand2")
        self._reg(self.tray_chk, "check")
        self.tray_chk.place(x=self.px(W // 2), y=self.px(28))
        if not HAS_TRAY:
            self.tray_chk.configure(state="disabled", text="后台不可用")
        self._btn(c, "恢复默认设置", self.reset_settings, CARD_PAD, 58, 116, 28)
        self._btn(c, "切换为竖屏" if self.orient == "landscape" else "切换为横屏",
                  self.toggle_orient, CARD_PAD + 124, 58, 116, 28)
        quit_b = tk.Button(c, text="退出程序", command=self.quit_app, font=self.fn(9),
                           relief="flat", bd=0, highlightthickness=0, takefocus=0,
                           cursor="hand2")
        self._reg(quit_b, "cardlink")
        quit_b.place(x=self.px(W - CARD_PAD - 72), y=self.px(58), width=self.px(72),
                     height=self.px(28))
        return c

    def toggle_orient(self):
        self.orient = "landscape" if self.orient == "portrait" else "portrait"
        self.design_h = 820 if self.orient == "landscape" else 1508
        self.design_w = LAND_W if self.orient == "landscape" else PORT_W
        self.S = self._compute_scale()
        self.save()
        self.rebuild()

    def rebuild(self):
        for w in list(self.root.winfo_children()):
            try:
                w.destroy()
            except Exception:
                pass
        self._paint = []
        self._segs = {}
        self._toast_win = None
        self.bg_item = None
        self.wall_photo = None
        self._build_all()
        self.apply_theme(initial=True)
        self.refresh_segments()
        self.update_hotkey_label()
        self.update_pos_label()
        self.update_primary_button()
        self._repaint_wallpaper()

    # --------- 容器小工具（全部固定像素定位，避免任何字体下互相挤）
    def _panel(self, x, y, w, h):
        f = tk.Frame(self.content, bg=self.T["card"], highlightthickness=1,
                     highlightbackground=self.T["line"], bd=0)
        self._reg(f, "card")
        f.place(x=self.px(x), y=self.px(y), width=self.px(w), height=self.px(h))
        return f

    def _text(self, parent, text, x, y, size=9, bold=False, role="sub", right=False):
        lb = tk.Label(parent, text=text, font=self.fn(size, bold), bd=0,
                      anchor="e" if right else "w")
        self._reg(lb, role)
        if right:
            lb.place(relx=1.0, x=-self.px(x), y=self.px(y), anchor="ne")
        else:
            lb.place(x=self.px(x), y=self.px(y), anchor="nw")
        return lb

    def _btn(self, parent, text, cmd, x, y, w, h, role="chip", size=9):
        b = tk.Button(parent, text=text, command=cmd, relief="flat", bd=0,
                      highlightthickness=0, cursor="hand2", font=self.fn(size), takefocus=0)
        self._reg(b, role)
        b.place(x=self.px(x), y=self.px(y), width=self.px(w), height=self.px(h))
        return b

    def _entry(self, parent, var, x, y, w, h):
        e = tk.Entry(parent, textvariable=var, justify="center", relief="flat", bd=0,
                     font=self.fn(12, True), highlightthickness=1)
        self._reg(e, "entry")
        e.place(x=self.px(x), y=self.px(y), width=self.px(w), height=self.px(h))
        return e

    def _seg(self, parent, group, options, on_pick, getter, y, w_total,
             cols=0, h=None, vgap=4):
        h = h or SEG_H
        btns = {}
        n = len(options)
        per_row = cols or n
        gapx = 4
        colw = (w_total - gapx * (per_row - 1)) / float(per_row)
        for i, (key, text) in enumerate(options):
            row, col = divmod(i, per_row)
            size = 9
            for s in (9, 8, 7):
                if len(text) * s * 1.333 * self.S <= colw * 0.9:
                    size = s
                    break
            b = tk.Button(parent, text=text, command=lambda k=key: on_pick(k), relief="flat",
                          bd=0, highlightthickness=0, cursor="hand2",
                          font=self.fn(size), takefocus=0)
            b.place(x=self.px(CARD_PAD + col * (colw + gapx)),
                    y=self.px(y + row * (h + vgap)),
                    width=self.px(colw), height=self.px(h))
            self._paint.append((b, "seg"))
            btns[key] = b
        self._segs[group] = (btns, getter)
        return btns

    # --------- 主题
    def _dim(self, base, alpha=None):
        """把按钮基色按按键透明度与卡片底混色：数值越小越透明。"""
        a = self.btn_alpha if alpha is None else alpha
        return _mixc(self.T["card"], base, a)

    def _reg(self, w, role):
        self._paint.append((w, role))
        self._style(w, role)
        return w

    def _style(self, w, role):
        T = self.T
        try:
            if role == "text":
                w.configure(bg=T["card"], fg=T["fg"])
            elif role == "sub":
                w.configure(bg=T["card"], fg=T["sub"])
            elif role == "floating_sub":
                w.configure(bg=T["bg"], fg=T["sub"])
            elif role == "chip":
                w.configure(bg=self._dim(T["chip"]), fg=T["chip_fg"],
                            activebackground=self._dim(T["hover"]),
                            activeforeground=T["fg"])
            elif role == "chip_static":
                w.configure(bg=self._dim(T["chip"]), fg=T["fg"])
            elif role == "entry":
                w.configure(bg=self._dim(T["chip"]), fg=T["fg"], insertbackground=T["fg"],
                            highlightbackground=self._dim(T["chip"]),
                            highlightcolor=T["accent"])
            elif role == "accent":
                a = max(self.btn_alpha, 0.55)
                w.configure(bg=self._dim(T["accent"], a), fg=T["on_accent"],
                            activebackground=self._dim(T["accent_d"], a),
                            activeforeground=T["on_accent"])
            elif role == "check":
                w.configure(bg=T["card"], fg=T["fg"], activebackground=T["card"],
                            activeforeground=T["fg"], selectcolor=self._dim(T["chip"]))
            elif role == "cardlink":
                w.configure(bg=T["card"], fg=T["sub"], activebackground=T["card"],
                            activeforeground=T["danger"])
            elif role == "card":
                w.configure(bg=T["card"], highlightbackground=T["line"])
            elif role == "slider":
                w.set_colors({"track": T["chip"], "fill": T["accent"],
                              "knob": T["accent_d"]})
            elif role == "scale":
                w.configure(bg=T["accent"], fg=T["sub"], troughcolor=T["chip"],
                            activebackground=T["accent_d"], highlightthickness=0,
                            bd=0, sliderrelief="flat", sliderlength=self.px(18))
            elif role == "titlebar":
                w.configure(bg=T["bg"])
            elif role == "titleline":
                w.configure(bg=T["line"])
            elif role == "titledot":
                w.configure(bg=T["bg"])
                w.delete("all")
                w.create_oval(0, 0, self.px(9), self.px(9), fill=T["accent"], outline="")
            elif role == "titletxt":
                w.configure(bg=T["bg"], fg=T["fg"], font=self.fn(10, True))
            elif role == "titlever":
                w.configure(bg=T["bg"], fg=T["sub"], font=self.fn(8))
            elif role == "titlesub":
                w.configure(bg=T["bg"], fg=T["sub"], font=self.fn(7))
            elif role in ("titlebtn", "titleclose"):
                w.configure(bg=T["bg"], fg=T["sub"], font=self.fn(10))
            elif role == "seg":
                pass
        except Exception:
            pass

    def current_theme_key(self):
        if self.theme_mode == "auto":
            return "light" if system_is_light() else "midnight"
        return self.theme_mode

    def apply_theme(self, initial=False):
        self.T = THEMES[self.current_theme_key()]
        try:
            self.canvas.configure(bg=self.T["bg"])
            self.content.configure(bg=self.T["bg"])
            self.root.configure(bg=self.T["bg"])
        except Exception:
            pass
        for w, role in self._paint:
            if role != "seg":
                self._style(w, role)
        self.refresh_segments()
        self.update_primary_button()
        self._repaint_wallpaper()
        self.apply_window_look()

    def refresh_segments(self):
        T = self.T
        for group, (btns, getter) in self._segs.items():
            cur = str(getter())
            for k, b in btns.items():
                try:
                    if str(k) == cur:
                        a = max(self.btn_alpha, 0.55)
                        b.configure(bg=self._dim(T["accent"], a), fg=T["on_accent"],
                                    activebackground=self._dim(T["accent_d"], a),
                                    activeforeground=T["on_accent"])
                    else:
                        b.configure(bg=self._dim(T["chip"]), fg=T["chip_fg"],
                                    activebackground=self._dim(T["hover"]),
                                    activeforeground=T["fg"])
                except Exception:
                    pass

    def pick_theme(self, key):
        self.theme_mode = key
        self.apply_theme()
        self.save()
        if key == "auto":
            self.toast("主题：跟随系统", "系统切换深浅色时会自动跟着变", self.T["ok"], 1600)
        else:
            self.toast("主题已切换", THEMES[key]["label"], self.T["ok"], 1400)

    def on_alpha(self, v):
        try:
            self.alpha = clamp(float(v) / 100.0, 0.65, 1.0)
        except Exception:
            return
        self.update_alpha_label()
        self.apply_window_look()

    def on_btn_alpha(self, v):
        try:
            self.btn_alpha = clamp(float(v) / 100.0, 0.15, 1.0)
        except Exception:
            return
        self.update_btn_alpha_label()
        self.apply_theme()
        self.save()

    def update_btn_alpha_label(self):
        try:
            self.btn_alpha_lbl.configure(text="%d%%" % int(round(self.btn_alpha * 100)))
        except Exception:
            pass

    def update_alpha_label(self):
        try:
            self.alpha_lbl.configure(text="%d%%" % int(round(self.alpha * 100)))
        except Exception:
            pass

    def apply_window_look(self):
        hwnd = _top_hwnd(self.root)
        if not hwnd:
            return
        set_app_window(hwnd)
        # 区域必须按窗口真实尺寸设，否则窗口放大后内容会被旧区域裁掉
        w = h = 0
        try:
            r = wt.RECT()
            if u32.GetWindowRect(hwnd, ctypes.byref(r)):
                w, h = r.right - r.left, r.bottom - r.top
        except Exception:
            pass
        if w <= 0 or h <= 0:
            w, h = getattr(self, "_win_size", (0, 0))
        if not w:
            w = self.root.winfo_width()
            h = self.root.winfo_height()
        radius = self.px(10) if self.round_corner else 0
        # 无边框窗口在 Win10/11 上 DWM 圆角都不生效，统一用区域裁切
        set_round_corner(hwnd, False)
        # 最大化时不要区域裁切：大窗口圆角看不出来，反而容易让内容显示不全
        on = bool(self.round_corner) and not self._maximized
        set_round_region(hwnd, w, h, radius, on)
        a = max(0.6, min(1.0, self.alpha))
        try:
            if a >= 0.999:
                # 全不透明时不要留 WS_EX_LAYERED：
                # 分层窗口改尺寸后容易整体变透明 / 内容不重绘
                ex = u32.GetWindowLongW(wt.HWND(hwnd), -20) & 0xFFFFFFFF
                if ex & 0x00080000:
                    u32.SetWindowLongW(wt.HWND(hwnd), -20,
                                       ctypes.c_long(ex & ~0x00080000))
            else:
                self.root.attributes("-alpha", a)
        except Exception:
            pass

    # ------------------------------------------------------------ 交互
    def update_interval_label(self):
        try:
            v = float(self.cps_var.get())
            if v <= 0:
                raise ValueError
        except Exception:
            self.interval_lbl.configure(text="请输入大于 0 的数字")
            return
        v = clamp(v, self.MIN_CPS, self.MAX_CPS)
        self.cps = v
        if v >= 1:
            self.interval_lbl.configure(text="每 %.0f 毫秒一次" % (1000.0 / v))
        else:
            self.interval_lbl.configure(text="每 %.1f 秒一次" % (1.0 / v))

    def update_hotkey_label(self):
        self.hotkey_lbl.configure(text=hotkey_text(self.mods, self.vk))

    def update_pos_label(self):
        if self.pos_mode == "cursor":
            self.pos_lbl.configure(text="跟着鼠标指针走")
        else:
            self.pos_lbl.configure(text="固定在 %d, %d" % self.pos)

    def update_primary_button(self):
        name = hotkey_text(self.mods, self.vk)
        if self.running:
            self.main_btn.configure(bg=self.T["danger"], activebackground=self.T["danger"],
                                    fg="#ffffff", text="停止   " + name)
        else:
            self.main_btn.configure(bg=self.T["accent"], activebackground=self.T["accent_d"],
                                    fg=self.T["on_accent"], text="开始   " + name)

    def step_cps(self, sign):
        try:
            v = float(self.cps_var.get())
        except Exception:
            v = self.cps
        step = 1 if v < 10 else (5 if v < 50 else (10 if v < 200 else 50))
        self.cps_var.set(fmt_num(clamp(round(v + sign * step, 2), self.MIN_CPS, self.MAX_CPS)))

    def pick_target(self, key):
        if self.running:
            self.stop()
        self.target = key
        self.refresh_segments()
        self.save()

    def pick_ctype(self, key):
        self.click_type = int(key)
        self.refresh_segments()
        self.save()

    def pick_mode(self, key):
        if self.running:
            self.stop()
        self.mode = key
        self.refresh_segments()
        self.save()

    def pick_pos_mode(self, key):
        self.pos_mode = key
        self.refresh_segments()
        self.update_pos_label()
        self.save()

    def toggle_topmost(self):
        self.topmost = bool(self.top_var.get())
        self.root.attributes("-topmost", self.topmost)
        self.save()

    def toggle_tray_opt(self):
        self.min_to_tray = bool(self.tray_var.get())
        self.save()

    def apply_run_limit(self):
        try:
            v = int(float(self.limit_var.get()))
        except Exception:
            v = 0
        self.run_limit = max(0, min(86400, v))
        self.limit_var.set(str(self.run_limit))
        self.save()

    def apply_max_clicks(self):
        try:
            v = int(float(self.max_var.get()))
        except Exception:
            v = 0
        self.max_clicks = max(0, min(99999999, v))
        self.max_var.set(str(self.max_clicks))
        self.save()

    def apply_delay(self):
        try:
            v = float(self.delay_var.get())
        except Exception:
            v = 0
        self.delay = clamp(round(v, 1), 0.0, 60.0)
        self.delay_var.set(fmt_num(self.delay))
        self.save()

    # ------------------------------------------------------------ 随机抖动
    def on_jitter(self, v):
        self.jitter = clamp(float(v), 0.0, 50.0)
        self.update_jitter_labels()

    def on_jitter_pos(self, v):
        self.jitter_pos = clamp(int(round(float(v))), 0, 10)
        self.update_jitter_labels()
        self.save()

    def update_jitter_labels(self):
        try:
            if self.jitter <= 0:
                self.jit_lbl.configure(text="关闭")
            else:
                self.jit_lbl.configure(text="± %d%%" % int(round(self.jitter)))
            if self.jitter_pos <= 0:
                self.jp_lbl.configure(text="关闭")
            else:
                self.jp_lbl.configure(text="± %d 像素" % self.jitter_pos)
        except Exception:
            pass

    # ------------------------------------------------------------ 窗口绑定
    def _foreground_ok(self):
        if not self.bind_pid:
            return True
        try:
            hwnd = u32.GetForegroundWindow()
            if not hwnd:
                return False
            pid = wt.DWORD(0)
            u32.GetWindowThreadProcessId(wt.HWND(hwnd), ctypes.byref(pid))
            return int(pid.value) == int(self.bind_pid)
        except Exception:
            return True

    def _window_title(self, hwnd):
        try:
            n = u32.GetWindowTextLengthW(wt.HWND(hwnd))
            b = ctypes.create_unicode_buffer(n + 1)
            u32.GetWindowTextW(wt.HWND(hwnd), b, n + 1)
            return b.value.strip()
        except Exception:
            return ""

    def bind_window(self):
        if self.bind_pid:
            self.bind_pid = 0
            self.bind_title = ""
            self.update_bind_label()
            self.save()
            self.toast("已解除窗口绑定", "任何窗口下都会连点", self.T["warn"], 2000)
            return
        self.toast("3 秒后绑定当前窗口", "现在切到你想连点的那个程序",
                   self.T["accent"], 3000)

        def worker():
            time.sleep(3.0)
            try:
                hwnd = u32.GetForegroundWindow()
                if not hwnd:
                    return
                pid = wt.DWORD(0)
                u32.GetWindowThreadProcessId(wt.HWND(hwnd), ctypes.byref(pid))
                if int(pid.value) == 0:
                    return
                title = self._window_title(hwnd) or ("PID %d" % pid.value)
                self.bind_pid = int(pid.value)
                self.bind_title = title
                self.post(lambda: (self.update_bind_label(), self.save(),
                                   self.toast("已绑定窗口", title, self.T["ok"], 2400)))
            except Exception:
                pass

        threading.Thread(target=worker, daemon=True).start()

    def update_bind_label(self):
        try:
            if self.bind_pid:
                t = self.bind_title or ("PID %d" % self.bind_pid)
                if len(t) > 20:
                    t = t[:20] + "…"
                self.bind_btn.configure(text="解除绑定")
                self.bind_lbl.configure(text="只在「%s」里点击" % t)
            else:
                self.bind_btn.configure(text="绑定窗口")
                self.bind_lbl.configure(text="未绑定，任何窗口都会点")
        except Exception:
            pass

    # ------------------------------------------------------------ 方案预设
    def _profile_snapshot(self):
        return {"cps": self.cps, "target": self.target,
                "click_type": self.click_type, "mode": self.mode,
                "pos_mode": self.pos_mode, "x": self.pos[0], "y": self.pos[1],
                "run_limit": self.run_limit, "max_clicks": self.max_clicks,
                "delay": self.delay, "jitter": self.jitter,
                "jitter_pos": self.jitter_pos}

    def save_profile(self):
        name = self.profile
        if not name:
            self.save_profile_new()
            return
        self.profiles[name] = self._profile_snapshot()
        self.save()
        self.update_profile_label()
        self.toast("方案已更新", "「%s」" % name, self.T["ok"], 1800)

    def save_profile_new(self):
        try:
            from tkinter import simpledialog
            name = simpledialog.askstring("保存方案", "给这套设置起个名字：",
                                          parent=self.root)
        except Exception:
            name = ""
        if not name:
            return
        name = name.strip()
        if not name:
            return
        self.profiles[name] = self._profile_snapshot()
        self.profile = name
        self.save()
        self.update_profile_label()
        self.toast("方案已保存", "「%s」" % name, self.T["ok"], 1800)

    def del_profile(self):
        if not self.profile or self.profile not in self.profiles:
            self.toast("还没有选中方案", "先在下拉里选一个", self.T["warn"], 2000)
            return
        name = self.profile
        self.profiles.pop(name, None)
        self.profile = ""
        self.save()
        self.update_profile_label()
        self.toast("已删除方案", name, self.T["warn"], 1800)

    def apply_profile(self, name):
        data = self.profiles.get(name)
        if not isinstance(data, dict):
            return
        if self.running:
            self.stop()
        self.profile = name
        try:
            self.cps = clamp(float(data.get("cps", self.cps)), self.MIN_CPS, self.MAX_CPS)
            self.target = data.get("target", self.target)
            self.click_type = int(data.get("click_type", self.click_type))
            self.mode = data.get("mode", self.mode)
            self.pos_mode = data.get("pos_mode", self.pos_mode)
            self.pos = (int(data.get("x", self.pos[0])), int(data.get("y", self.pos[1])))
            self.run_limit = max(0, int(data.get("run_limit", 0)))
            self.max_clicks = max(0, int(data.get("max_clicks", 0)))
            self.delay = clamp(float(data.get("delay", 0)), 0.0, 60.0)
            self.jitter = clamp(float(data.get("jitter", 0)), 0.0, 50.0)
            self.jitter_pos = clamp(int(data.get("jitter_pos", 0)), 0, 10)
        except Exception:
            pass
        self.cps_var.set(fmt_num(self.cps))
        self.limit_var.set(str(self.run_limit))
        self.max_var.set(str(self.max_clicks))
        self.delay_var.set(fmt_num(self.delay))
        try:
            self.jit_scale.set(int(round(self.jitter)))
            self.jp_scale.set(int(round(self.jitter_pos)))
        except Exception:
            pass
        self.update_jitter_labels()
        self.update_pos_label()
        self.refresh_segments()
        self.update_profile_label()
        self.save()

    def show_profile_menu(self):
        try:
            m = tk.Menu(self.root, tearoff=0)
            if self.profiles:
                for name in sorted(self.profiles):
                    m.add_command(label=name,
                                  command=lambda n=name: self.apply_profile(n))
            else:
                m.add_command(label="（还没有保存的方案）", state="disabled")
            m.add_separator()
            m.add_command(label="新建 / 另存为…", command=self.save_profile_new)
            x = self.prof_btn.winfo_rootx()
            y = self.prof_btn.winfo_rooty() + self.prof_btn.winfo_height()
            m.tk_popup(x, y)
        except Exception:
            pass

    def update_profile_label(self):
        try:
            self.prof_btn.configure(text=self.profile or "无")
        except Exception:
            pass

    # ------------------------------------------------------------ 界面缩放
    def on_zoom(self, ev):
        if self._user_size:
            self.toast("窗口大小已手动定过", "先点还原或拖动边缘调整，滚轮比例不再生效",
                       self.T["sub"], 1600)
            return "break"
        step = 0.05 if ev.delta > 0 else -0.05
        self.zoom = clamp(round(self.zoom + step, 2), 0.65, 1.8)
        if self._zoom_job:
            try:
                self.root.after_cancel(self._zoom_job)
            except Exception:
                pass
        self._zoom_job = self.root.after(140, self._apply_zoom)
        return "break"

    def _apply_zoom(self):
        self._zoom_job = None
        try:
            self.S = self._compute_scale()
            self.rebuild()
            self.save()
            self.toast("界面缩放 %d%%" % int(round(self.zoom * 100)),
                       "按住 Ctrl 滚动滚轮继续调整", self.T["accent"], 1400)
        except Exception:
            pass

    def on_wheel(self, ev):
        """内容超出窗口时，普通滚轮上下滚动。"""
        if not getattr(self, "_scrollable", False):
            return
        try:
            self.canvas.yview_scroll(-1 if ev.delta > 0 else 1, "units")
        except Exception:
            pass

    def reset_settings(self):
        if self.running:
            self.stop()
        d = DEFAULT_CFG
        self.cps = d["cps"]
        self.cps_var.set(fmt_num(self.cps))
        self.target = d["target"]
        self.click_type = d["click_type"]
        self.mode = d["mode"]
        self.pos_mode = d["pos_mode"]
        self.vk = d["vk"]
        self.mods = []
        self.run_limit = 0
        self.limit_var.set("0")
        self.max_clicks = 0
        self.max_var.set("0")
        self.delay = 0
        self.delay_var.set("0")
        self.jitter = 0
        self.jitter_pos = 0
        try:
            self.jit_scale.set(0)
            self.jp_scale.set(0)
        except Exception:
            pass
        self.update_jitter_labels()
        self.theme_mode = "auto"
        self.var_sync()
        self.apply_theme()
        self.save()
        self.toast("已恢复默认设置", "快捷键回到 F6", self.T["ok"], 1800)

    def var_sync(self):
        self.top_var.set(self.topmost)
        self.tray_var.set(self.min_to_tray)
        self.refresh_segments()
        self.update_hotkey_label()
        self.update_pos_label()
        self.update_primary_button()

    def pick_coords(self):
        self.pick_btn.configure(text="3…")
        self.root.after(1000, lambda: self.pick_btn.configure(text="2…"))
        self.root.after(2000, lambda: self.pick_btn.configure(text="1…"))
        self.root.after(3000, self._grab_cursor)

    def _grab_cursor(self):
        pt = wt.POINT()
        u32.GetCursorPos(ctypes.byref(pt))
        self.pos = (pt.x, pt.y)
        self.pos_mode = "fixed"
        self.refresh_segments()
        self.update_pos_label()
        self.pick_btn.configure(text="拾取坐标")
        self.save()

    # ------------------------------------------------------------ 快捷键录入
    def start_record(self):
        if self.recording:
            return
        self.recording = True
        self.rec_btn.configure(text="请按键…")
        threading.Thread(target=self._record_worker, daemon=True).start()

    def _record_worker(self):
        ignore = {0x01, 0x02, 0x04}
        t0 = time.time()
        while time.time() - t0 < 2 and self.alive:
            if not any(key_down(v) for v in range(8, 255) if v not in ignore):
                break
            time.sleep(0.02)
        got = None
        deadline = time.time() + 8
        while time.time() < deadline and self.alive:
            for vk in sorted(set(range(8, 255)) - PURE_MOD_VKS):
                if vk in ignore:
                    continue
                if key_down(vk):
                    got = vk
                    break
            if got:
                break
            time.sleep(0.02)
        if got:
            mods = [m for m in MOD_ORDER if key_down(MOD_MAIN[m])]
            while key_down(got) and self.alive:
                time.sleep(0.02)
            self.post(lambda: self._apply_hotkey(mods, got))
        else:
            self.post(self._cancel_record)

    def _apply_hotkey(self, mods, vk):
        self.mods = mods
        self.vk = vk
        self.recording = False
        self.rec_btn.configure(text="修改")
        self.update_hotkey_label()
        self.update_primary_button()
        ok = self.save()
        if ok and verify_saved("vk", vk) and verify_saved("mods", list(mods)):
            self.toast("快捷键已保存", "%s · 关掉再打开也不会变" % hotkey_text(mods, vk),
                       self.T["ok"], 2000)
        elif ok:
            self.toast("快捷键可能没存上", "请检查程序所在文件夹的写入权限",
                       self.T["danger"], 3000)

    def _cancel_record(self):
        self.recording = False
        self.rec_btn.configure(text="修改")

    # ------------------------------------------------------------ 壁纸
    def _init_wallpaper(self):
        if not self.wall_path or not HAS_PIL:
            self._update_wall_label()
            return
        if not os.path.exists(self.wall_path):
            self.wall_path = ""
            self.wall_kind = ""
            self._update_wall_label()
            return
        self.load_wallpaper(self.wall_path, async_=True)

    def _update_wall_label(self):
        if not self.wall_path:
            self.wall_lbl.configure(text="未设置（背景纯净）")
            return
        name = os.path.basename(self.wall_path)
        if len(name) > 16:
            name = name[:13] + "…"
        self.wall_lbl.configure(text=("%s · %s" % (name, "视频" if self.wall_kind == "video"
                                                  else "图片")))

    def pick_wall(self):
        from tkinter import filedialog
        path = filedialog.askopenfilename(
            title="选择壁纸",
            filetypes=[("图片或视频", "*.png *.jpg *.jpeg *.bmp *.webp *.gif *.mp4 *.mov *.avi *.mkv *.webm *.wmv"),
                       ("所有文件", "*.*")])
        if path:
            self.load_wallpaper(path)

    def clear_wall(self):
        if not self.wall_path:
            return
        self.wall_path = ""
        self.wall_kind = ""
        self.wall_frames = []
        self._wall_cache.clear()
        self.wall_photo = None
        try:
            self.content.itemconfig(self.bg_item, image="")
        except Exception:
            pass
        self._update_wall_label()
        self.save()
        self.toast("壁纸已清除", "", self.T["sub"], 1200)

    def load_wallpaper(self, path, async_=False):
        if not HAS_PIL:
            self.toast("无法设置壁纸", "当前环境缺少图像组件", self.T["danger"], 2600)
            return
        ext = os.path.splitext(path)[1].lower()
        self.wall_path = path
        self.wall_kind = "video" if ext in VIDEO_EXT and ext != ".gif" else "image"
        self._update_wall_label()
        self.save()
        self._wall_token += 1
        token = self._wall_token
        if self.wall_kind == "image":
            try:
                self._show_static_wall(path)
            except Exception:
                self.toast("这张图打不开", "换一张试试", self.T["danger"], 2600)
            return
        # 视频：后台抽帧
        if self._loading_wall:
            return
        self._loading_wall = True
        self.toast("正在处理视频…", "只做一次，之后秒开", self.T["warn"], 2200)
        w = self.root.winfo_width() or self.px(DESIGN_W)
        h = self.root.winfo_height() or self.px(720)
        threading.Thread(target=self._prepare_video, args=(path, token, w, h),
                         daemon=True).start()

    def _show_static_wall(self, path):
        img = Image.open(path).convert("RGB")
        img = cover_image(img, self.root.winfo_width() or self.px(DESIGN_W),
                          self.root.winfo_height() or self.px(760))
        self.wall_photo = ImageTk.PhotoImage(img)
        self.content.itemconfig(self.bg_item, image=self.wall_photo)
        self.wall_frames = []

    def _frame_dir(self, path):
        try:
            key = "%s_%d_%d" % (os.path.basename(path), os.path.getsize(path),
                                int(os.path.getmtime(path)))
        except Exception:
            key = os.path.basename(path)
        safe = "".join(c if c.isalnum() else "_" for c in key)[:60]
        return os.path.join(WALL_DIR, safe)

    def _prepare_video(self, path, token, w, h):
        try:
            d = self._frame_dir(path)
            need = (not os.path.isdir(d)) or len(
                [f for f in os.listdir(d) if f.endswith(".jpg")]) < 4
            if need:
                self._extract_frames(path, d, w, h)
            files = sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith(".jpg"))
            self.post(lambda: self._start_video_play(files, token))
        except Exception:
            self.post(lambda: self.toast("视频处理失败", "换个格式试试（mp4 最稳）",
                                         self.T["danger"], 3000))
        finally:
            self._loading_wall = False

    def _extract_frames(self, path, out_dir, w, h):
        import av                          # 只在需要时加载，平时不占内存
        try:
            os.makedirs(out_dir, exist_ok=True)
        except Exception:
            pass
        container = av.open(path)
        stream = container.streams.video[0]
        fps = float(stream.average_rate or 25)
        step = max(1, int(round(fps / 8.0)))          # 目标 8 帧/秒
        saved = 0
        n = 0
        for frame in container.decode(stream):
            if n % step == 0:
                img = frame.to_image()
                img = cover_image(img, w, h)
                img.save(os.path.join(out_dir, "%04d.jpg" % saved), quality=72)
                saved += 1
                if saved >= 60:                        # 最多 60 帧，控制体积与内存
                    break
            n += 1
        container.close()
        if saved == 0:
            raise RuntimeError("no frame")

    def _start_video_play(self, files, token):
        if token != self._wall_token or not files:
            return
        self.wall_frames = files
        self.wall_idx = 0
        self._wall_cache.clear()
        self.toast("壁纸已设置", "视频壁纸 %d 帧循环" % len(files), self.T["ok"], 1600)
        self._wall_tick()

    def _wall_tick(self):
        if not self.wall_frames or not self.alive:
            return
        try:
            idx = self.wall_idx % len(self.wall_frames)
            f = self.wall_frames[idx]
            ph = self._wall_cache.get(f)
            if ph is None:
                with Image.open(f) as im:
                    ph = ImageTk.PhotoImage(im.convert("RGB"))
                if len(self._wall_cache) > 4:          # 只留几帧，省内存
                    self._wall_cache.clear()
                self._wall_cache[f] = ph
            self.content.itemconfig(self.bg_item, image=ph)
            self.wall_photo = ph
            self.wall_idx = idx + 1
        except Exception:
            pass
        self.root.after(125, self._wall_tick)          # 8 帧/秒

    def _repaint_wallpaper(self):
        if not self.wall_path or not HAS_PIL:
            return
        if self.wall_kind == "image" and self.wall_photo is not None:
            try:
                self.content.itemconfig(self.bg_item, image=self.wall_photo)
            except Exception:
                pass

    # ------------------------------------------------------------ 提示
    def toast(self, title, sub, color=None, ms=2200):
        color = color or self.T["ok"]
        if self._toast_win is not None:
            try:
                self._toast_win.destroy()
            except Exception:
                pass
            self._toast_win = None
        try:
            top = tk.Toplevel(self.root)
        except Exception:
            return
        self._toast_win = top
        top.overrideredirect(True)
        try:
            top.attributes("-topmost", True)
            top.attributes("-alpha", 0.0)
        except Exception:
            pass
        top.configure(bg=self.T["card"])
        card = tk.Frame(top, bg=self.T["card"])
        card.pack(padx=1, pady=1)
        tk.Frame(card, bg=color, width=max(3, self.px(4))).pack(side="left", fill="y")
        box = tk.Frame(card, bg=self.T["card"])
        box.pack(side="left", padx=(self.px(12), self.px(18)), pady=self.px(8))
        tk.Label(box, text=title, bg=self.T["card"], fg=self.T["fg"],
                 font=self.fn(10, True)).pack(anchor="w")
        if sub:
            tk.Label(box, text=sub, bg=self.T["card"], fg=self.T["sub"],
                     font=self.fn(8)).pack(anchor="w", pady=(self.px(2), 0))
        top.update_idletasks()
        top.geometry("+%d+%d" % (self.px(16), self.px(16)))

        def fade_in(a=0.0):
            if not self.alive or self._toast_win is not top:
                return
            a = min(0.97, a + 0.16)
            try:
                top.attributes("-alpha", a)
            except Exception:
                return
            if a < 0.97:
                top.after(22, lambda: fade_in(a))
            else:
                top.after(ms, fade_out)

        def fade_out(a=0.97):
            if not self.alive or self._toast_win is not top:
                return
            a -= 0.13
            try:
                if a <= 0:
                    top.destroy()
                    if self._toast_win is top:
                        self._toast_win = None
                    return
                top.attributes("-alpha", a)
            except Exception:
                return
            top.after(22, lambda: fade_out(a))

        fade_in()

    # ------------------------------------------------------------ 托盘
    def _tray_menu(self):
        return pystray.Menu(
            pystray.MenuItem("显示窗口", lambda i, it: self.post(self.show_window), default=True),
            pystray.MenuItem(lambda it: ("停止连点" if self.running else "开始连点"),
                             lambda i, it: self.post(self.toggle)),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("退出", lambda i, it: self.post(self.quit_app)),
        )

    def ensure_tray(self):
        if not HAS_TRAY or self.tray is not None:
            return self.tray is not None
        try:
            img = Image.open(io.BytesIO(base64.b64decode(TRAY_PNG_B64)))
            self.tray = pystray.Icon("AutoClicker", img, "连点器", self._tray_menu())
            self.tray.run_detached()
            return True
        except Exception:
            self.tray = None
            return False

    def hide_to_tray(self):
        if not self.ensure_tray():
            self.quit_app()
            return
        self.root.withdraw()
        try:
            self.tray.notify("连点器仍在后台运行，按 %s 开始 / 停止"
                             % hotkey_text(self.mods, self.vk), "连点器")
        except Exception:
            pass

    def show_window(self):
        try:
            self.root.deiconify()
            self.root.attributes("-topmost", self.topmost)
            self.root.lift()
            self.root.focus_force()
            self.root.after(30, self.apply_window_look)
        except Exception:
            pass

    def quit_app(self):
        self.running = False
        self.alive = False
        self.run_evt.clear()
        self.save()
        if self.tray is not None:
            try:
                self.tray.stop()
            except Exception:
                pass
            self.tray = None
        self.wall_photo = None
        self._wall_cache.clear()
        try:
            self.root.destroy()
        except Exception:
            pass

    # ------------------------------------------------------------ 主循环刷新
    def post(self, fn):
        self._ui_queue.append(fn)

    def _refresh_win_rect(self):
        try:
            if self.root.state() == "normal":
                x, y = self.root.winfo_rootx(), self.root.winfo_rooty()
                self._win_rect = (x, y, x + self.root.winfo_width(), y + self.root.winfo_height())
            else:
                self._win_rect = None
        except Exception:
            self._win_rect = None

    def point_blocked(self, x, y):
        r = self._win_rect
        return bool(r and r[0] <= x < r[2] and r[1] <= y < r[3])

    def blocked_now(self):
        if not self._win_rect:
            return False
        if self.pos_mode == "fixed":
            return self.point_blocked(self.pos[0], self.pos[1])
        pt = wt.POINT()
        u32.GetCursorPos(ctypes.byref(pt))
        return self.point_blocked(pt.x, pt.y)

    def ui_tick(self):
        while self._ui_queue:
            try:
                self._ui_queue.pop(0)()
            except Exception:
                pass
        # 又有人双击了 exe：事件被置位，自己把窗口露出来（界面库状态下才可靠）
        if self._show_evt:
            try:
                if kernel32.WaitForSingleObject(self._show_evt, 0) == 0:
                    kernel32.ResetEvent(self._show_evt)
                    self.show_window()
            except Exception:
                pass
        self._refresh_win_rect()

        # 自动主题：跟系统深浅色
        if self.theme_mode == "auto" and time.time() - self._last_theme_check > 2.5:
            self._last_theme_check = time.time()
            light = system_is_light()
            if light != self._last_sys_light:
                self._last_sys_light = light
                if self._last_sys_light is not None:
                    self.apply_theme()

        name = hotkey_text(self.mods, self.vk)
        if self.running != self._last_running:
            self._last_running = self.running
            if self.running:
                extra = "%s 次/秒" % fmt_num(self.cps)
                if self.delay > 0:
                    extra = "%s 秒后开始 · %s" % (fmt_num(self.delay), extra)
                if self.run_limit:
                    extra += " · %d 秒后自动停" % self.run_limit
                if self.max_clicks:
                    extra += " · 点满 %d 次停" % self.max_clicks
                if self.bind_pid:
                    extra += " · 仅限绑定窗口"
                self.toast("连点已开始", "%s · 按 %s 停止" % (extra, name), self.T["ok"])
            else:
                self.toast("连点已停止", "本次共点击 %d 次" % self.count, self.T["warn"], 1800)
            self.update_primary_button()

        now = time.perf_counter()
        if self.running:
            if now < self._started_at:
                self.status_lbl.configure(
                    text="● %.1f 秒后开始" % (self._started_at - now), fg=self.T["warn"])
            elif self.bind_pid and not self._foreground_ok():
                self.status_lbl.configure(text="● 不在绑定窗口，已暂停", fg=self.T["warn"])
            elif self.blocked_now():
                self.status_lbl.configure(text="● 鼠标在窗口上，暂不点击", fg=self.T["warn"])
            else:
                left = ""
                if self.run_limit:
                    left = " · 剩 %ds" % max(0, int(self.run_limit - (now - self._started_at)))
                if self.max_clicks:
                    left += " · 剩 %d 次" % max(0, self.max_clicks - self.count)
                self.status_lbl.configure(text="● 连点中" + left, fg=self.T["ok"])
        else:
            self.status_lbl.configure(text="● 待机", fg=self.T["sub"])

        # 实时 CPS：最近 1 秒内的点击次数
        if self._cps_marks:
            self._cps_marks = [t for t in self._cps_marks if now - t <= 1.0]
        self._cps_now = float(len(self._cps_marks))
        txt = "已点击 %d 次" % self.count
        if self.running:
            txt += "　·　%.1f 次/秒" % self._cps_now
        self.count_lbl.configure(text=txt)

        # 处理拖进来的文件（窗口过程只排队，这里才动界面）
        if self.drop is not None and self.drop.queue:
            items = self.drop.queue[:]
            self.drop.queue.clear()
            for p in items:
                self.on_drop(p)

        if self.alive:
            self.root.after(60, self.ui_tick)

    # ------------------------------------------------------------ 开始 / 停止
    def toggle(self):
        if self.running:
            self.stop()
        else:
            self.start()

    def start(self, warmup=0.15):
        if self.running:
            return
        self.running = True
        self.count = 0
        self._cps_marks = []
        pre = self.delay if self.delay > 0 else 0.0
        self._started_at = time.perf_counter() + pre
        self.warmup_deadline = time.perf_counter() + warmup + pre
        self.run_evt.set()

    def stop(self):
        if not self.running:
            return
        self.running = False
        self.run_evt.clear()

    def save(self):
        ok = save_config({"cps": self.cps, "target": self.target, "click_type": self.click_type,
                          "mode": self.mode, "vk": self.vk, "mods": self.mods,
                          "pos_mode": self.pos_mode, "x": self.pos[0], "y": self.pos[1],
                          "topmost": self.topmost, "min_to_tray": self.min_to_tray,
                          "theme": self.theme_mode, "wall": self.wall_path,
                          "wall_kind": self.wall_kind, "run_limit": self.run_limit,
                          "alpha": self.alpha, "round_corner": self.round_corner,
                          "btn_alpha": self.btn_alpha,
                          "orient": (getattr(self, "_restore_orient", None) or "portrait")
                                    if self._maximized else self.orient,
                          "jitter": self.jitter, "jitter_pos": self.jitter_pos,
                          "delay": self.delay, "max_clicks": self.max_clicks,
                          "bind_pid": self.bind_pid, "bind_title": self.bind_title,
                          "profiles": self.profiles, "profile": self.profile,
                          "zoom": self.zoom})
        if not ok:
            self.post(lambda: self.toast("设置没能保存", "换一个可写的文件夹放程序",
                                         self.T["danger"], 3000))
        return ok

    def on_close(self):
        self.save()
        if self.min_to_tray and self.ensure_tray():
            self.hide_to_tray()
        else:
            self.quit_app()

    # ------------------------------------------------------------ 连点线程
    def click_loop(self):
        while self.alive:
            if not self.run_evt.wait(0.3):
                continue
            delay = self.warmup_deadline - time.perf_counter()
            if delay > 0:
                time.sleep(delay)
            next_at = time.perf_counter()
            while self.alive and self.run_evt.is_set():
                t0 = time.perf_counter()
                if self.run_limit and (t0 - self._started_at) >= self.run_limit:
                    self.post(lambda: self.toast("已到设定时间", "自动停止连点",
                                                 self.T["warn"], 2200))
                    self.stop()
                    break
                if self.max_clicks and self.count >= self.max_clicks:
                    self.post(lambda: self.toast("已点满 %d 次" % self.max_clicks,
                                                 "自动停止连点", self.T["warn"], 2200))
                    self.stop()
                    break
                # 绑定了窗口时，只在目标程序在前台才点
                if self.bind_pid and not self._foreground_ok():
                    time.sleep(0.08)
                    next_at = time.perf_counter()      # 暂停后重新对齐节拍
                    continue
                try:
                    if self.pos_mode == "fixed":
                        skip = self.point_blocked(self.pos[0], self.pos[1])
                    else:
                        pt = wt.POINT()
                        u32.GetCursorPos(ctypes.byref(pt))
                        skip = self.point_blocked(pt.x, pt.y)
                    if not skip:
                        self._emit_clicks()
                        self.count += 1
                        now = time.perf_counter()
                        self._cps_marks.append(now)
                        if len(self._cps_marks) > 1200:
                            del self._cps_marks[:600]
                except Exception:
                    pass
                interval = 1.0 / max(self.cps, 0.1)
                if self.jitter > 0:
                    k = self.jitter / 100.0
                    interval *= random.uniform(1.0 - k, 1.0 + k)
                # 绝对时间表：第 n 次点击的目标时刻 = 起点 + n*间隔，
                # 误差不会一轮轮累积；只睡到目标前 1.5 毫秒，剩下的忙等补上。
                next_at += interval
                now2 = time.perf_counter()
                if next_at < now2 - 0.05:            # 落后太多（被系统抢占），重新对齐
                    next_at = now2
                gap = next_at - now2
                if gap > 0.0025:
                    time.sleep(gap - 0.0015)
                while time.perf_counter() < next_at:
                    if not self.run_evt.is_set():
                        break

    def _emit_clicks(self):
        pos = None
        if self.pos_mode == "fixed":
            px_, py_ = self.pos
            if self.jitter_pos > 0:
                px_ += random.randint(-self.jitter_pos, self.jitter_pos)
                py_ += random.randint(-self.jitter_pos, self.jitter_pos)
            pos = (px_, py_)
        if self.target == "alt":
            btn = "left" if self._alt_state else "right"
            self._alt_state = not self._alt_state
            buttons = [btn]
        else:
            buttons = [self.target]
        for b in buttons:
            for i in range(self.click_type):
                send_click(b, pos)
                if self.click_type > 1 and i < self.click_type - 1:
                    time.sleep(0.02)

    # ------------------------------------------------------------ 热键线程
    def hotkey_loop(self):
        last = False
        up_count = 0
        while self.alive:
            if self.recording:
                last = False
                up_count = 0
                time.sleep(0.03)
                continue
            down = combo_down(self.mods, self.vk)
            if self.mode == "toggle":
                if down and not last:
                    self.post(self.toggle)
            else:
                if down:
                    up_count = 0
                    if not self.run_evt.is_set():
                        self.start(warmup=0.05)
                else:
                    up_count += 1
                    if up_count >= 2 and self.run_evt.is_set():
                        self.stop()
            last = down
            time.sleep(0.012)


def main():
    try:                        # 把系统定时器精度提到 1 毫秒，高频连点才不会越睡越长
        ctypes.WinDLL("winmm").timeBeginPeriod(1)
    except Exception:
        pass
    if not acquire_single_instance():
        result = focus_running_instance()
        if result is not False:          # True=已叫出来，None=本来就没有实例
            return
        # 叫不回来：结束那一份，自己顶上来，保证双击 exe 一定看得到窗口
        hwnd = u32.FindWindowW(None, "连点器")
        if hwnd:
            kill_running_instance(hwnd)
            time.sleep(1.2)
        if not acquire_single_instance():
            return
    root = tk.Tk()
    app = App(root)
    root.update_idletasks()
    root.after(900, app._ensure_visible)     # 兜底：窗口没显示出来就强制显示
    if HAS_TRAY:
        root.after(120, app.ensure_tray)
    root.after(260, lambda: app.toast(
        "连点器已启动",
        "按 %s 开始，再按一次停止" % hotkey_text(app.mods, app.vk), app.T["ok"], 2600))
    try:
        app.drop = DropFiles(root, app.on_drop)
    except Exception:
        app.drop = None
    root.mainloop()


def _on_drop(self, path):
    ext = os.path.splitext(path)[1].lower()
    if ext in VIDEO_EXT or ext in IMAGE_EXT:
        self.load_wallpaper(path)
    else:
        self.toast("这个文件不支持", "请拖入图片或视频", self.T["danger"], 2600)


App.on_drop = _on_drop

if __name__ == "__main__":
    main()


