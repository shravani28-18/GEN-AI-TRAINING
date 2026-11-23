
import json
from datetime import datetime
from pathlib import Path

import plotly.graph_objects as go
import requests
import streamlit as st

st.set_page_config(
    page_title="PashuSeva",
    page_icon="ðŸ„",
    layout="wide"
)
import os

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000") + "/ask"
METRICS_URL = API_URL.rsplit("/ask", 1)[0] + "/metrics"
BASE_DIR = Path(__file__).resolve().parent.parent
FEEDBACK_FILE = BASE_DIR / "data" / "feedback.json"

# Translate displayed numbers into Devanagari digits
def local_number(value, language):
    text = str(value)
    if language in ["मराठी", "हिंदी"]:
        digits = str.maketrans("0123456789", "०१२३४५६७८९")
        return text.translate(digits)
    return text


# All UI translations
TEXT = {
    "English": {
        "title": "🐄 PashuSeva",
        "subtitle": "Smart Animal Care Assistant",
        "animal": "Select Animal",
        "animals": ["Cow", "Buffalo", "Calf"],
        "feed_title": "🥬 Daily Feed Plate",
        "feed_note": "Estimated daily fodder guide for adult dairy animals.",
        "count": "Number of adult animals",
        "requirement": "Daily fodder requirement",
        "dry": "Dry Fodder",
        "legume": "Green Legume",
        "non_legume": "Green Non-legume",
        "total_green": "Total green fodder",
        "chart": "Daily Feed Plate",
        "water": "💧 Water Reminder: Keep clean drinking water available.",
        "mineral": "🧂 Mineral Mixture Reminder: Follow recommended NDDB feeding guidance.",
        "reference": "Reference: NDDB – Feeding of Dairy Animals",
        "guide": "Open NDDB Feeding Guide",
        "chat": "Ask your question",
        "placeholder": "Ask about feeding, diseases, vaccination...",
        "sources": "📚 Sources",
        "helpful": "👍 Helpful",
        "not_helpful": "👎 Not helpful",
        "thanks": "Thank you for your feedback!",
        "thinking": "Thinking...",
        "error": "Backend connection failed. Please check whether FastAPI is running.",
        "no_answer": "No answer received.",
        "range_note": "Actual needs depend on animal type, body weight and milk yield."
    },
    "मराठी": {
        "title": "🐄 पशुसेवा",
        "subtitle": "जनावरांच्या काळजीसाठी स्मार्ट सहाय्यक",
        "animal": "जनावर निवडा",
        "animals": ["गाय", "म्हैस", "वासरू"],
        "feed_title": "🥬 दैनिक चारा ताट",
        "feed_note": "प्रौढ दुग्धजन्य जनावरांसाठी अंदाजे दैनिक चारा मार्गदर्शन.",
        "count": "प्रौढ जनावरांची संख्या",
        "requirement": "दैनिक चाऱ्याची गरज",
        "dry": "सुका चारा",
        "legume": "द्विदल हिरवा चारा",
        "non_legume": "अद्विदल हिरवा चारा",
        "total_green": "एकूण हिरवा चारा",
        "chart": "दैनिक चारा ताट",
        "water": "💧 पाण्याची सूचना: जनावरांना नेहमी स्वच्छ पिण्याचे पाणी द्या.",
        "mineral": "🧂 खनिज मिश्रण: NDDB च्या शिफारशीनुसार खनिज मिश्रण द्या.",
        "reference": "संदर्भ: NDDB – दुग्धजन्य जनावरांचा आहार",
        "guide": "NDDB आहार मार्गदर्शक उघडा",
        "chat": "तुमचा प्रश्न विचारा",
        "placeholder": "खाद्य, आजार, लसीकरण याबद्दल विचारा...",
        "sources": "📚 संदर्भ स्रोत",
        "helpful": "👍 उपयुक्त",
        "not_helpful": "👎 उपयुक्त नाही",
        "thanks": "तुमच्या अभिप्रायाबद्दल धन्यवाद!",
        "thinking": "विचार करत आहे...",
        "error": "Backend कनेक्शन अयशस्वी. FastAPI सुरू आहे का ते तपासा.",
        "no_answer": "उत्तर मिळाले नाही.",
        "range_note": "प्रत्यक्ष गरज जनावराचा प्रकार, वजन आणि दूध उत्पादनावर अवलंबून असते."
    },
    "हिंदी": {
        "title": "🐄 पशुसेवा",
        "subtitle": "पशुओं की देखभाल के लिए स्मार्ट सहायक",
        "animal": "पशु चुनें",
        "animals": ["गाय", "भैंस", "बछड़ा"],
        "feed_title": "🥬 दैनिक चारा प्लेट",
        "feed_note": "वयस्क डेयरी पशुओं के लिए अनुमानित दैनिक चारा मार्गदर्शन।",
        "count": "वयस्क पशुओं की संख्या",
        "requirement": "दैनिक चारे की आवश्यकता",
        "dry": "सूखा चारा",
        "legume": "दलहनी हरा चारा",
        "non_legume": "गैर-दलहनी हरा चारा",
        "total_green": "कुल हरा चारा",
        "chart": "दैनिक चारा प्लेट",
        "water": "💧 पानी की सलाह: पशुओं को हमेशा साफ पीने का पानी दें।",
        "mineral": "🧂 खनिज मिश्रण: NDDB की सलाह के अनुसार खनिज मिश्रण दें।",
        "reference": "संदर्भ: NDDB – डेयरी पशुओं का आहार",
        "guide": "NDDB आहार मार्गदर्शिका खोलें",
        "chat": "अपना प्रश्न पूछें",
        "placeholder": "चारा, बीमारी, टीकाकरण के बारे में पूछें...",
        "sources": "📚 स्रोत",
        "helpful": "👍 उपयोगी",
        "not_helpful": "👎 उपयोगी नहीं",
        "thanks": "आपकी प्रतिक्रिया के लिए धन्यवाद!",
        "thinking": "सोच रहा है...",
        "error": "Backend से कनेक्शन नहीं हुआ। जाँचें कि FastAPI चल रहा है या नहीं।",
        "no_answer": "कोई उत्तर प्राप्त नहीं हुआ।",
        "range_note": "वास्तविक आवश्यकता पशु के प्रकार, वजन और दूध उत्पादन पर निर्भर करती है।"
    }
}

