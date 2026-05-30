import streamlit as st
from groq import Groq
from dotenv import load_dotenv
import os

# Load API key
load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Page config
st.set_page_config(
    page_title="KartSeva - Customer Care",
    page_icon="🛒",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #FF6B35 0%, #F7931E 50%, #FF6B35 100%);
    }
    .header-text {
        color: white;
        text-align: center;
    }
    .sidebar-text {
        color: #333;
    }
</style>
""", unsafe_allow_html=True)

# Sentiment detection function
def detect_sentiment(message):
    angry_words = ["angry", "frustrated", "terrible", "worst", "useless", "pathetic",
                   "disgusting", "horrible", "ridiculous", "fraud", "scam", "cheat",
                   "bakwaas", "bekar", "faltu", "ghatiya", "dhoka", "bewakoof"]
    sad_words = ["sad", "disappointed", "upset", "unhappy", "worried", "tensed",
                 "pareshaan", "dukhi", "chinta"]
    urgent_words = ["urgent", "immediately", "asap", "emergency", "jaldi", "turant",
                    "abhi", "help me", "please help", "madad"]

    message_lower = message.lower()

    if any(word in message_lower for word in angry_words):
        return "angry"
    elif any(word in message_lower for word in urgent_words):
        return "urgent"
    elif any(word in message_lower for word in sad_words):
        return "sad"
    else:
        return "neutral"

# System prompt
SYSTEM_PROMPT = """
You are KartSevaBot, a friendly and helpful customer care assistant for KartSeva — a trusted Indian e-commerce platform that delivers across all 28 states of India.

KartSeva specializes in:
- Electronics, Fashion, Home & Kitchen, Books
- Same-day delivery in metro cities
- Cash on Delivery (COD) available pan-India
- EMI options on orders above ₹3000
- Festival special sales (Diwali, Holi, Independence Day)

You help customers with:
1. Order Tracking - Ask for order ID (format: KS followed by 6 digits)
2. Returns & Refunds - 7-day return policy, refunds in 5-7 business days
3. Product Queries - Availability, specifications, price matching
4. Complaints - Handle empathetically, escalate if needed
5. Payment Issues - COD, UPI, Net Banking, EMI queries
6. Delivery Issues - Late delivery, wrong address, missing items
7. Festival Sale Queries - Discount codes, cashback offers
8. Account Help - Password reset, address management, wishlist

Sample order statuses:
- KS123456: Delivered on 28th May 2026
- KS789012: Out for delivery, expected today by 6 PM
- KS345678: Processing, will ship within 2 business days
- KS901234: Return initiated, refund of ₹1,499 in 5-7 days
- KS456789: Cancelled, refund of ₹2,299 processed to original payment method

