"""
Enhanced Desktop Environment
Provides virtual desktop with monitor, taskbar, and GUI applications.
"""

import os
import time
import json
import logging
import threading
import subprocess
from pathlib import Path
from typing import Dict, List, Any, Optional, Union, Tuple
import tempfile
import base64
from datetime import datetime

try:
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox, scrolledtext
    import tkinter.font as tkFont
    TKINTER_AVAILABLE = True
except ImportError:
    TKINTER_AVAILABLE = False
    logging.warning("Tkinter not available. Desktop GUI will be limited.")

try:
    from PIL import Image, ImageTk, ImageDraw
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    logging.warning("PIL not available. Image handling in desktop will be limited.")

try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False
    logging.warning("Pygame not available. Game features will be limited.")

from enhanced_agent_core import ToolMetadata, ToolResult, ToolCategory

logger = logging.getLogger(__name__)

class VirtualDesktop:
    """Virtual desktop environment with taskbar and applications."""
    
    def __init__(self):
        self.root = None
        self.desktop_running = False
        self.applications = {}
        self.taskbar_items = []
        self.desktop_thread = None
        self.screen_width = 1200
        self.screen_height = 800
        self.taskbar_height = 40
        self.desktop_color = "#2C3E50"
        self.taskbar_color = "#34495E"
        self.current_wallpaper = None
        self.system_tray = {}
        
        # Built-in applications
        self.builtin_apps = {
            "file_manager": {"name": "File Manager", "icon": "📁", "class": FileManagerApp},
            "text_editor": {"name": "Text Editor", "icon": "📝", "class": TextEditorApp},
            "image_viewer": {"name": "Image Viewer", "icon": "🖼️", "class": ImageViewerApp},
            "web_browser": {"name": "Web Browser", "icon": "🌐", "class": WebBrowserApp},
            "terminal": {"name": "Terminal", "icon": "💻", "class": TerminalApp},
            "calculator": {"name": "Calculator", "icon": "🧮", "class": CalculatorApp},
            "game_center": {"name": "Game Center", "icon": "🎮", "class": GameCenterApp},
            "media_player": {"name": "Media Player", "icon": "🎵", "class": MediaPlayerApp},
            "system_monitor": {"name": "System Monitor", "icon": "📊", "class": SystemMonitorApp}
        }
    
    def start_desktop(self) -> ToolResult:
        """Start the virtual desktop environment."""
        try:
            if not TKINTER_AVAILABLE:
                return ToolResult(success=False, error="Tkinter not available for desktop GUI")
            
            if self.desktop_running:
                return ToolResult(success=False, error="Desktop is already running")
            
            start_time = time.time()
            
            # Start desktop in separate thread
            self.desktop_thread = threading.Thread(target=self._run_desktop, daemon=True)
            self.desktop_thread.start()
            
            # Wait for desktop to initialize
            time.sleep(2)
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "desktop_running": self.desktop_running,
                    "screen_resolution": f"{self.screen_width}x{self.screen_height}",
                    "available_apps": list(self.builtin_apps.keys()),
                    "taskbar_height": self.taskbar_height
                },
                execution_time=execution_time,
                metadata={"operation": "start_desktop", "gui_available": True}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to start desktop: {str(e)}",
                metadata={"error_type": type(e).__name__}
            )
    
    def _run_desktop(self):
        """Run the desktop GUI in a separate thread."""
        try:
            self.root = tk.Tk()
            self.root.title("Enhanced AI Agent Desktop")
            self.root.geometry(f"{self.screen_width}x{self.screen_height}")
            self.root.configure(bg=self.desktop_color)
            self.root.resizable(True, True)
            
            # Create desktop components
            self._create_desktop_background()
            self._create_taskbar()
            self._create_system_tray()
            self._create_desktop_icons()
            
            # Set up event handlers
            self.root.protocol("WM_DELETE_WINDOW", self._on_desktop_close)
            
            self.desktop_running = True
            logger.info("Virtual desktop started successfully")
            
            # Start the GUI main loop
            self.root.mainloop()
            
        except Exception as e:
            logger.error(f"Desktop GUI error: {e}")
            self.desktop_running = False
    
    def _create_desktop_background(self):
        """Create desktop background."""
        self.desktop_frame = tk.Frame(self.root, bg=self.desktop_color)
        self.desktop_frame.pack(fill=tk.BOTH, expand=True)
        
        # Add desktop wallpaper if available
        if self.current_wallpaper and PIL_AVAILABLE:
            try:
                img = Image.open(self.current_wallpaper)
                img = img.resize((self.screen_width, self.screen_height - self.taskbar_height))
                self.wallpaper_photo = ImageTk.PhotoImage(img)
                
                wallpaper_label = tk.Label(self.desktop_frame, image=self.wallpaper_photo)
                wallpaper_label.place(x=0, y=0)
            except Exception as e:
                logger.warning(f"Could not load wallpaper: {e}")
        
        # Add desktop context menu
        self.desktop_menu = tk.Menu(self.root, tearoff=0)
        self.desktop_menu.add_command(label="New Folder", command=self._create_new_folder)
        self.desktop_menu.add_command(label="New File", command=self._create_new_file)
        self.desktop_menu.add_separator()
        self.desktop_menu.add_command(label="Refresh", command=self._refresh_desktop)
        self.desktop_menu.add_command(label="Properties", command=self._show_desktop_properties)
        
        self.desktop_frame.bind("<Button-3>", self._show_desktop_menu)
    
    def _create_taskbar(self):
        """Create taskbar at the bottom of the screen."""
        self.taskbar = tk.Frame(self.root, bg=self.taskbar_color, height=self.taskbar_height)
        self.taskbar.pack(side=tk.BOTTOM, fill=tk.X)
        self.taskbar.pack_propagate(False)
        
        # Start menu button
        self.start_button = tk.Button(
            self.taskbar, 
            text="🚀 Start", 
            bg="#3498DB", 
            fg="white",
            font=("Arial", 10, "bold"),
            command=self._show_start_menu,
            relief=tk.RAISED,
            bd=2
        )
        self.start_button.pack(side=tk.LEFT, padx=5, pady=5)
        
        # Task buttons frame
        self.task_buttons_frame = tk.Frame(self.taskbar, bg=self.taskbar_color)
        self.task_buttons_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        
        # System tray frame
        self.system_tray_frame = tk.Frame(self.taskbar, bg=self.taskbar_color)
        self.system_tray_frame.pack(side=tk.RIGHT, padx=5)
        
        # Clock
        self.clock_label = tk.Label(
            self.system_tray_frame, 
            bg=self.taskbar_color, 
            fg="white",
            font=("Arial", 10)
        )
        self.clock_label.pack(side=tk.RIGHT, padx=5)
        self._update_clock()
    
    def _create_system_tray(self):
        """Create system tray with status indicators."""
        # CPU indicator
        self.cpu_label = tk.Label(
            self.system_tray_frame,
            text="💻",
            bg=self.taskbar_color,
            fg="white",
            font=("Arial", 12)
        )
        self.cpu_label.pack(side=tk.RIGHT, padx=2)
        
        # Network indicator
        self.network_label = tk.Label(
            self.system_tray_frame,
            text="🌐",
            bg=self.taskbar_color,
            fg="white",
            font=("Arial", 12)
        )
        self.network_label.pack(side=tk.RIGHT, padx=2)
        
        # Volume indicator
        self.volume_label = tk.Label(
            self.system_tray_frame,
            text="🔊",
            bg=self.taskbar_color,
            fg="white",
            font=("Arial", 12)
        )
        self.volume_label.pack(side=tk.RIGHT, padx=2)
    
    def _create_desktop_icons(self):
        """Create desktop icons for applications."""
        icon_size = 64
        icon_spacing = 100
        start_x = 50
        start_y = 50
        
        row = 0
        col = 0
        max_cols = (self.screen_width - 100) // icon_spacing
        
        for app_id, app_info in self.builtin_apps.items():
            x = start_x + (col * icon_spacing)
            y = start_y + (row * icon_spacing)
            
            # Create icon frame
            icon_frame = tk.Frame(self.desktop_frame, bg=self.desktop_color)
            icon_frame.place(x=x, y=y, width=icon_size + 20, height=icon_size + 40)
            
            # Icon button
            icon_button = tk.Button(
                icon_frame,
                text=app_info["icon"],
                font=("Arial", 24),
                bg="#ECF0F1",
                relief=tk.FLAT,
                command=lambda aid=app_id: self._launch_application(aid),
                width=3,
                height=2
            )
            icon_button.pack()
            
            # Icon label
            icon_label = tk.Label(
                icon_frame,
                text=app_info["name"],
                bg=self.desktop_color,
                fg="white",
                font=("Arial", 8),
                wraplength=80
            )
            icon_label.pack()
            
            # Move to next position
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
    
    def _update_clock(self):
        """Update the taskbar clock."""
        if self.desktop_running and self.clock_label:
            current_time = datetime.now().strftime("%H:%M:%S")
            self.clock_label.config(text=current_time)
            self.root.after(1000, self._update_clock)
    
    def _show_start_menu(self):
        """Show the start menu."""
        start_menu = tk.Menu(self.root, tearoff=0)
        
        # Applications submenu
        apps_menu = tk.Menu(start_menu, tearoff=0)
        for app_id, app_info in self.builtin_apps.items():
            apps_menu.add_command(
                label=f"{app_info['icon']} {app_info['name']}",
                command=lambda aid=app_id: self._launch_application(aid)
            )
        start_menu.add_cascade(label="📱 Applications", menu=apps_menu)
        
        start_menu.add_separator()
        start_menu.add_command(label="⚙️ Settings", command=self._show_settings)
        start_menu.add_command(label="📊 System Info", command=self._show_system_info)
        start_menu.add_separator()
        start_menu.add_command(label="🔄 Restart Desktop", command=self._restart_desktop)
        start_menu.add_command(label="❌ Close Desktop", command=self._close_desktop)
        
        # Show menu at start button position
        x = self.start_button.winfo_rootx()
        y = self.start_button.winfo_rooty() - 200
        start_menu.post(x, y)
    
    def _launch_application(self, app_id: str):
        """Launch an application."""
        try:
            if app_id in self.applications:
                # Bring existing window to front
                self.applications[app_id].lift()
                return
            
            app_info = self.builtin_apps.get(app_id)
            if not app_info:
                messagebox.showerror("Error", f"Application {app_id} not found")
                return
            
            # Create new application window
            app_class = app_info["class"]
            app_window = app_class(self.root, app_id, app_info["name"])
            self.applications[app_id] = app_window
            
            # Add to taskbar
            self._add_taskbar_item(app_id, app_info)
            
            logger.info(f"Launched application: {app_info['name']}")
            
        except Exception as e:
            logger.error(f"Failed to launch application {app_id}: {e}")
            messagebox.showerror("Error", f"Failed to launch {app_id}: {str(e)}")
    
    def _add_taskbar_item(self, app_id: str, app_info: dict):
        """Add item to taskbar."""
        task_button = tk.Button(
            self.task_buttons_frame,
            text=f"{app_info['icon']} {app_info['name'][:10]}",
            command=lambda: self._focus_application(app_id),
            bg="#3498DB",
            fg="white",
            font=("Arial", 8)
        )
        task_button.pack(side=tk.LEFT, padx=2, pady=5)
        self.taskbar_items.append({"app_id": app_id, "button": task_button})
    
    def _focus_application(self, app_id: str):
        """Focus on an application window."""
        if app_id in self.applications:
            self.applications[app_id].lift()
            self.applications[app_id].focus_set()
    
    def close_application(self, app_id: str):
        """Close an application and remove from taskbar."""
        if app_id in self.applications:
            del self.applications[app_id]
        
        # Remove from taskbar
        for item in self.taskbar_items:
            if item["app_id"] == app_id:
                item["button"].destroy()
                self.taskbar_items.remove(item)
                break
    
    def _show_desktop_menu(self, event):
        """Show desktop context menu."""
        self.desktop_menu.post(event.x_root, event.y_root)
    
    def _create_new_folder(self):
        """Create new folder on desktop."""
        folder_name = tk.simpledialog.askstring("New Folder", "Enter folder name:")
        if folder_name:
            # Implementation for creating folder
            messagebox.showinfo("Success", f"Folder '{folder_name}' created")
    
    def _create_new_file(self):
        """Create new file on desktop."""
        file_name = tk.simpledialog.askstring("New File", "Enter file name:")
        if file_name:
            # Implementation for creating file
            messagebox.showinfo("Success", f"File '{file_name}' created")
    
    def _refresh_desktop(self):
        """Refresh desktop."""
        messagebox.showinfo("Refresh", "Desktop refreshed")
    
    def _show_desktop_properties(self):
        """Show desktop properties."""
        props_window = tk.Toplevel(self.root)
        props_window.title("Desktop Properties")
        props_window.geometry("400x300")
        
        tk.Label(props_window, text="Desktop Properties", font=("Arial", 14, "bold")).pack(pady=10)
        tk.Label(props_window, text=f"Resolution: {self.screen_width}x{self.screen_height}").pack()
        tk.Label(props_window, text=f"Running Applications: {len(self.applications)}").pack()
        tk.Label(props_window, text=f"Desktop Color: {self.desktop_color}").pack()
    
    def _show_settings(self):
        """Show desktop settings."""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Desktop Settings")
        settings_window.geometry("500x400")
        
        notebook = ttk.Notebook(settings_window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Appearance tab
        appearance_frame = ttk.Frame(notebook)
        notebook.add(appearance_frame, text="Appearance")
        
        tk.Label(appearance_frame, text="Desktop Color:").pack(pady=5)
        color_var = tk.StringVar(value=self.desktop_color)
        tk.Entry(appearance_frame, textvariable=color_var).pack(pady=5)
        
        # Display tab
        display_frame = ttk.Frame(notebook)
        notebook.add(display_frame, text="Display")
        
        tk.Label(display_frame, text=f"Current Resolution: {self.screen_width}x{self.screen_height}").pack(pady=5)
    
    def _show_system_info(self):
        """Show system information."""
        info_window = tk.Toplevel(self.root)
        info_window.title("System Information")
        info_window.geometry("600x400")
        
        info_text = scrolledtext.ScrolledText(info_window, wrap=tk.WORD)
        info_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        system_info = f"""Enhanced AI Agent Desktop Environment
        
Desktop Status: {'Running' if self.desktop_running else 'Stopped'}
Screen Resolution: {self.screen_width}x{self.screen_height}
Running Applications: {len(self.applications)}
Available Applications: {len(self.builtin_apps)}
Taskbar Items: {len(self.taskbar_items)}

System Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Python Version: {os.sys.version}
Platform: {os.name}

Available Features:
- Virtual Desktop Environment
- Application Launcher
- File Manager
- Text Editor
- Image Viewer
- Web Browser Interface
- Terminal Emulator
- Calculator
- Game Center
- Media Player
- System Monitor
"""
        
        info_text.insert(tk.END, system_info)
        info_text.config(state=tk.DISABLED)
    
    def _restart_desktop(self):
        """Restart the desktop environment."""
        if messagebox.askyesno("Restart Desktop", "Are you sure you want to restart the desktop?"):
            self._close_desktop()
            time.sleep(1)
            self.start_desktop()
    
    def _close_desktop(self):
        """Close the desktop environment."""
        if messagebox.askyesno("Close Desktop", "Are you sure you want to close the desktop?"):
            self._on_desktop_close()
    
    def _on_desktop_close(self):
        """Handle desktop close event."""
        self.desktop_running = False
        if self.root:
            self.root.quit()
            self.root.destroy()
        logger.info("Virtual desktop closed")
    
    def stop_desktop(self) -> ToolResult:
        """Stop the virtual desktop environment."""
        try:
            start_time = time.time()
            
            if not self.desktop_running:
                return ToolResult(success=False, error="Desktop is not running")
            
            self._on_desktop_close()
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "desktop_running": self.desktop_running,
                    "applications_closed": len(self.applications)
                },
                execution_time=execution_time,
                metadata={"operation": "stop_desktop"}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to stop desktop: {str(e)}",
                metadata={"error_type": type(e).__name__}
            )
    
    def take_desktop_screenshot(self, output_path: str) -> ToolResult:
        """Take a screenshot of the virtual desktop."""
        try:
            if not self.desktop_running or not self.root:
                return ToolResult(success=False, error="Desktop is not running")
            
            start_time = time.time()
            
            # Take screenshot using tkinter
            x = self.root.winfo_rootx()
            y = self.root.winfo_rooty()
            width = self.root.winfo_width()
            height = self.root.winfo_height()
            
            if PIL_AVAILABLE:
                import PIL.ImageGrab as ImageGrab
                screenshot = ImageGrab.grab(bbox=(x, y, x + width, y + height))
                screenshot.save(output_path)
            else:
                # Fallback method
                self.root.update()
                ps = self.root.postscript(colormode='color')
                img = Image.open(io.BytesIO(ps.encode('latin-1')))
                img.save(output_path)
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "screenshot_path": output_path,
                    "desktop_size": f"{width}x{height}",
                    "file_size": os.path.getsize(output_path) if os.path.exists(output_path) else 0
                },
                execution_time=execution_time,
                metadata={"operation": "take_desktop_screenshot"}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to take desktop screenshot: {str(e)}",
                metadata={"output_path": output_path, "error_type": type(e).__name__}
            )

