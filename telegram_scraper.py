"""
telegram_scraper.py (updated)
- Embedded progress bars (scan + download) in main window
- Cancelable scanning (Stop Scan button)
- Async scan progress: shows dialogs scanned / total + percentage
- Improved Tkinter GUI (sidebar with recently used bots & recent searches)
- Saves config and recent lists to config.json

Use responsibly — only index content you own or have permission to access.
Requires: pip install telethon
"""
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import asyncio
from telethon import TelegramClient, errors
from telethon.tl.types import DocumentAttributeFilename
import threading
import re
from datetime import datetime
import os
import queue
import json
import time

CONFIG_FILE = "config.json"
SESSION_PREFIX = "session_"
DOWNLOAD_DIR = "downloads"
MAX_RECENT = 12  # keep up to this many recent items

# -------------------------
# Utility helpers
# -------------------------
def now_ts():
    return datetime.now().strftime("%H:%M:%S")

def safe_fname(name):
    return re.sub(r'[<>:"/\\|?*]', '_', name or "")

def human_size(size):
    if not size:
        return "N/A"
    try:
        size = float(size)
    except Exception:
        return "N/A"
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024:
            return f"{size:.2f} {unit}"
        size /= 1024
    return f"{size:.2f} PB"

# -------------------------
# Main application
# -------------------------
class TelegramFileScraperApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Telegram Bot File Scraper")
        self.root.geometry("1150x720")

        self.config = {}

        # Telethon client fields
        self.client = None
        self.loop = None
        self.is_connected = False
        self.current_bot = None

        # threading / async control
        self.code_queue = queue.Queue()
        self.cancel_scan_event = threading.Event()
        self.scan_thread = None

        # data
        self.search_results = []
        self.recent_bots = []
        self.recent_queries = []
        self.recent_downloads = []

        # create folders
        os.makedirs(DOWNLOAD_DIR, exist_ok=True)

        # build GUI first
        self.build_gui()

        # load config after GUI is ready
        self.config = self.load_config()

        # Optional auto-connect note
        if self.config.get("auto_connect"):
            self.log("Auto-connect enabled in config — click Connect to proceed.")


    # -------------------------
    # Config persistence
    # -------------------------
    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                # load recents into lists
                self.recent_bots = data.get("recent_bots", [])
                self.recent_queries = data.get("recent_queries", [])
                self.recent_downloads = data.get("recent_downloads", [])
                # fill UI fields
                if data.get("api_id"):
                    self.api_id_entry.insert(0, str(data.get("api_id")))
                if data.get("api_hash"):
                    self.api_hash_entry.insert(0, data.get("api_hash"))
                if data.get("phone"):
                    self.phone_entry.insert(0, data.get("phone"))
                self.update_recent_lists()
                self.log("Loaded config (if any).")
                return data
            except Exception as e:
                self.log(f"Failed to load config: {e}")
                return {}
        return {}

    def save_config(self):
        data = {
            "api_id": self.api_id_entry.get().strip(),
            "api_hash": self.api_hash_entry.get().strip(),
            "phone": self.phone_entry.get().strip(),
            "auto_connect": bool(self.auto_connect_var.get()),
            "recent_bots": self.recent_bots,
            "recent_queries": self.recent_queries,
            "recent_downloads": self.recent_downloads
        }
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            self.log("Saved configuration.")
        except Exception as e:
            self.log(f"Error saving config: {e}")

    def push_recent(self, lst, value):
        if not value:
            return lst
        value = value.strip()
        if value in lst:
            lst.remove(value)
        lst.insert(0, value)
        if len(lst) > MAX_RECENT:
            lst = lst[:MAX_RECENT]
        return lst

    # -------------------------
    # GUI
    # -------------------------
    def build_gui(self):
        # Main container frames
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill="both", expand=True, padx=8, pady=8)

        left_col = ttk.Frame(main_frame, width=320)
        left_col.pack(side="left", fill="y", padx=(0,8))

        right_col = ttk.Frame(main_frame)
        right_col.pack(side="right", fill="both", expand=True)

        # Left column: connection + recent lists
        self.build_left(left_col)

        # Right column: search, results, progress, log
        self.build_right(right_col)

    def build_left(self, parent):
        # Connection section
        conn_lab = ttk.LabelFrame(parent, text="Connection", padding=8)
        conn_lab.pack(fill="x", pady=(0,8))
        ttk.Label(conn_lab, text="API ID:").grid(row=0, column=0, sticky="w")
        self.api_id_entry = ttk.Entry(conn_lab, width=20)
        self.api_id_entry.grid(row=0, column=1, padx=4, pady=2)
        ttk.Label(conn_lab, text="API Hash:").grid(row=1, column=0, sticky="w")
        self.api_hash_entry = ttk.Entry(conn_lab, width=26)
        self.api_hash_entry.grid(row=1, column=1, padx=4, pady=2)
        ttk.Label(conn_lab, text="Phone (+94...):").grid(row=2, column=0, sticky="w")
        self.phone_entry = ttk.Entry(conn_lab, width=20)
        self.phone_entry.grid(row=2, column=1, padx=4, pady=2)

        self.auto_connect_var = tk.BooleanVar(value=self.config.get("auto_connect", False))
        ttk.Checkbutton(conn_lab, text="Auto connect on startup", variable=self.auto_connect_var).grid(row=3, column=0, columnspan=2, sticky="w", pady=(2,4))

        btn_frame = ttk.Frame(conn_lab)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=6)
        self.connect_btn = ttk.Button(btn_frame, text="Connect", command=self.on_connect_clicked, width=12)
        self.connect_btn.pack(side="left", padx=4)
        self.disconnect_btn = ttk.Button(btn_frame, text="Disconnect", command=self.on_disconnect_clicked, width=12, state="disabled")
        self.disconnect_btn.pack(side="left", padx=4)

        self.status_label = ttk.Label(conn_lab, text="Not connected", foreground="red")
        self.status_label.grid(row=5, column=0, columnspan=2, sticky="w")

        # Recently used lists
        recent_lab = ttk.LabelFrame(parent, text="Recently used", padding=8)
        recent_lab.pack(fill="both", expand=True)

        ttk.Label(recent_lab, text="Bots (click to autofill):").pack(anchor="w")
        self.recent_bots_listbox = tk.Listbox(recent_lab, height=8)
        self.recent_bots_listbox.pack(fill="x", pady=(2,6))
        self.recent_bots_listbox.bind("<<ListboxSelect>>", self.on_recent_bot_selected)

        ttk.Label(recent_lab, text="Recent searches (click to autofill):").pack(anchor="w")
        self.recent_queries_listbox = tk.Listbox(recent_lab, height=6)
        self.recent_queries_listbox.pack(fill="x", pady=(2,6))
        self.recent_queries_listbox.bind("<<ListboxSelect>>", self.on_recent_query_selected)

        ttk.Label(recent_lab, text="Recent downloads:").pack(anchor="w")
        self.recent_downloads_listbox = tk.Listbox(recent_lab, height=6)
        self.recent_downloads_listbox.pack(fill="x", pady=(2,6))
        # double click to open folder or show path
        self.recent_downloads_listbox.bind("<Double-1>", self.on_recent_download_open)

        self.update_recent_lists()

    def build_right(self, parent):
        # top: Search controls
        search_lab = ttk.LabelFrame(parent, text="Bot Search", padding=8)
        search_lab.pack(fill="x", pady=(0,8))

        ttk.Label(search_lab, text="Bot username:").grid(row=0, column=0, sticky="w")
        self.bot_entry = ttk.Entry(search_lab, width=40)
        self.bot_entry.grid(row=0, column=1, padx=6, pady=2)
        self.bot_entry.insert(0, "@")

        ttk.Label(search_lab, text="Search query:").grid(row=1, column=0, sticky="w")
        self.search_entry = ttk.Entry(search_lab, width=60)
        self.search_entry.grid(row=1, column=1, padx=6, pady=2)

        ttk.Label(search_lab, text="Max msgs per chat:").grid(row=2, column=0, sticky="w")
        self.limit_entry = ttk.Entry(search_lab, width=8)
        self.limit_entry.grid(row=2, column=1, sticky="w", padx=6, pady=2)
        self.limit_entry.insert(0, "200")

        self.scan_all_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(search_lab, text="Scan all chats (may be slow)", variable=self.scan_all_var).grid(row=2, column=1, sticky="e", padx=6)

        # search / stop buttons
        btn_frame = ttk.Frame(search_lab)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=6)
        self.search_btn = ttk.Button(btn_frame, text="Search Files", command=self.on_search_clicked, width=14, state="disabled")
        self.search_btn.pack(side="left", padx=6)
        self.stop_btn = ttk.Button(btn_frame, text="Stop Scan", command=self.on_stop_scan, width=14, state="disabled")
        self.stop_btn.pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Clear Results", command=self.clear_results).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Export List", command=self.export_list).pack(side="left", padx=6)

        # results tree
        results_lab = ttk.LabelFrame(parent, text="Search Results", padding=8)
        results_lab.pack(fill="both", expand=True)

        columns = ("Idx", "Chat", "MsgID", "FileName", "Size", "Type", "Date")
        self.tree = ttk.Treeview(results_lab, columns=columns, show="headings", height=18)
        for col, w in (("Idx",40), ("Chat",200), ("MsgID",80), ("FileName",420), ("Size",90), ("Type",100), ("Date",160)):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="w")
        self.tree.pack(side="left", fill="both", expand=True)
        self.tree.bind("<Double-1>", self.on_item_double_click)

        rsb = ttk.Scrollbar(results_lab, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=rsb.set)
        rsb.pack(side="right", fill="y")

        # download buttons and progress
        action_frame = ttk.Frame(parent)
        action_frame.pack(fill="x", pady=(8,0))
        self.download_btn = ttk.Button(action_frame, text="Download Selected", command=self.download_selected, state="disabled")
        self.download_btn.pack(side="left", padx=6)
        ttk.Label(action_frame, text="Save folder:").pack(side="left", padx=(12,4))
        self.save_entry = ttk.Entry(action_frame, width=40)
        self.save_entry.pack(side="left", padx=4)
        self.save_entry.insert(0, DOWNLOAD_DIR)

        # Progress area
        progress_lab = ttk.LabelFrame(parent, text="Progress", padding=8)
        progress_lab.pack(fill="x", pady=(8,0))
        # scan progress
        self.scan_progress_var = tk.IntVar(value=0)
        self.scan_progressbar = ttk.Progressbar(progress_lab, orient="horizontal", mode="determinate", maximum=100, variable=self.scan_progress_var)
        self.scan_progressbar.pack(fill="x", padx=6, pady=4)
        self.scan_status_label = ttk.Label(progress_lab, text="Idle")
        self.scan_status_label.pack(anchor="w", padx=6)

        # download progress
        ttk.Label(progress_lab, text="Download:").pack(anchor="w", padx=6, pady=(6,0))
        self.download_progress_var = tk.IntVar(value=0)
        self.download_progressbar = ttk.Progressbar(progress_lab, orient="horizontal", mode="determinate", maximum=100, variable=self.download_progress_var)
        self.download_progressbar.pack(fill="x", padx=6, pady=4)
        self.download_status_label = ttk.Label(progress_lab, text="No download in progress")
        self.download_status_label.pack(anchor="w", padx=6)

        # log
        log_lab = ttk.LabelFrame(parent, text="Log", padding=8)
        log_lab.pack(fill="both", expand=True, pady=(8,0))
        self.log_text = scrolledtext.ScrolledText(log_lab, height=8, wrap="word")
        self.log_text.pack(fill="both", expand=True)

    def update_recent_lists(self):
        # bots
        self.recent_bots_listbox.delete(0, tk.END)
        for b in self.recent_bots:
            self.recent_bots_listbox.insert(tk.END, b)
        # queries
        self.recent_queries_listbox.delete(0, tk.END)
        for q in self.recent_queries:
            self.recent_queries_listbox.insert(tk.END, q)
        # downloads
        self.recent_downloads_listbox.delete(0, tk.END)
        for d in self.recent_downloads:
            self.recent_downloads_listbox.insert(tk.END, d)

    def log(self, msg):
        ts = now_ts()
        self.log_text.insert(tk.END, f"[{ts}] {msg}\n")
        self.log_text.see(tk.END)

    # -------------------------
    # Connect / disconnect
    # -------------------------
    def on_connect_clicked(self):
        api = self.api_id_entry.get().strip()
        ahash = self.api_hash_entry.get().strip()
        phone = self.phone_entry.get().strip()
        if not api or not ahash or not phone:
            messagebox.showerror("Missing", "Please fill api_id, api_hash and phone.")
            return
        try:
            api_int = int(api)
        except Exception:
            messagebox.showerror("Invalid", "API ID must be a number.")
            return

        self.connect_btn.config(state="disabled")
        thread = threading.Thread(target=self.connect_thread, args=(api_int, ahash, phone), daemon=True)
        thread.start()

    def connect_thread(self, api_id, api_hash, phone):
        try:
            self.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.loop)
            session_name = SESSION_PREFIX + re.sub(r'\D', '', phone)
            self.client = TelegramClient(session_name, api_id, api_hash, loop=self.loop)
            self.loop.run_until_complete(self.start_client(phone))
            self.is_connected = True
            self.root.after(0, lambda: self.on_connected_ui())
            # keep event loop running in background for run_coroutine_threadsafe calls
            self.loop.run_forever()
        except Exception as e:
            self.root.after(0, lambda: self.log(f"Connection failed: {e}"))
            self.root.after(0, lambda: messagebox.showerror("Error", f"Connection failed: {e}"))
            self.root.after(0, lambda: self.connect_btn.config(state="normal"))

    async def start_client(self, phone):
        await self.client.connect()
        if not await self.client.is_user_authorized():
            await self.client.send_code_request(phone)
            self.root.after(0, lambda: self.log("Sent verification code; check Telegram app."))
            code = await self.loop.run_in_executor(None, self.prompt_code)
            if not code:
                raise Exception("No verification code provided.")
            try:
                await self.client.sign_in(phone, code)
            except Exception as e:
                if 'password' in str(e).lower():
                    pwd = await self.loop.run_in_executor(None, self.prompt_password)
                    await self.client.sign_in(password=pwd)
                else:
                    raise

    def prompt_code(self):
        # block and ask user via modal
        return self._prompt_modal("Verification code", "Enter the verification code you received:")

    def prompt_password(self):
        return self._prompt_modal("2FA Password", "Enter your two-step verification password:", password=True)

    def _prompt_modal(self, title, label, password=False, timeout=120):
        dlg = tk.Toplevel(self.root)
        dlg.title(title)
        dlg.transient(self.root)
        dlg.grab_set()
        ttk.Label(dlg, text=label).pack(padx=10, pady=(10,6))
        ent = ttk.Entry(dlg, width=30, show="*" if password else "")
        ent.pack(padx=10, pady=(0,8))
        ent.focus_set()
        result = {"value": None}

        def on_submit():
            result["value"] = ent.get().strip()
            dlg.destroy()

        ttk.Button(dlg, text="OK", command=on_submit).pack(pady=(0,10))
        self.root.wait_window(dlg)
        return result["value"]

    def on_connected_ui(self):
        self.status_label.config(text="Connected", foreground="green")
        self.connect_btn.config(state="normal")
        self.disconnect_btn.config(state="normal")
        self.search_btn.config(state="normal")
        self.download_btn.config(state="normal")
        # push recent connection into config and save
        self.config = self.config or {}
        self.config["api_id"] = self.api_id_entry.get().strip()
        self.config["api_hash"] = self.api_hash_entry.get().strip()
        self.config["phone"] = self.phone_entry.get().strip()
        self.config["auto_connect"] = bool(self.auto_connect_var.get())
        self.save_config()
        self.log("Connected to Telegram. Ready to search.")

    def on_disconnect_clicked(self):
        try:
            if self.client:
                # stop loop
                self.loop.call_soon_threadsafe(self.loop.stop)
                self.loop.run_until_complete(self.client.disconnect())
            self.client = None
            self.is_connected = False
            self.status_label.config(text="Not connected", foreground="red")
            self.connect_btn.config(state="normal")
            self.disconnect_btn.config(state="disabled")
            self.search_btn.config(state="disabled")
            self.download_btn.config(state="disabled")
            self.log("Disconnected from Telegram.")
        except Exception as e:
            self.log(f"Error disconnecting: {e}")

    # -------------------------
    # Search/Scan logic
    # -------------------------
    def on_search_clicked(self):
        bot = self.bot_entry.get().strip()
        query = self.search_entry.get().strip()
        if not bot or not query:
            messagebox.showerror("Missing", "Enter bot username and search query.")
            return
        if not bot.startswith("@"):
            bot = "@" + bot
        try:
            limit = int(self.limit_entry.get())
        except Exception:
            messagebox.showerror("Invalid", "Max msgs per chat must be a number.")
            return

        # Push to recents
        self.recent_bots = self.push_recent(self.recent_bots, bot)
        self.recent_queries = self.push_recent(self.recent_queries, query)
        self.update_recent_lists()
        self.save_config()

        self.log(f"Starting search: bot={bot} query='{query}' limit={limit} scan_all={self.scan_all_var.get()}")

        self.search_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.cancel_scan_event.clear()
        self.scan_thread = threading.Thread(target=self.scan_thread_target, args=(bot, query, limit), daemon=True)
        self.scan_thread.start()

    def on_stop_scan(self):
        if self.scan_thread and self.scan_thread.is_alive():
            self.cancel_scan_event.set()
            self.log("Stop requested; scanner will exit as soon as possible.")
            self.stop_btn.config(state="disabled")

    def scan_thread_target(self, bot_username, query, limit):
        try:
            future = asyncio.run_coroutine_threadsafe(self.fetch_messages_scan(bot_username, query, limit), self.loop)
            results = future.result(timeout=600)
            self.root.after(0, lambda: self.display_results(results))
        except Exception as e:
            self.root.after(0, lambda: self.log(f"Scan error: {e}"))
            self.root.after(0, lambda: messagebox.showerror("Scan error", str(e)))
        finally:
            self.root.after(0, lambda: self.search_btn.config(state="normal"))
            self.root.after(0, lambda: self.stop_btn.config(state="disabled"))
            self.root.after(0, lambda: self.scan_progress_var.set(0))
            self.root.after(0, lambda: self.scan_status_label.config(text="Idle"))

    async def fetch_messages_scan(self, bot_username, query, limit):
        results = []
        seen = set()
        try:
            bot = await self.client.get_entity(bot_username)
            self.current_bot = bot
        except Exception as e:
            raise Exception(f"Cannot resolve bot {bot_username}: {e}")

        # Try to send query to bot so it may respond in PM
        try:
            await self.client.send_message(bot, query)
            self.root.after(0, lambda: self.log("Query sent to bot (if allowed)."))
        except errors.ChatWriteForbiddenError:
            self.root.after(0, lambda: self.log("Write forbidden to this bot. Continuing scanning."))

        await asyncio.sleep(1.2)  # short wait for bot PM response

        # 1: search bot PMs
        try:
            async for msg in self.client.iter_messages(bot, search=query, limit=limit):
                if self.cancel_scan_event.is_set():
                    self.root.after(0, lambda: self.log("Scan canceled (during bot PMs)."))
                    return results
                if msg and getattr(msg, "media", None):
                    key = (getattr(msg, "peer_id", None), msg.id)
                    if key in seen:
                        continue
                    seen.add(key)
                    fi = self.extract_file_info(msg)
                    if fi:
                        fi['chat'] = getattr(bot, 'username', str(getattr(bot, 'id', 'bot')))
                        results.append(fi)
        except Exception as e:
            self.root.after(0, lambda: self.log(f"Bot PM search error: {e}"))

        # 2: scan dialogs if requested
        if self.scan_all_var.get():
            dialogs = await self.client.get_dialogs(limit=500)
            total = len(dialogs)
            scanned = 0
            self.root.after(0, lambda: self.scan_status_label.config(text=f"Scanning dialogs: 0/{total}"))
            for d in dialogs:
                if self.cancel_scan_event.is_set():
                    self.root.after(0, lambda: self.log("Scan canceled by user."))
                    break
                scanned += 1
                # update progress
                pct = int(scanned * 100 / total) if total else 0
                self.root.after(0, lambda s=scanned, t=total, p=pct: (self.scan_progress_var.set(p), self.scan_status_label.config(text=f"Scanning dialogs: {s}/{t} ({p}%)")))
                # skip the bot chat (already searched)
                try:
                    if getattr(d.entity, "id", None) == bot.id:
                        continue
                except Exception:
                    pass
                # iterate messages in this dialog
                try:
                    async for m in self.client.iter_messages(d.entity, limit=limit):
                        if self.cancel_scan_event.is_set():
                            break
                        # include if media and is from/via/forwarded by bot
                        via = getattr(m, "via_bot_id", None)
                        sender = getattr(m, "sender_id", None)
                        fwd = getattr(m, "fwd_from", None) or getattr(m, "forward", None)
                        forwarded_from_bot = False
                        try:
                            if fwd and getattr(fwd, "from_id", None):
                                forwarded_from_bot = (getattr(fwd.from_id, "user_id", fwd.from_id) == bot.id) or (fwd.from_id == bot.id)
                        except Exception:
                            forwarded_from_bot = False
                        is_from_bot = (via == bot.id) or (sender == bot.id) or forwarded_from_bot
                        if m and getattr(m, "media", None) and is_from_bot:
                            key = (getattr(d.entity, "id", None), m.id)
                            if key in seen:
                                continue
                            seen.add(key)
                            fi = self.extract_file_info(m)
                            if fi:
                                fi['chat'] = getattr(d, 'name', str(d.entity))
                                results.append(fi)
                except Exception as e:
                    # skip dialogs we cannot access
                    self.root.after(0, lambda e=e, name=getattr(d, 'name', str(d.entity)): self.log(f"Skipping dialog {name}: {e}"))
                    continue

            self.root.after(0, lambda: self.scan_status_label.config(text=f"Scan finished: {len(results)} files found"))

        self.root.after(0, lambda: self.log(f"Scan complete found {len(results)} items."))
        return results

    # -------------------------
    # Extract file info
    # -------------------------
    def extract_file_info(self, message):
        if not message:
            return None
        file_info = {
            'message': message,
            'message_id': message.id,
            'file_name': None,
            'size': None,
            'type': None,
            'date': message.date.strftime("%Y-%m-%d %H:%M") if message.date else "N/A",
            'chat': "(unknown)"
        }
        if getattr(message, "document", None):
            doc = message.document
            filename = None
            for attr in getattr(doc, "attributes", []):
                if isinstance(attr, DocumentAttributeFilename):
                    filename = getattr(attr, "file_name", None)
                    break
            filename = filename or getattr(doc, "file_name", None) or f"document_{message.id}"
            file_info['file_name'] = filename
            file_info['size'] = human_size(getattr(doc, "size", None))
            file_info['type'] = getattr(doc, "mime_type", "document")
            return file_info
        if getattr(message, "video", None):
            vid = message.video
            file_info['file_name'] = getattr(vid, "file_name", f"video_{message.id}")
            file_info['size'] = human_size(getattr(vid, "size", None))
            file_info['type'] = "video"
            return file_info
        if getattr(message, "audio", None):
            aud = message.audio
            file_info['file_name'] = getattr(aud, "title", f"audio_{message.id}")
            file_info['size'] = human_size(getattr(aud, "size", None))
            file_info['type'] = "audio"
            return file_info
        if getattr(message, "photo", None):
            file_info['file_name'] = f"photo_{message.id}.jpg"
            file_info['size'] = "N/A"
            file_info['type'] = "photo"
            return file_info
        # text references
        if message.text and any(ext in message.text.lower() for ext in ['.mkv', '.mp4', '.avi', '.zip', '.rar', '.pdf', '.epub']):
            file_info['file_name'] = message.text[:180].strip()
            file_info['type'] = "text_reference"
            file_info['size'] = "N/A"
            return file_info
        return None

    # -------------------------
    # Results display
    # -------------------------
    def display_results(self, results):
        self.clear_results()
        self.search_results = results
        for idx, fi in enumerate(results, start=1):
            chat = fi.get('chat', "(unknown)")
            self.tree.insert("", "end", values=(idx, chat, fi['message_id'], fi.get('file_name', 'N/A'), fi.get('size', 'N/A'), fi.get('type','N/A'), fi.get('date','N/A')))
        self.log(f"Displayed {len(results)} results.")
        if results:
            self.download_btn.config(state="normal")

    def clear_results(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.search_results = []
        self.download_btn.config(state="disabled")

    def on_item_double_click(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        item = self.tree.item(sel[0])
        values = item['values']
        # show basic details
        idx = int(values[0]) - 1
        fi = self.search_results[idx]
        txt = f"File: {fi.get('file_name')}\nType: {fi.get('type')}\nSize: {fi.get('size')}\nChat: {fi.get('chat')}\nMsgID: {fi.get('message_id')}\nDate: {fi.get('date')}"
        messagebox.showinfo("File details", txt)

    # -------------------------
    # Download with embedded progress
    # -------------------------
    def download_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select an item to download.")
            return
        item = self.tree.item(sel[0])
        idx = int(item['values'][0]) - 1
        fi = self.search_results[idx]
        save_folder = self.save_entry.get().strip() or DOWNLOAD_DIR
        os.makedirs(save_folder, exist_ok=True)
        # update recent downloads
        preview_name = fi.get('file_name') or f"file_{fi['message_id']}"
        self.recent_downloads = self.push_recent(self.recent_downloads, preview_name)
        self.update_recent_lists()
        self.save_config()

        thread = threading.Thread(target=self.download_thread, args=(fi, save_folder), daemon=True)
        thread.start()

    def download_thread(self, file_info, folder):
        try:
            future = asyncio.run_coroutine_threadsafe(self.download_coroutine(file_info, folder), self.loop)
            future.result(timeout=900)
        except Exception as e:
            self.root.after(0, lambda: self.log(f"Download error: {e}"))
            self.root.after(0, lambda: messagebox.showerror("Download error", str(e)))

    async def download_coroutine(self, file_info, folder):
        message = file_info['message']
        fname = file_info.get('file_name') or f"file_{file_info['message_id']}"
        fname = safe_fname(fname)
        path = os.path.join(folder, fname)

        # reset progress
        self.root.after(0, lambda: self.download_progress_var.set(0))
        self.root.after(0, lambda: self.download_status_label.config(text=f"Downloading {fname}..."))

        def progress_cb(downloaded, total):
            try:
                pct = int(downloaded * 100 / total) if total else 0
            except Exception:
                pct = 0
            # push UI update
            self.root.after(0, lambda p=pct, d=downloaded, t=total: self.update_download_progress(p, d, t))

        saved_path = await self.client.download_media(message, file=path, progress_callback=progress_cb)
        self.root.after(0, lambda: self.log(f"Downloaded: {saved_path}"))
        self.root.after(0, lambda: self.download_status_label.config(text=f"Completed: {saved_path}"))
        # push to recent downloads
        self.recent_downloads = self.push_recent(self.recent_downloads, saved_path)
        self.root.after(0, lambda: self.update_recent_lists())
        self.save_config()

    def update_download_progress(self, percent, downloaded, total):
        try:
            self.download_progress_var.set(percent)
            if total:
                self.download_status_label.config(text=f"{percent}% — {human_size(downloaded)} / {human_size(total)}")
            else:
                self.download_status_label.config(text=f"{percent}% — {human_size(downloaded)}")
        except Exception:
            pass

    # -------------------------
    # Recent list actions
    # -------------------------
    def on_recent_bot_selected(self, event):
        sel = event.widget.curselection()
        if not sel:
            return
        val = event.widget.get(sel[0])
        self.bot_entry.delete(0, tk.END)
        self.bot_entry.insert(0, val)

    def on_recent_query_selected(self, event):
        sel = event.widget.curselection()
        if not sel:
            return
        val = event.widget.get(sel[0])
        self.search_entry.delete(0, tk.END)
        self.search_entry.insert(0, val)

    def on_recent_download_open(self, event):
        sel = event.widget.curselection()
        if not sel:
            return
        path = event.widget.get(sel[0])
        messagebox.showinfo("Recent download", f"Path: {path}")

    # -------------------------
    # Export list
    # -------------------------
    def export_list(self):
        if not self.search_results:
            messagebox.showwarning("No results", "No results to export.")
            return
        try:
            fname = "file_list.txt"
            with open(fname, "w", encoding="utf-8") as f:
                f.write("Telegram Bot File List\n")
                f.write("="*80 + "\n\n")
                for i, fi in enumerate(self.search_results, start=1):
                    f.write(f"{i}. {fi.get('file_name')}\n")
                    f.write(f"   Chat: {fi.get('chat')}\n")
                    f.write(f"   MsgID: {fi.get('message_id')}\n")
                    f.write(f"   Size: {fi.get('size')}\n")
                    f.write(f"   Type: {fi.get('type')}\n")
                    f.write(f"   Date: {fi.get('date')}\n\n")
            self.log(f"Exported list to {fname}")
            messagebox.showinfo("Exported", f"Exported to {fname}")
        except Exception as e:
            self.log(f"Export failed: {e}")
            messagebox.showerror("Error", str(e))

# -------------------------
# Run app
# -------------------------
def main():
    root = tk.Tk()
    app = TelegramFileScraperApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
