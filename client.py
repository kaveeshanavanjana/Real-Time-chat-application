import socket
import threading
import customtkinter as ctk
from PIL import Image, ImageDraw
import tkinter as tk
import os

# Configuration
HOST = '127.0.0.1'
PORT = 1234
ctk.set_appearance_mode("System")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

class ChatClient(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Messenger")
        self.geometry("900x600")
        
        # Configure grid layout
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.client = None
        self.username = ""
        self.is_connected = False

        self.show_login_screen()

    def show_login_screen(self):
        """Displays the login screen matching the top part of the reference image."""
        self.login_frame = ctk.CTkFrame(self, corner_radius=20)
        self.login_frame.place(relx=0.5, rely=0.5, anchor="center")

        title_label = ctk.CTkLabel(self.login_frame, text="Username Enter", font=("Arial", 16))
        title_label.pack(pady=(20, 10), padx=30)

        self.username_entry_login = ctk.CTkEntry(self.login_frame, placeholder_text="Username", width=200)
        self.username_entry_login.pack(pady=(0, 20), padx=30)

        join_button = ctk.CTkButton(self.login_frame, text="Enter", width=100, command=self.join_server)
        join_button.pack(pady=(0, 20))

    def join_server(self):
        username = self.username_entry_login.get().strip()
        if not username:
            return

        self.username = username
        
        try:
            self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client.connect((HOST, PORT))
            self.client.sendall(username.encode())
            
            self.is_connected = True
            
            # Remove login screen and show chat
            self.login_frame.destroy()
            self.setup_chat_ui()
            
            # Start listening thread
            threading.Thread(target=self.receive_messages, daemon=True).start()
            
        except Exception as e:
            print(f"Connection error: {e}")
            # In a real app, show an error label

    def setup_chat_ui(self):
        """Builds the main chat interface matching the reference image."""
        
        # Main Layout: Sidebar (Left) + Chat Area (Right)
        self.grid_columnconfigure(0, weight=1)  # Sidebar: 0 (Fixed width) - wait, Sidebar is usually fixed
        self.grid_columnconfigure(1, weight=3) # Chat: 1 (Expand)
        self.grid_rowconfigure(0, weight=1)

        # --- Sidebar ---
        self.sidebar_frame = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_propagate(False) # detailed width

        # Sidebar Header (Profile)
        self.profile_frame = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        self.profile_frame.pack(pady=20, padx=20, fill="x")
        
        # Placeholder User Icon
        self.user_icon = ctk.CTkLabel(self.profile_frame, text="", width=50, height=50, fg_color="#3B8ED0", corner_radius=25) 
        # Note: True circular images need Pillow Masking, simple rounded corner label is a good proxy or use CTkImage with mask.
        self.user_icon.pack(side="left")
        
        self.username_label = ctk.CTkLabel(self.profile_frame, text=self.username, font=("Arial", 18, "bold"))
        self.username_label.pack(side="left", padx=10)

        # Active Chats List (Static for now as server doesn't broadcast user list)
        self.chat_list_label = ctk.CTkLabel(self.sidebar_frame, text="Active Chats", anchor="w", font=("Arial", 12, "bold"), text_color="gray")
        self.chat_list_label.pack(padx=20, pady=(20, 10), fill="x")

        # Global Chat Item
        self.global_chat_btn = ctk.CTkButton(self.sidebar_frame, text="Global Chat", fg_color=("#3B8ED0", "#1f538d"), height=40, anchor="w")
        self.global_chat_btn.pack(padx=10, pady=5, fill="x")


        # --- Chat Area ---
        self.chat_area_frame = ctk.CTkFrame(self, corner_radius=0, fg_color=("white", "#1a1a1a")) # Light/Dark mode bg
        self.chat_area_frame.grid(row=0, column=1, sticky="nsew")
        
        self.chat_area_frame.grid_rowconfigure(1, weight=1) # Messages area expands
        self.chat_area_frame.grid_columnconfigure(0, weight=1)

        # Header
        self.chat_header = ctk.CTkFrame(self.chat_area_frame, height=60, corner_radius=0, fg_color="transparent")
        self.chat_header.grid(row=0, column=0, sticky="ew")
        self.header_label = ctk.CTkLabel(self.chat_header, text="Global Chat", font=("Arial", 16, "bold"))
        self.header_label.pack(side="left", padx=20, pady=15)
        
        # Messages Scrollable Area
        self.messages_scroll = ctk.CTkScrollableFrame(self.chat_area_frame, fg_color="transparent")
        self.messages_scroll.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        self.messages_scroll.grid_columnconfigure(0, weight=1)

        # Input Area
        self.input_frame = ctk.CTkFrame(self.chat_area_frame, height=60, corner_radius=0, fg_color="transparent")
        self.input_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=20)
        
        self.message_entry = ctk.CTkEntry(self.input_frame, placeholder_text="Type a message...", height=40, corner_radius=20)
        self.message_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.message_entry.bind("<Return>", lambda event: self.send_message())

        self.send_btn = ctk.CTkButton(self.input_frame, text="Send", width=80, height=40, corner_radius=20, command=self.send_message)
        self.send_btn.pack(side="right")

    def display_message(self, message, is_self=False):
        """Adds a message bubble to the scrollable frame."""
        # Check if message is system message or user message
        if ": " in message:
            sender, msg_text = message.split(": ", 1)
        else:
            sender = "System"
            msg_text = message

        # Determine alignment and color
        if sender == self.username:
            is_self = True
        
        # Bubble Container
        bubble_frame = ctk.CTkFrame(self.messages_scroll, fg_color="transparent")
        bubble_frame.pack(fill="x", pady=5)

        if is_self:
            # Self: Right aligned, Blue
            justify = "right"
            anchor = "e"
            color = "#3B8ED0" # Blue
            text_color = "white"
            bubble_anchor = "e"
            margin_left = 50
            margin_right = 10
        else:
             # Others: Left aligned, Gray
            justify = "left"
            anchor = "w"
            color = ("#E5E5EA", "#333333") # Light Gray / Dark Gray
            text_color = ("black", "white")
            bubble_anchor = "w"
            margin_left = 10
            margin_right = 50

        # Optional: Sender Name (if not self)
        if not is_self and sender != "System":
             name_label = ctk.CTkLabel(bubble_frame, text=sender, font=("Arial", 10), text_color="gray")
             name_label.pack(anchor=anchor, padx=margin_left)

        # Message Bubble
        message_label = ctk.CTkLabel(
            bubble_frame, 
            text=msg_text, 
            fg_color=color, 
            text_color=text_color,
            corner_radius=15,
            font=("Arial", 14),
            wraplength=400, # Wrap text
            pady=10,
            padx=15
        )
        message_label.pack(anchor=anchor, padx=(margin_left, margin_right))
        
        # Auto scroll to bottom
        self.after(10, self._scroll_to_bottom)

    def _scroll_to_bottom(self):
        self.messages_scroll._parent_canvas.yview_moveto(1.0)

    def send_message(self):
        msg = self.message_entry.get().strip()
        if not msg:
            return
        
        if self.client:
            self.client.sendall(msg.encode())
            
            # Manually display own message immediately (Server broadcasts back usually, but Good UX shows it immediately)
            # However, provided existing server broadcasts to self too. 
            # If server broadcasts to everyone including sender:
            # We should wait for server response to avoid duplicate.
            # Looking at backend: `brodacast` sends to all `active_clients`. "You" are in active_clients.
            # So I should NOT display it here manually, or I will get duplicates.
            # I will just clear the entry.
            
            self.message_entry.delete(0, 'end')

    def receive_messages(self):
        while self.is_connected:
            try:
                message = self.client.recv(1024).decode('utf-8')
                if message:
                    # Update GUI on main thread
                    # self.after is thread-safe in Tkinter (mostly), using it to schedule
                    self.after(0, lambda: self.display_message(message))
            except:
                self.is_connected = False
                self.after(0, lambda: self.display_message("System: Disconnected from server."))
                break

if __name__ == "__main__":
    app = ChatClient()
    app.mainloop()
