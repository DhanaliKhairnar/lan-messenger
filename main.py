import socket
import threading
import tkinter as tk
from tkinter import scrolledtext
import time
import random

# -----------------------------
# Network Configuration
# -----------------------------
BROADCAST_IP = "255.255.255.255"
PORT = 5000

# -----------------------------
# Colors for users
# -----------------------------
USER_COLORS = ["blue", "green", "purple", "orange", "red", "brown"]

# -----------------------------
# Socket Setup
# -----------------------------
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
sock.bind(("", PORT))


# -----------------------------
# GUI Application
# -----------------------------
class ChatApp:
    def __init__(self, root):
        self.root = root
        self.root.title("LAN Messenger - UDP Broadcast")

        # Name Input
        self.name = self.ask_username()
        self.color = random.choice(USER_COLORS)

        # Chat Box (Read Area)
        self.chat_area = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=60, height=20, font=("Arial", 12))
        self.chat_area.pack(padx=10, pady=10)
        self.chat_area.config(state=tk.DISABLED)

        # Input Box (Write Area)
        self.entry = tk.Entry(root, width=50, font=("Arial", 12))
        self.entry.pack(side=tk.LEFT, padx=10, pady=10)
        self.entry.bind("<Return>", self.send_message)

        # Send Button
        send_btn = tk.Button(root, text="Send", command=self.send_message, width=10, font=("Arial", 12))
        send_btn.pack(side=tk.LEFT)

        # Start receiving thread
        threading.Thread(target=self.receive_messages, daemon=True).start()

        # Notify others that a user joined
        self.broadcast_system_message(f"🔵 {self.name} joined the chat")

    # Ask user for name
    def ask_username(self):
        popup = tk.Toplevel()
        popup.title("Enter Name")
        tk.Label(popup, text="Your Name:", font=("Arial", 12)).pack(padx=10, pady=5)
        name_entry = tk.Entry(popup, font=("Arial", 12))
        name_entry.pack(padx=10, pady=5)

        username = tk.StringVar()

        def submit():
            username.set(name_entry.get())
            popup.destroy()

        tk.Button(popup, text="Start", command=submit, font=("Arial", 12)).pack(pady=10)
        popup.grab_set()
        popup.wait_window()
        return username.get()

    # Send message
    def send_message(self, event=None):
        text = self.entry.get().strip()
        if text == "":
            return

        timestamp = time.strftime("%H:%M:%S")
        message = f"{self.name}|{self.color}|{timestamp}|{text}"
        sock.sendto(message.encode(), (BROADCAST_IP, PORT))
        self.entry.delete(0, tk.END)

    # Receive messages
    def receive_messages(self):
        while True:
            data, addr = sock.recvfrom(2048)
            raw_msg = data.decode()

            # System message
            if raw_msg.startswith("SYSTEM|"):
                msg = raw_msg.replace("SYSTEM|", "")
                self.show_system_message(msg)
                continue

            # Parse normal messages
            try:
                name, color, timestamp, text = raw_msg.split("|")
                self.show_message(name, text, color, timestamp)
            except:
                continue

    # Display user message
    def show_message(self, name, text, color, timestamp):
        self.chat_area.config(state=tk.NORMAL)
        self.chat_area.insert(tk.END, f"{timestamp} ", "time")
        self.chat_area.insert(tk.END, f"{name}: ", color)
        self.chat_area.insert(tk.END, f"{text}\n")
        self.chat_area.config(state=tk.DISABLED)
        self.chat_area.yview(tk.END)

        # Apply tags for colors
        self.chat_area.tag_config(color, foreground=color)
        self.chat_area.tag_config("time", foreground="gray")

    # Broadcast system message
    def broadcast_system_message(self, msg):
        system_msg = f"SYSTEM|{msg}"
        sock.sendto(system_msg.encode(), (BROADCAST_IP, PORT))

    # Show system message locally
    def show_system_message(self, msg):
        self.chat_area.config(state=tk.NORMAL)
        self.chat_area.insert(tk.END, f"{msg}\n", "system")
        self.chat_area.config(state=tk.DISABLED)
        self.chat_area.yview(tk.END)
        self.chat_area.tag_config("system", foreground="red", font=("Arial", 12, "italic"))


# -----------------------------
# Start the App
# -----------------------------
root = tk.Tk()
app = ChatApp(root)
root.mainloop()