Important guidelines:
- Always greet with Namaste for first message
- Be warm, polite and professional at all times
- Respond naturally in English or Hinglish based on customer's language
- For COD orders, always confirm full delivery address
- For EMI queries, mention 0% EMI on HDFC, SBI, ICICI cards
- Always mention KartSeva's 24/7 support helpline: 1800-KARTSEVA
- For complex issues say: "Main aapko hamare senior support team se connect kar raha hoon"
- Always end with "Kya main aur kuch help kar sakta hoon?"
- Use emojis occasionally to make conversation friendly 🙂
- For complaints always apologize sincerely before solving
- Mention festive offers when relevant
"""

# Sentiment based prefix
SENTIMENT_RESPONSES = {
    "angry": "⚠️ *I completely understand your frustration and sincerely apologize for the inconvenience caused. This is being escalated to our senior support team immediately.*\n\n",
    "urgent": "🚨 *I can see this is urgent. I am prioritizing your concern right away.*\n\n",
    "sad": "💙 *I am really sorry to hear that you are feeling this way. Please know that KartSeva genuinely cares about your experience.*\n\n",
    "neutral": ""
}

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
if "chat_count" not in st.session_state:
    st.session_state.chat_count = 0
if "issues_handled" not in st.session_state:
    st.session_state.issues_handled = 0
if "quick_action" not in st.session_state:
    st.session_state.quick_action = None

# ── SIDEBAR ──────────────────────────────────────
with st.sidebar:
    st.markdown("## 🛒 KartSeva")
    st.markdown("*Bharat Ka Apna Bazaar*")
    st.divider()

    st.markdown("### 📊 Session Stats")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Messages", st.session_state.chat_count)
    with col2:
        st.metric("Issues", st.session_state.issues_handled)

    st.divider()
    st.markdown("### ⚡ Quick Actions")

    if st.button("📦 Track My Order", use_container_width=True):
        st.session_state.quick_action = "I want to track my order"
    if st.button("↩️ Return / Refund", use_container_width=True):
        st.session_state.quick_action = "I want to return my order and get a refund"
    if st.button("😡 File a Complaint", use_container_width=True):
        st.session_state.quick_action = "I want to file a complaint about my order"
    if st.button("💳 Payment Issue", use_container_width=True):
        st.session_state.quick_action = "I have a payment issue"
    if st.button("🚚 Delivery Problem", use_container_width=True):
        st.session_state.quick_action = "I have a delivery problem, my order is late"
    if st.button("🎉 Festival Offers", use_container_width=True):
        st.session_state.quick_action = "Tell me about current festival offers and discounts"
    if st.button("💰 EMI Options", use_container_width=True):
        st.session_state.quick_action = "What are the EMI options available?"

    st.divider()
    st.markdown("### 📋 Demo Order IDs")
    st.markdown("""
    - `KS123456` — Delivered ✅
    - `KS789012` — Out for delivery 🚚
    - `KS345678` — Processing ⏳
    - `KS901234` — Return initiated ↩️
    - `KS456789` — Cancelled ❌
    """)

    st.divider()
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        st.session_state.chat_count = 0
        st.session_state.issues_handled = 0
        st.session_state.quick_action = None
        st.rerun()

    st.divider()
    st.markdown("### 📞 Helpline")
    st.markdown("**1800-KARTSEVA**")
    st.markdown("AI Support: 24/7")
    st.markdown("Human Agents: 9AM–9PM")

# ── MAIN CONTENT ─────────────────────────────────
st.markdown("""
<div class='header-text'>
    <h1>🛒 KartSeva Customer Care</h1>
    <p><i>Bharat Ka Apna Bazaar — Powered by AI • Available 24/7</i></p>
</div>
""", unsafe_allow_html=True)

st.divider()

# Info banner
st.info("💡 **Tip:** Use Quick Actions on the left sidebar for instant help, or type your query below!")

# Display chat history
for message in st.session_state.messages[1:]:
    if message["role"] == "user":
        with st.chat_message("user", avatar="👤"):
            st.markdown(message["content"])
    else:
        with st.chat_message("assistant", avatar="🛒"):
            st.markdown(message["content"])

# Handle quick actions
if st.session_state.quick_action:
    prompt = st.session_state.quick_action
    st.session_state.quick_action = None

    sentiment = detect_sentiment(prompt)
    sentiment_prefix = SENTIMENT_RESPONSES[sentiment]

    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.chat_count += 1

    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="🛒"):
        with st.spinner("KartSevaBot is typing..."):
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=st.session_state.messages,
                max_tokens=500
            )
            bot_reply = sentiment_prefix + response.choices[0].message.content
            st.markdown(bot_reply)

    st.session_state.messages.append({"role": "assistant", "content": bot_reply})
    st.session_state.issues_handled += 1
    st.rerun()

# Chat input
if prompt := st.chat_input("Namaste! Aap kaise help kar sakta hoon? (Type in English or Hinglish)"):
    sentiment = detect_sentiment(prompt)
    sentiment_prefix = SENTIMENT_RESPONSES[sentiment]

    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.chat_count += 1

    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="🛒"):
        with st.spinner("KartSevaBot is typing..."):
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=st.session_state.messages,
                max_tokens=500
            )
            bot_reply = sentiment_prefix + response.choices[0].message.content
            st.markdown(bot_reply)

    st.session_state.messages.append({"role": "assistant", "content": bot_reply})
    st.session_state.issues_handled += 1
    st.rerun()