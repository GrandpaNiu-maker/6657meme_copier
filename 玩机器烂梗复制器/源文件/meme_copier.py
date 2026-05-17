"""烂梗复制器 - 从 sb6657.cn 获取随机烂梗并复制到剪切板。"""
import tkinter as tk
from tkinter import ttk
import urllib.request
import urllib.error
import json
import ssl
import socket
import threading
import sys
import os

# ── 常量 ──────────────────────────────────────────────
API_BASE = "https://hguofichp.cn:10086"
API_RANDOM = f"{API_BASE}/machine/getRandOne"
API_ADD_CNT = f"{API_BASE}/machine/addCnt/{{}}"
REQUEST_TIMEOUT = 8

BG_COLOR = "#f0f0f0"
CARD_BG = "#ffffff"
TEXT_COLOR = "#333333"
HINT_COLOR = "#999999"
SUCCESS_COLOR = "#2e7d32"
ERROR_COLOR = "#c62828"
ACCENT_COLOR = "#4a6fa5"
FONT_FAMILY = "Microsoft YaHei UI"

WINDOW_TITLE = "玩机器烂梗复制器"
WINDOW_WIDTH = 440
WINDOW_HEIGHT = 340
MIN_WIDTH = 360
MIN_HEIGHT = 280

# ── 主应用类 ──────────────────────────────────────────
class MemeCopierApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(WINDOW_TITLE)
        self._set_icon()
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.minsize(MIN_WIDTH, MIN_HEIGHT)
        self.root.configure(bg=BG_COLOR)

        # 窗口居中
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = (sw - WINDOW_WIDTH) // 2
        y = (sh - WINDOW_HEIGHT) // 2
        self.root.geometry(f"+{x}+{y}")

        # 剪切板相关的 StringVar
        self.display_text = tk.StringVar(value="点击下方按钮获取随机烂梗")
        self.status_text = tk.StringVar(value="就绪")
        self.button_text = tk.StringVar(value="复制烂梗")

        # 样式
        self.style = ttk.Style()
        self.style.theme_use("vista")
        self.style.configure("TButton", font=(FONT_FAMILY, 11), padding=8)
        self.style.configure("TLabel", font=(FONT_FAMILY, 10), background=BG_COLOR)
        self.style.configure("Header.TLabel", font=(FONT_FAMILY, 15, "bold"), background=BG_COLOR)
        self.style.configure("Status.TLabel", font=(FONT_FAMILY, 9), background=BG_COLOR)
        self.style.configure("Card.TFrame", background=CARD_BG, relief="groove", borderwidth=2)

        self._build_ui()
        self._bind_events()

    def _set_icon(self):
        if getattr(sys, 'frozen', False):
            base = sys._MEIPASS
        else:
            base = os.path.dirname(os.path.abspath(__file__))
        icon_path = os.path.join(base, "6657.ico")
        if os.path.exists(icon_path):
            self.root.iconbitmap(icon_path)

    def _build_ui(self):
        # 顶部容器
        top = ttk.Frame(self.root, padding=(20, 16, 20, 0))
        top.pack(fill="x")

        header = ttk.Label(top, text="玩机器烂梗复制器", style="Header.TLabel")
        header.pack()

        sep = ttk.Separator(self.root, orient="horizontal")
        sep.pack(fill="x", padx=24, pady=(8, 10))

        # 显示卡片区域
        card_outer = ttk.Frame(self.root, padding=(24, 0))
        card_outer.pack(fill="both", expand=True)

        self.card_frame = tk.Frame(
            card_outer, bg=CARD_BG, relief="groove", bd=2, height=120
        )
        self.card_frame.pack(fill="both", expand=True)
        self.card_frame.pack_propagate(False)

        self.card_label = tk.Label(
            self.card_frame,
            textvariable=self.display_text,
            bg=CARD_BG,
            fg=HINT_COLOR,
            font=(FONT_FAMILY, 11),
            wraplength=380,
            justify="left",
            anchor="nw",
            padx=14,
            pady=14,
        )
        self.card_label.pack(fill="both", expand=True)

        # 按钮区域
        btn_area = ttk.Frame(self.root, padding=(24, 14))
        btn_area.pack(fill="x")

        self.copy_btn = ttk.Button(
            btn_area,
            textvariable=self.button_text,
            command=self._on_copy_click,
            width=14,
        )
        self.copy_btn.pack()

        # 底部区域：状态 + 作者
        bottom = ttk.Frame(self.root, padding=(20, 0))
        bottom.pack(fill="x", pady=(0, 8))

        self.status_label = ttk.Label(
            bottom, textvariable=self.status_text, style="Status.TLabel"
        )
        self.status_label.pack(side="left")

        author = tk.Label(
            bottom,
            text="BiliBili-Rynoxx",
            bg=BG_COLOR,
            fg="#aaaaaa",
            font=(FONT_FAMILY, 8),
        )
        author.pack(side="right")

    def _bind_events(self):
        self.root.bind("<Return>", lambda e: self._on_copy_click())
        self.root.bind("<Configure>", self._on_resize)

    def _on_resize(self, event):
        if event.widget == self.root:
            new_width = self.card_frame.winfo_width()
            if new_width > 20:
                self.card_label.configure(wraplength=new_width - 32)

    def _on_copy_click(self):
        self.copy_btn.configure(state="disabled")
        self.button_text.set("加载中...")
        self.status_text.set("正在获取烂梗...")
        self.status_label.configure(foreground=HINT_COLOR)

        thread = threading.Thread(target=self._fetch_meme, daemon=True)
        thread.start()

    def _fetch_meme(self):
        try:
            req = urllib.request.Request(API_RANDOM, method="GET")
            with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT, context=ssl.create_default_context()) as resp:
                body = resp.read().decode("utf-8")
                data = json.loads(body)

            if data.get("code") != 200:
                raise ValueError(f"API returned code {data.get('code')}")

            meme_data = data.get("data", {})
            text = meme_data.get("barrage", "")
            meme_id = meme_data.get("id")

            if not text or not text.strip():
                raise ValueError("empty barrage text")

            self.root.after(0, self._on_success, meme_id, text)

        except (urllib.error.URLError, socket.timeout, OSError) as e:
            msg = self._map_network_error(e)
            self.root.after(0, self._on_error, msg)
        except (json.JSONDecodeError, ValueError) as e:
            msg = self._map_data_error(e)
            self.root.after(0, self._on_error, msg)
        except Exception as e:
            self.root.after(0, self._on_error, f"未知错误: {e}")

    def _map_network_error(self, e):
        reason = str(e)
        if "timed out" in reason.lower() or "timeout" in reason.lower():
            return "网络超时，请检查网络连接后重试"
        if "getaddrinfo" in reason.lower() or "name or service not known" in reason.lower():
            return "无法连接到服务器，请检查网络"
        if "connection refused" in reason.lower():
            return "服务器暂时不可用，请稍后重试"
        if "certificate" in reason.lower() or "ssl" in reason.lower():
            return "安全连接失败，请稍后重试"
        if isinstance(e, urllib.error.HTTPError):
            code = e.code
            if 500 <= code < 600:
                return f"服务器繁忙，请稍后重试 (HTTP {code})"
            return f"服务器返回异常状态 (HTTP {code})"
        return f"网络请求失败: {reason}"

    def _map_data_error(self, e):
        reason = str(e)
        if "empty barrage" in reason.lower():
            return "获取到的文本为空，请再试一次"
        return "服务器返回数据异常，请稍后重试"

    def _on_success(self, meme_id, text):
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.root.update()

        self.display_text.set(text)
        self.card_label.configure(fg=TEXT_COLOR)
        self.status_text.set("已复制到剪切板!")
        self.status_label.configure(foreground=SUCCESS_COLOR)
        self.button_text.set("复制烂梗")
        self.copy_btn.configure(state="normal")

        if meme_id:
            self._increment_counter_async(meme_id)

    def _on_error(self, msg):
        self.display_text.set(msg)
        self.card_label.configure(fg=ERROR_COLOR)
        self.status_text.set("获取失败")
        self.status_label.configure(foreground=ERROR_COLOR)
        self.button_text.set("复制烂梗")
        self.copy_btn.configure(state="normal")

    def _increment_counter_async(self, meme_id):
        def _call():
            try:
                url = API_ADD_CNT.format(meme_id)
                urllib.request.urlopen(url, timeout=3)
            except Exception:
                pass
        threading.Thread(target=_call, daemon=True).start()

    def run(self):
        self.root.mainloop()


# ── 入口 ──────────────────────────────────────────────
if __name__ == "__main__":
    if sys.platform == "win32":
        try:
            from ctypes import windll
            windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    app = MemeCopierApp()
    app.run()