# Language selector
language = st.selectbox(
    "Select Language / \u092d\u093e\u0937\u093e \u0928\u093f\u0935\u0921\u093e / \u092d\u093e\u0937\u093e \u091a\u0941\u0928\u0947\u0902",
    ["English", "मराठी", "हिंदी"]
)

t = TEXT[language]

st.title(t["title"])
st.caption(t["subtitle"])

st.divider()

# Animal selection
animal_type = st.selectbox(
    t["animal"],
    t["animals"]
)

# Daily Feed Plate
st.divider()
st.subheader(t["feed_title"])
st.caption(t["feed_note"])

adult_count = st.number_input(
    t["count"],
    min_value=1,
    max_value=100,
    value=1,
    step=1
)

st.caption(
    f"{t['range_note']} "
    f"{local_number(adult_count, language)}"
)

# Estimated daily requirements per adult animal
dry_min = 4 * adult_count
dry_max = 6 * adult_count

green_min = 15 * adult_count
green_max = 20 * adult_count

# Midpoint used for chart
dry = 5 * adult_count
green = 17.5 * adult_count

# Green fodder ratio: legume : non-legume = 1 : 3
legume = green * 0.25
non_legume = green * 0.75

col1, col2 = st.columns(2)

with col1:
    st.markdown(f"### {t['requirement']}")

    st.metric(
        t["dry"],
        f"{local_number(dry_min, language)}–{local_number(dry_max, language)} kg"
    )

    st.metric(
        t["legume"],
        f"{local_number(round(green_min * 0.25, 1), language)}–"
        f"{local_number(round(green_max * 0.25, 1), language)} kg"
    )

    st.metric(
        t["non_legume"],
        f"{local_number(round(green_min * 0.75, 1), language)}–"
        f"{local_number(round(green_max * 0.75, 1), language)} kg"
    )

    st.caption(
        f"{t['total_green']}: "
        f"{local_number(green_min, language)}–"
        f"{local_number(green_max, language)} kg"
    )

with col2:
    st.markdown(f"### {t['chart']}")

    labels = [t["dry"], t["legume"], t["non_legume"]]
    values = [dry, legume, non_legume]

    custom_values = [
        f"{local_number(round(value, 1), language)} kg"
        for value in values
    ]

    fig = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,
                customdata=custom_values,
                hole=0,
                textinfo="percent",
                hovertemplate="%{label}<br>%{customdata}<extra></extra>"
            )
        ]
    )

    fig.update_layout(
        title=t["chart"],
        showlegend=True,
        margin={"t": 50, "b": 20, "l": 10, "r": 10}
    )

    st.plotly_chart(fig, use_container_width=True)

st.info(t["water"])
st.info(t["mineral"])

st.caption(t["reference"])

st.link_button(
    t["guide"],
    "https://nddb.coop/farmer/animal-nutrition/feeding-of-dairy-animals"
)

st.divider()


