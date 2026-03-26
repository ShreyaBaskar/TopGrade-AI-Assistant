import threading
import datetime
import webbrowser
import time
import pyttsx3
import speech_recognition as sr
import random
import tkinter as tk
import wikipedia

# ---------------- Speech ----------------
engine = pyttsx3.init()
engine.setProperty("rate", 155)

voices = engine.getProperty('voices')
if len(voices) > 1:
    engine.setProperty('voice', voices[1].id)

def speak(text, update_cb=None):
    if update_cb:
        update_cb(text, "bot")
    engine.say(text)
    engine.runAndWait()

def listen(status_cb=None):
    r = sr.Recognizer()
    r.energy_threshold = 150

    try:
        with sr.Microphone() as source:
            if status_cb:
                status_cb("🎙️ Listening...")
            r.adjust_for_ambient_noise(source)
            audio = r.listen(source, timeout=5)

        if status_cb:
            status_cb("🧠 Thinking...")

        query = r.recognize_google(audio, language="en-in")
        return query.lower()

    except:
        return ""

# ---------------- Student Jokes ----------------
def student_joke():
    jokes = [
        "Why did the student bring a ladder? To reach higher marks!",
        "Why do programmers love exams? Because they debug their knowledge!",
        "Why was the math book sad? Too many problems!",
        "Why do students sleep early? To dream about attendance!",
        "Why did the student fail? Because Ctrl+C and Ctrl+V didn’t work!"
    ]
    return random.choice(jokes)

# ---------------- Commands ----------------
def process_command(query, speak_fn, username):
    if "time" in query:
        speak_fn(datetime.datetime.now().strftime("Time is %I:%M %p"))

    elif "youtube" in query:
        webbrowser.open("https://youtube.com")
        speak_fn("Opening YouTube")

    elif "joke" in query:
        speak_fn(student_joke())

    elif "who is" in query or "what is" in query:
        try:
            speak_fn("Searching Wikipedia...")
            topic = query.replace("who is", "").replace("what is", "")
            result = wikipedia.summary(topic, sentences=2)
            speak_fn(result)
        except:
            speak_fn("Sorry, I couldn't find information.")

    elif "clear chat" in query:
        speak_fn("Clearing chat")
        return "CLEAR"

    elif "exit" in query:
        speak_fn(f"Goodbye {username}!")
        return False

    else:
        speak_fn("Sorry, I didn't understand")

    return True

