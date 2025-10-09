import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import asyncio
from telethon import TelegramClient, events
from telethon.tl.types import Message
import threading
import re
from datetime import datetime
import os
import queue

class TelegramFileScraper:
    def __init__(self, root):
        self.root = root
        self.root.title("Telegram Bot File Scraper")
        self.root.geometry("1000x700")
        
        # Telegram client variables
        self.client = None
        self.is_connected = False
        self.current_bot = None
        self.search_results = []
        self.loop = None
        self.code_queue = queue.Queue()  # Queue for code input
        
        # Create downloads folder
        if not os.path.exists('downloads'):
            os.makedirs('downloads')
        
        # Create GUI
        self.create_widgets()
        
    def create_widgets(self):
        # Top Frame - Connection Settings
        top_frame = ttk.LabelFrame(self.root, text="Connection Settings", padding=10)
        top_frame.pack(fill="x", padx=10, pady=5)
        
        # API Credentials
        ttk.Label(top_frame, text="API ID:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.api_id_entry = ttk.Entry(top_frame, width=30)
        self.api_id_entry.grid(row=0, column=1, padx=5, pady=2)
        
        ttk.Label(top_frame, text="API Hash:").grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.api_hash_entry = ttk.Entry(top_frame, width=30)
        self.api_hash_entry.grid(row=1, column=1, padx=5, pady=2)
        
        ttk.Label(top_frame, text="Phone (+94771234567):").grid(row=2, column=0, sticky="w", padx=5, pady=2)
        self.phone_entry = ttk.Entry(top_frame, width=30)
        self.phone_entry.grid(row=2, column=1, padx=5, pady=2)
        
        self.connect_btn = ttk.Button(top_frame, text="Connect", command=self.connect_telegram)
        self.connect_btn.grid(row=3, column=0, columnspan=2, pady=10)
        
        self.status_label = ttk.Label(top_frame, text="Status: Not Connected", foreground="red")
        self.status_label.grid(row=4, column=0, columnspan=2)
        
        # Middle Frame - Bot and Search
        middle_frame = ttk.LabelFrame(self.root, text="Bot Search", padding=10)
        middle_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(middle_frame, text="Bot Username:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.bot_entry = ttk.Entry(middle_frame, width=30)
        self.bot_entry.grid(row=0, column=1, padx=5, pady=2)
        self.bot_entry.insert(0, "@")
        
        ttk.Label(middle_frame, text="Search Query:").grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.search_entry = ttk.Entry(middle_frame, width=30)
        self.search_entry.grid(row=1, column=1, padx=5, pady=2)
        
        ttk.Label(middle_frame, text="Max Messages:").grid(row=2, column=0, sticky="w", padx=5, pady=2)
        self.limit_entry = ttk.Entry(middle_frame, width=30)
        self.limit_entry.insert(0, "100")
        self.limit_entry.grid(row=2, column=1, padx=5, pady=2)
        
        self.search_btn = ttk.Button(middle_frame, text="Search Files", command=self.search_files, state="disabled")
        self.search_btn.grid(row=3, column=0, columnspan=2, pady=10)
        
        # Results Frame
        results_frame = ttk.LabelFrame(self.root, text="Search Results", padding=10)
        results_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Create Treeview for results
        columns = ("ID", "File Name", "Size", "Type", "Date")
        self.tree = ttk.Treeview(results_frame, columns=columns, show="tree headings", height=15)
        
        self.tree.heading("#0", text="Index")
        self.tree.heading("ID", text="Message ID")
        self.tree.heading("File Name", text="File Name")
        self.tree.heading("Size", text="Size")
        self.tree.heading("Type", text="Type")
        self.tree.heading("Date", text="Date")
        
        self.tree.column("#0", width=60)
        self.tree.column("ID", width=80)
        self.tree.column("File Name", width=400)
        self.tree.column("Size", width=100)
        self.tree.column("Type", width=100)
        self.tree.column("Date", width=150)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(results_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Bind double-click event
        self.tree.bind("<Double-1>", self.on_item_double_click)
        
        # Bottom Frame - Actions and Log
        bottom_frame = ttk.Frame(self.root, padding=10)
        bottom_frame.pack(fill="x", padx=10, pady=5)
        
        self.download_btn = ttk.Button(bottom_frame, text="Download Selected", command=self.download_selected, state="disabled")
        self.download_btn.pack(side="left", padx=5)
        
        self.clear_btn = ttk.Button(bottom_frame, text="Clear Results", command=self.clear_results)
        self.clear_btn.pack(side="left", padx=5)
        
        self.export_btn = ttk.Button(bottom_frame, text="Export List", command=self.export_list)
        self.export_btn.pack(side="left", padx=5)
        
        # Log Frame
        log_frame = ttk.LabelFrame(self.root, text="Log", padding=5)
        log_frame.pack(fill="x", padx=10, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=6, wrap=tk.WORD)
        self.log_text.pack(fill="both", expand=True)
        
    def log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        
    def connect_telegram(self):
        api_id = self.api_id_entry.get().strip()
        api_hash = self.api_hash_entry.get().strip()
        phone = self.phone_entry.get().strip()
        
        if not api_id or not api_hash or not phone:
            messagebox.showerror("Error", "Please fill in all connection fields")
            return
        
        try:
            api_id = int(api_id)
        except ValueError:
            messagebox.showerror("Error", "API ID must be a number")
            return
        
        self.log("Connecting to Telegram...")
        self.connect_btn.config(state="disabled")
        
        thread = threading.Thread(target=self.connect_async, args=(api_id, api_hash, phone))
        thread.daemon = True
        thread.start()
        
    def connect_async(self, api_id, api_hash, phone):
        try:
            # Create a new event loop for this thread
            self.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.loop)
            
            self.client = TelegramClient('session_' + phone.replace('+', ''), api_id, api_hash, loop=self.loop)
            
            # Run the connection
            self.loop.run_until_complete(self.start_client(phone))
            
            self.is_connected = True
            self.root.after(0, self.on_connected)
            self.root.after(0, lambda: self.log("Successfully connected to Telegram!"))
            
            # Keep the loop running
            self.loop.run_forever()
            
        except Exception as e:
            self.root.after(0, lambda: self.log(f"Connection error: {str(e)}"))
            self.root.after(0, lambda: messagebox.showerror("Error", f"Failed to connect: {str(e)}"))
            self.root.after(0, lambda: self.connect_btn.config(state="normal"))
    
    async def start_client(self, phone):
        """Start the Telegram client with proper async code callback"""
        await self.client.connect()
        
        if not await self.client.is_user_authorized():
            await self.client.send_code_request(phone)
            self.root.after(0, lambda: self.log("Code sent to your Telegram app"))
            
            # Get code from user via GUI
            code = await self.loop.run_in_executor(None, self.prompt_code)
            
            if not code:
                raise Exception("No code provided")
            
            try:
                await self.client.sign_in(phone, code)
            except Exception as e:
                # Handle two-step verification if needed
                if 'password' in str(e).lower():
                    password = await self.loop.run_in_executor(None, self.prompt_password)
                    await self.client.sign_in(password=password)
                else:
                    raise
    
    def prompt_code(self):
        """Prompt user for verification code using custom dialog"""
        # Request code input on main thread
        self.root.after(0, self.show_code_dialog)
        
        # Wait for code from queue
        try:
            code = self.code_queue.get(timeout=120)  # 2 minute timeout
            return code
        except queue.Empty:
            return None
    
    def show_code_dialog(self):
        """Show custom dialog for code input"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Verification Code")
        dialog.geometry("300x150")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (300 // 2)
        y = (dialog.winfo_screenheight() // 2) - (150 // 2)
        dialog.geometry(f'300x150+{x}+{y}')
        
        ttk.Label(dialog, text="Enter the verification code\nreceived on Telegram:", 
                 justify="center").pack(pady=20)
        
        code_entry = ttk.Entry(dialog, width=20, font=('Arial', 12))
        code_entry.pack(pady=10)
        code_entry.focus()
        
        def submit_code():
            code = code_entry.get().strip()
            if code:
                self.code_queue.put(code)
                dialog.destroy()
        
        def on_enter(event):
            submit_code()
        
        code_entry.bind('<Return>', on_enter)
        
        submit_btn = ttk.Button(dialog, text="Submit", command=submit_code)
        submit_btn.pack(pady=10)
        
        dialog.protocol("WM_DELETE_WINDOW", lambda: self.code_queue.put(None) or dialog.destroy())
    
    def prompt_password(self):
        """Prompt for two-step verification password"""
        self.root.after(0, self.show_password_dialog)
        
        try:
            password = self.code_queue.get(timeout=120)
            return password
        except queue.Empty:
            return None
    
    def show_password_dialog(self):
        """Show dialog for 2FA password"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Two-Step Verification")
        dialog.geometry("300x150")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (300 // 2)
        y = (dialog.winfo_screenheight() // 2) - (150 // 2)
        dialog.geometry(f'300x150+{x}+{y}')
        
        ttk.Label(dialog, text="Enter your 2FA password:", 
                 justify="center").pack(pady=20)
        
        pwd_entry = ttk.Entry(dialog, width=20, font=('Arial', 12), show="*")
        pwd_entry.pack(pady=10)
        pwd_entry.focus()
        
        def submit_pwd():
            pwd = pwd_entry.get().strip()
            if pwd:
                self.code_queue.put(pwd)
                dialog.destroy()
        
        def on_enter(event):
            submit_pwd()
        
        pwd_entry.bind('<Return>', on_enter)
        
        submit_btn = ttk.Button(dialog, text="Submit", command=submit_pwd)
        submit_btn.pack(pady=10)
        
        dialog.protocol("WM_DELETE_WINDOW", lambda: self.code_queue.put(None) or dialog.destroy())
        
    def on_connected(self):
        self.status_label.config(text="Status: Connected", foreground="green")
        self.search_btn.config(state="normal")
        self.download_btn.config(state="normal")
        
    def search_files(self):
        bot_username = self.bot_entry.get().strip()
        query = self.search_entry.get().strip()
        
        if not bot_username or not query:
            messagebox.showerror("Error", "Please enter bot username and search query")
            return
        
        if not bot_username.startswith("@"):
            bot_username = "@" + bot_username
        
        try:
            limit = int(self.limit_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Max messages must be a number")
            return
        
        self.log(f"Searching in {bot_username} for '{query}'...")
        self.search_btn.config(state="disabled")
        
        thread = threading.Thread(target=self.search_async, args=(bot_username, query, limit))
        thread.daemon = True
        thread.start()
        
    def search_async(self, bot_username, query, limit):
        try:
            # Schedule the coroutine in the client's event loop
            future = asyncio.run_coroutine_threadsafe(
                self.fetch_messages(bot_username, query, limit),
                self.loop
            )
            results = future.result(timeout=30)
            self.root.after(0, lambda: self.display_results(results))
        except Exception as e:
            self.root.after(0, lambda: self.log(f"Search error: {str(e)}"))
            self.root.after(0, lambda: messagebox.showerror("Error", f"Search failed: {str(e)}"))
        finally:
            self.root.after(0, lambda: self.search_btn.config(state="normal"))
        
    async def fetch_messages(self, bot_username, query, limit):
        results = []
        
        try:
            # Get the bot entity
            bot = await self.client.get_entity(bot_username)
            self.current_bot = bot
            
            # Send search query to bot
            await self.client.send_message(bot, query)
            self.root.after(0, lambda: self.log(f"Sent query to {bot_username}, waiting for response..."))
            
            # Wait a bit for bot to respond
            await asyncio.sleep(3)
            
            # Fetch messages from the bot
            async for message in self.client.iter_messages(bot, limit=limit):
                file_info = self.extract_file_info(message)
                if file_info:
                    results.append(file_info)
                    
            self.root.after(0, lambda: self.log(f"Found {len(results)} files"))
            
        except Exception as e:
            self.root.after(0, lambda: self.log(f"Error fetching messages: {str(e)}"))
            raise
        
        return results
    
    def extract_file_info(self, message):
        if not message:
            return None
        
        file_info = {
            'message_id': message.id,
            'message': message,
            'file_name': None,
            'size': None,
            'type': None,
            'date': message.date.strftime("%Y-%m-%d %H:%M") if message.date else "N/A"
        }
        
        # Check for document/file
        if message.document:
            file_info['file_name'] = getattr(message.document.attributes[0], 'file_name', 'Unknown') if message.document.attributes else 'Unknown'
            file_info['size'] = self.format_size(message.document.size)
            file_info['type'] = message.document.mime_type or "document"
            return file_info
        
        # Check for video
        if message.video:
            file_info['file_name'] = f"Video_{message.id}"
            file_info['size'] = self.format_size(message.video.size) if hasattr(message.video, 'size') else "N/A"
            file_info['type'] = "video"
            return file_info
        
        # Check for audio
        if message.audio:
            file_info['file_name'] = getattr(message.audio, 'title', f"Audio_{message.id}")
            file_info['size'] = self.format_size(message.audio.size) if hasattr(message.audio, 'size') else "N/A"
            file_info['type'] = "audio"
            return file_info
        
        # Check message text for file references
        if message.text and any(ext in message.text.lower() for ext in ['.mkv', '.mp4', '.avi', '.zip', '.rar', '.pdf']):
            file_info['file_name'] = message.text[:100]
            file_info['type'] = "text_reference"
            return file_info
        
        return None
    
    def format_size(self, size):
        if not size:
            return "N/A"
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024:
                return f"{size:.2f} {unit}"
            size /= 1024
        return f"{size:.2f} TB"
    
    def display_results(self, results):
        self.clear_results()
        self.search_results = results
        
        for idx, file_info in enumerate(results, 1):
            self.tree.insert("", "end", text=str(idx), values=(
                file_info['message_id'],
                file_info['file_name'] or "N/A",
                file_info['size'] or "N/A",
                file_info['type'] or "N/A",
                file_info['date']
            ))
        
        self.log(f"Displayed {len(results)} results")
    
    def clear_results(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.search_results = []
    
    def on_item_double_click(self, event):
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            values = item['values']
            self.log(f"Selected: {values[1]}")
    
    def download_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a file to download")
            return
        
        item = self.tree.item(selected[0])
        idx = int(item['text']) - 1
        
        if 0 <= idx < len(self.search_results):
            file_info = self.search_results[idx]
            self.log(f"Starting download: {file_info['file_name']}")
            
            thread = threading.Thread(target=self.download_async, args=(file_info,))
            thread.daemon = True
            thread.start()
    
    def download_async(self, file_info):
        try:
            future = asyncio.run_coroutine_threadsafe(
                self.download_file(file_info),
                self.loop
            )
            future.result(timeout=300)  # 5 minute timeout
        except Exception as e:
            self.root.after(0, lambda: self.log(f"Download error: {str(e)}"))
            self.root.after(0, lambda: messagebox.showerror("Error", f"Download failed: {str(e)}"))
    
    async def download_file(self, file_info):
        try:
            message = file_info['message']
            file_name = file_info['file_name'] or f"file_{file_info['message_id']}"
            
            # Clean filename
            file_name = re.sub(r'[<>:"/\\|?*]', '_', file_name)
            
            self.root.after(0, lambda: self.log(f"Downloading {file_name}..."))
            
            path = await self.client.download_media(message, file=f"downloads/{file_name}")
            
            self.root.after(0, lambda: self.log(f"Downloaded to: {path}"))
            self.root.after(0, lambda: messagebox.showinfo("Success", f"File downloaded to: {path}"))
        except Exception as e:
            raise
    
    def export_list(self):
        if not self.search_results:
            messagebox.showwarning("Warning", "No results to export")
            return
        
        try:
            with open("file_list.txt", "w", encoding="utf-8") as f:
                f.write("Telegram Bot File List\n")
                f.write("=" * 80 + "\n\n")
                
                for idx, file_info in enumerate(self.search_results, 1):
                    f.write(f"{idx}. {file_info['file_name']}\n")
                    f.write(f"   Message ID: {file_info['message_id']}\n")
                    f.write(f"   Size: {file_info['size']}\n")
                    f.write(f"   Type: {file_info['type']}\n")
                    f.write(f"   Date: {file_info['date']}\n\n")
            
            self.log("List exported to file_list.txt")
            messagebox.showinfo("Success", "File list exported to file_list.txt")
        except Exception as e:
            messagebox.showerror("Error", f"Export failed: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = TelegramFileScraper(root)
    root.mainloop()