# Professional Analytics Dashboard
st.divider()
with st.expander("📊 PashuSeva Analytics Dashboard", expanded=False):
    st.caption("Live API monitoring and usage statistics")

    if st.button("🔄 Refresh Analytics"):
        st.session_state["refresh_analytics"] = True

    try:
        metrics_response = requests.get(METRICS_URL, timeout=10)
        metrics_response.raise_for_status()
        metrics = metrics_response.json()

        api_stats = metrics.get("api_requests", {})
        cache_stats = metrics.get("cache", {})

        col1, col2, col3 = st.columns(3)

        col1.metric("Total API Requests", api_stats.get("total_requests", 0))
        col2.metric("Successful Requests", api_stats.get("successful_requests", 0))
        col3.metric("Failed Requests", api_stats.get("failed_requests", 0))

        col4, col5, col6 = st.columns(3)

        col4.metric("Average Latency", f"{api_stats.get('average_latency_ms', 0)} ms")
        col5.metric("Cache Hit Rate", f"{cache_stats.get('hit_rate_percent', 0)}%")
        col6.metric("Cache Entries", cache_stats.get("entries", 0))

        st.subheader("Gemini Token Usage")

        token_col1, token_col2, token_col3 = st.columns(3)
        token_col1.metric("Input Tokens", api_stats.get("input_tokens", 0))
        token_col2.metric("Output Tokens", api_stats.get("output_tokens", 0))
        token_col3.metric("Total Tokens", api_stats.get("total_tokens", 0))

        chart_data = {
            "Request Type": ["Successful", "Failed", "Cache Hits", "Cache Misses"],
            "Count": [
                api_stats.get("successful_requests", 0),
                api_stats.get("failed_requests", 0),
                cache_stats.get("hits", 0),
                cache_stats.get("misses", 0),
            ],
        }

        st.subheader("Usage Overview")
        st.bar_chart(chart_data, x="Request Type", y="Count")

        st.caption("Metrics are in-memory and reset when the API process restarts.")

    except requests.exceptions.RequestException:
        st.warning("Analytics unavailable. Please check the API connection.")

# Chat section
st.subheader(t["chat"])

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for i, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message.get("citations"):
            with st.expander(t["sources"]):
                for citation in message["citations"]:
                    source = str(citation.get("source", "Unknown source"))
                    source_name = source.replace("\\", "/").rsplit("/", 1)[-1]
                    page = citation.get("page", "Unknown")
                    st.markdown(f"- **{source_name}** - Page {page}")

        if message["role"] == "assistant" and message.get("feedback") is None:
            col1, col2 = st.columns(2)

            with col1:
                if st.button(t["helpful"], key=f"up_{i}"):
                    message["feedback"] = "positive"

            with col2:
                if st.button(t["not_helpful"], key=f"down_{i}"):
                    message["feedback"] = "negative"

            if message.get("feedback"):
                FEEDBACK_FILE.parent.mkdir(parents=True, exist_ok=True)

                feedback_data = {
                    "timestamp": datetime.now().isoformat(),
                    "question": message.get("question", ""),
                    "answer": message["content"],
                    "feedback": message["feedback"]
                }

                existing_feedback = []

                if FEEDBACK_FILE.exists():
                    try:
                        existing_feedback = json.loads(
                            FEEDBACK_FILE.read_text(encoding="utf-8")
                        )
                    except json.JSONDecodeError:
                        existing_feedback = []

                existing_feedback.append(feedback_data)

                FEEDBACK_FILE.write_text(
                    json.dumps(
                        existing_feedback,
                        indent=2,
                        ensure_ascii=False
                    ),
                    encoding="utf-8"
                )

                st.success(t["thanks"])

# Chat input
question = st.chat_input(t["placeholder"])

if question:
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"), st.spinner(t["thinking"]):
        try:
            language_instruction = {
                "English": "Answer in English.",
                "\u092e\u0930\u093e\u0920\u0940": "\u0915\u0943\u092a\u092f\u093e \u092e\u0930\u093e\u0920\u0940\u0924 \u0909\u0924\u094d\u0924\u0930 \u0926\u094d\u092f\u093e.",
                "\u0939\u093f\u0902\u0926\u0940": "\u0915\u0943\u092a\u092f\u093e \u0939\u093f\u0902\u0926\u0940 \u092e\u0947\u0902 \u0909\u0924\u094d\u0924\u0930 \u0926\u0947\u0902."
            }

            final_question = (
                f"{language_instruction[language]}\n"
                f"Animal: {animal_type}\n"
                f"Question: {question}"
            )

            response = requests.post(
                API_URL,
                json={
                    "question": final_question,
                    "animal_profile": None,
                    "approved": False,
                    "thread_id": "pashuseva-streamlit"
                },
                timeout=120
            )

            response.raise_for_status()
            result = response.json()

            answer = result.get("answer", t["no_answer"])
            citations = result.get("citations", [])

            st.markdown(answer)

            if citations:
                with st.expander(t["sources"]):
                    for citation in citations:
                        source = str(citation.get("source", "Unknown source"))
                        source_name = source.replace("\\", "/").rsplit("/", 1)[-1]
                        page = citation.get("page", "Unknown")
                        st.markdown(f"- **{source_name}** - Page {page}")

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "citations": citations,
                "question": question,
                "feedback": None
            })

        except requests.exceptions.RequestException:
            st.error(t["error"])