# ---------------- UI ----------------
class App:
    def __init__(self, root, name):
        self.username = name
        self.root = root
        self.root.title("TopGrade AI Assistant")
        self.root.geometry("900x600")
        self.root.configure(bg="#E5E7EB")

        self.is_listening = False

        # Top Bar
        top = tk.Frame(root, bg="#FF7A00", height=60)
        top.pack(fill="x")

        tk.Label(
            top,
            text="🤖 TopGrade AI Assistant",
            bg="#FF7A00",
            fg="white",
            font=("Segoe UI", 16, "bold")
        ).pack(pady=15)

        # Scrollable Chat
        container = tk.Frame(root, bg="#E5E7EB")
        container.pack(fill="both", expand=True, padx=20, pady=10)

        canvas = tk.Canvas(container, bg="#E5E7EB", highlightthickness=0)
        scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)

        self.chat_frame = tk.Frame(canvas, bg="#E5E7EB")

        self.chat_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.chat_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.canvas = canvas

        # Status
        self.status = tk.StringVar()
        self.status.set("Idle")

        tk.Label(
            root,
            textvariable=self.status,
            bg="#E5E7EB",
            fg="#444",
            font=("Segoe UI", 10, "bold")
        ).pack()

        # Mic Button
        self.btn = tk.Button(
            root,
            text="🎤",
            bg="#FF7A00",
            fg="white",
            font=("Segoe UI", 20, "bold"),
            width=3,
            bd=0,
            command=self.toggle
        )
        self.btn.pack(pady=10)

        # Clear Chat Button
        self.clear_btn = tk.Button(
            root,
            text="🧹 Clear Chat",
            bg="#444",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            bd=0,
            command=self.clear_chat
        )
        self.clear_btn.pack(pady=5)

        # Welcome
        self.add_message(f"Welcome {self.username}! 🎉", "bot")

    def clear_chat(self):
        for widget in self.chat_frame.winfo_children():
            widget.destroy()

    # Chat UI (FIXED INDENTATION)
    def add_message(self, text, sender):
        container = tk.Frame(self.chat_frame, bg="#E5E7EB")
        container.pack(fill="x", pady=5)

        bubble = tk.Label(
            container,
            text="",
            wraplength=400,
            padx=20,
            pady=12,
            font=("Segoe UI", 11, "bold"),
            justify="left",
            bd=0,
            relief="flat"
        )

        if sender == "user":
            bubble.config(bg="#FF7A00", fg="white")
            bubble.pack(anchor="e", padx=10)
            bubble.config(text=text)
            bubble.config(highlightthickness=0)
            bubble.config(borderwidth=0)
        else:
            bubble.config(bg="white", fg="#000000")
            bubble.pack(anchor="w", padx=10)
            self.type_text(bubble, text)
            bubble.config(borderwidth=0)

        self.canvas.yview_moveto(1.0)

    def type_text(self, label, text):
        def animate(i=0):
            if i <= len(text):
                label.config(text=text[:i])
                self.root.after(20, animate, i + 1)
        animate()

    def toggle(self):
        if not self.is_listening:
            self.is_listening = True
            self.btn.config(text="⏹", bg="red")
            threading.Thread(target=self.loop).start()
        else:
            self.is_listening = False
            self.btn.config(text="🎤", bg="#FF7A00")

    def loop(self):
        speak(f"Hello {self.username}, how can I help you?",
              lambda t, s="bot": self.add_message(t, s))

        while self.is_listening:
            query = listen(self.update_status)

            if query:
                self.add_message(query, "user")

                def speak_fn(text):
                    speak(text, lambda t, s="bot": self.add_message(t, s))

                result = process_command(query, speak_fn, self.username)

                if result == "CLEAR":
                    self.clear_chat()
                elif result is False:
                    self.is_listening = False
                    break

            time.sleep(0.5)

    def update_status(self, msg):
        self.status.set(msg)

# ---------------- Login ----------------
def start_assistant(name):
    root = tk.Tk()
    app = App(root, name)
    root.mainloop()

def login():
    login_win = tk.Tk()
    login_win.title("TopGrade Login")

    # Centered bigger window
    screen_width = login_win.winfo_screenwidth()
    screen_height = login_win.winfo_screenheight()

    x = (screen_width // 2) - (600 // 2)
    y = (screen_height // 2) - (450 // 2)

    login_win.geometry(f"600x450+{x}+{y}")
    login_win.configure(bg="#E5E7EB")

    top = tk.Frame(login_win, bg="#FF7A00", height=60)
    top.pack(fill="x")

    tk.Label(
        top,
        text="🔐 TopGrade Login",
        bg="#FF7A00",
        fg="white",
        font=("Segoe UI", 14, "bold")
    ).pack(pady=15)

    frame = tk.Frame(login_win, bg="#E5E7EB")
    frame.pack(expand=True)

    tk.Label(
        frame,
        text="Enter your name",
        bg="#E5E7EB",
        font=("Segoe UI", 12, "bold")
    ).pack(pady=10)

    name_entry = tk.Entry(frame, font=("Segoe UI", 14), justify="center")
    name_entry.pack(pady=15, ipadx=20, ipady=8)

    def submit():
        name = name_entry.get().strip()
        if name:
            login_win.destroy()
            start_assistant(name)

    tk.Button(
        frame,
        text="Login",
        bg="#FF7A00",
        fg="white",
        font=("Segoe UI", 14, "bold"),
        bd=0,
        padx=30,
        pady=10,
        command=submit
    ).pack(pady=25)

    login_win.mainloop()

# ---------------- Run ----------------
login()