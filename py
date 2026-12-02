import streamlit as st
from groq import APIError, AuthenticationError, Groq

st.title("Print Cost Calculator")

with st.form("print_order"):
    item = st.selectbox("Print item", ["Brochure", "Poster", "Postcard"])
    price = st.number_input("Price per copy (KRW)", min_value=0, value=2500, step=100)
    copies = st.number_input("Number of copies", min_value=1, value=10, step=1)
    api_key = st.text_input("Groq API key (for the savings tip)", type="password")
    submitted = st.form_submit_button("Calculate and get a tip")

if submitted:
    total = price * copies
    st.success(f"Total print cost: {total:,} KRW")

    if not api_key.strip():
        st.info("Enter your Groq API key to get a savings tip.")
        st.stop()

    prompt = (
        f"I plan to print {copies} copies of this item: {item}. "
        f"The price per copy is {price:,} KRW and the total is {total:,} KRW. "
        "Give one practical way to reduce the cost for this print order. "
        "Answer in English in at most two sentences. "
        "Avoid quoting unverified prices or savings amounts."
    )

    try:
        with st.spinner("Getting a savings tip..."):
            client = Groq(api_key=api_key.strip(), timeout=15.0, max_retries=0)
            response = client.chat.completions.create(
                model="openai/gpt-oss-20b",
                messages=[{"role": "user", "content": prompt}],
                max_completion_tokens=1024,
            )
        tip = (response.choices[0].message.content or "").strip()
        if tip:
            st.subheader("Savings tip from Groq")
            st.write(tip)
        else:
            st.warning("Groq returned an empty tip. Please try again.")
    except AuthenticationError:
        st.error("Check your Groq API key and try again.")
    except APIError:
        st.error("Groq could not process the request. Please try again shortly.")
