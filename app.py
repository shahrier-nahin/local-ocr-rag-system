import os
import streamlit as st
from rag import add_document, ask_question, generate_answer


# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(
    page_title="Bangla OCR + RAG",
    page_icon="📄",
    layout="centered"
)


# -----------------------------
# MODERN UI CSS
# -----------------------------
st.markdown(
    """
    <style>

    .stApp {
        background: linear-gradient(
            135deg,
            #f5fff7,
            #eef7ff
        );
    }


    h1 {
        text-align:center;
        font-size:42px !important;
        font-weight:800 !important;
        color:#1B5E20;
    }


    .subtitle {

        text-align:center;
        color:#555;
        font-size:18px;
        margin-bottom:30px;

    }



    .block-container {

        max-width:850px;
        padding-top:2rem;

    }



    .stButton button {

        width:100%;
        border-radius:20px;

        background:linear-gradient(
            90deg,
            #2E7D32,
            #66BB6A
        );

        color:white;
        font-size:18px;
        font-weight:600;

        padding:10px;

        border:none;

    }



    .stButton button:hover {

        transform:scale(1.03);

        box-shadow:
        0px 5px 20px rgba(46,125,50,0.3);

    }



    [data-testid="stFileUploader"] {

        background:white;

        padding:20px;

        border-radius:20px;

        box-shadow:
        0px 8px 25px rgba(0,0,0,0.08);

    }



    .user-box {


        background:#E8F5E9;

        padding:15px;

        border-radius:18px;

        margin:15px 0;

        border-left:5px solid #2E7D32;

        font-size:17px;

    }



    .ai-box {


        background:white;

        padding:18px;

        border-radius:18px;

        margin:15px 0;


        box-shadow:
        0px 5px 20px rgba(0,0,0,0.08);


        border-left:5px solid #66BB6A;

        font-size:17px;

        line-height:1.7;

    }



    </style>

    """,
    unsafe_allow_html=True
)



# -----------------------------
# HEADER
# -----------------------------
st.markdown(
    """
    <h1>📄 Smart OCR + RAG Assistant</h1>

    <div class="subtitle">
    Upload Bangla / English documents and chat with your files using Local AI 🤖
    </div>

    """,
    unsafe_allow_html=True
)



# -----------------------------
# SESSION STATES
# -----------------------------
if "doc_processed" not in st.session_state:
    st.session_state.doc_processed = False


if "messages" not in st.session_state:
    st.session_state.messages = []



# -----------------------------
# UPLOAD SECTION
# -----------------------------
uploaded_file = st.file_uploader(
    "Upload PDF",
    type=["pdf"]
)



if uploaded_file:


    os.makedirs(
        "data/docs",
        exist_ok=True
    )


    file_path = os.path.join(
        "data/docs",
        uploaded_file.name
    )



    with open(file_path,"wb") as f:
        f.write(
            uploaded_file.getbuffer()
        )



    st.success("📂 File uploaded successfully!")



    if st.button("🚀 Process Document"):


        with st.spinner(
            "Reading and indexing document..."
        ):

            add_document(file_path)


        st.session_state.doc_processed = True


        # clear old chat for new document
        st.session_state.messages = []


        st.success(
            "✅ Document indexed successfully!"
        )



# -----------------------------
# CHAT SECTION
# -----------------------------

if st.session_state.doc_processed:


    st.markdown(
        "## 💬 Chat with your document"
    )



    # show previous chats

    for message in st.session_state.messages:


        if message["role"] == "user":


            st.markdown(
                f"""

                <div class="user-box">

                🧑 <b>You</b>

                <br><br>

                {message["content"]}

                </div>

                """,

                unsafe_allow_html=True
            )


        else:


            st.markdown(
                f"""

                <div class="ai-box">

                🤖 <b>AI Assistant</b>

                <br><br>

                {message["content"]}

                </div>

                """,

                unsafe_allow_html=True
            )





    # chat input bottom

    question = st.chat_input(
        "Ask something about your document..."
    )



    if question:


        # save user message

        st.session_state.messages.append(
            {
                "role":"user",
                "content":question
            }
        )



        with st.spinner(
            "Thinking..."
        ):


            context = ask_question(
                question
            )


            answer = generate_answer(
                context,
                question
            )



        # save AI response

        st.session_state.messages.append(
            {
                "role":"assistant",
                "content":answer
            }
        )



        # refresh

        st.rerun()