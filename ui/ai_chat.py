
import os

import streamlit as st
from dotenv import load_dotenv
from langchain_groq import ChatGroq

from commerce.catalog import get_all_products

load_dotenv()

MODEL_NAME = "openai/gpt-oss-20b"


def get_product_context():

    products = get_all_products()

    if not products:
        return "No product information is currently available."

    product_lines = []

    for product in products:

        product_lines.append(
            f"""
Product: {product.get('name', 'Unknown')}
Category: {product.get('category', 'General')}
Description: {product.get('description', 'Not available')}
Price: AED {product.get('price_aed', 0)} 
Available Stock: {product.get('stock_quantity', 'Unknown')}
"""
        )

    return "\n".join(product_lines)


def get_ai_response(messages):

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise RuntimeError("AI service configuration is unavailable.")

    llm = ChatGroq(
        model=MODEL_NAME,
        temperature=0.3,
        api_key=api_key
    )

    product_context = get_product_context()

    system_prompt = f"""
You are Sentinel AI, an intelligent ceramic shopping assistant.

YOUR RESPONSIBILITIES:
- Answer questions about ceramic products.
- Explain product features and categories.
- Compare available products.
- Recommend products based on customer requirements.
- Answer general shopping questions.

PRODUCT CATALOGUE:
{product_context}

IMPORTANT RULES:
1. Use the catalogue as the source of truth for product information.
2. Display all prices in AED.
3. Never invent products, prices or stock availability.
4. If information is unavailable, say so clearly.
5. Never claim an order has been placed or payment completed.
6. Never claim a refund has been processed.
7. Do not access or reveal private customer information.
8. For order-specific questions, direct customers to log in
   to their Customer Portal.
9. Be friendly, professional and concise.
10. Do not mention internal database credentials or secrets.
"""

    conversation = [
        ("system", system_prompt)
    ]

    for message in messages[-12:]:

        conversation.append((
            message["role"],
            message["content"]
        ))

    response = llm.invoke(conversation)

    return response.content.strip()


def render_ai_chat():

    st.markdown("## 🤖 Chat with Sentinel AI")

    st.caption(
        "Your intelligent assistant for ceramic products and shopping."
    )

    if "ai_chat_messages" not in st.session_state:
        st.session_state.ai_chat_messages = [
            {
                "role": "assistant",
                "content": (
                    "Hello! 👋 I'm Sentinel AI. "
                    "I can help you explore ceramic products, "
                    "compare prices and find the right products "
                    "for your requirements. What are you looking for?"
                )
            }
        ]

    # DISPLAY CHAT HISTORY

    for message in st.session_state.ai_chat_messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # CHAT INPUT

    prompt = st.chat_input(
        "Ask Sentinel AI about ceramic products..."
    )

    if prompt:

        st.session_state.ai_chat_messages.append({
            "role": "user",
            "content": prompt
        })

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):

            with st.spinner("Sentinel AI is thinking..."):

                try:

                    answer = get_ai_response(
                        st.session_state.ai_chat_messages
                    )

                    st.markdown(answer)

                    st.session_state.ai_chat_messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception:
                    st.error(
                        "Sentinel AI is temporarily unavailable. "
                        "Please try again."
                    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "Clear Conversation",
            use_container_width=True
        ):

            st.session_state.ai_chat_messages = [
                {
                    "role": "assistant",
                    "content": (
                        "Hello! 👋 I'm Sentinel AI. "
                        "How can I help you today?"
                    )
                }
            ]

            st.rerun()

    with col2:

        if st.button(
            "← Back to Home",
            use_container_width=True
        ):

            st.session_state["app_view"] = "landing"
            st.rerun()
