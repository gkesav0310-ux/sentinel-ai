
import os
import re

import streamlit as st
from dotenv import load_dotenv
from langchain_groq import ChatGroq

from commerce.catalog import get_all_products
from commerce.customer import track_customer_order

load_dotenv()

MODEL_NAME = "openai/gpt-oss-20b"


def get_product_context():

    products = get_all_products()

    product_lines = []

    for product in products:
        product_lines.append(
            f"""
Product: {product.get('name')}
Category: {product.get('category')}
Description: {product.get('description')}
Price: AED {product.get('price_aed')}
"""
        )

    return "\n".join(product_lines)


def find_order_number(message):

    match = re.search(
        r"\b[A-Z]{2,5}-[A-Z0-9-]+\b",
        message.upper()
    )

    return match.group(0) if match else None


def get_order_context(order_number):

    customer_id = st.session_state.get("customer_id")

    if not customer_id:
        return (
            "ORDER_ACCESS: CUSTOMER_NOT_LOGGED_IN. "
            "Ask the customer to log in before accessing order details."
        )

    try:
        result = track_customer_order(
            customer_id,
            order_number
        )

    except Exception:
        return "ORDER_ACCESS: TEMPORARILY_UNAVAILABLE."

    if not result:
        return (
            f"ORDER_ACCESS: NOT_FOUND. "
            f"Order {order_number} was not found in this customer's account."
        )

    order = result["order"]

    items = result["items"]
    events = result["events"]

    item_details = []

    for item in items:
        item_details.append(
            f"""
- Product: {item['product_name']}
  Quantity: {item['quantity']}
  Unit price: AED {item['unit_price_aed']}
  Line total: AED {item['line_total_aed']}
"""
        )

    event_details = []

    for event in events:
        event_details.append(
            f"""
- Status: {event['status']}
  Update: {event['note'] or 'No additional update'}
  Date: {event['created_at']}
"""
        )

    return f"""
VERIFIED CUSTOMER ORDER INFORMATION

Order number: {order['order_number']}
Current status: {order['status']}
Payment status: {order['payment_status']}

Order created: {order['created_at']}
Last updated: {order['updated_at']}
Expected delivery: {order['expected_delivery'] or 'Not provided'}

Shipping address: {order['shipping_address'] or 'Not provided'}

Products:
{''.join(item_details)}

Order total: AED {order['total_aed']}
Subtotal: AED {order['subtotal_aed']}
Shipping: AED {order['shipping_aed']}

ORDER EVENT HISTORY:
{''.join(event_details)}

This information was retrieved from the authenticated customer's
own account. Do not invent missing tracking information or dates.
"""


def get_ai_response(messages, order_context=""):

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise RuntimeError("AI service configuration unavailable.")

    llm = ChatGroq(
        model=MODEL_NAME,
        temperature=0.2,
        api_key=api_key
    )

    product_context = get_product_context()

    system_prompt = f"""
You are Sentinel AI, an intelligent ceramic shopping
and customer support assistant.

PRODUCT CATALOGUE:
{product_context}

VERIFIED ORDER INFORMATION:
{order_context or 'No order information was retrieved.'}

YOUR RESPONSIBILITIES:

1. Answer product questions and recommend products.
2. Explain order status using verified order information.
3. Explain expected delivery dates when available.
4. Summarize the complete order event history.
5. Explain payment status and item-level costs.
6. Help customers understand refund procedures.

STRICT RULES:

- Never invent order information, tracking events or delivery dates.
- Only discuss order details supplied in VERIFIED ORDER INFORMATION.
- If the customer is not logged in, explain that authentication
  is required to access private order details.
- If an order was not found, explain that it could not be found
  in the customer's account.
- Never reveal another customer's information.
- Never claim a refund has been approved or processed unless
  verified refund information explicitly confirms it.
- A refund recommendation is not a refund approval.
- Final refund decisions require authorized human review.
- Display all prices in AED.
- Be friendly, detailed, professional and helpful.
- Do not redirect customers unnecessarily when verified
  order information is already available.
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
        "Your intelligent ceramic shopping and customer support assistant."
    )

    if st.session_state.get("customer_id"):

        st.success(
            f"Logged in as {st.session_state.get('customer_name')}"
        )

    else:

        st.info(
            "You can explore products as a guest. "
            "Log in to access your personal order information."
        )

    if "ai_chat_messages" not in st.session_state:

        st.session_state.ai_chat_messages = [
            {
                "role": "assistant",
                "content": (
                    "Hello! 👋 I'm Sentinel AI. "
                    "I can help you explore ceramic products, "
                    "compare prices and track your orders. "
                    "What can I help you with today?"
                )
            }
        ]

    for message in st.session_state.ai_chat_messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input(
        "Ask about products, orders or delivery..."
    )

    if prompt:

        st.session_state.ai_chat_messages.append({
            "role": "user",
            "content": prompt
        })

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):

            with st.spinner("Sentinel AI is investigating..."):

                try:

                    order_number = find_order_number(prompt)

                    order_context = ""

                    if order_number:

                        order_context = get_order_context(
                            order_number
                        )

                    answer = get_ai_response(
                        st.session_state.ai_chat_messages,
                        order_context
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

        if st.button("Clear Conversation", use_container_width=True):

            st.session_state.ai_chat_messages = [
                {
                    "role": "assistant",
                    "content": "Hello! 👋 How can I help you today?"
                }
            ]

            st.rerun()

    with col2:

        if st.button("← Back to Home", use_container_width=True):

            st.session_state["app_view"] = "landing"
            st.rerun()
