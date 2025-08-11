
# import os
# import pandas as pd
# from dotenv import load_dotenv
# import google.generativeai as genai
# import chainlit as cl

# # ==== Load environment variables ====
# load_dotenv()
# api_key = os.getenv("GEMINI_API_KEY")

# # Configure Gemini API
# genai.configure(api_key=api_key)

# # ==== Load CSV ====
# df = pd.read_csv("../Task1/cleaned_file.csv")  # Must have image_name, text columns

# # ==== Summarization function ====
# def summarize_with_gemini(text):
#     model = genai.GenerativeModel("gemini-2.0-flash")
#     prompt = f"Summarize the following image content in 2-3 sentences:\n\n{text}"
#     response = model.generate_content(prompt)
#     return response.text

# # ==== RAG pipeline ====
# def get_summary_from_image(image_name):
#     row = df[df['image_name'] == image_name]
#     if row.empty:
#         return f"No text found for {image_name}"
#     text = row.iloc[0]['text']
#     return summarize_with_gemini(text)

# # ==== Chainlit UI ====
# @cl.on_chat_start
# async def start():
#     await cl.Message(content="📷 Please upload a JPG image to get its summary.").send()

# @cl.on_message
# async def main(message: cl.Message):
#     if not message.elements:
#         await cl.Message(content="⚠️ Please upload a JPG image file.").send()
#         return

#     for element in message.elements:
#         if element.type == "image" and element.name.lower().endswith(".jpg"):
#             image_name = element.name
#             summary = get_summary_from_image(image_name)
#             await cl.Message(
#                 content=f"**Summary for {image_name}:**\n\n{summary}",
#                 elements=[cl.Image(name=image_name, path=element.path)]
#             ).send()
#         else:
#             await cl.Message(content="❌ Only `.jpg` images are supported.").send()


import os
import mysql.connector
from dotenv import load_dotenv
import google.generativeai as genai
import chainlit as cl

# ==== Load environment variables ====
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

# Configure Gemini API
genai.configure(api_key=api_key)

# ==== MySQL Connection ====
db_connection = mysql.connector.connect(
    host="localhost",         # Change if your MySQL host is different
    user="root",              # Your MySQL username
    password="Atharv@11", # Your MySQL password
    database="img_db"         # Your database name
)

# ==== Summarization function ====
def summarize_with_gemini(text):
    model = genai.GenerativeModel("gemini-2.0-flash")
    prompt = f"Summarize the following image content in 2-3 sentences:\n\n{text}"
    response = model.generate_content(prompt)
    return response.text

# ==== RAG pipeline (fetch from MySQL) ====
def get_summary_from_image(image_name):
    cursor = db_connection.cursor()
    query = "SELECT text FROM imagedata WHERE image_name = %s"
    cursor.execute(query, (image_name,))
    result = cursor.fetchone()
    cursor.close()

    if not result:
        return f"No text found for {image_name}"

    text = result[0]
    return summarize_with_gemini(text)

# ==== Chainlit UI ====
@cl.on_chat_start
async def start():
    await cl.Message(content="📷 Please upload a JPG image to get its summary.").send()

@cl.on_message
async def main(message: cl.Message):
    if not message.elements:
        await cl.Message(content="⚠️ Please upload a JPG image file.").send()
        return

    for element in message.elements:
        if element.type == "image" and element.name.lower().endswith(".jpg"):
            image_name = element.name
            summary = get_summary_from_image(image_name)
            await cl.Message(
                content=f"**Summary for {image_name}:**\n\n{summary}",
                elements=[cl.Image(name=image_name, path=element.path)]
            ).send()
        else:
            await cl.Message(content="❌ Only `.jpg` images are supported.").send()
