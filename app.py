import streamlit as st
import datetime
import wikipedia
import random

st.set_page_config(page_title="TopGrade AI Assistant")

st.title("🤖 TopGrade AI Assistant")

# Store chat
if "chat" not in st.session_state:
    st.session_state.chat = []

# Joke function
def student_joke():
    jokes = [
        "Why did the student bring a ladder? To reach higher marks!",
        "Why do programmers love exams? Because they debug their knowledge!",
        "Why was the math book sad? Too many problems!"
    ]
    return random.choice(jokes)

# Command processing
def process_command(query):
    if "time" in query:
        return datetime.datetime.now().strftime("Time is %I:%M %p")

    elif "joke" in query:
        return student_joke()

    elif "who is" in query or "what is" in query:
        try:
            topic = query.replace("who is", "").replace("what is", "")
            return wikipedia.summary(topic, sentences=2)
        except:
            return "Couldn't find information."

    elif "clear" in query:
        st.session_state.chat = []
        return "Chat cleared"

    else:
        return "Sorry, I didn't understand"

# Input box
user_input = st.text_input("Type your message:")

if user_input:
    st.session_state.chat.append(("You", user_input))
    response = process_command(user_input.lower())
    st.session_state.chat.append(("Bot", response))

# Display chat
for sender, msg in st.session_state.chat:
    if sender == "You":
        st.markdown(f"**🟠 {sender}:** {msg}")
    else:
        st.markdown(f"**⚪ {sender}:** {msg}")