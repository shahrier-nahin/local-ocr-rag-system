import fitz
import pytesseract
from PIL import Image
import chromadb
from sentence_transformers import SentenceTransformer
from ollama import chat
from io import BytesIO


# -----------------------------
# CONFIG
# -----------------------------

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


# Bangla + English embedding model
model = SentenceTransformer(
    "intfloat/multilingual-e5-small",
    cache_folder="model_cache"
)



# -----------------------------
# DATABASE
# -----------------------------

client = chromadb.PersistentClient(
    path="db"
)


collection = client.get_or_create_collection(
    "docs"
)



# -----------------------------
# OCR
# -----------------------------

def ocr_image(image):

    return pytesseract.image_to_string(
        image,
        lang="ben+eng",
        config="--psm 6"
    )



# -----------------------------
# PDF EXTRACTION
# -----------------------------

def extract_text_from_pdf(pdf_path):

    doc = fitz.open(pdf_path)

    text = ""


    for page_no, page in enumerate(doc):

        page_text = page.get_text()


        # scanned pdf fallback

        if len(page_text.strip()) < 20:


            pix = page.get_pixmap(
                dpi=300
            )


            image = Image.open(
                BytesIO(
                    pix.tobytes("png")
                )
            )


            page_text = ocr_image(image)


            print(
                f"Page {page_no+1}: OCR used"
            )


        else:

            print(
                f"Page {page_no+1}: Text extracted"
            )



        text += page_text + "\n"



    return text




# -----------------------------
# CHUNKING
# -----------------------------

def chunk_text(
    text,
    chunk_size=300
):

    words = text.split()


    chunks=[]


    for i in range(
        0,
        len(words),
        chunk_size
    ):


        chunks.append(
            " ".join(
                words[i:i+chunk_size]
            )
        )


    return chunks




# -----------------------------
# ADD DOCUMENT
# -----------------------------

def add_document(file_path):


    # avoid duplicate ids

    collection.delete(
        where={
            "source":file_path
        }
    )



    text = extract_text_from_pdf(
        file_path
    )


    print(
        "TEXT PREVIEW:"
    )

    print(
        text[:500]
    )



    chunks = chunk_text(
        text
    )



    for i,chunk in enumerate(chunks):


        embedding = model.encode(
            "passage: " + chunk
        ).tolist()



        collection.add(

            ids=[
                f"{file_path}_{i}"
            ],


            documents=[
                chunk
            ],


            embeddings=[
                embedding
            ],


            metadatas=[
                {
                    "source":file_path
                }
            ]

        )


    print(
        f"Indexed {len(chunks)} chunks"
    )





# -----------------------------
# RETRIEVAL
# -----------------------------

def ask_question(question):


    query_embedding = model.encode(
        "query: " + question
    ).tolist()



    results = collection.query(

        query_embeddings=[
            query_embedding
        ],

        n_results=4

    )



    docs = results["documents"][0]



    return "\n\n".join(
        docs
    )





# -----------------------------
# QWEN ANSWER
# -----------------------------

def generate_answer(context, question):

    prompt = f"""

You are a strict document question answering AI.

Your task:
Answer the user's question using ONLY the provided context.

IMPORTANT LANGUAGE RULE:
- Detect the language of the QUESTION.
- If the question is English, answer ONLY in English.
- If the question is Bangla, answer ONLY in Bangla.

Do NOT follow the language of the context.
Do NOT translate the context.
Do NOT copy large parts of the context.

Give a short direct answer.

If the answer is not found in the context:
English:
"I could not find the answer in the uploaded document."

Bangla:
"আপলোড করা নথিতে এই প্রশ্নের উত্তর পাওয়া যায়নি।"


Context:
{context}


Question:
{question}


Answer:

"""


    response = chat(
        model="qwen2.5:3b",
        messages=[
            {
                "role":"user",
                "content":prompt
            }
        ],
        options={
            "temperature":0.1
        }
    )


    return response["message"]["content"]