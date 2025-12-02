import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import json
import os
from datetime import datetime
import threading
from instagram_api import InstagramAPI
from PIL import Image, ImageTk

class InstagramUploader:
    def __init__(self, root):
        self.root = root
        self.root.title("Instagram Uploader")
        self.root.geometry("1400x800")
        self.root.minsize(1200, 600)
        
        # Load config
        self.config_file = "config.json"
        self.load_config()
        
        # Initialize Instagram API
        self.instagram_api = InstagramAPI(self.config)
        
        # Dark/Light mode colors
        self.themes = {
            "dark": {
                "bg": "#1e1e1e",
                "fg": "#ffffff",
                "secondary_bg": "#2d2d2d",
                "accent": "#E1306C",
                "button_bg": "#E1306C",
                "button_fg": "#ffffff",
                "entry_bg": "#3c3c3c",
                "entry_fg": "#ffffff"
            },
            "light": {
                "bg": "#f0f0f0",
                "fg": "#000000",
                "secondary_bg": "#ffffff",
                "accent": "#E1306C",
                "button_bg": "#E1306C",
                "button_fg": "#ffffff",
                "entry_bg": "#ffffff",
                "entry_fg": "#000000"
            }
        }
        
        self.current_theme = self.config.get("theme", "dark")
        self.create_ui()
        self.apply_theme()
        
    def load_config(self):
        """Load configuration from file"""
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as f:
                self.config = json.load(f)
        else:
            self.config = {
                "accounts": [],
                "theme": "dark",
                "upload_history": []
            }
            self.save_config()
    
    def save_config(self):
        """Save configuration to file"""
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=4)
    
    def create_ui(self):
        """Create the user interface"""
        # Header
        self.header_frame = tk.Frame(self.root)
        self.header_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.title_label = tk.Label(
            self.header_frame,
            text="📸 Instagram Uploader",
            font=("Segoe UI", 18, "bold")
        )
        self.title_label.pack(side=tk.LEFT)
        
        self.theme_btn = tk.Button(
            self.header_frame,
            text="☀️" if self.current_theme == "dark" else "🌙",
            font=("Segoe UI", 12),
            command=self.toggle_theme,
            relief=tk.FLAT,
            cursor="hand2"
        )
        self.theme_btn.pack(side=tk.RIGHT, padx=5)
        
        # Main content area - two column layout
        self.content_frame = tk.Frame(self.root)
        self.content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Left panel with scrollbar
        self.main_canvas = tk.Canvas(self.content_frame, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.content_frame, orient="vertical", command=self.main_canvas.yview)
        self.scrollable_frame = tk.Frame(self.main_canvas)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.main_canvas.configure(scrollregion=self.main_canvas.bbox("all"))
        )
        
        self.main_canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.main_canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.main_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.LEFT, fill=tk.Y)
        
        # Right panel - Preview
        preview_container = tk.Frame(self.content_frame, width=500)
        preview_container.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        preview_canvas = tk.Canvas(preview_container, highlightthickness=0)
        preview_scrollbar = ttk.Scrollbar(preview_container, orient="vertical", command=preview_canvas.yview)
        self.preview_frame = tk.Frame(preview_canvas)
        
        self.preview_frame.bind(
            "<Configure>",
            lambda e: preview_canvas.configure(scrollregion=preview_canvas.bbox("all"))
        )
        
        preview_canvas.create_window((0, 0), window=self.preview_frame, anchor="nw")
        preview_canvas.configure(yscrollcommand=preview_scrollbar.set)
        
        preview_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        preview_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # API Configuration Section
        self.create_api_section()
        
        # Video/Image Upload Section
        self.create_upload_section()
        
        # Upload History Section
        self.create_history_section()
        
        # Preview Section
        self.create_preview_section()
        
        # Status bar
        self.status_frame = tk.Frame(self.root)
        self.status_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        self.status_label = tk.Label(
            self.status_frame,
            text="Ready",
            font=("Segoe UI", 9),
            anchor=tk.W
        )
        self.status_label.pack(fill=tk.X)
        
        # Mouse wheel scrolling
        self.main_canvas.bind_all("<MouseWheel>", self._on_mousewheel)
    
    def _on_mousewheel(self, event):
        self.main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def create_api_section(self):
        """Create API configuration section"""
        api_frame = tk.LabelFrame(
            self.scrollable_frame,
            text="👥 Account Management",
            font=("Segoe UI", 11, "bold"),
            padx=15,
            pady=15
        )
        api_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Accounts list
        tk.Label(api_frame, text="Saved Accounts:", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=(0, 5))
        
        accounts_list_frame = tk.Frame(api_frame)
        accounts_list_frame.grid(row=1, column=0, columnspan=2, sticky=tk.EW, pady=5)
        
        accounts_scroll = ttk.Scrollbar(accounts_list_frame)
        accounts_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.accounts_listbox = tk.Listbox(
            accounts_list_frame,
            font=("Segoe UI", 10),
            height=4,
            yscrollcommand=accounts_scroll.set,
            selectmode=tk.EXTENDED
        )
        self.accounts_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        accounts_scroll.config(command=self.accounts_listbox.yview)
        
        # Load accounts
        self.refresh_accounts_list()
        
        # Add new account section
        tk.Label(api_frame, text="Add New Account:", font=("Segoe UI", 10, "bold")).grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=(15, 5))
        
        # Username
        tk.Label(api_frame, text="Username:", font=("Segoe UI", 10)).grid(row=3, column=0, sticky=tk.W, pady=5)
        self.username_entry = tk.Entry(api_frame, font=("Segoe UI", 10), width=50)
        self.username_entry.grid(row=3, column=1, sticky=tk.EW, pady=5, padx=5)
        
        # Password
        tk.Label(api_frame, text="Password:", font=("Segoe UI", 10)).grid(row=4, column=0, sticky=tk.W, pady=5)
        
        password_frame = tk.Frame(api_frame)
        password_frame.grid(row=4, column=1, sticky=tk.EW, pady=5, padx=5)
        
        self.password_entry = tk.Entry(password_frame, font=("Segoe UI", 10), show="*")
        self.password_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        self.show_password_btn = tk.Button(
            password_frame,
            text="👁",
            font=("Segoe UI", 10),
            command=self.toggle_password,
            cursor="hand2",
            width=3
        )
        self.show_password_btn.pack(side=tk.RIGHT)
        
        # Buttons frame
        btn_frame = tk.Frame(api_frame)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=10)
        
        self.add_account_btn = tk.Button(
            btn_frame,
            text="➕ Add Account",
            font=("Segoe UI", 10),
            command=self.add_account,
            cursor="hand2"
        )
        self.add_account_btn.pack(side=tk.LEFT, padx=5)
        
        self.remove_account_btn = tk.Button(
            btn_frame,
            text="➖ Remove Selected",
            font=("Segoe UI", 10),
            command=self.remove_account,
            cursor="hand2"
        )
        self.remove_account_btn.pack(side=tk.LEFT, padx=5)
        
        self.test_btn = tk.Button(
            btn_frame,
            text="✅ Test Selected",
            font=("Segoe UI", 10),
            command=self.test_connection,
            cursor="hand2"
        )
        self.test_btn.pack(side=tk.LEFT, padx=5)
        
        # Status
        self.auth_status_label = tk.Label(
            api_frame,
            text="Select accounts to upload to",
            font=("Segoe UI", 10)
        )
        self.auth_status_label.grid(row=6, column=0, columnspan=2, pady=5)
        
        api_frame.columnconfigure(1, weight=1)
    
    def create_upload_section(self):
        """Create video/image upload section"""
        upload_frame = tk.LabelFrame(
            self.scrollable_frame,
            text="📤 Upload Content",
            font=("Segoe UI", 11, "bold"),
            padx=15,
            pady=15
        )
        upload_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Media file
        tk.Label(upload_frame, text="Media File:", font=("Segoe UI", 10)).grid(row=0, column=0, sticky=tk.W, pady=5)
        
        file_frame = tk.Frame(upload_frame)
        file_frame.grid(row=0, column=1, sticky=tk.EW, pady=5)
        
        self.media_path_entry = tk.Entry(file_frame, font=("Segoe UI", 10))
        self.media_path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        self.browse_btn = tk.Button(
            file_frame,
            text="Browse",
            font=("Segoe UI", 10),
            command=self.browse_media,
            cursor="hand2"
        )
        self.browse_btn.pack(side=tk.RIGHT)
        
        tk.Label(upload_frame, text="(Images: JPG, PNG | Videos: MP4, MOV)", font=("Segoe UI", 8), fg="gray").grid(row=1, column=1, sticky=tk.W)
        
        # Caption
        tk.Label(upload_frame, text="Caption:", font=("Segoe UI", 10)).grid(row=2, column=0, sticky=tk.NW, pady=5)
        self.caption_text = tk.Text(upload_frame, font=("Segoe UI", 10), height=5, width=50)
        self.caption_text.grid(row=2, column=1, sticky=tk.EW, pady=5)
        
        # Upload button
        self.upload_btn = tk.Button(
            upload_frame,
            text="🚀 UPLOAD TO INSTAGRAM",
            font=("Segoe UI", 12, "bold"),
            command=self.upload_media,
            cursor="hand2",
            pady=10
        )
        self.upload_btn.grid(row=3, column=0, columnspan=2, pady=15, sticky=tk.EW)
        
        # Progress
        self.progress_label = tk.Label(upload_frame, text="", font=("Segoe UI", 10))
        self.progress_label.grid(row=4, column=0, columnspan=2, pady=5)
        
        upload_frame.columnconfigure(1, weight=1)
    
    def create_history_section(self):
        """Create upload history section"""
        history_frame = tk.LabelFrame(
            self.scrollable_frame,
            text="📊 Upload History",
            font=("Segoe UI", 11, "bold"),
            padx=15,
            pady=15
        )
        history_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Scrollable text widget
        text_scroll = ttk.Scrollbar(history_frame)
        text_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.history_text = tk.Text(
            history_frame,
            font=("Consolas", 9),
            height=10,
            yscrollcommand=text_scroll.set,
            wrap=tk.WORD
        )
        self.history_text.pack(fill=tk.BOTH, expand=True)
        text_scroll.config(command=self.history_text.yview)
        
        # Load history
        self.refresh_history()
    
    def create_preview_section(self):
        """Create media preview section"""
        preview_label = tk.Label(
            self.preview_frame,
            text="📱 Media Preview",
            font=("Segoe UI", 16, "bold")
        )
        preview_label.pack(pady=(0, 10))
        
        # Media preview frame
        self.media_preview_frame = tk.LabelFrame(
            self.preview_frame,
            text="Preview",
            font=("Segoe UI", 11, "bold"),
            padx=5,
            pady=5
        )
        self.media_preview_frame.pack(fill=tk.X, pady=5)
        
        # Preview display
        self.preview_canvas = tk.Canvas(
            self.media_preview_frame,
            bg="#000000",
            highlightthickness=0,
            height=400
        )
        self.preview_canvas.pack(fill=tk.X)
        
        # Media info frame
        self.media_info_frame = tk.LabelFrame(
            self.preview_frame,
            text="Media Information",
            font=("Segoe UI", 11, "bold"),
            padx=15,
            pady=15
        )
        self.media_info_frame.pack(fill=tk.X, pady=5)
        
        self.info_text = tk.Text(
            self.media_info_frame,
            font=("Consolas", 9),
            height=6,
            wrap=tk.WORD,
            relief=tk.FLAT
        )
        self.info_text.pack(fill=tk.X)
        self.info_text.insert(tk.END, "No media selected")
        self.info_text.config(state=tk.DISABLED)
        
        # Upload preview frame
        self.upload_preview_frame = tk.LabelFrame(
            self.preview_frame,
            text="Upload Preview",
            font=("Segoe UI", 11, "bold"),
            padx=15,
            pady=15
        )
        self.upload_preview_frame.pack(fill=tk.X, pady=5)
        
        self.preview_text = tk.Text(
            self.upload_preview_frame,
            font=("Segoe UI", 9),
            height=10,
            wrap=tk.WORD,
            relief=tk.FLAT
        )
        self.preview_text.pack(fill=tk.X)
        
        self.preview_text.insert(tk.END, "Select media and add caption to see upload preview")
        self.preview_text.config(state=tk.DISABLED)
        
        # Bind events to update preview
        self.root.after(100, self.bind_preview_updates)
    
    def bind_preview_updates(self):
        """Bind events to update preview"""
        self.caption_text.bind("<KeyRelease>", lambda e: self.update_preview())
    
    def update_preview(self, *args):
        """Update upload preview"""
        try:
            media_path = self.media_path_entry.get().strip()
            caption = self.caption_text.get(1.0, tk.END).strip()
            
            self.preview_text.config(state=tk.NORMAL)
            self.preview_text.delete(1.0, tk.END)
            
            if not media_path:
                self.preview_text.insert(tk.END, "Select media and add caption to see upload preview")
                self.preview_text.config(state=tk.DISABLED)
                return
            
            # Show preview
            self.preview_text.insert(tk.END, "═" * 40 + "\n", "header")
            self.preview_text.insert(tk.END, "INSTAGRAM UPLOAD PREVIEW\n", "header")
            self.preview_text.insert(tk.END, "═" * 40 + "\n\n", "header")
            
            self.preview_text.insert(tk.END, "📝 Caption:\n", "bold")
            self.preview_text.insert(tk.END, f"{caption if caption else '[No caption]'}\n\n")
            
            self.preview_text.insert(tk.END, "─" * 40 + "\n\n")
            
            # Validation
            self.preview_text.insert(tk.END, "✅ Validation:\n", "bold")
            
            if not os.path.exists(media_path):
                self.preview_text.insert(tk.END, "⚠️ Media file not found\n", "warning")
            else:
                self.preview_text.insert(tk.END, "✓ Media file exists\n")
            
            selected = self.accounts_listbox.curselection()
            if not selected:
                self.preview_text.insert(tk.END, "⚠️ No accounts selected\n", "warning")
            else:
                self.preview_text.insert(tk.END, f"✓ {len(selected)} account(s) selected\n")
            
            # Configure tags
            self.preview_text.tag_config("header", font=("Segoe UI", 11, "bold"))
            self.preview_text.tag_config("bold", font=("Segoe UI", 10, "bold"))
            self.preview_text.tag_config("warning", foreground="orange")
            
            self.preview_text.config(state=tk.DISABLED)
            
        except Exception as e:
            pass
    
    def refresh_history(self):
        """Refresh upload history display"""
        self.history_text.delete(1.0, tk.END)
        history = self.config.get("upload_history", [])
        
        if not history:
            self.history_text.insert(tk.END, "No uploads yet.\n")
        else:
            for item in reversed(history[-10:]):  # Show last 10
                self.history_text.insert(tk.END, f"[{item['timestamp']}]\n")
                if 'account' in item:
                    self.history_text.insert(tk.END, f"Account: @{item['account']}\n")
                self.history_text.insert(tk.END, f"Caption: {item.get('caption', 'N/A')[:50]}...\n")
                self.history_text.insert(tk.END, f"Status: {item['status']}\n")
                self.history_text.insert(tk.END, "-" * 50 + "\n\n")
    
    def toggle_theme(self):
        """Toggle between dark and light mode"""
        self.current_theme = "light" if self.current_theme == "dark" else "dark"
        self.config["theme"] = self.current_theme
        self.save_config()
        self.theme_btn.config(text="☀️" if self.current_theme == "dark" else "🌙")
        self.apply_theme()
    
    def apply_theme(self):
        """Apply the current theme to all widgets"""
        theme = self.themes[self.current_theme]
        
        # Root
        self.root.config(bg=theme["bg"])
        
        # Header
        self.header_frame.config(bg=theme["bg"])
        self.title_label.config(bg=theme["bg"], fg=theme["fg"])
        self.theme_btn.config(bg=theme["button_bg"], fg=theme["button_fg"])
        
        # Canvas and scrollable frame
        self.content_frame.config(bg=theme["bg"])
        self.main_canvas.config(bg=theme["bg"])
        self.scrollable_frame.config(bg=theme["bg"])
        
        # Status
        self.status_frame.config(bg=theme["bg"])
        self.status_label.config(bg=theme["bg"], fg=theme["fg"])
        
        # Update all frames and widgets
        for widget in self.scrollable_frame.winfo_children():
            self.apply_theme_to_widget(widget, theme)
        
        # Update preview frame and its children
        self.preview_frame.config(bg=theme["bg"])
        for widget in self.preview_frame.winfo_children():
            self.apply_theme_to_widget(widget, theme)
    
    def apply_theme_to_widget(self, widget, theme):
        """Recursively apply theme to a widget and its children"""
        widget_type = widget.winfo_class()
        
        try:
            if widget_type in ["Frame", "Labelframe"]:
                widget.config(bg=theme["secondary_bg"])
                if widget_type == "Labelframe":
                    widget.config(fg=theme["fg"])
            elif widget_type == "Label":
                widget.config(bg=theme["secondary_bg"], fg=theme["fg"])
            elif widget_type == "Button":
                widget.config(bg=theme["button_bg"], fg=theme["button_fg"])
            elif widget_type in ["Entry", "Text"]:
                widget.config(bg=theme["entry_bg"], fg=theme["entry_fg"], insertbackground=theme["fg"])
            elif widget_type == "Canvas":
                if widget != self.preview_canvas:
                    widget.config(bg=theme["bg"])
        except:
            pass
        
        # Recursively apply to children
        for child in widget.winfo_children():
            self.apply_theme_to_widget(child, theme)
    
    def refresh_accounts_list(self):
        """Refresh the accounts listbox"""
        self.accounts_listbox.delete(0, tk.END)
        accounts = self.config.get("accounts", [])
        for account in accounts:
            self.accounts_listbox.insert(tk.END, f"@{account['username']}")
    
    def add_account(self):
        """Add new account"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password!")
            return
        
        # Check if account already exists
        accounts = self.config.get("accounts", [])
        for account in accounts:
            if account['username'] == username:
                messagebox.showerror("Error", f"Account @{username} already exists!")
                return
        
        # Add account
        accounts.append({
            "username": username,
            "password": password
        })
        self.config["accounts"] = accounts
        self.save_config()
        
        # Clear entries
        self.username_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        
        # Refresh list
        self.refresh_accounts_list()
        self.update_status(f"Account @{username} added!")
        messagebox.showinfo("Success", f"Account @{username} added successfully!")
    
    def remove_account(self):
        """Remove selected account(s)"""
        selected = self.accounts_listbox.curselection()
        if not selected:
            messagebox.showerror("Error", "Please select account(s) to remove!")
            return
        
        accounts = self.config.get("accounts", [])
        
        # Remove in reverse order to avoid index issues
        for index in reversed(selected):
            username = accounts[index]['username']
            accounts.pop(index)
            self.update_status(f"Removed @{username}")
        
        self.config["accounts"] = accounts
        self.save_config()
        
        # Refresh list
        self.refresh_accounts_list()
        messagebox.showinfo("Success", f"Removed {len(selected)} account(s)!")
    
    def test_connection(self):
        """Test Instagram connection for selected account(s)"""
        selected = self.accounts_listbox.curselection()
        if not selected:
            messagebox.showerror("Error", "Please select account(s) to test!")
            return
        
        self.update_status("Testing connection...")
        threading.Thread(target=self._test_connection_thread, args=(selected,), daemon=True).start()
    
    def _test_connection_thread(self, selected_indices):
        """Background thread for testing connection"""
        try:
            accounts = self.config.get("accounts", [])
            results = []
            
            for index in selected_indices:
                account = accounts[index]
                temp_config = {"instagram_username": account['username'], "instagram_password": account['password']}
                temp_api = InstagramAPI(temp_config)
                
                result = temp_api.test_connection()
                if result:
                    results.append(f"✅ @{result}")
                else:
                    results.append(f"❌ @{account['username']} - Failed")
            
            result_text = "\n".join(results)
            self.root.after(0, lambda: self.auth_status_label.config(text=f"{len([r for r in results if '✅' in r])}/{len(results)} accounts working"))
            self.root.after(0, lambda: self.update_status("Connection test completed"))
            self.root.after(0, lambda: messagebox.showinfo("Connection Test Results", result_text))
            
        except Exception as e:
            self.root.after(0, lambda: self.update_status(f"Error: {str(e)}"))
            self.root.after(0, lambda: messagebox.showerror("Error", f"Connection error: {str(e)}"))
    
    def browse_media(self):
        """Browse for media file"""
        filename = filedialog.askopenfilename(
            title="Select Media",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png"),
                ("Video files", "*.mp4 *.mov"),
                ("All files", "*.*")
            ]
        )
        if filename:
            self.media_path_entry.delete(0, tk.END)
            self.media_path_entry.insert(0, filename)
            self.show_media_preview(filename)
            self.update_preview()
    
    def show_media_preview(self, media_path):
        """Show media preview"""
        try:
            # Get file info
            file_size = os.path.getsize(media_path)
            file_size_mb = file_size / (1024 * 1024)
            file_name = os.path.basename(media_path)
            file_ext = os.path.splitext(file_name)[1]
            
            # Update info
            self.info_text.config(state=tk.NORMAL)
            self.info_text.delete(1.0, tk.END)
            self.info_text.insert(tk.END, f"📁 {file_name}\n\n")
            self.info_text.insert(tk.END, f"📦 Size: {file_size_mb:.2f} MB\n")
            self.info_text.insert(tk.END, f"🎬 Format: {file_ext.upper()}\n")
            self.info_text.config(state=tk.DISABLED)
            
            # Show image preview
            ext = file_ext.lower()
            if ext in ['.jpg', '.jpeg', '.png']:
                img = Image.open(media_path)
                
                # Resize to fit preview
                canvas_width = 450
                img_width, img_height = img.size
                aspect_ratio = img_width / img_height
                new_width = canvas_width
                new_height = int(canvas_width / aspect_ratio)
                
                img_resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img_resized)
                
                self.preview_canvas.config(height=new_height)
                self.preview_canvas.delete("all")
                self.preview_canvas.create_image(0, 0, anchor=tk.NW, image=photo)
                self.preview_canvas.image = photo
            else:
                # Video - just show placeholder
                self.preview_canvas.delete("all")
                self.preview_canvas.create_text(
                    225, 200,
                    text="🎥 Video Selected\n\n(Preview not available)",
                    fill="white",
                    font=("Segoe UI", 14),
                    justify=tk.CENTER
                )
                
        except Exception as e:
            print(f"Preview error: {str(e)}")
    
    def upload_media(self):
        """Upload media to Instagram"""
        media_path = self.media_path_entry.get().strip()
        caption = self.caption_text.get(1.0, tk.END).strip()
        
        if not media_path or not os.path.exists(media_path):
            messagebox.showerror("Error", "Please select a valid media file!")
            return
        
        # Get selected accounts
        selected = self.accounts_listbox.curselection()
        if not selected:
            messagebox.showerror("Error", "Please select account(s) to upload to!")
            return
        
        accounts = self.config.get("accounts", [])
        selected_accounts = [accounts[i] for i in selected]
        
        # Confirm multi-upload
        if len(selected_accounts) > 1:
            response = messagebox.askyesno(
                "Upload to Multiple Accounts",
                f"Upload to {len(selected_accounts)} accounts?\n\n" + "\n".join([f"@{acc['username']}" for acc in selected_accounts])
            )
            if not response:
                return
        
        self.upload_btn.config(state=tk.DISABLED)
        self.update_status("Starting upload...")
        self.progress_label.config(text="Uploading...")
        
        threading.Thread(
            target=self._upload_thread,
            args=(media_path, caption, selected_accounts),
            daemon=True
        ).start()
    
    def _upload_thread(self, media_path, caption, accounts):
        """Background thread for uploading to multiple accounts"""
        results = []
        
        for account in accounts:
            try:
                temp_config = {
                    "instagram_username": account['username'],
                    "instagram_password": account['password']
                }
                temp_api = InstagramAPI(temp_config)
                
                self.root.after(0, lambda u=account['username']: self.progress_label.config(text=f"Uploading to @{u}..."))
                
                result = temp_api.upload_media(media_path, caption)
                
                if result:
                    results.append(f"✅ @{account['username']}")
                    
                    # Save to history
                    history_item = {
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "account": account['username'],
                        "caption": caption,
                        "status": "Success"
                    }
                    self.config["upload_history"].append(history_item)
                else:
                    results.append(f"❌ @{account['username']} - Failed")
                    
                    # Save failed to history
                    history_item = {
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "account": account['username'],
                        "caption": caption,
                        "status": "Failed"
                    }
                    self.config["upload_history"].append(history_item)
                    
            except Exception as e:
                results.append(f"❌ @{account['username']} - {str(e)}")
                
                # Save error to history
                history_item = {
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "account": account['username'],
                    "caption": caption,
                    "status": f"Error: {str(e)}"
                }
                self.config["upload_history"].append(history_item)
        
        # Save config
        self.save_config()
        
        # Show results
        success_count = len([r for r in results if '✅' in r])
        result_text = "\n".join(results)
        
        if success_count == len(accounts):
            self.root.after(0, lambda: self.progress_label.config(text=f"✅ Uploaded to all {len(accounts)} accounts!", fg="green"))
        else:
            self.root.after(0, lambda: self.progress_label.config(text=f"⚠️ Uploaded to {success_count}/{len(accounts)} accounts", fg="orange"))
        
        self.root.after(0, lambda: self.update_status("Upload completed!"))
        self.root.after(0, lambda: self.refresh_history())
        self.root.after(0, lambda: messagebox.showinfo("Upload Results", result_text))
        self.root.after(0, lambda: self.upload_btn.config(state=tk.NORMAL))
    
    def update_status(self, message):
        """Update status bar"""
        self.status_label.config(text=message)
    
    def toggle_password(self):
        """Toggle password visibility"""
        if self.password_entry.cget("show") == "*":
            self.password_entry.config(show="")
            self.show_password_btn.config(text="🙈")
        else:
            self.password_entry.config(show="*")
            self.show_password_btn.config(text="👁")

if __name__ == "__main__":
    root = tk.Tk()
    app = InstagramUploader(root)
    root.mainloop()
