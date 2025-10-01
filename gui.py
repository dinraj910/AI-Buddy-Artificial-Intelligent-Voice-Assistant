import tkinter as tk
from tkinter import scrolledtext, messagebox
from speech_utils import listen, speak, speak_blocking, reset_tts_engine
from ai_buddy import AIBuddyAI
import os

class AIBuddyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("My AI Buddy - Voice Assistant")
        self.root.geometry("800x600")
        self.root.minsize(600, 400)  # Minimum size
        self.root.resizable(True, True)  # Allow resizing
        
        # Configure window for better stability and prevent crashes
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Configure grid weights for proper resizing
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        try:
            # Load background image first
            self.load_background()
            
            # AI instance (using Groq free model)
            self.ai = AIBuddyAI(model="groq")
            
            # Check API status
            api_status = self.ai.check_api_status()
            print(f"API Status: {api_status}")

            # Create main container frame that adjusts with window size
            self.main_frame = tk.Frame(root, bg="")
            self.main_frame.grid(row=0, column=0, sticky="nsew", padx=15, pady=15)
            
            # Configure main frame grid weights
            self.main_frame.grid_rowconfigure(0, weight=1)
            self.main_frame.grid_columnconfigure(0, weight=1)
            
            # Create a highly transparent frame for the text area
            self.text_frame = tk.Frame(
                self.main_frame, 
                bg="#000000",  # Very transparent background
                relief="flat",
                bd=0
            )
            self.text_frame.grid(row=0, column=0, sticky="nsew", pady=(0, 20))
            
            # Configure text frame grid weights
            self.text_frame.grid_rowconfigure(0, weight=1)
            self.text_frame.grid_columnconfigure(0, weight=1)
            
            # Text area with improved transparency and modern fonts
            self.text_area = scrolledtext.ScrolledText(
                self.text_frame, 
                wrap=tk.WORD,
                font=("Segoe UI", 13, "normal"),  # Modern, readable font
                bg="#0d1117",  # Very dark but visible background (GitHub dark style)
                fg="#f0f6fc",  # Light text for contrast
                insertbackground="#58a6ff",  # Blue cursor
                relief="flat",
                borderwidth=0,
                highlightthickness=0,
                selectbackground="#1f6feb",  # Blue selection
                selectforeground="#ffffff",
                padx=10,
                pady=8
            )
            self.text_area.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
            
            # Load mic icon
            self.load_mic_icon()

            # Button container frame
            self.button_frame = tk.Frame(self.main_frame, bg="")
            self.button_frame.grid(row=1, column=0, sticky="ew", pady=5)
            
            # Configure button frame grid weights
            self.button_frame.grid_columnconfigure(0, weight=1)
            self.button_frame.grid_columnconfigure(1, weight=0)

            # Main talk button with improved styling
            self.talk_button = tk.Button(
                self.button_frame, 
                text="🎤 Talk to AI", 
                font=("Segoe UI", 15, "bold"),
                bg="#238636", 
                fg="white", 
                command=self.on_talk,
                relief="flat", 
                bd=0, 
                padx=25, 
                pady=15,
                activebackground="#2ea043",
                activeforeground="white",
                cursor="hand2"
            )
            self.talk_button.grid(row=0, column=0, sticky="ew", padx=(0, 10))

            # Add TTS Reset button with improved styling
            self.reset_button = tk.Button(
                self.button_frame,
                text="🔄 Fix Audio",
                font=("Segoe UI", 11, "normal"),
                bg="#fd7e14",
                fg="white",
                command=self.reset_tts,
                relief="flat",
                bd=0,
                padx=20,
                pady=12,
                activebackground="#e8590c",
                activeforeground="white",
                cursor="hand2"
            )
            self.reset_button.grid(row=0, column=1)

            # Add initial greeting with API status
            if "❌" in api_status:
                self.text_area.insert(tk.END, "🤖 AI: Hey! I need a Groq API key to work at full power.\n")
                self.text_area.insert(tk.END, "💡 Good news: Groq is totally FREE! Get your key at:\n")
                self.text_area.insert(tk.END, "🔗 https://console.groq.com/keys\n\n")
                self.text_area.insert(tk.END, f"📊 Status: {api_status}\n\n")
                self.text_area.insert(tk.END, "🗣️ But hey, I can still chat with you using my built-in responses! Try saying 'hello'\n")
            elif "⚠️" in api_status:
                self.text_area.insert(tk.END, "🤖 AI: Hey there! Having some API hiccups but I'm still here to chat!\n")
                self.text_area.insert(tk.END, f"📊 Status: {api_status}\n\n")
                self.text_area.insert(tk.END, "🗣️ Click the button and let's have a conversation!\n")
            else:
                self.text_area.insert(tk.END, "🤖 AI: Hey there! I'm powered by Groq and ready for some great conversations!\n")
                self.text_area.insert(tk.END, "✨ Free AI active - we can chat as much as you want!\n")
                self.text_area.insert(tk.END, "🗣️ Hit that button and let's talk!\n\n")
                
            # Configure text colors for different message types (better contrast)
            self.text_area.tag_configure("user", foreground="#58a6ff", font=("Segoe UI", 13, "normal"))  # GitHub blue for user
            self.text_area.tag_configure("ai", foreground="#2ea043", font=("Segoe UI", 13, "normal"))    # GitHub green for AI
            self.text_area.tag_configure("system", foreground="#f85149", font=("Segoe UI", 12, "italic")) # GitHub red for system
            
        except Exception as e:
            messagebox.showerror("Initialization Error", f"Failed to initialize app: {str(e)}")

    def on_closing(self):
        """Handle window closing gracefully"""
        try:
            self.root.quit()
            self.root.destroy()
        except:
            pass

    def load_background(self):
        """Set a clean default background"""
        try:
            # Use a clean dark theme background
            self.root.config(bg="#0d1117")  # GitHub dark theme
            print("✅ Using clean dark theme background")
        except Exception as e:
            print(f"Could not set background: {e}")
            self.root.config(bg="#0d1117")  # Fallback

    def load_mic_icon(self):
        """Use emoji instead of icon file"""
        # We'll just use the emoji in the button text
        pass

    def reset_tts(self):
        """Reset the TTS engine if it stops working"""
        try:
            self.reset_button.config(state="disabled", text="🔄 Fixing...")
            self.root.update()
            
            reset_tts_engine()
            
            self.text_area.insert(tk.END, "🔧 TTS engine reset successfully!\n", "system")
            self.text_area.see(tk.END)
            
            # Test the TTS
            speak("Audio is working again!")
            
        except Exception as e:
            self.text_area.insert(tk.END, f"❌ TTS reset failed: {e}\n", "system")
        finally:
            self.reset_button.config(state="normal", text="🔄 Fix Audio")

    def on_talk(self):
        try:
            self.talk_button.config(state="disabled", text="🎤 Listening...")
            self.root.update()
            
            user_input = listen()
            
            if not user_input:
                self.text_area.insert(tk.END, "❓ Hmm, didn't catch that. Try again!\n", "system")
                return
                
            # Insert user message with blue color
            self.text_area.insert(tk.END, f"👤 You: {user_input}\n", "user")
            self.text_area.see(tk.END)
            self.root.update()
            
            self.talk_button.config(text="🤖 Thinking...")
            self.root.update()
            
            ai_response = self.ai.get_response(user_input)
            
            # Insert AI response with green color
            self.text_area.insert(tk.END, f"🤖 AI: {ai_response}\n\n", "ai")
            self.text_area.see(tk.END)
            self.root.update()
            
            # Use blocking speech to ensure it completes
            self.talk_button.config(text="🗣️ Speaking...")
            self.root.update()
            
            speak_blocking(ai_response)
            
        except Exception as e:
            error_msg = f"Error during conversation: {str(e)}"
            self.text_area.insert(tk.END, f"❌ Error: {error_msg}\n", "system")
            messagebox.showerror("Error", error_msg)
        finally:
            self.talk_button.config(state="normal", text="🎤 Talk to AI")

if __name__ == "__main__":
    try:
        root = tk.Tk()
        app = AIBuddyApp(root)
        root.mainloop()
    except Exception as e:
        print(f"Critical error: {e}")
        if 'root' in locals():
            messagebox.showerror("Critical Error", f"Application failed to start: {str(e)}")