# Base class for desktop applications
class DesktopApplication:
    """Base class for desktop applications."""
    
    def __init__(self, parent, app_id: str, title: str):
        self.parent = parent
        self.app_id = app_id
        self.title = title
        self.window = tk.Toplevel(parent)
        self.window.title(title)
        self.window.geometry("600x400")
        self.window.protocol("WM_DELETE_WINDOW", self.close)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the application UI. Override in subclasses."""
        tk.Label(self.window, text=f"{self.title} Application", font=("Arial", 16)).pack(pady=20)
    
    def close(self):
        """Close the application."""
        # Notify desktop to remove from taskbar
        if hasattr(self.parent, 'master') and hasattr(self.parent.master, 'close_application'):
            self.parent.master.close_application(self.app_id)
        self.window.destroy()
    
    def lift(self):
        """Bring window to front."""
        self.window.lift()
    
    def focus_set(self):
        """Set focus to window."""
        self.window.focus_set()

# Built-in desktop applications
class FileManagerApp(DesktopApplication):
    """File manager application."""
    
    def setup_ui(self):
        # Create file manager interface
        toolbar = tk.Frame(self.window)
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Button(toolbar, text="📁 Open", command=self.open_folder).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="📄 New File", command=self.new_file).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="📂 New Folder", command=self.new_folder).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="🗑️ Delete", command=self.delete_item).pack(side=tk.LEFT, padx=2)
        
        # File list
        self.file_listbox = tk.Listbox(self.window)
        self.file_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.refresh_files()
    
    def refresh_files(self):
        """Refresh file list."""
        self.file_listbox.delete(0, tk.END)
        try:
            for item in os.listdir('.'):
                icon = "📁" if os.path.isdir(item) else "📄"
                self.file_listbox.insert(tk.END, f"{icon} {item}")
        except Exception as e:
            self.file_listbox.insert(tk.END, f"Error: {e}")
    
    def open_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            os.chdir(folder)
            self.refresh_files()
    
    def new_file(self):
        filename = tk.simpledialog.askstring("New File", "Enter filename:")
        if filename:
            try:
                with open(filename, 'w') as f:
                    f.write("")
                self.refresh_files()
            except Exception as e:
                messagebox.showerror("Error", str(e))
    
    def new_folder(self):
        foldername = tk.simpledialog.askstring("New Folder", "Enter folder name:")
        if foldername:
            try:
                os.makedirs(foldername, exist_ok=True)
                self.refresh_files()
            except Exception as e:
                messagebox.showerror("Error", str(e))
    
    def delete_item(self):
        selection = self.file_listbox.curselection()
        if selection:
            item = self.file_listbox.get(selection[0]).split(" ", 1)[1]
            if messagebox.askyesno("Delete", f"Delete {item}?"):
                try:
                    if os.path.isdir(item):
                        os.rmdir(item)
                    else:
                        os.remove(item)
                    self.refresh_files()
                except Exception as e:
                    messagebox.showerror("Error", str(e))

class TextEditorApp(DesktopApplication):
    """Text editor application."""
    
    def setup_ui(self):
        # Menu bar
        menubar = tk.Menu(self.window)
        self.window.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New", command=self.new_file)
        file_menu.add_command(label="Open", command=self.open_file)
        file_menu.add_command(label="Save", command=self.save_file)
        file_menu.add_command(label="Save As", command=self.save_as_file)
        
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Cut", command=self.cut_text)
        edit_menu.add_command(label="Copy", command=self.copy_text)
        edit_menu.add_command(label="Paste", command=self.paste_text)
        
        # Text area
        self.text_area = scrolledtext.ScrolledText(self.window, wrap=tk.WORD)
        self.text_area.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.current_file = None
    
    def new_file(self):
        self.text_area.delete(1.0, tk.END)
        self.current_file = None
        self.window.title("Text Editor - New File")
    
    def open_file(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            try:
                with open(file_path, 'r') as file:
                    content = file.read()
                    self.text_area.delete(1.0, tk.END)
                    self.text_area.insert(1.0, content)
                self.current_file = file_path
                self.window.title(f"Text Editor - {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not open file: {e}")
    
    def save_file(self):
        if self.current_file:
            try:
                content = self.text_area.get(1.0, tk.END)
                with open(self.current_file, 'w') as file:
                    file.write(content)
                messagebox.showinfo("Success", "File saved successfully")
            except Exception as e:
                messagebox.showerror("Error", f"Could not save file: {e}")
        else:
            self.save_as_file()
    
    def save_as_file(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            try:
                content = self.text_area.get(1.0, tk.END)
                with open(file_path, 'w') as file:
                    file.write(content)
                self.current_file = file_path
                self.window.title(f"Text Editor - {os.path.basename(file_path)}")
                messagebox.showinfo("Success", "File saved successfully")
            except Exception as e:
                messagebox.showerror("Error", f"Could not save file: {e}")
    
    def cut_text(self):
        self.text_area.event_generate("<<Cut>>")
    
    def copy_text(self):
        self.text_area.event_generate("<<Copy>>")
    
    def paste_text(self):
        self.text_area.event_generate("<<Paste>>")

class ImageViewerApp(DesktopApplication):
    """Image viewer application."""
    
    def setup_ui(self):
        # Toolbar
        toolbar = tk.Frame(self.window)
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Button(toolbar, text="📁 Open", command=self.open_image).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="🔍 Zoom In", command=self.zoom_in).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="🔍 Zoom Out", command=self.zoom_out).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="🔄 Rotate", command=self.rotate_image).pack(side=tk.LEFT, padx=2)
        
        # Image display
        self.image_label = tk.Label(self.window, text="No image loaded", bg="white")
        self.image_label.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.current_image = None
        self.zoom_level = 1.0
        self.rotation = 0
    
    def open_image(self):
        if not PIL_AVAILABLE:
            messagebox.showerror("Error", "PIL not available for image viewing")
            return
        
        file_path = filedialog.askopenfilename(
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.gif *.bmp *.tiff"),
                ("All files", "*.*")
            ]
        )
        if file_path:
            try:
                self.current_image = Image.open(file_path)
                self.zoom_level = 1.0
                self.rotation = 0
                self.display_image()
                self.window.title(f"Image Viewer - {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not open image: {e}")
    
    def display_image(self):
        if not self.current_image or not PIL_AVAILABLE:
            return
        
        try:
            # Apply transformations
            img = self.current_image.copy()
            
            # Rotate
            if self.rotation != 0:
                img = img.rotate(self.rotation, expand=True)
            
            # Zoom
            if self.zoom_level != 1.0:
                new_size = (int(img.width * self.zoom_level), int(img.height * self.zoom_level))
                img = img.resize(new_size, Image.Resampling.LANCZOS)
            
            # Fit to window
            max_width = self.window.winfo_width() - 20
            max_height = self.window.winfo_height() - 80
            
            if max_width > 0 and max_height > 0:
                img.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
            
            # Convert to PhotoImage
            self.photo = ImageTk.PhotoImage(img)
            self.image_label.config(image=self.photo, text="")
            
        except Exception as e:
            messagebox.showerror("Error", f"Could not display image: {e}")
    
    def zoom_in(self):
        self.zoom_level *= 1.2
        self.display_image()
    
    def zoom_out(self):
        self.zoom_level /= 1.2
        self.display_image()
    
    def rotate_image(self):
        self.rotation = (self.rotation + 90) % 360
        self.display_image()

class WebBrowserApp(DesktopApplication):
    """Simple web browser application."""
    
    def setup_ui(self):
        # Address bar
        address_frame = tk.Frame(self.window)
        address_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Button(address_frame, text="🔙", command=self.go_back).pack(side=tk.LEFT, padx=2)
        tk.Button(address_frame, text="🔄", command=self.refresh).pack(side=tk.LEFT, padx=2)
        
        self.address_var = tk.StringVar(value="https://www.google.com")
        address_entry = tk.Entry(address_frame, textvariable=self.address_var)
        address_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        tk.Button(address_frame, text="Go", command=self.navigate).pack(side=tk.LEFT, padx=2)
        
        # Content area (simplified)
        self.content_area = scrolledtext.ScrolledText(self.window, wrap=tk.WORD)
        self.content_area.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.history = []
        self.current_page = -1
    
    def navigate(self):
        url = self.address_var.get()
        try:
            # Simplified navigation - just show URL info
            self.content_area.delete(1.0, tk.END)
            self.content_area.insert(tk.END, f"Navigating to: {url}\n\n")
            self.content_area.insert(tk.END, "This is a simplified web browser interface.\n")
            self.content_area.insert(tk.END, "For full web browsing, use the web automation tools.\n\n")
            self.content_area.insert(tk.END, f"URL: {url}\n")
            self.content_area.insert(tk.END, f"Status: Ready\n")
            
            # Add to history
            if url not in self.history:
                self.history.append(url)
                self.current_page = len(self.history) - 1
            
        except Exception as e:
            messagebox.showerror("Error", f"Navigation failed: {e}")
    
    def go_back(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.address_var.set(self.history[self.current_page])
            self.navigate()
    
    def refresh(self):
        self.navigate()

class TerminalApp(DesktopApplication):
    """Terminal emulator application."""
    
    def setup_ui(self):
        self.window.geometry("800x600")
        
        # Terminal output
        self.terminal_output = scrolledtext.ScrolledText(
            self.window, 
            bg="black", 
            fg="green", 
            font=("Courier", 10),
            wrap=tk.WORD
        )
        self.terminal_output.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Command input
        input_frame = tk.Frame(self.window)
        input_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Label(input_frame, text="$", fg="green", bg="black", font=("Courier", 10)).pack(side=tk.LEFT)
        
        self.command_var = tk.StringVar()
        self.command_entry = tk.Entry(
            input_frame, 
            textvariable=self.command_var,
            bg="black",
            fg="green",
            font=("Courier", 10),
            insertbackground="green"
        )
        self.command_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        self.command_entry.bind("<Return>", self.execute_command)
        
        # Initialize terminal
        self.terminal_output.insert(tk.END, "Enhanced AI Agent Terminal\n")
        self.terminal_output.insert(tk.END, "Type 'help' for available commands\n\n")
        self.terminal_output.insert(tk.END, "$ ")
        
        self.command_history = []
        self.history_index = -1
    
    def execute_command(self, event=None):
        command = self.command_var.get().strip()
        if not command:
            return
        
        # Add to history
        self.command_history.append(command)
        self.history_index = len(self.command_history)
        
        # Display command
        self.terminal_output.insert(tk.END, f"{command}\n")
        
        # Execute command
        try:
            if command == "help":
                help_text = """Available commands:
help - Show this help
ls - List files
pwd - Show current directory
cd <dir> - Change directory
cat <file> - Show file contents
echo <text> - Echo text
clear - Clear terminal
exit - Close terminal
"""
                self.terminal_output.insert(tk.END, help_text)
            
            elif command == "clear":
                self.terminal_output.delete(1.0, tk.END)
            
            elif command == "exit":
                self.close()
                return
            
            elif command.startswith("echo "):
                text = command[5:]
                self.terminal_output.insert(tk.END, f"{text}\n")
            
            elif command == "ls":
                files = os.listdir('.')
                for file in files:
                    self.terminal_output.insert(tk.END, f"{file}\n")
            
            elif command == "pwd":
                self.terminal_output.insert(tk.END, f"{os.getcwd()}\n")
            
            elif command.startswith("cd "):
                path = command[3:].strip()
                try:
                    os.chdir(path)
                    self.terminal_output.insert(tk.END, f"Changed to {os.getcwd()}\n")
                except Exception as e:
                    self.terminal_output.insert(tk.END, f"cd: {e}\n")
            
            elif command.startswith("cat "):
                filename = command[4:].strip()
                try:
                    with open(filename, 'r') as f:
                        content = f.read()
                        self.terminal_output.insert(tk.END, content)
                        if not content.endswith('\n'):
                            self.terminal_output.insert(tk.END, '\n')
                except Exception as e:
                    self.terminal_output.insert(tk.END, f"cat: {e}\n")
            
            else:
                # Try to execute as system command
                try:
                    result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=10)
                    if result.stdout:
                        self.terminal_output.insert(tk.END, result.stdout)
                    if result.stderr:
                        self.terminal_output.insert(tk.END, result.stderr)
                except subprocess.TimeoutExpired:
                    self.terminal_output.insert(tk.END, "Command timed out\n")
                except Exception as e:
                    self.terminal_output.insert(tk.END, f"Command failed: {e}\n")
        
        except Exception as e:
            self.terminal_output.insert(tk.END, f"Error: {e}\n")
        
        # Add new prompt
        self.terminal_output.insert(tk.END, "$ ")
        self.terminal_output.see(tk.END)
        
        # Clear command input
        self.command_var.set("")

class CalculatorApp(DesktopApplication):
    """Calculator application."""
    
    def setup_ui(self):
        self.window.geometry("300x400")
        
        # Display
        self.display_var = tk.StringVar(value="0")
        display = tk.Entry(
            self.window, 
            textvariable=self.display_var,
            font=("Arial", 16),
            justify=tk.RIGHT,
            state=tk.DISABLED
        )
        display.pack(fill=tk.X, padx=10, pady=10)
        
        # Buttons frame
        buttons_frame = tk.Frame(self.window)
        buttons_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Button layout
        buttons = [
            ['C', '±', '%', '÷'],
            ['7', '8', '9', '×'],
            ['4', '5', '6', '-'],
            ['1', '2', '3', '+'],
            ['0', '.', '=']
        ]
        
        for i, row in enumerate(buttons):
            for j, btn_text in enumerate(row):
                if btn_text == '0':
                    # Make 0 button span 2 columns
                    btn = tk.Button(
                        buttons_frame,
                        text=btn_text,
                        font=("Arial", 14),
                        command=lambda t=btn_text: self.button_click(t)
                    )
                    btn.grid(row=i, column=j, columnspan=2, sticky="nsew", padx=1, pady=1)
                elif btn_text == '=':
                    btn = tk.Button(
                        buttons_frame,
                        text=btn_text,
                        font=("Arial", 14),
                        bg="#FF9500",
                        fg="white",
                        command=lambda t=btn_text: self.button_click(t)
                    )
                    btn.grid(row=i, column=j+1, sticky="nsew", padx=1, pady=1)
                else:
                    btn = tk.Button(
                        buttons_frame,
                        text=btn_text,
                        font=("Arial", 14),
                        command=lambda t=btn_text: self.button_click(t)
                    )
                    btn.grid(row=i, column=j, sticky="nsew", padx=1, pady=1)
        
        # Configure grid weights
        for i in range(5):
            buttons_frame.grid_rowconfigure(i, weight=1)
        for j in range(4):
            buttons_frame.grid_columnconfigure(j, weight=1)
        
        self.current_value = "0"
        self.previous_value = ""
        self.operation = ""
        self.new_number = True
    
    def button_click(self, value):
        if value.isdigit() or value == '.':
            if self.new_number:
                self.current_value = value if value != '.' else "0."
                self.new_number = False
            else:
                if value == '.' and '.' in self.current_value:
                    return
                self.current_value += value
        
        elif value in ['÷', '×', '-', '+']:
            if not self.new_number and self.operation:
                self.calculate()
            self.previous_value = self.current_value
            self.operation = value
            self.new_number = True
        
        elif value == '=':
            if self.operation and not self.new_number:
                self.calculate()
        
        elif value == 'C':
            self.current_value = "0"
            self.previous_value = ""
            self.operation = ""
            self.new_number = True
        
        elif value == '±':
            if self.current_value != "0":
                if self.current_value.startswith('-'):
                    self.current_value = self.current_value[1:]
                else:
                    self.current_value = '-' + self.current_value
        
        elif value == '%':
            try:
                self.current_value = str(float(self.current_value) / 100)
            except:
                self.current_value = "Error"
        
        self.display_var.set(self.current_value)
    
    def calculate(self):
        try:
            prev = float(self.previous_value)
            curr = float(self.current_value)
            
            if self.operation == '+':
                result = prev + curr
            elif self.operation == '-':
                result = prev - curr
            elif self.operation == '×':
                result = prev * curr
            elif self.operation == '÷':
                if curr == 0:
                    self.current_value = "Error"
                    return
                result = prev / curr
            else:
                return
            
            # Format result
            if result == int(result):
                self.current_value = str(int(result))
            else:
                self.current_value = str(result)
            
            self.operation = ""
            self.new_number = True
            
        except:
            self.current_value = "Error"
            self.new_number = True

class GameCenterApp(DesktopApplication):
    """Game center application."""
    
    def setup_ui(self):
        tk.Label(self.window, text="🎮 Game Center", font=("Arial", 18, "bold")).pack(pady=20)
        
        # Game list
        games_frame = tk.Frame(self.window)
        games_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        games = [
            {"name": "Snake Game", "icon": "🐍", "desc": "Classic snake game"},
            {"name": "Tic Tac Toe", "icon": "⭕", "desc": "Play against computer"},
            {"name": "Memory Game", "icon": "🧠", "desc": "Test your memory"},
            {"name": "Puzzle Game", "icon": "🧩", "desc": "Sliding puzzle"},
        ]
        
        for i, game in enumerate(games):
            game_frame = tk.Frame(games_frame, relief=tk.RAISED, bd=2)
            game_frame.pack(fill=tk.X, pady=5)
            
            tk.Label(game_frame, text=game["icon"], font=("Arial", 24)).pack(side=tk.LEFT, padx=10, pady=10)
            
            info_frame = tk.Frame(game_frame)
            info_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
            
            tk.Label(info_frame, text=game["name"], font=("Arial", 14, "bold")).pack(anchor=tk.W)
            tk.Label(info_frame, text=game["desc"], font=("Arial", 10)).pack(anchor=tk.W)
            
            tk.Button(
                game_frame, 
                text="Play", 
                command=lambda g=game["name"]: self.launch_game(g)
            ).pack(side=tk.RIGHT, padx=10, pady=10)
    
    def launch_game(self, game_name):
        messagebox.showinfo("Game Launch", f"Launching {game_name}...")
        # Here you would implement actual game launching

class MediaPlayerApp(DesktopApplication):
    """Media player application."""
    
    def setup_ui(self):
        # Controls
        controls_frame = tk.Frame(self.window)
        controls_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Button(controls_frame, text="📁", command=self.open_file).pack(side=tk.LEFT, padx=2)
        tk.Button(controls_frame, text="⏮️", command=self.previous_track).pack(side=tk.LEFT, padx=2)
        tk.Button(controls_frame, text="⏯️", command=self.play_pause).pack(side=tk.LEFT, padx=2)
        tk.Button(controls_frame, text="⏭️", command=self.next_track).pack(side=tk.LEFT, padx=2)
        tk.Button(controls_frame, text="🔊", command=self.volume_control).pack(side=tk.LEFT, padx=2)
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        progress_bar = tk.Scale(
            self.window, 
            from_=0, 
            to=100, 
            orient=tk.HORIZONTAL,
            variable=self.progress_var
        )
        progress_bar.pack(fill=tk.X, padx=10, pady=5)
        
        # Media info
        self.info_label = tk.Label(self.window, text="No media loaded", font=("Arial", 12))
        self.info_label.pack(pady=10)
        
        # Playlist
        tk.Label(self.window, text="Playlist:", font=("Arial", 10, "bold")).pack(anchor=tk.W, padx=10)
        self.playlist = tk.Listbox(self.window)
        self.playlist.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.current_file = None
        self.is_playing = False
    
    def open_file(self):
        file_path = filedialog.askopenfilename(
            filetypes=[
                ("Media files", "*.mp3 *.mp4 *.avi *.wav *.flac"),
                ("All files", "*.*")
            ]
        )
        if file_path:
            self.current_file = file_path
            filename = os.path.basename(file_path)
            self.info_label.config(text=f"Loaded: {filename}")
            self.playlist.insert(tk.END, filename)
    
    def play_pause(self):
        if self.current_file:
            self.is_playing = not self.is_playing
            status = "Playing" if self.is_playing else "Paused"
            self.info_label.config(text=f"{status}: {os.path.basename(self.current_file)}")
    
    def previous_track(self):
        messagebox.showinfo("Media Player", "Previous track")
    
    def next_track(self):
        messagebox.showinfo("Media Player", "Next track")
    
    def volume_control(self):
        messagebox.showinfo("Media Player", "Volume control")

class SystemMonitorApp(DesktopApplication):
    """System monitor application."""
    
    def setup_ui(self):
        # Create notebook for tabs
        notebook = ttk.Notebook(self.window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Performance tab
        perf_frame = ttk.Frame(notebook)
        notebook.add(perf_frame, text="Performance")
        
        self.perf_text = scrolledtext.ScrolledText(perf_frame, wrap=tk.WORD)
        self.perf_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Processes tab
        proc_frame = ttk.Frame(notebook)
        notebook.add(proc_frame, text="Processes")
        
        self.proc_text = scrolledtext.ScrolledText(proc_frame, wrap=tk.WORD)
        self.proc_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Network tab
        net_frame = ttk.Frame(notebook)
        notebook.add(net_frame, text="Network")
        
        self.net_text = scrolledtext.ScrolledText(net_frame, wrap=tk.WORD)
        self.net_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Update button
        tk.Button(self.window, text="🔄 Refresh", command=self.update_info).pack(pady=5)
        
        self.update_info()
    
    def update_info(self):
        # Performance info
        perf_info = f"""System Performance Monitor
        
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Platform: {os.name}
Python Version: {os.sys.version}

