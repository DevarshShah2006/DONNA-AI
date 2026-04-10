import customtkinter as ctk
import threading
from datetime import datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from main import DonnaAssistant

class DonnaHUD(ctk.CTk):
    """
    Cinematic HUD interface for Donna AI
    - Aurora visualizer center stage
    - Glassmorphism chat panel
    - Minimalist controls
    """
    
    def __init__(self, assistant: 'DonnaAssistant'):
        super().__init__()
        self.assistant = assistant
        self.current_state = "idle"
        
        # Window config
        self.title("DONNA")
        self.geometry("1000x800")
        self.configure(fg_color="#020202")
        
        # Fonts
        self.font_mono = ctk.CTkFont(family="SF Mono", size=11)
        self.font_ui = ctk.CTkFont(family="Helvetica Neue", size=13)
        self.font_title = ctk.CTkFont(family="Helvetica Neue", size=14, weight="bold")
        
        self.setup_ui()
        
    def setup_ui(self):
        """Build interface"""
        # Grid setup
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Header
        header = ctk.CTkFrame(self, fg_color="#0a0a0a", height=40, corner_radius=0)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        
        self.status_label = ctk.CTkLabel(
            header,
            text="● DONNA // STANDBY",
            font=self.font_mono,
            text_color="#22c55e"
        )
        self.status_label.pack(side="left", padx=20, pady=10)
        
        # Voice toggle
        self.voice_btn = ctk.CTkButton(
            header,
            text="🎤",
            width=35,
            height=35,
            corner_radius=17,
            fg_color="#1f1f1f",
            hover_color="#333333",
            command=self.toggle_listen
        )
        self.voice_btn.pack(side="right", padx=20, pady=2)
        
        # Main content
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.grid(row=1, column=0, sticky="nsew")
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(0, weight=1)
        
        # Aurora Visualizer
        from .aurora_ring import AuroraRing
        self.visualizer = AuroraRing(content, size=450)
        self.visualizer.place(relx=0.5, rely=0.35, anchor="center")
        
        # State indicator
        self.state_text = ctk.CTkLabel(
            content,
            text="READY",
            font=self.font_title,
            text_color="#444444"
        )
        self.state_text.place(relx=0.5, rely=0.65, anchor="center")
        
        # Chat Panel (Glassmorphism)
        chat_frame = ctk.CTkFrame(
            content,
            fg_color="#0f0f0f",
            corner_radius=20,
            border_width=1,
            border_color="#222222"
        )
        chat_frame.place(relx=0.5, rely=0.82, relwidth=0.85, relheight=0.28, anchor="center")
        
        # Chat text
        self.chat_box = ctk.CTkTextbox(
            chat_frame,
            font=self.font_ui,
            fg_color="transparent",
            text_color="#e5e5e5",
            scrollbar_button_color="#333333",
            wrap="word"
        )
        self.chat_box.pack(fill="both", expand=True, padx=15, pady=15)
        self.chat_box.configure(state="disabled")
        
        # Input area
        input_frame = ctk.CTkFrame(self, fg_color="#0a0a0a", height=70, corner_radius=0)
        input_frame.grid(row=2, column=0, sticky="ew")
        input_frame.grid_propagate(False)
        input_frame.grid_columnconfigure(0, weight=1)
        
        self.input_entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="Type your message to Donna...",
            font=self.font_ui,
            fg_color="#1a1a1a",
            text_color="#ffffff",
            placeholder_text_color="#555555",
            border_color="#333333",
            corner_radius=25,
            height=45
        )
        self.input_entry.grid(row=0, column=0, sticky="ew", padx=20, pady=12)
        self.input_entry.bind("<Return>", lambda e: self.send_message())
        
        send_btn = ctk.CTkButton(
            input_frame,
            text="→",
            width=45,
            height=45,
            corner_radius=22,
            fg_color="#8B5CF6",
            hover_color="#7c3aed",
            font=ctk.CTkFont(size=20),
            command=self.send_message
        )
        send_btn.grid(row=0, column=1, padx=(0, 20), pady=12)
        
    def set_state(self, state: str):
        """Update UI state"""
        self.current_state = state
        self.visualizer.update_state(state)
        
        colors = {
            "idle": "#444444",
            "listening": "#ec4899",
            "speaking": "#06b6d4",
            "thinking": "#3b82f6"
        }
        labels = {
            "idle": "READY",
            "listening": "LISTENING",
            "speaking": "SPEAKING",
            "thinking": "PROCESSING"
        }
        
        self.state_text.configure(text=labels.get(state, "").upper())
        self.state_text.configure(text_color=colors.get(state, "#444444"))
        
        if state == "listening":
            self.status_label.configure(text="● DONNA // ACTIVE", text_color="#ec4899")
        else:
            self.status_label.configure(text="● DONNA // ONLINE", text_color="#22c55e")
            
    def toggle_listen(self):
        """Toggle voice listening"""
        if self.current_state == "listening":
            self.set_state("idle")
        else:
            self.set_state("listening")
            threading.Thread(target=self.listen_thread, daemon=True).start()
            
    def listen_thread(self):
        """Background listening"""
        text = self.assistant.voice.listen()
        if text:
            self.after(0, lambda: self.process_input(text))
        else:
            self.after(0, lambda: self.set_state("idle"))
            
    def send_message(self):
        """Send text message"""
        text = self.input_entry.get().strip()
        if text:
            self.input_entry.delete(0, "end")
            self.process_input(text)
            
    def process_input(self, text: str):
        """Process and respond"""
        self.add_message("You", text, "#888888")
        self.set_state("thinking")
        
        threading.Thread(
            target=self.response_thread,
            args=(text,),
            daemon=True
        ).start()
        
    def response_thread(self, text: str):
        """Get AI response"""
        response = self.assistant.process_input(text)
        self.after(0, lambda: self.show_response(response))
        
    def show_response(self, response: str):
        """Display response"""
        self.set_state("speaking")
        self.add_message("Donna", response, "#8B5CF6")
        
        threading.Thread(
            target=lambda: (
                self.assistant.voice.speak(response),
                self.after(0, lambda: self.set_state("idle"))
            ),
            daemon=True
        ).start()
        
    def add_message(self, sender: str, text: str, color: str):
        """Add message to chat"""
        self.chat_box.configure(state="normal")
        
        time_str = datetime.now().strftime("%H:%M")
        
        self.chat_box.insert("end", f"{time_str} ", "time")
        self.chat_box.insert("end", f"{sender}: ", "sender")
        self.chat_box.insert("end", f"{text}\n\n", "msg")
        
        self.chat_box.tag_config("time", foreground="#444444", font=self.font_mono)
        self.chat_box.tag_config("sender", foreground=color, font=self.font_title)
        self.chat_box.tag_config("msg", foreground="#e5e5e5", font=self.font_ui)
        
        self.chat_box.see("end")
        self.chat_box.configure(state="disabled")
