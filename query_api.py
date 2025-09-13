from fastapi import FastAPI, File, UploadFile, HTTPException
from pydantic import BaseModel
import openai
import os
import PyPDF2
import uuid
import boto3
from pymongo import MongoClient

import shutil  # For saving files locally
from pathlib import Path  # For handling file paths

# Initialize FastAPI app
app = FastAPI()


aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
aws_region = os.getenv("AWS_REGION")


client = boto3.client(
    service_name="bedrock-runtime",
    region_name=aws_region,
    aws_access_key_id=aws_access_key,
    aws_secret_access_key=aws_secret_key
)

# List and print Bedrock foundation models
try:
    bedrock_client = boto3.client(
        service_name="bedrock",
        region_name=aws_region,
        aws_access_key_id=aws_access_key,
        aws_secret_access_key=aws_secret_key
    )
    response = bedrock_client.list_foundation_models()
    for model in response.get("modelSummaries", []):
        print(model["modelId"], "-", model["providerName"])
except Exception as e:
    print("Error listing Bedrock foundation models:", e)


MONGO_URI = os.getenv("MONGO_URI", "mongodb://iicladmin:iiclindia%40123@18.212.60.183:27017/?authSource=admin")
mongo_client = MongoClient(MONGO_URI)
db = mongo_client['chat-session']
collection = db['query_document_id']

# Document query model
class DocumentQuery(BaseModel):
    question: str
    document_id: str

# Helper function to query GPT-3.5
def query_gpt_3_5(question: str, document_content: str):
    messages = [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": f"Based on the following document, answer the question below:\n\nDocument: {document_content}\n\nQuestion: {question}"}
    ]

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            temperature=0.7,
            max_tokens=500
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Function to extract text from PDF
def extract_text_from_pdf(file):
    try:
        pdf_reader = PyPDF2.PdfReader(file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text()
        return text
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error extracting text from PDF: {str(e)}")

# Endpoint to upload and process document content
@app.post("/upload_document/")
async def upload_document(file: UploadFile = File(...)):
    try:
        # Only process PDFs
        if file.content_type != "application/pdf":
            raise HTTPException(status_code=400, detail="Only PDF files are supported.")

        # Define the upload directory
        upload_dir = Path("uploaded_files/query_documents")
        upload_dir.mkdir(parents=True, exist_ok=True)  # Create the directory if it doesn't exist

        # Save the uploaded file to the directory
        file_path = upload_dir / file.filename
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Extract text from the saved PDF
        with open(file_path, "rb") as saved_file:
            content = extract_text_from_pdf(saved_file)

        # Generate a unique document ID
        document_id = str(uuid.uuid4())

        # Create a document to insert into MongoDB
        document = {
            "_id": document_id,
            "filename": file.filename,
            "content": content,
            "file_path": str(file_path)  # Store the file path for reference
        }

        # Insert the document into MongoDB
        collection.insert_one(document)

        # Return the document ID and file path to the user
        return {"document_id": document_id, "filename": file.filename, "file_path": str(file_path)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading file: {str(e)}")

# Endpoint to query document content using GPT-3.5
@app.post("/query_document/")
async def query_document(query: DocumentQuery):
    try:
        # Retrieve the document content from MongoDB
        document = collection.find_one({"_id": query.document_id})
        if not document:
            raise HTTPException(status_code=404, detail="Document not found.")

        document_content = document['content']

        # Query GPT-3.5 with the document content and question
        answer = query_gpt_3_5(query.question, document_content)
        return {"question": query.question, "answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