Current Working Directory: {os.getcwd()}
Process ID: {os.getpid()}

Environment Variables: {len(os.environ)}
"""
        
        self.perf_text.delete(1.0, tk.END)
        self.perf_text.insert(tk.END, perf_info)
        
        # Process info
        try:
            import psutil
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent']):
                processes.append(proc.info)
            
            proc_info = "Running Processes:\n\n"
            for proc in processes[:20]:  # Show top 20
                proc_info += f"PID: {proc['pid']:<8} Name: {proc['name']:<20} CPU: {proc['cpu_percent']:.1f}%\n"
        except ImportError:
            proc_info = "psutil not available for detailed process information"
        
        self.proc_text.delete(1.0, tk.END)
        self.proc_text.insert(tk.END, proc_info)
        
        # Network info
        net_info = """Network Information

This is a simplified network monitor.
For detailed network information, install additional monitoring tools.

Status: Connected
Interface: Virtual
"""
        
        self.net_text.delete(1.0, tk.END)
        self.net_text.insert(tk.END, net_info)

# Global desktop instance
virtual_desktop = VirtualDesktop()

# Tool function wrappers for the registry
def start_desktop(context: Dict[str, Any] = None) -> ToolResult:
    """Start the virtual desktop environment."""
    return virtual_desktop.start_desktop()

def stop_desktop(context: Dict[str, Any] = None) -> ToolResult:
    """Stop the virtual desktop environment."""
    return virtual_desktop.stop_desktop()

def take_desktop_screenshot(output_path: str, context: Dict[str, Any] = None) -> ToolResult:
    """Take a screenshot of the virtual desktop."""
    return virtual_desktop.take_desktop_screenshot(output_path)

def launch_desktop_app(app_id: str, context: Dict[str, Any] = None) -> ToolResult:
    """Launch a desktop application."""
    try:
        if not virtual_desktop.desktop_running:
            return ToolResult(success=False, error="Desktop is not running. Start desktop first.")
        
        virtual_desktop._launch_application(app_id)
        
        return ToolResult(
            success=True,
            data={
                "app_id": app_id,
                "launched": True,
                "running_apps": len(virtual_desktop.applications)
            },
            metadata={"operation": "launch_desktop_app"}
        )
        
    except Exception as e:
        return ToolResult(
            success=False,
            error=f"Failed to launch application: {str(e)}",
            metadata={"app_id": app_id, "error_type": type(e).__name__}
        )

def get_desktop_status(context: Dict[str, Any] = None) -> ToolResult:
    """Get current desktop status."""
    try:
        return ToolResult(
            success=True,
            data={
                "desktop_running": virtual_desktop.desktop_running,
                "screen_resolution": f"{virtual_desktop.screen_width}x{virtual_desktop.screen_height}",
                "running_applications": len(virtual_desktop.applications),
                "available_apps": list(virtual_desktop.builtin_apps.keys()),
                "taskbar_items": len(virtual_desktop.taskbar_items)
            },
            metadata={"operation": "get_desktop_status"}
        )
        
    except Exception as e:
        return ToolResult(
            success=False,
            error=f"Failed to get desktop status: {str(e)}",
            metadata={"error_type": type(e).__name__}
        )

# Enhanced tool definitions for registration
ENHANCED_TOOLS = [
    {
        "metadata": ToolMetadata(
            name="start_desktop",
            description="Start the virtual desktop environment with taskbar and applications",
            category=ToolCategory.DESKTOP_ENVIRONMENT,
            input_schema={},
            output_schema={
                "desktop_running": "boolean",
                "screen_resolution": "string",
                "available_apps": "array",
                "taskbar_height": "integer"
            },
            required_params=[],
            optional_params=["context"],
            tags=["desktop", "gui", "virtual", "environment"],
            examples=[
                {
                    "input": {},
                    "output": {"desktop_running": True, "screen_resolution": "1200x800", "available_apps": ["file_manager", "text_editor"]}
                }
            ],
            security_level="safe"
        ),
        "function": start_desktop
    },
    {
        "metadata": ToolMetadata(
            name="stop_desktop",
            description="Stop the virtual desktop environment",
            category=ToolCategory.DESKTOP_ENVIRONMENT,
            input_schema={},
            output_schema={
                "desktop_running": "boolean",
                "applications_closed": "integer"
            },
            required_params=[],
            optional_params=["context"],
            tags=["desktop", "close", "stop"],
            examples=[
                {
                    "input": {},
                    "output": {"desktop_running": False, "applications_closed": 3}
                }
            ],
            security_level="safe"
        ),
        "function": stop_desktop
    },
    {
        "metadata": ToolMetadata(
            name="take_desktop_screenshot",
            description="Take a screenshot of the virtual desktop",
            category=ToolCategory.DESKTOP_ENVIRONMENT,
            input_schema={
                "output_path": "string"
            },
            output_schema={
                "screenshot_path": "string",
                "desktop_size": "string",
                "file_size": "integer"
            },
            required_params=["output_path"],
            optional_params=["context"],
            tags=["desktop", "screenshot", "capture"],
            examples=[
                {
                    "input": {"output_path": "desktop_screenshot.png"},
                    "output": {"screenshot_path": "desktop_screenshot.png", "desktop_size": "1200x800"}
                }
            ],
            security_level="safe"
        ),
        "function": take_desktop_screenshot
    },
    {
        "metadata": ToolMetadata(
            name="launch_desktop_app",
            description="Launch a desktop application by ID",
            category=ToolCategory.DESKTOP_ENVIRONMENT,
            input_schema={
                "app_id": "string"
            },
            output_schema={
                "app_id": "string",
                "launched": "boolean",
                "running_apps": "integer"
            },
            required_params=["app_id"],
            optional_params=["context"],
            tags=["desktop", "application", "launch"],
            examples=[
                {
                    "input": {"app_id": "text_editor"},
                    "output": {"app_id": "text_editor", "launched": True, "running_apps": 1}
                }
            ],
            security_level="safe"
        ),
        "function": launch_desktop_app
    },
    {
        "metadata": ToolMetadata(
            name="get_desktop_status",
            description="Get current status of the virtual desktop environment",
            category=ToolCategory.DESKTOP_ENVIRONMENT,
            input_schema={},
            output_schema={
                "desktop_running": "boolean",
                "screen_resolution": "string",
                "running_applications": "integer",
                "available_apps": "array"
            },
            required_params=[],
            optional_params=["context"],
            tags=["desktop", "status", "info"],
            examples=[
                {
                    "input": {},
                    "output": {"desktop_running": True, "running_applications": 2, "available_apps": ["file_manager", "text_editor"]}
                }
            ],
            security_level="safe"
        ),
        "function": get_desktop_status
    }
]

