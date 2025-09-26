from fastapi import FastAPI, File, UploadFile, HTTPException, Request, Body, Form
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import os
import io
import shutil
import uuid
from dotenv import load_dotenv
import docx
from pdfminer.high_level import extract_text as extract_pdf_text
from mongodb_handler import MongoDBHandler
from typing import List , Optional
from pathlib import Path
import PyPDF2
import docx2txt
import chromadb
import boto3
import logging
from chromadb.config import Settings
import traceback
from pymongo import MongoClient
from docx import Document
from coorporate_law import generate_lease_contract, review_contract, recommend_clauses, identify_risks, legal_lens_proofread, summarize_contract, compare_contract_versions,generate_corporate_nda,generate_employee_agreement
from uuid import uuid4
from datetime import datetime
from fastapi.staticfiles import StaticFiles
from bson import ObjectId

# Load environment variables,Used to securely store API keys instead of hardcoding them.
load_dotenv()

# Initialize FastAPI app
app = FastAPI()

# Add CORS middleware to allow cross-origin requests,
#Enables Cross-Origin Resource Sharing (CORS) so the API can accept requests from different origins.

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#Enables Cross-Origin Resource Sharing (CORS) so the API can accept requests from different origins.

aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
aws_region = os.getenv("AWS_REGION")

if not all([aws_access_key, aws_secret_key, aws_region]):
    raise RuntimeError("Missing AWS credentials or region in environment variables.")

client = boto3.client(
    service_name="bedrock-runtime",
    region_name=aws_region,
    aws_access_key_id=aws_access_key,
    aws_secret_access_key=aws_secret_key
)

def list_bedrock_models():
    try:
        bedrock_client = boto3.client(
            service_name="bedrock",
            region_name=aws_region,
            aws_access_key_id=aws_access_key,
            aws_secret_access_key=aws_secret_key
        )
        response = bedrock_client.list_foundation_models()
        for model in response.get("modelSummaries", []):
            logging.info(f"{model['modelId']} - {model['providerName']}")
    except Exception as e:
        logging.error(f"Error listing Bedrock foundation models: {e}")

# Call list_bedrock_models() only when needed, not at import time.

# Initialize MongoDB handler
#Connects to a MongoDB database for storing session/chat data.
db_handler = MongoDBHandler( 
    uri="mongodb://iicladmin:iiclindia%40123@18.212.60.183:27017/?authSource=admin",
    db_name="chat-session"
)

# Initialize ChromaDB client for document embeddings
#Loads ChromaDB, an embedding database for document-based AI search.
chroma_client = chromadb.Client(Settings(persist_directory="chromadb_data"))
print("ChromaDB client initialized.")

# Define collection name for ChromaDB
collection_name = "document_embeddings"

# Define upload directory for contract review files,Ensures the directory exists.
UPLOAD_DIR = "uploaded_files/review_contract"
os.makedirs(UPLOAD_DIR, exist_ok=True)  # Ensure directory exists


#Initializes another MongoDB connection for agreement storage.
mongo_client = MongoClient("mongodb://iicladmin:iiclindia%40123@18.212.60.183:27017/?authSource=admin")
db = mongo_client["chat-session"]  # Database name

# In-memory session storage (use persistent storage in production)
#Defines a temporary storage for chat sessions
sessions = {}

# Pydantic models for request bodies and input parameters
#data formats for different types of API requests(Text request,converstaioninput...etc)
class TextRequest(BaseModel):
    text: str
#Contains a session_id (a unique identifier for the conversation) and user_input (the message from the user).
#Helps maintain context in conversational AI or chatbot applications.
class ConversationInput(BaseModel):#
    session_id: str
    user_input: str

class DocumentQuery(BaseModel):
    question: str
    document_id: str

class GenerateContractRequest(BaseModel):
    party_a: str
    party_b: str
    jurisdiction: str

class RecommendClausesRequest(BaseModel):
    contract_type: str
    existing_clauses: list

class GenerateNDARequest(BaseModel):
    party_a: str
    party_b: str
    jurisdiction: str

class GenerateEmployeeAgreementRequest(BaseModel):
    party_a: str  # Employer
    employee_name: str  # Employee
    jurisdiction: str

class EmployeeConversationState(BaseModel):
    party_a: str = None
    employee_name: str = None
    jurisdiction: str = None
    employee_position: str = None
    employee_salary: str = None
    pay_frequency: str = None
    probation_period: str = None
    working_hours: str = None
    non_compete_duration: str = None
    notice_period: str = None
    dispute_resolution: str = None
    agreement_date: str = None



class LeaseConversationState(BaseModel):
    party_a: str = None
    party_b: str = None
    jurisdiction: str = None
    agreement_date: str = None
    commencement_date: str = None
    lease_ending_date: str = None
    notice_periods: str = None
    termination_notice_period: str = None
    landlord_signature_date: str = None
    tenant_signature_date: str = None
    witness_signature_date: str = None
    landlord_name: str = None
    landlord_address: str = None
    landlord_contact: str = None
    landlord_email: str = None
    landlord_id: str = None
    tenant_company_name: str = None
    tenant_registered_address: str = None
    tenant_contact_person: str = None
    tenant_contact_number: str = None
    tenant_email: str = None
    tenant_id: str = None
    property_address: str = None
    property_location: str = None
    structure_type: str = None
    area_size: str = None
    facilities: str = None
    permitted_use: str = None
    total_annual_rent: str = None
    installment_amounts: str = None
    payment_frequency: str = None
    payment_method: str = None
    security_deposit_amount: str = None
    security_deposit_conditions: str = None
    late_fee_penalties: str = None
    tax_details: str = None
    lease_duration: str = None
    renewal_options: str = None
    maintenance_responsibilities: str = None
    utilities_responsibilities: str = None
    sublease_terms: str = None
    alterations_policy: str = None
    insurance_requirements: str = None
    compliance_requirements: str = None
    environmental_conditions: str = None
    confidentiality_terms: str = None
    dispute_resolution: str = None

# Helper function to generate session ID
def generate_session_id():
    session_id = str(uuid4())
    print(f"Generated Session ID: {session_id}")  # Debugging Session ID Generation
    return session_id

# Helper function to save the uploaded file
def save_uploaded_file(upload_file: UploadFile, destination: str):
    # Create the directory if it does not exist
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    try:
        with open(destination, "wb") as buffer:
            shutil.copyfileobj(upload_file.file, buffer)
        print(f"File saved successfully to {destination}")  # Debugging File Saving
    except Exception as e:
        print(f"Error saving file: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error saving file: {str(e)}")

# Helper functions for file extraction
def extract_text_from_txt(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        text = file.read()
    print(f"Extracted text from TXT: {text[:100]}...")  # Debugging Text Extraction
    return text

def extract_text_from_docx(file_path):
    doc = docx.Document(file_path)
    text = "\n".join([para.text for para in doc.paragraphs])
    print(f"Extracted text from DOCX: {text[:100]}...")  # Debugging Text Extraction
    return text

def extract_text_from_pdf(pdf_input):
    print(f"Extracting text from PDF...")  # Debugging PDF Extraction
    if isinstance(pdf_input, io.BytesIO):
        pdf_input.seek(0)
    text = extract_pdf_text(pdf_input)
    print(f"Extracted text from PDF: {text[:100]}...")  # Debugging Text Extraction
    return text

def extract_text_from_file(file_path: str):
    extension = file_path.split(".")[-1].lower()
    print(f"File extension detected: {extension}")  # Debugging File Extension
    if extension == "pdf":
        return extract_text_from_pdf(file_path)
    elif extension == "txt":
        return extract_text_from_txt(file_path)
    elif extension == "docx":
        return extract_text_from_docx(file_path)
    else:
        raise ValueError(f"Unsupported file type: {extension}")
    
# Helper function to extract text from Word document
def extract_text_from_word(file_path):
    try:
        text = docx2txt.process(file_path)
        return text
    except Exception as e:
        print(f"Exception in extract_text_from_word: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=f"Error extracting text from Word document: {str(e)}")

# Helper function to chunk the document content
def chunk_text(text, max_tokens=500):
    words = text.split()
    chunks = []
    current_chunk = []

    for word in words:
        current_chunk.append(word)
        if len(current_chunk) >= max_tokens:
            chunks.append(' '.join(current_chunk))
            current_chunk = []

    if current_chunk:
        chunks.append(' '.join(current_chunk))

    print(f"Chunked text into {len(chunks)} chunks.")  # Debugging Chunking
    return chunks

# Function to generate embeddings for text
def generate_embeddings(text_list: List[str]) -> List[List[float]]:
    try:
        embeddings = []
        batch_size = 20  

        for i in range(0, len(text_list), batch_size):
            batch = text_list[i:i+batch_size]
            print(f"Generating embeddings for batch of size {len(batch)}.")  # Debugging Embedding Generation
            print(f"Batch content: {batch}")  # Debugging Batch Content
            response = client.embeddings.create(
                input=batch,
                model="text-embedding-ada-002"
            )
            print(f"Embedding response: {response}")  # Debugging Embedding Response
            batch_embeddings = [data.embedding for data in response.data]
            embeddings.extend(batch_embeddings)

        print(f"Generated embeddings for {len(text_list)} texts.")  # Debugging Embedding Completion
        return embeddings
    except Exception as e:
        print(f"Exception in generate_embeddings: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error generating embeddings: {str(e)}")
    
# Serve uploaded files
upload_dir = Path("uploaded_files\query_documents")
upload_dir.mkdir(parents=True, exist_ok=True)  # Ensure directory exists
app.mount("/uploaded_files", StaticFiles(directory=upload_dir.parent), name="uploaded_files")

# Helper function to extract text from PDF for query document
def extract_text_from_pdf_query(file_path):
    try:
        with open(file_path, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text()
        print(f"Extracted text from PDF query: {text[:100]}...")  # Debugging Text Extraction
        return text
    except Exception as e:
        print(f"Exception in extract_text_from_pdf_query: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=f"Error extracting text from PDF: {str(e)}")

# Helper function to extract text from Word document for query document
def extract_text_from_word_query(file_path):
    try:
        text = docx2txt.process(file_path)
        print(f"Extracted text from Word query: {text[:100]}...")  # Debugging Text Extraction
        return text
    except Exception as e:
        print(f"Exception in extract_text_from_word_query: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=f"Error extracting text from Word document: {str(e)}")

# Function to update session state for Employee Agreement
#If a user sends input related to their employment contract, this function would store session details dynamically
def update_employee_session(user_id, key, value):
    if user_id not in sessions:
        sessions[user_id] = EmployeeConversationState()
    setattr(sessions[user_id], key, value)
    print(f"Updated Employee Session for {user_id}: {key} = {value}")  # Debugging Session Update

# Function to update session state for NDA
#Check if the user has an active NDA session,Update session state,Debugging output
def update_nda_session(user_id, key, value):
    if user_id not in sessions:
        sessions[user_id] = NDAConversationState()
    setattr(sessions[user_id], key, value)
    print(f"Updated NDA Session for {user_id}: {key} = {value}")  # Debugging Session Update

# Function to update session state for Lease Agreement
def update_lease_session(user_id, key, value):
    if user_id not in sessions:
        sessions[user_id] = LeaseConversationState()
    setattr(sessions[user_id], key, value)
    print(f"Updated Lease Session for {user_id}: {key} = {value}")  # Debugging Session Update
    
# In-memory session storage (use persistent storage in production)
uploaded_documents = {}
import boto3
import json

client = boto3.client("bedrock-runtime", region_name="us-east-1")

def legal_lens_proofread(file_path):
    # Safe file reading
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            contract_text = f.read()
    except UnicodeDecodeError:
        with open(file_path, "r", encoding="latin-1") as f:
            contract_text = f.read()

    # Messages API format for Claude 3 (Bedrock)
    body = {
        "anthropic_version": "bedrock-2023-05-31",
        "system": "You are a legal expert and professional proofreader.",
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": f"""Please proofread the following legal document. 
Identify errors in grammar, punctuation, legal terminology, and citation formatting. 
Ensure that the document is accurate, consistent, and professionally polished.

Document Text:
{contract_text}

Review the text and suggest corrections or improvements, categorized by type 
(Grammar, Punctuation, Legal Terminology, Citation Formatting).
"""
                    }
                ],
            }
        ],
        "max_tokens": 2048,
        "temperature": 0.2,
    }

    response = client.invoke_model(
        modelId="anthropic.claude-3-sonnet-20240229-v1:0",  
        contentType="application/json",
        accept="application/json",
        body=json.dumps(body),
    )

    result = json.loads(response["body"].read())

    # Anthropic Claude on Bedrock returns output in 'content' key
    proofread_analysis = result["content"][0]["text"]

    return {
        "proofread_analysis": proofread_analysis
    }

# Function to apply the user action to the document
def handle_user_action(document_text, suggestion, error_type, action, user_edit=None):
    if action == "accept":
        return document_text.replace(error_type, suggestion)
    elif action == "reject":
        return document_text  # No changes for reject
    elif action == "edit" and user_edit:
        return document_text.replace(error_type, user_edit)
    else:
        raise ValueError("Invalid action or missing user edit for 'edit' action.")

# Endpoint for legal lens proofreading (accepts file upload)
@app.post("/legal-lens")
async def legal_lens_route(file: UploadFile = File(...)):
    try:
        # Save the uploaded file in the uploaded_files/review_contract directory
        file_location = os.path.join(UPLOAD_DIR, file.filename)
        save_uploaded_file(file, file_location)

        # Call the legal lens proofread function with the file path
        proofread_report = legal_lens_proofread(file_location)
        #Passes the saved file to legal_lens_proofread().Prints the proofread report for debugging.
        print(f"Proofread Report: {proofread_report}")  
        return {"proofread_report": proofread_report}
    except Exception as e:
        print(f"Error in legal_lens_route: {str(e)}")  # Debugging Error
        raise HTTPException(status_code=500, detail=str(e))

# Endpoint for handling user actions on suggestions (accept/reject/edit) using Bedrock Claude
@app.post("/legal-lens/action")
async def apply_user_action(document_id: str, suggestion: str, error_type: str, action: str, user_edit: Optional[str] = None):
    try:
        # Fetch the document text (for now using in-memory storage)
        document_text = uploaded_documents.get(document_id)

        if not document_text:
            raise HTTPException(status_code=404, detail="Document not found")

        # Compose prompt for Claude
        if action == "accept":
            user_instruction = f"Apply the following suggestion to the document: {suggestion} (for error: {error_type})."
        elif action == "reject":
            user_instruction = f"Reject the following suggestion and keep the document unchanged: {suggestion} (for error: {error_type})."
        elif action == "edit" and user_edit:
            user_instruction = f"Apply this user edit instead of the suggestion: {user_edit} (for error: {error_type})."
        else:
            raise ValueError("Invalid action or missing user edit for 'edit' action.")

        prompt = f"""
Document Text:
{document_text}

{user_instruction}

Return the updated document text only, with the change applied as described above.
"""

        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "system": "You are a legal document editor and proofreader. Apply the user's action to the document as instructed.",
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt}
                    ]
                }
            ],
            "max_tokens": 2048,
            "temperature": 0.2
        }

        response = client.invoke_model(
            modelId="anthropic.claude-3-sonnet-20240229-v1:0",
            contentType="application/json",
            accept="application/json",
            body=json.dumps(body),
        )
        response_body = response["body"].read()
        try:
            result = json.loads(response_body)
        except Exception as e:
            print("Could not parse JSON:", str(e))
            raise ValueError("Failed to parse Bedrock response as JSON")
        updated_document = None
        if "results" in result:
            updated_document = result["results"][0]["content"][0]["text"].strip()
        elif "output" in result:
            updated_document = result["output"]["content"][0]["text"].strip()
        elif "generation" in result:
            updated_document = result["generation"]["content"][0]["text"].strip()
        elif isinstance(result, dict) and "content" in result and isinstance(result["content"], list):
            updated_document = result["content"][0].get("text", "").strip()
        elif isinstance(result, str):
            updated_document = result.strip()
        else:
            raise ValueError("Cannot find updated document in Bedrock response")

        # Update the document in storage (could be a DB update)
        uploaded_documents[document_id] = updated_document

        return {"updated_document": updated_document}
    except Exception as e:
        print(f"Error in apply_user_action: {str(e)}")  # Debugging Error
        raise HTTPException(status_code=500, detail=str(e))

# ================================== FastAPI Endpoints ==================================


# Endpoint to view an uploaded document
@app.get("/view_document/{file_name}")
async def view_document(file_name: str):
    file_path = os.path.join(UPLOAD_DIR, file_name)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(file_path)

client = boto3.client("bedrock-runtime", region_name="us-east-1")  # Supported region
@app.post("/headnote")
async def generate_headnote(file: UploadFile = File(...)):
    session_id = generate_session_id()
    save_path = f"./uploaded_files/headnote/{file.filename}"

    try:
        # Save uploaded file
        save_uploaded_file(file, save_path)
        print(f"File uploaded: {file.filename}")

        view_url = f"/view_document/{file.filename}"

        # Extract PDF text
        if file.filename.endswith(".pdf"):
            pdf_text = extract_text_from_pdf(io.BytesIO(open(save_path, 'rb').read()))
            print(f"Extracted Text: {pdf_text[:100]}...")
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type.")

        # Truncate text if necessary
        max_input_tokens = 16385
        pdf_text = pdf_text[:max_input_tokens]
        print(f"Text truncated to {max_input_tokens} tokens.")

        # Prepare Messages API body for Claude 3
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "system": "You are an experienced legal professional writing headnotes according to Indian Penal Code (IPC).",
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": pdf_text}
                    ]
                }
            ],
            "max_tokens": 2048,
            "temperature": 0.7
        }

        print("Calling Claude 3 on Bedrock for headnote generation...")
        response = client.invoke_model(
            modelId="anthropic.claude-3-sonnet-20240229-v1:0",
            contentType="application/json",
            accept="application/json",
            body=json.dumps(body),
        )

        # Read and debug the raw response
        response_body = response["body"].read()
        print("Raw Bedrock response body:", response_body)

        # Attempt to parse JSON
        try:
            result = json.loads(response_body)
            print("Parsed Bedrock JSON response:", json.dumps(result, indent=2))
        except Exception as e:
            print("Could not parse JSON:", str(e))
            raise ValueError("Failed to parse Bedrock response as JSON")

        # Safe extraction of generated text
        headnote = None
        if "results" in result:
            headnote = result["results"][0]["content"][0]["text"].strip()
        elif "output" in result:
            headnote = result["output"]["content"][0]["text"].strip()
        elif "generation" in result:
            headnote = result["generation"]["content"][0]["text"].strip()
        elif isinstance(result, dict) and "content" in result and isinstance(result["content"], list):
            # fallback for some Bedrock formats
            headnote = result["content"][0].get("text", "").strip()
        elif isinstance(result, str):
            headnote = result.strip()
        else:
            raise ValueError("Cannot find generated text in Bedrock response")

        print(f"Received headnote from Claude 3: {headnote}")

        # Store in MongoDB
        db_handler.set_collection("headnote-generation")
        db_handler.store_session(session_id, {"response": headnote})
        print(f"Stored headnote in MongoDB with session ID: {session_id}")

        return {
            "session_id": session_id,
            "headnote": headnote,
            "view_url": view_url
        }

    except Exception as e:
        print(f"Error in headnote generation: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generating headnote: {str(e)}")
        
# Endpoint to classify IPC sections  
@app.post("/ipc-classifier")
async def classify_ipc(file: UploadFile = File(...)):
    session_id = generate_session_id()
    save_path = f"./uploaded_files/ipc-classifier/{file.filename}"
    try:
        # Ensure content type is correct
        if file.content_type not in ["application/pdf"]:
            raise HTTPException(status_code=400, detail="Unsupported file type.")

        # Save the uploaded file
        save_uploaded_file(file, save_path)
        print(f"File uploaded: {file.filename}")  # Debugging File Upload

        # Generate a view URL for the uploaded file
        view_url = f"/view_document/{file.filename}"

        # Extract text from the uploaded file
        if file.filename.endswith(".pdf"):
            pdf_text = extract_text_from_pdf(io.BytesIO(open(save_path, 'rb').read()))
            print(f"Extracted Text: {pdf_text[:100]}...")  # Debugging Extracted Text Preview
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type.")

        # Truncate text if necessary
        max_input_tokens = 16385
        pdf_text = pdf_text[:max_input_tokens]
        print(f"Text truncated to {max_input_tokens} tokens.")  # Debugging Text Truncation

       
        #Call Bedrock Claude for IPC classification
        print("Calling Bedrock Claude for IPC classification...")  # Debugging API Call
        system_prompt ="""I would like you to be an experienced legal professional who provides both the relevant IPC sections and the reasons for their applicability based on the details of a given Indian legal case. First, you will identify the relevant IPC sections for the case. After identifying the sections, you will provide 5 reasons why the case is related to those particular IPC sections.

Please note that there have been recent changes in the IPC sections related to the given case. The previous IPC sections and their updated versions are as follows:

Previous IPC Section: IPC Section 420 - 'Cheating'
New IPC Section: IPC Section 316 - 'Cheating'

Previous IPC Section: IPC Section 124A - 'Sedition'
New IPC Section: IPC Section 150 - 'Sedition'

Previous IPC Section: IPC Section 302 - 'Murder'
New IPC Section: IPC Section 302 - 'Snatching'

Previous IPC Section: IPC Section 307 - 'Attempt to murder'
New IPC Section: IPC Section 307 - 'Robbery'

Previous IPC Sections: IPC Sections 375 and 376 - 'Rape'
New IPC Section: IPC Section 63 - 'Rape'

Previous IPC Section: IPC Section 120B - 'Criminal conspiracy'
New IPC Section: IPC Section 120 - 'Voluntarily causing hurt or grievous hurt on provocation'

Previous IPC Section: IPC Section 505 - 'Statements creating enmity'
New IPC Section: IPC Section 194 - 'Promoting enmity between different groups on the ground of religion, race, place of birth, residence, language, etc., and doing acts prejudicial to the maintenance of harmony'

Previous IPC Section: IPC Section 499 - 'Defamation'
New IPC Section: IPC Section 354 - 'Defamation'

For any given case, you must first identify the IPC sections (only section numbers) relevant to the case, and then, for each IPC section, provide 5 concise reasons explaining why the case is related to the identified IPC sections. Ensure that you respond as per the new IPC sections whenever applicable."""
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "system": system_prompt,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": pdf_text}
                    ]
                }
            ],
            "max_tokens": 2048,
            "temperature": 0.7
        }
        response = client.invoke_model(
            modelId="anthropic.claude-3-sonnet-20240229-v1:0",
            contentType="application/json",
            accept="application/json",
            body=json.dumps(body),
        )
        response_body = response["body"].read()
        try:
            result = json.loads(response_body)
        except Exception as e:
            print("Could not parse JSON:", str(e))
            raise ValueError("Failed to parse Bedrock response as JSON")
        ipc_sections = None
        if "results" in result:
            ipc_sections = result["results"][0]["content"][0]["text"].strip()
        elif "output" in result:
            ipc_sections = result["output"]["content"][0]["text"].strip()
        elif "generation" in result:
            ipc_sections = result["generation"]["content"][0]["text"].strip()
        elif isinstance(result, dict) and "content" in result and isinstance(result["content"], list):
            ipc_sections = result["content"][0].get("text", "").strip()
        elif isinstance(result, str):
            ipc_sections = result.strip()
        else:
            raise ValueError("Cannot find IPC sections in Bedrock response")
        print(f"Received IPC sections from Claude: {ipc_sections}")  # Debugging Claude Response
      # Store session data in MongoDB
        db_handler.set_collection("ipc-classifier")
        db_handler.store_session(session_id, {"sections": ipc_sections})
        print(f"Stored IPC sections in MongoDB with session ID: {session_id}")  # Debugging MongoDB Storage

        return {
            "session_id": session_id,
            "ipc_sections": ipc_sections,
            "view_url": view_url  # Return the view URL for the uploaded document
        }

    except Exception as e:
        print(f"Error in IPC classification: {str(e)}")  # Debugging Error
        raise HTTPException(status_code=500, detail=f"Error classifying IPC: {str(e)}")


# Endpoint to conduct legal case research
@app.post("/legal-research")
async def legal_case_research(file: UploadFile = File(...)):
    session_id = generate_session_id()
    save_path = f"./uploaded_files/legal-research/{file.filename}"
    try:
        # Save the uploaded file
        save_uploaded_file(file, save_path)
        print(f"File uploaded: {file.filename}")  # Debugging File Upload

        # Generate a view URL for the uploaded file
        view_url = f"/view_document/{file.filename}"

        # Extract text from the uploaded file
        if file.filename.endswith(".pdf"):
            pdf_text = extract_text_from_pdf(io.BytesIO(open(save_path, 'rb').read()))
            print(f"Extracted Text: {pdf_text[:100]}...")  # Debugging Extracted Text Preview
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type.")

        # Truncate text if necessary
        max_input_tokens = 16385
        pdf_text = pdf_text[:max_input_tokens]
        print(f"Text truncated to {max_input_tokens} tokens.")  # Debugging Text Truncation


        # Call Bedrock Claude for legal case research
        print("Calling Bedrock Claude for legal case research...")  # Debugging API Call
        system_prompt = "I would like you to be an experienced legal researcher. I will give you the case details and you have to give 5 previous cases along with brief details of the case which are solved by supreme court earlier of the similar type to the case details given along with the probability score for that particular case."
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "system": system_prompt,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": pdf_text}
                    ]
                }
            ],
            "max_tokens": 2048,
            "temperature": 0.7
        }
        response = client.invoke_model(
            modelId="anthropic.claude-3-sonnet-20240229-v1:0",
            contentType="application/json",
            accept="application/json",
            body=json.dumps(body),
        )
        response_body = response["body"].read()
        try:
            result = json.loads(response_body)
        except Exception as e:
            print("Could not parse JSON:", str(e))
            raise ValueError("Failed to parse Bedrock response as JSON")
        research_result = None
        if "results" in result:
            research_result = result["results"][0]["content"][0]["text"].strip()
        elif "output" in result:
            research_result = result["output"]["content"][0]["text"].strip()
        elif "generation" in result:
            research_result = result["generation"]["content"][0]["text"].strip()
        elif isinstance(result, dict) and "content" in result and isinstance(result["content"], list):
            research_result = result["content"][0].get("text", "").strip()
        elif isinstance(result, str):
            research_result = result.strip()
        else:
            raise ValueError("Cannot find legal research result in Bedrock response")
        print(f"Received legal research result from Claude: {research_result}")  # Debugging Claude Response

        # Store session data in MongoDB
        db_handler.set_collection("legal-case-research")
        db_handler.store_session(session_id, {"response": research_result})
        print(f"Stored legal research result in MongoDB with session ID: {session_id}")  # Debugging MongoDB Storage

        return {
            "session_id": session_id,
            "research_result": research_result,
            "view_url": view_url  # Return the view URL for the uploaded document
        }

    except Exception as e:
        print(f"Error in legal research: {str(e)}")  # Debugging Error
        raise HTTPException(status_code=500, detail=f"Error conducting legal case research: {str(e)}")



# Endpoint to summarize text using Bedrock Claude
@app.post("/text-summarizer")
async def summarize_text(file: UploadFile = File(...)):
    session_id = generate_session_id()
    save_path = f"./uploaded_files/text-summarizer/{file.filename}"
    try:
        # Save the uploaded file
        save_uploaded_file(file, save_path)
        print(f"File uploaded: {file.filename}")

        # Generate a view URL for the uploaded file
        view_url = f"/view_document/{file.filename}"

        # Extract text from the uploaded file
        if file.filename.endswith(".pdf"):
            extracted_text = extract_text_from_pdf(io.BytesIO(open(save_path, 'rb').read()))
            print(f"Extracted Text: {extracted_text[:100]}...")
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type.")

        # Truncate text if necessary
        max_input_tokens = 16385
        extracted_text = extracted_text[:max_input_tokens]
        print(f"Text truncated to {max_input_tokens} tokens.")

        # Prepare Claude 3 Bedrock payload
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "system": "You are an expert legal document summarizer. Summarize the following document in a concise and coherent manner, highlighting the key points and main ideas without losing any essential information.",
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": extracted_text}
                    ]
                }
            ],
            "max_tokens": 2048,
            "temperature": 0.7
        }

        print("Calling Claude 3 on Bedrock for summarization...")
        response = client.invoke_model(
            modelId="anthropic.claude-3-sonnet-20240229-v1:0",
            contentType="application/json",
            accept="application/json",
            body=json.dumps(body),
        )

        response_body = response["body"].read()
        print("Raw Bedrock response body:", response_body)

        try:
            result = json.loads(response_body)
            print("Parsed Bedrock JSON response:", json.dumps(result, indent=2))
        except Exception as e:
            print("Could not parse JSON:", str(e))
            raise ValueError("Failed to parse Bedrock response as JSON")

        summary = None
        if "results" in result:
            summary = result["results"][0]["content"][0]["text"].strip()
        elif "output" in result:
            summary = result["output"]["content"][0]["text"].strip()
        elif "generation" in result:
            summary = result["generation"]["content"][0]["text"].strip()
        elif isinstance(result, dict) and "content" in result and isinstance(result["content"], list):
            summary = result["content"][0].get("text", "").strip()
        elif isinstance(result, str):
            summary = result.strip()
        else:
            raise ValueError("Cannot find generated summary in Bedrock response")

        print(f"Received summary from Claude 3: {summary}")

        # Store session data in MongoDB
        db_handler.set_collection("text-summarizer")
        db_handler.store_session(session_id, {"response": summary})
        print(f"Stored summary in MongoDB with session ID: {session_id}")

        return {
            "session_id": session_id,
            "summary": summary,
            "view_url": view_url
        }

    except Exception as e:
        error_message = str(e)
        print(f"Error in summarizing text: {error_message}")
        if "Operation not allowed" in error_message or "ValidationException" in error_message:
            raise HTTPException(
                status_code=403,
                detail="Your AWS account does not have permission to use this Bedrock model. Please check your IAM permissions and model access in the AWS console."
            )
        raise HTTPException(status_code=500, detail=f"Error summarizing text: {error_message}")


# Endpoint to continue conversation for IPC Classifier
@app.post("/continue-conversation-ipc")
async def continue_ipc_conversation(conversation: ConversationInput):
    try:
        # Log received input for debugging
        print(f"Received input for IPC: session_id={conversation.session_id}, user_input={conversation.user_input}")

        # Set collection and retrieve previous session data
        db_handler.set_collection("ipc-classifier")
        previous_session = db_handler.retrieve_session(conversation.session_id)

        if previous_session is None:
            print(f"Session {conversation.session_id} not found in collection ipc-classifier")  # Debugging Session Retrieval
            raise HTTPException(status_code=404, detail=f"Session {conversation.session_id} not found.")

        if "sections" not in previous_session:
            print(f"No previous sections found in session {conversation.session_id}")
            raise HTTPException(status_code=404, detail=f"No previous sections found in session {conversation.session_id}.")

        previous_sections = previous_session["sections"]
        print(f"Previous IPC sections: {previous_sections}")  # Debugging Previous Sections

        if previous_sections == conversation.user_input:
            print("Same sections as previous session. Skipping API call.")  # Debugging Duplicate Input
            return {"session_id": conversation.session_id, "response": previous_sections}

        # Call Bedrock Claude for conversation continuation
        print("Calling Bedrock Claude for IPC conversation continuation...")  # Debugging API Call
        payload = {
            "anthropic_version": "bedrock-2023-05-31",
            "system": "Continue the IPC classification conversation based on previous sections.",
            "messages": [
                {"role": "user", "content": [
                    {"type": "text", "text": previous_sections}
                ]},
                {"role": "user", "content": [
                    {"type": "text", "text": conversation.user_input}
                ]}
            ],
            "max_tokens": 2048,
            "temperature": 0.7
        }
        response = client.invoke_model(
            modelId="anthropic.claude-3-sonnet-20240229-v1:0",
            body=json.dumps(payload),
            contentType="application/json",
            accept="application/json"
        )
        response_body = response["body"].read()
        try:
            result = json.loads(response_body)
        except Exception as e:
            print("Could not parse JSON:", str(e))
            raise ValueError("Failed to parse Bedrock response as JSON")
        follow_up_response = None
        if "results" in result:
            follow_up_response = result["results"][0]["content"][0]["text"].strip()
        elif "output" in result:
            follow_up_response = result["output"]["content"][0]["text"].strip()
        elif "generation" in result:
            follow_up_response = result["generation"]["content"][0]["text"].strip()
        elif isinstance(result, dict) and "content" in result and isinstance(result["content"], list):
            follow_up_response = result["content"][0].get("text", "").strip()
        elif isinstance(result, str):
            follow_up_response = result.strip()
        else:
            raise ValueError("Cannot find follow-up IPC response in Bedrock response")
        print(f"Received follow-up IPC response from Claude: {follow_up_response}")  # Debugging Claude Response

        # Store the new response under 'sections'
        db_handler.store_session(conversation.session_id, {"sections": follow_up_response})
        print(f"Stored follow-up IPC response in MongoDB with session ID: {conversation.session_id}")  # Debugging MongoDB Storage

        return {"session_id": conversation.session_id, "response": follow_up_response}

    except Exception as e:
        print(f"Error in continuing IPC conversation: {str(e)}")  # Debugging Error
        raise HTTPException(status_code=500, detail=f"Error continuing IPC conversation: {str(e)}")

# Endpoint to continue conversation for Legal Research
@app.post("/continue-conversation-legal-research")
async def continue_legal_research_conversation(conversation: ConversationInput):
    try:
        # Log received input for debugging
        print(f"Received input for Legal Research: session_id={conversation.session_id}, user_input={conversation.user_input}")

        # Set collection and retrieve previous session data
        db_handler.set_collection("legal-case-research")
        previous_session = db_handler.retrieve_session(conversation.session_id)

        if previous_session is None:
            print(f"Session {conversation.session_id} not found in collection legal-case-research")  # Debugging Session Retrieval
            raise HTTPException(status_code=404, detail=f"Session {conversation.session_id} not found.")

        if "response" not in previous_session:
            print(f"No previous response found in session {conversation.session_id}")
            raise HTTPException(status_code=404, detail=f"No previous response found in session {conversation.session_id}.")

        previous_response = previous_session["response"]
        print(f"Previous Legal Research response: {previous_response}")  # Debugging Previous Response

        if previous_response == conversation.user_input:
            print("Same response as previous session. Skipping API call.")  # Debugging Duplicate Input
            return {"session_id": conversation.session_id, "response": previous_response}

        # Call Bedrock Claude for conversation continuation
        print("Calling Bedrock Claude for Legal Research conversation continuation...")  # Debugging API Call
        prompt = f"Previous response: {previous_response}\nUser input: {conversation.user_input}\nContinue the legal research conversation based on the above."
        payload = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 4096,
            "system": "You are a legal research assistant. Continue the legal research conversation based on the previous response and the new user input.",
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }
        response = client.invoke_model(
            modelId="anthropic.claude-3-sonnet-20240229-v1:0",
            body=json.dumps(payload),
            contentType="application/json"
        )
        response_body = json.loads(response["body"].read()) if hasattr(response["body"], "read") else json.loads(response["body"])
        follow_up_response = response_body["content"][0]["text"].strip() if "content" in response_body and response_body["content"] else "No response from model."
        print(f"Received follow-up Legal Research response: {follow_up_response}")  # Debugging Bedrock Response

        # Store session data in MongoDB
        db_handler.store_session(conversation.session_id, {"response": follow_up_response})
        print(f"Stored follow-up Legal Research response in MongoDB with session ID: {conversation.session_id}")  # Debugging MongoDB Storage

        return {"session_id": conversation.session_id, "response": follow_up_response}

    except Exception as e:
        print(f"Error in continuing Legal Research conversation: {str(e)}")  # Debugging Error
        raise HTTPException(status_code=500, detail=f"Error continuing Legal Research conversation: {str(e)}")

# @app.post("/upload_document/")w
# async def upload_document(file: UploadFile = File(...)):
#     try:
#         print(f"Received file: {file.filename}")
#         allowed_content_types = [
#             "application/pdf",
#             "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
#             "application/msword"
#         ]

#         if file.content_type not in allowed_content_types:
#             print(f"Unsupported file type: {file.content_type}")
#             raise HTTPException(status_code=400, detail="Only PDF and Word documents are supported.")

#         # Save the file with its original filename
#         sanitized_filename = file.filename.replace(" ", "_")  # Replace spaces with underscores for URL safety
#         file_path = upload_dir / sanitized_filename

#         # Ensure filename is unique to avoid overwriting
#         if file_path.exists():
#             unique_suffix = f"_{uuid.uuid4()}"
#             file_path = upload_dir / f"{Path(sanitized_filename).stem}{unique_suffix}{Path(sanitized_filename).suffix}"

#         with open(file_path, "wb") as buffer:
#             shutil.copyfileobj(file.file, buffer)
#         print(f"File saved to: {file_path}")

#         if file.content_type == "application/pdf":
#             content = extract_text_from_pdf(file_path)
#         elif file.content_type in ["application/vnd.openxmlformats-officedocument.wordprocessingml.document", "application/msword"]:
#             content = extract_text_from_word(file_path)
#         else:
#             raise HTTPException(status_code=400, detail="Unsupported file type.")

#         print(f"Extracted content length: {len(content)}")
#         print(f"Content preview: {content[:500]}")

#         document_id = str(uuid.uuid4())
#         print(f"Generated document ID: {document_id}")

#         chunks = chunk_text(content)
#         print(f"Number of chunks: {len(chunks)}")

#         embeddings = generate_embeddings(chunks)

#         collection = chroma_client.get_or_create_collection(name=collection_name)
#         print(f"Collection '{collection_name}' accessed.")

#         ids = [f"{document_id}_{idx}" for idx in range(len(chunks))]
#         metadatas = [{"document_id": document_id, "chunk_id": idx} for idx in range(len(chunks))]

#         collection.add(
#             ids=ids,
#             embeddings=embeddings,
#             metadatas=metadatas,
#             documents=chunks
#         )
#         print(f"Added embeddings to ChromaDB collection.")

#         # Construct view document URL
#         view_document_url = f"/uploaded_files/query_documents/{file_path.name}"

#         return {
#             "document_id": document_id,
#             "filename": file.filename,
#             "view_document_url": view_document_url
#         }
#     except HTTPException as he:
#         raise he
#     except Exception as e:
#         print(f"Exception in upload_document: {str(e)}")
#         traceback.print_exc()
#         raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@app.post("/upload_document/")
async def upload_document(file: UploadFile = File(...)):
    try:
        print(f"Received file: {file.filename}")
        allowed_content_types = [
            "application/pdf",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "application/msword"
        ]

        if file.content_type not in allowed_content_types:
            print(f"Unsupported file type: {file.content_type}")
            raise HTTPException(status_code=400, detail="Only PDF and Word documents are supported.")

        # Save the file with a unique name but keep original filename for URL
        sanitized_filename = file.filename.replace(" ", "_")  # Replace spaces with underscores for URL safety
        unique_filename = f"{uuid.uuid4()}{Path(sanitized_filename).suffix}"
        file_path = upload_dir / unique_filename

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        print(f"File saved to: {file_path}")

        if file.content_type == "application/pdf":
            content = extract_text_from_pdf(file_path)
        elif file.content_type in ["application/vnd.openxmlformats-officedocument.wordprocessingml.document", "application/msword"]:
            content = extract_text_from_word(file_path)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type.")

        print(f"Extracted content length: {len(content)}")
        print(f"Content preview: {content[:500]}")

        document_id = str(uuid.uuid4())
        print(f"Generated document ID: {document_id}")

        chunks = chunk_text(content)
        print(f"Number of chunks: {len(chunks)}")

        embeddings = generate_embeddings(chunks)

        collection = chroma_client.get_or_create_collection(name=collection_name)
        print(f"Collection '{collection_name}' accessed.")

        ids = [f"{document_id}_{idx}" for idx in range(len(chunks))]
        metadatas = [{"document_id": document_id, "chunk_id": idx} for idx in range(len(chunks))]

        collection.add(
            ids=ids,
            embeddings=embeddings,
            metadatas=metadatas,
            documents=chunks
        )
        print(f"Added embeddings to ChromaDB collection.")

        # Construct view document URL using the original filename
        view_document_url = f"/uploaded_files/query_documents/{sanitized_filename}"

        return {
            "document_id": document_id,
            "filename": file.filename,
            "view_document_url": view_document_url
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        print(f"Exception in upload_document: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")




#Endpoint to query document content using RAG with ChromaDB
@app.post("/query_document/")
async def query_document(query: DocumentQuery):
    try:
        print(f"Received query: {query}")  # Debugging Query Reception
        question_embedding_response = client.embeddings.create(
            input=[query.question],
            model="text-embedding-ada-002"
        )
        print(f"Question embedding response: {question_embedding_response}")  # Debugging Embedding Response
        question_embedding = question_embedding_response.data[0].embedding

        collection = chroma_client.get_collection(name=collection_name)
        print(f"Collection '{collection_name}' accessed.")  # Debugging Collection Access

        results = collection.query(
            query_embeddings=[question_embedding],
            n_results=3,
            where={"document_id": query.document_id}
        )
        print(f"ChromaDB query results: {results}")  # Debugging Query Results

        if not results['documents'] or not results['documents'][0]:
            print("No relevant document chunks found.")  # Debugging No Results
            raise HTTPException(status_code=404, detail="No relevant document chunks found.")

        top_chunks = results['documents'][0]
        print(f"Top chunks retrieved: {top_chunks}")  # Debugging Top Chunks

        context = "\n\n".join(top_chunks)
        prompt = f"Answer the question based on the context below.\n\nContext: {context}\n\nQuestion: {query.question}\nAnswer:"
        print(f"Generated prompt: {prompt}")  # Debugging Prompt

        # Use Bedrock Claude for answering the question
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "system": "You are an experienced legal professional assistant.",
            "messages": [
                {"role": "user", "content": [
                    {"type": "text", "text": prompt}
                ]}
            ],
            "max_tokens": 1024,
            "temperature": 0.7
        }
        response = client.invoke_model(
            modelId="anthropic.claude-3-sonnet-20240229-v1:0",
            body=json.dumps(body),
            contentType="application/json",
            accept="application/json"
        )
        response_body = response["body"].read()
        try:
            result = json.loads(response_body)
        except Exception as e:
            print("Could not parse JSON:", str(e))
            raise ValueError("Failed to parse Bedrock response as JSON")
        answer = None
        if "results" in result:
            answer = result["results"][0]["content"][0]["text"].strip()
        elif "output" in result:
            answer = result["output"]["content"][0]["text"].strip()
        elif "generation" in result:
            answer = result["generation"]["content"][0]["text"].strip()
        elif isinstance(result, dict) and "content" in result and isinstance(result["content"], list):
            answer = result["content"][0].get("text", "").strip()
        elif isinstance(result, str):
            answer = result.strip()
        else:
            raise ValueError("Cannot find answer in Bedrock response")
        print(f"Received answer from Claude: {answer}")  # Debugging Claude Response
        return {"question": query.question, "answer": answer}
    except Exception as e:
        print(f"Exception in query_document: {str(e)}")  # Debugging Exception
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


# Endpoint to review a contract (accepts file upload)
@app.post("/review-contract")
async def review_contract_route(file: UploadFile = File(...)):
    try:
        # Save the uploaded file in the uploaded_files/review_contract directory
        file_location = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_location, "wb") as buffer:
            buffer.write(await file.read())
        print(f"File saved to: {file_location}")  # Debugging File Save

        # Call Bedrock Claude for contract review
        print("Calling Bedrock Claude for contract review...")
        # Read contract text with encoding fallback
        try:
            with open(file_location, "r", encoding="utf-8") as f:
                contract_text = f.read()
        except UnicodeDecodeError:
            with open(file_location, "r", encoding="latin-1") as f:
                contract_text = f.read()
        # Prompt for contract review
        system_prompt = "You are a legal expert. Review the following contract and provide a detailed analysis, highlighting any potential issues, risks, or missing clauses."
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "system": system_prompt,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": contract_text}
                    ]
                }
            ],
            "max_tokens": 2048,
            "temperature": 0.7
        }
        response = client.invoke_model(
            modelId="anthropic.claude-3-sonnet-20240229-v1:0",
            contentType="application/json",
            accept="application/json",
            body=json.dumps(body),
        )
        response_body = response["body"].read()
        try:
            result = json.loads(response_body)
        except Exception as e:
            print("Could not parse JSON:", str(e))
            raise ValueError("Failed to parse Bedrock response as JSON")
        reviewed_contract = None
        if "results" in result:
            reviewed_contract = result["results"][0]["content"][0]["text"].strip()
        elif "output" in result:
            reviewed_contract = result["output"]["content"][0]["text"].strip()
        elif "generation" in result:
            reviewed_contract = result["generation"]["content"][0]["text"].strip()
        elif isinstance(result, dict) and "content" in result and isinstance(result["content"], list):
            reviewed_contract = result["content"][0].get("text", "").strip()
        elif isinstance(result, str):
            reviewed_contract = result.strip()
        else:
            raise ValueError("Cannot find reviewed contract in Bedrock response")
        print(f"Reviewed Contract: {reviewed_contract}")  # Debugging Reviewed Contract
        return {"reviewed_contract": reviewed_contract}
    except Exception as e:
        print(f"Error in review_contract_route: {str(e)}")  # Debugging Error
        raise HTTPException(status_code=500, detail=str(e))

# Endpoint to recommend clauses
@app.post("/recommend-clauses")
async def recommend_clauses_route(contract_type: str, file: UploadFile = File(...)):
    try:
        # Save uploaded file temporarily
        temp_file_path = f"temp_{file.filename}"
        with open(temp_file_path, "wb") as temp_file:
            temp_file.write(await file.read())

        # Extract text from the uploaded file using your existing function
        extracted_text = extract_text_from_file(temp_file_path)

        # Remove the temporary file after extraction
        os.remove(temp_file_path)

        # Call Bedrock Claude for clause recommendation
        print("Calling Bedrock Claude for clause recommendation...")
        system_prompt = f"You are a legal expert. Based on the following contract type: {contract_type}, and the provided contract text, recommend additional clauses that should be included to make the contract more robust and comprehensive."
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "system": system_prompt,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": extracted_text}
                    ]
                }
            ],
            "max_tokens": 2048,
            "temperature": 0.7
        }
        response = client.invoke_model(
            modelId="anthropic.claude-3-sonnet-20240229-v1:0",
            contentType="application/json",
            accept="application/json",
            body=json.dumps(body),
        )
        response_body = response["body"].read()
        try:
            result = json.loads(response_body)
        except Exception as e:
            print("Could not parse JSON:", str(e))
            raise ValueError("Failed to parse Bedrock response as JSON")
        additional_clauses = None
        if "results" in result:
            additional_clauses = result["results"][0]["content"][0]["text"].strip()
        elif "output" in result:
            additional_clauses = result["output"]["content"][0]["text"].strip()
        elif "generation" in result:
            additional_clauses = result["generation"]["content"][0]["text"].strip()
        elif isinstance(result, dict) and "content" in result and isinstance(result["content"], list):
            additional_clauses = result["content"][0].get("text", "").strip()
        elif isinstance(result, str):
            additional_clauses = result.strip()
        else:
            raise ValueError("Cannot find additional clauses in Bedrock response")
        print(f"Recommended Clauses: {additional_clauses}")  # Debugging Output
        return {"additional_clauses": additional_clauses}
    except Exception as e:
        print(f"Error in recommend_clauses_route: {str(e)}")  # Debugging
        raise HTTPException(status_code=500, detail=str(e))


# Endpoint to identify risks in a contract (accepts file upload)
@app.post("/identify-risks")
async def identify_risks_route(file: UploadFile = File(...)):
    try:
        # Save the uploaded file in the uploaded_files/review_contract directory
        file_location = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_location, "wb") as buffer:
            buffer.write(await file.read())
        print(f"File saved to: {file_location}")  # Debugging File Save

        # Call the identify risks function with the file path
        risks = identify_risks(file_location)
        print(f"Identified Risks: {risks}")  # Debugging Risks
        return {"risks": risks}
    except Exception as e:
        print(f"Error in identify_risks_route: {str(e)}")  # Debugging Error
        raise HTTPException(status_code=500, detail=str(e))

# Endpoint for legal lens proofreading (accepts file upload)
@app.post("/legal-lens")
async def legal_lens_route(file: UploadFile = File(...)):
    try:
        # Save the uploaded file in the uploaded_files/review_contract directory
        file_location = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_location, "wb") as buffer:
            buffer.write(await file.read())
        print(f"File saved to: {file_location}")  # Debugging File Save

        # Call the legal lens proofread function with the file path
        proofread_report = legal_lens_proofread(file_location)
        print(f"Proofread Report: {proofread_report}")  # Debugging Proofread Report
        return {"proofread_report": proofread_report}
    except Exception as e:
        print(f"Error in legal_lens_route: {str(e)}")  # Debugging Error
        raise HTTPException(status_code=500, detail=str(e))

# Endpoint to summarize a contract (accepts file upload)
@app.post("/summarize-contract")
async def summarize_contract_route(file: UploadFile = File(...)):
    try:
        # Save the uploaded file in the uploaded_files/review_contract directory
        file_location = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_location, "wb") as buffer:
            buffer.write(await file.read())
        print(f"File saved to: {file_location}")  # Debugging File Save

        # Extract text from the uploaded file
        try:
            with open(file_location, "r", encoding="utf-8") as f:
                contract_text = f.read()
        except UnicodeDecodeError:
            with open(file_location, "r", encoding="latin-1") as f:
                contract_text = f.read()

        # Call Bedrock Claude for contract summarization
        print("Calling Bedrock Claude for contract summarization...")
        system_prompt = "You are a legal expert. Summarize the following contract in a concise and clear manner, highlighting the key points, obligations, and any important clauses."
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "system": system_prompt,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": contract_text}
                    ]
                }
            ],
            "max_tokens": 2048,
            "temperature": 0.7
        }
        response = client.invoke_model(
            modelId="anthropic.claude-3-sonnet-20240229-v1:0",
            contentType="application/json",
            accept="application/json",
            body=json.dumps(body),
        )
        response_body = response["body"].read()
        try:
            result = json.loads(response_body)
        except Exception as e:
            print("Could not parse JSON:", str(e))
            raise ValueError("Failed to parse Bedrock response as JSON")
        contract_summary = None
        if "results" in result:
            contract_summary = result["results"][0]["content"][0]["text"].strip()
        elif "output" in result:
            contract_summary = result["output"]["content"][0]["text"].strip()
        elif "generation" in result:
            contract_summary = result["generation"]["content"][0]["text"].strip()
        elif isinstance(result, dict) and "content" in result and isinstance(result["content"], list):
            contract_summary = result["content"][0].get("text", "").strip()
        elif isinstance(result, str):
            contract_summary = result.strip()
        else:
            raise ValueError("Cannot find contract summary in Bedrock response")
        print(f"Contract Summary: {contract_summary}")  # Debugging Contract Summary
        return {"contract_summary": contract_summary}
    except Exception as e:
        print(f"Error in summarize_contract_route: {str(e)}")  # Debugging Error
        raise HTTPException(status_code=500, detail=str(e))

# Endpoint to compare contract versions (accepts two file uploads)
@app.post("/compare-contracts")
async def compare_contracts_route(file_v1: UploadFile = File(...), file_v2: UploadFile = File(...)):
    try:
        # Save both uploaded files
        file_location_v1 = os.path.join(UPLOAD_DIR, file_v1.filename)
        file_location_v2 = os.path.join(UPLOAD_DIR, file_v2.filename)

        with open(file_location_v1, "wb") as buffer:
            buffer.write(await file_v1.read())
        print(f"File V1 saved to: {file_location_v1}")  # Debugging File Save

        with open(file_location_v2, "wb") as buffer:
            buffer.write(await file_v2.read())
        print(f"File V2 saved to: {file_location_v2}")  # Debugging File Save

        # Extract text from both files
        try:
            with open(file_location_v1, "r", encoding="utf-8") as f1:
                text_v1 = f1.read()
        except UnicodeDecodeError:
            with open(file_location_v1, "r", encoding="latin-1") as f1:
                text_v1 = f1.read()

        try:
            with open(file_location_v2, "r", encoding="utf-8") as f2:
                text_v2 = f2.read()
        except UnicodeDecodeError:
            with open(file_location_v2, "r", encoding="latin-1") as f2:
                text_v2 = f2.read()

        # Call Bedrock Claude for contract comparison
        print("Calling Bedrock Claude for contract comparison...")
        system_prompt = "You are a legal expert. Compare the following two contract versions and provide a detailed summary of the changes, additions, and removals. Highlight any important differences, risks, or improvements."
        prompt = f"""
Contract Version 1:
{text_v1}

Contract Version 2:
{text_v2}

Compare the two contracts and summarize the key differences, additions, removals, and any legal implications.
"""
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "system": system_prompt,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt}
                    ]
                }
            ],
            "max_tokens": 2048,
            "temperature": 0.7
        }
        response = client.invoke_model(
            modelId="anthropic.claude-3-sonnet-20240229-v1:0",
            contentType="application/json",
            accept="application/json",
            body=json.dumps(body),
        )
        response_body = response["body"].read()
        try:
            result = json.loads(response_body)
        except Exception as e:
            print("Could not parse JSON:", str(e))
            raise ValueError("Failed to parse Bedrock response as JSON")
        changes_summary = None
        if "results" in result:
            changes_summary = result["results"][0]["content"][0]["text"].strip()
        elif "output" in result:
            changes_summary = result["output"]["content"][0]["text"].strip()
        elif "generation" in result:
            changes_summary = result["generation"]["content"][0]["text"].strip()
        elif isinstance(result, dict) and "content" in result and isinstance(result["content"], list):
            changes_summary = result["content"][0].get("text", "").strip()
        elif isinstance(result, str):
            changes_summary = result.strip()
        else:
            raise ValueError("Cannot find changes summary in Bedrock response")
        print(f"Changes Summary: {changes_summary}")  # Debugging Changes Summary
        return {"changes_summary": changes_summary}
    except Exception as e:
        print(f"Error in compare_contracts_route: {str(e)}")  # Debugging Error
        raise HTTPException(status_code=500, detail=str(e))
    
# ============================================================
# ================== Employee Agreement API ==================
# ============================================================

# Collection where employee agreements will be stored
agreements_collection = db["generate_employee_agree"]

# Data model for Employee Agreement Conversation State
class EmployeeConversationState(BaseModel):
    party_a: str = None
    employee_name: str = None
    jurisdiction: str = None
    employee_position: str = None
    employee_salary: str = None
    pay_frequency: str = None
    probation_period: str = None
    working_hours: str = None
    non_compete_duration: str = None
    notice_period: str = None
    dispute_resolution: str = None
    agreement_date: str = None

# Function to update session state for Employee Agreement
def update_employee_session(user_id, key, value):
    if user_id not in sessions:
        sessions[user_id] = EmployeeConversationState()
    setattr(sessions[user_id], key, value)

# Function to generate Employee Agreement using GPT-3.5 Turbo
def generate_employee_agreement(agreement_details):
    # Extract the jurisdiction from agreement_details
    jurisdiction = agreement_details['jurisdiction']
    
    # Define jurisdiction-specific requirements
    jurisdiction_details = {
        "singapore": {
            "governing_law": "This Agreement shall be governed by and construed in accordance with the laws of Singapore. The parties submit to the exclusive jurisdiction of the courts of Singapore.",
            "additional_clauses": "The Employee agrees to comply with the Personal Data Protection Act (PDPA) of Singapore."
        },
        "uae": {
            "governing_law": "This Agreement shall be governed by and construed in accordance with the laws of the United Arab Emirates. The parties submit to the exclusive jurisdiction of the courts of the UAE.",
            "additional_clauses": "The Employee agrees to comply with the UAE Federal Law No. 8 of 1980 regulating Labor Relations."
        },
        "india": {
            "governing_law": "This Agreement shall be governed by and construed in accordance with the laws of India. The parties submit to the exclusive jurisdiction of the courts of [Specify State], India.",
            "additional_clauses": "The Employee agrees to comply with the applicable labor laws under the Shops and Establishment Act of the relevant state."
        }
    }

    # Standardize the jurisdiction input to lowercase
    jurisdiction_key = jurisdiction.lower()

    # Check if the jurisdiction is supported
    if jurisdiction_key not in jurisdiction_details:
        raise ValueError(f"Jurisdiction '{jurisdiction}' is not supported.")

    # Get jurisdiction-specific details
    jd = jurisdiction_details[jurisdiction_key]

    # Prepare the prompt for GPT-3.5 Turbo
    prompt = f"""
    Draft a comprehensive Corporate Employee Agreement between {agreement_details['party_a']} (Employer) and {agreement_details['employee_name']} (Employee) under the jurisdiction of {jurisdiction.title()}.
    The agreement should be detailed and include all clauses as per the specified jurisdiction. 

    **Agreement Date:** {agreement_details['details']['agreement_date']}

    **Parties:**
    - **Employer:** {agreement_details['party_a']}
    - **Employee:** {agreement_details['employee_name']}

    **Position and Duties:**
    The Employee is hired for the position of {agreement_details['details']['employee_position']} at {agreement_details['party_a']}. The Employee agrees to perform the duties and responsibilities as per the job description provided by the Employer.

    **Compensation and Benefits:**
    - Base salary of {agreement_details['details']['employee_salary']} payable on a {agreement_details['details']['pay_frequency']} basis.
    - The Employee is entitled to benefits such as health insurance, bonuses, stock options, or other perks as outlined in the Company's benefits policy.

    **Probation Period:**
    The Employee will be subject to a probationary period of {agreement_details['details']['probation_period']} months. During this period, the Company may terminate employment without notice or severance.

    **Working Hours:**
    The Employee is expected to work {agreement_details['details']['working_hours']} per week. Overtime is payable according to company policy and applicable labor laws.

    **Confidentiality:**
    The Employee shall not disclose any Confidential Information obtained during their employment, both during and after the term of employment.

    **Non-Compete and Non-Solicitation:**
    The Employee agrees not to compete with the Company or solicit any employees, customers, or clients of the Company for a period of {agreement_details['details']['non_compete_duration']} after termination.

    **Intellectual Property Rights:**
    Any intellectual property created by the Employee during the term of employment that is related to the Company's business shall be the exclusive property of the Company.

    **Termination and Notice Period:**
    Either party may terminate this Agreement by giving {agreement_details['details']['notice_period']} months' notice. The Company reserves the right to pay the Employee in lieu of notice.

    **Dispute Resolution:**
    Any disputes arising out of this Agreement shall be resolved through {agreement_details['details']['dispute_resolution']} in accordance with the rules of the relevant arbitration or mediation body.

    **Governing Law and Jurisdiction:**
    {jd['governing_law']}

    **Additional Clauses:**
    {jd['additional_clauses']}
    """

    # Call Bedrock Claude to generate the agreement
    payload = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 4096,
        "system": "You are a highly skilled legal assistant specializing in drafting comprehensive corporate employee agreements. Provide a detailed and legally accurate employee agreement based on the provided details. Generate at least 7000 words.",
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    response = client.invoke_model(
        modelId="anthropic.claude-3-sonnet-20240229-v1:0",
        body=json.dumps(payload),
        contentType="application/json"
    )

    response_body = json.loads(response["body"].read()) if hasattr(response["body"], "read") else json.loads(response["body"])
    agreement_text = response_body["content"][0]["text"].strip() if "content" in response_body and response_body["content"] else "No response from model."

    # Save the agreement to a Word document inside employee_agreement folder
    document_directory = "generated_documents/employee_agreement"
    os.makedirs(document_directory, exist_ok=True)  # Ensure the directory exists

    filename = f"{agreement_details['employee_name']}_employee_agreement_{agreement_details['party_a']}.docx"
    document_path = os.path.join(document_directory, filename)

    document = Document()
    document.add_heading('Corporate Employee Agreement', 0)
    document.add_paragraph(agreement_text)
    document.save(document_path)

    # Store agreement details in MongoDB
    agreement_record = {
        "party_a": agreement_details['party_a'],
        "employee_name": agreement_details['employee_name'],
        "jurisdiction": agreement_details['jurisdiction'],
        "agreement_text": agreement_text,
        "document_path": document_path,
        "details": agreement_details['details']
    }
    
    # Insert the agreement record into the MongoDB collection
    agreements_collection.insert_one(agreement_record)

    return {"agreement_text": agreement_text, "document_path": document_path}

# Endpoint to handle chat-based interaction for Employee Agreement
@app.post("/employeeagreementchat")
async def employee_chat_interaction(request: Request):
    user_id = request.client.host  # Or another identifier (auth token, etc.)

    # Retrieve the current conversation state from session
    state = sessions.get(user_id, EmployeeConversationState())

    if not state.party_a:
        return {"message": "Who is the Employer? (party_a)"}
    elif not state.employee_name:
        return {"message": "What is the Employee's name? (employee_name)"}
    elif not state.jurisdiction:
        return {"message": "What is the jurisdiction? (india, uae, singapore)"}
    elif not state.employee_position:
        return {"message": "What is the Employee's position?"}
    elif not state.employee_salary:
        return {"message": "What is the Employee's salary?"}
    elif not state.pay_frequency:
        return {"message": "What is the pay frequency? (e.g., monthly, weekly)"}
    elif not state.probation_period:
        return {"message": "What is the probation period (in months)?"}
    elif not state.working_hours:
        return {"message": "What are the working hours per week?"}
    elif not state.non_compete_duration:
        return {"message": "What is the non-compete duration (in months)?"}
    elif not state.notice_period:
        return {"message": "What is the notice period?"}
    elif not state.dispute_resolution:
        return {"message": "What is the method of dispute resolution? (e.g., arbitration)"}
    elif not state.agreement_date:
        return {"message": "What is the agreement date? (YYYY-MM-DD)"}

    # If we have all the data, compile the final response, generate the agreement, and clear the session
    agreement_details = {
        "party_a": state.party_a,
        "employee_name": state.employee_name,
        "jurisdiction": state.jurisdiction,
        "details": {
            "employee_position": state.employee_position,
            "employee_salary": state.employee_salary,
            "pay_frequency": state.pay_frequency,
            "probation_period": state.probation_period,
            "working_hours": state.working_hours,
            "non_compete_duration": state.non_compete_duration,
            "notice_period": state.notice_period,
            "dispute_resolution": state.dispute_resolution,
            "agreement_date": state.agreement_date
        }
    }

    # Call the function to generate employee agreement and store it in MongoDB
    agreement_text = generate_employee_agreement(agreement_details)

    # # Store the agreement as a Word document
    # document_directory = os.path.abspath(os.path.join("generated_documents", "employee_agreement"))
    # os.makedirs(document_directory, exist_ok=True)  # Ensure the directory exists

    # filename = f"{state.employee_name}_employee_agreement_{state.party_a}.docx"
    # document_path = os.path.abspath(os.path.join(document_directory, filename))

    # Create the Word document
    document = Document()
    document.add_heading('Corporate Employee Agreement', 0)
    document.add_paragraph(agreement_text)
    # document.save(document_path)

    # # Store agreement details in MongoDB
    # agreement_record = {
    #     "party_a": state.party_a,
    #     "employee_name": state.employee_name,
    #     "jurisdiction": state.jurisdiction,
    #     "agreement_text": agreement_text,
    #     "document_path": document_path,
    #     "details": agreement_details
    # }

    # # Insert into MongoDB and get the document ID
    # inserted_agreement = agreements_collection.insert_one(agreement_record)
    # document_id = str(inserted_agreement.inserted_id)  # Convert ObjectId to string


    # Retrieve the document ID from the agreement generation function
    document_id = agreements_collection.find_one(
        {"employee_name": state.employee_name, "party_a": state.party_a},
        {"_id": 1}
    )["_id"]
    document_id = str(document_id)  # Convert ObjectId to string

    
    # Clear the session after response is formed
    sessions.pop(user_id)

    return {
        "agreement_text": agreement_text,
        # "document_path": document_path,
        "document_id": document_id  # Returning generated document ID
    }
    
    
# Endpoint to process user responses dynamically for Employee Agreement
@app.post("/employeeagreementprocess_response")
async def employee_process_response(request: Request, response: dict = Body(..., example={"message": "string"})):
    user_id = request.client.host
    message = response["message"]

    # Check what part of the conversation we're in based on the session
    state = sessions.get(user_id, EmployeeConversationState())

    if not state.party_a:
        update_employee_session(user_id, "party_a", message)
    elif not state.employee_name:
        update_employee_session(user_id, "employee_name", message)
    elif not state.jurisdiction:
        update_employee_session(user_id, "jurisdiction", message)
    elif not state.employee_position:
        update_employee_session(user_id, "employee_position", message)
    elif not state.employee_salary:
        update_employee_session(user_id, "employee_salary", message)
    elif not state.pay_frequency:
        update_employee_session(user_id, "pay_frequency", message)
    elif not state.probation_period:
        update_employee_session(user_id, "probation_period", message)
    elif not state.working_hours:
        update_employee_session(user_id, "working_hours", message)
    elif not state.non_compete_duration:
        update_employee_session(user_id, "non_compete_duration", message)
    elif not state.notice_period:
        update_employee_session(user_id, "notice_period", message)
    elif not state.dispute_resolution:
        update_employee_session(user_id, "dispute_resolution", message)
    elif not state.agreement_date:
        update_employee_session(user_id, "agreement_date", message)

    # Redirect back to chat interaction
    return await employee_chat_interaction(request)



# ============================================================
# ===================== Corporate NDA API ====================
# ============================================================

# Collection where NDAs will be stored
nda_collection = db["generate_nda"]

# Data model for NDA Conversation State
class NDAConversationState(BaseModel):
    party_a: str = None
    party_b: str = None
    jurisdiction: str = None
    effective_date: str = None
    term_duration: str = None
    disclosing_party_name: str = None
    disclosing_party_address: str = None
    disclosing_party_contact_person: str = None
    disclosing_party_email: str = None
    receiving_party_name: str = None
    receiving_party_address: str = None
    receiving_party_contact_person: str = None
    receiving_party_email: str = None
    confidential_information_description: str = None
    purpose: str = None
    notice_addresses: str = None
    jurisdiction_state: str = None

# Function to update session state for NDA
def update_nda_session(user_id, key, value):
    if user_id not in sessions:
        sessions[user_id] = NDAConversationState()
    setattr(sessions[user_id], key, value)

# Function to generate Corporate NDA using GPT-3.5 Turbo
def generate_corporate_nda(party_a, party_b, jurisdiction, nda_details):
    # Define jurisdiction-specific requirements
    jurisdiction_details = {
        "singapore": {
            "governing_law": "This Agreement shall be governed by and construed in accordance with the laws of Singapore. The parties submit to the exclusive jurisdiction of the courts of Singapore.",
            "additional_clauses": "Both parties agree to comply with the Personal Data Protection Act (PDPA) of Singapore."
        },
        "uae": {
            "governing_law": "This Agreement shall be governed by and construed in accordance with the laws of the United Arab Emirates. The parties submit to the exclusive jurisdiction of the courts of the UAE.",
            "additional_clauses": "The parties acknowledge and agree to comply with the UAE Federal Law No. 2 of 2019 on the Use of Information and Communication Technology (ICT) in Health Fields if applicable."
        },
        "india": {
            "governing_law": "This Agreement shall be governed by and construed in accordance with the laws of India. The parties submit to the exclusive jurisdiction of the courts of [Specify State], India.",
            "additional_clauses": "Both parties agree to comply with the Information Technology Act, 2000, and the rules thereunder."
        }
    }

    # Standardize the jurisdiction input to lowercase
    jurisdiction_key = jurisdiction.lower()

    # Check if the jurisdiction is supported
    if jurisdiction_key not in jurisdiction_details:
        return {"error": f"Jurisdiction '{jurisdiction}' is not supported."}

    # Get jurisdiction-specific details
    jd = jurisdiction_details[jurisdiction_key]

    # Prepare the prompt for GPT-3.5 Turbo
    prompt = f"""
    Draft a comprehensive Corporate Non-Disclosure Agreement (NDA) between {party_a} (Disclosing Party) and {party_b} (Receiving Party) under the jurisdiction of {jurisdiction.title()}.
    The agreement should be detailed and include all clauses as per the specified jurisdiction. Include all standard NDA clauses.

    **Effective Date:** {nda_details['effective_date']}
    **Term Duration:** {nda_details['term_duration']} years
    **Disclosing Party:**
    - Name: {nda_details['disclosing_party_name']}
    - Address: {nda_details['disclosing_party_address']}
    - Contact Person: {nda_details['disclosing_party_contact_person']}
    - Email: {nda_details['disclosing_party_email']}

    **Receiving Party:**
    - Name: {nda_details['receiving_party_name']}
    - Address: {nda_details['receiving_party_address']}
    - Contact Person: {nda_details['receiving_party_contact_person']}
    - Email: {nda_details['receiving_party_email']}

    **Confidential Information:**
    - Description: {nda_details['confidential_information_description']}
    
    **Purpose:**
    - {nda_details['purpose']}

    **Notices:**
    - Addresses for Notices: {nda_details['notice_addresses']}

    **Governing Law and Jurisdiction:**
    {jd['governing_law']}
    
    **Additional Clauses:**
    {jd['additional_clauses']}
    """

    # Call Bedrock Claude to generate the NDA
    payload = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 4096,
        "system": "You are a highly skilled legal assistant specializing in drafting comprehensive corporate Non-Disclosure Agreements (NDAs). Provide the full NDA based on the details provided, ensuring all clauses are included and compliant with the specified jurisdiction. Generate at least 7500 words.",
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    response = client.invoke_model(
        modelId="anthropic.claude-3-sonnet-20240229-v1:0",
        body=json.dumps(payload),
        contentType="application/json"
    )

    response_body = json.loads(response["body"].read()) if hasattr(response["body"], "read") else json.loads(response["body"])
    nda_agreement = response_body["content"][0]["text"].strip() if "content" in response_body and response_body["content"] else "No response from model."
    return nda_agreement

# Endpoint to handle chat-based interaction for NDA
@app.post("/nda_chat")
async def nda_chat_interaction(request: Request):
    user_id = request.client.host  # Or another identifier (auth token, etc.)
    
    # Retrieve the current conversation state from session
    state = sessions.get(user_id, NDAConversationState())
    
    # Check what information is missing and prompt for that
    if not state.party_a:
        return {"message": "Who is the Disclosing Party (party_a)?"}
    elif not state.party_b:
        return {"message": "Who is the Receiving Party (party_b)?"}
    elif not state.jurisdiction:
        return {"message": "What is the jurisdiction (india, uae, singapore)?"}
    elif not state.effective_date:
        return {"message": "What is the effective date of the Agreement (e.g., 1st January 2024)?"}
    elif not state.term_duration:
        return {"message": "What is the term duration of confidentiality obligations (in years)?"}
    elif not state.disclosing_party_name:
        return {"message": "What is the Disclosing Party's full legal name?"}
    elif not state.disclosing_party_address:
        return {"message": "What is the Disclosing Party's address?"}
    elif not state.disclosing_party_contact_person:
        return {"message": "Who is the Disclosing Party's contact person?"}
    elif not state.disclosing_party_email:
        return {"message": "What is the Disclosing Party's email address?"}
    elif not state.receiving_party_name:
        return {"message": "What is the Receiving Party's full legal name?"}
    elif not state.receiving_party_address:
        return {"message": "What is the Receiving Party's address?"}
    elif not state.receiving_party_contact_person:
        return {"message": "Who is the Receiving Party's contact person?"}
    elif not state.receiving_party_email:
        return {"message": "What is the Receiving Party's email address?"}
    elif not state.confidential_information_description:
        return {"message": "Provide a description of the confidential information."}
    elif not state.purpose:
        return {"message": "What is the purpose for which the confidential information is disclosed?"}
    elif not state.notice_addresses:
        return {"message": "What are the addresses for notices?"}
    
    # Once all information is collected, generate the NDA using GPT-3.5 Turbo
    nda_details = {
        "effective_date": state.effective_date,
        "term_duration": state.term_duration,
        "disclosing_party_name": state.disclosing_party_name,
        "disclosing_party_address": state.disclosing_party_address,
        "disclosing_party_contact_person": state.disclosing_party_contact_person,
        "disclosing_party_email": state.disclosing_party_email,
        "receiving_party_name": state.receiving_party_name,
        "receiving_party_address": state.receiving_party_address,
        "receiving_party_contact_person": state.receiving_party_contact_person,
        "receiving_party_email": state.receiving_party_email,
        "confidential_information_description": state.confidential_information_description,
        "purpose": state.purpose,
        "notice_addresses": state.notice_addresses,
        "jurisdiction_state": state.jurisdiction_state,
    }
    
    nda_agreement = generate_corporate_nda(state.party_a, state.party_b, state.jurisdiction, nda_details)
    
    # Store the generated NDA as a Word document
    document_directory = os.path.join("generated_documents", "corporate_nda")
    os.makedirs(document_directory, exist_ok=True)  # Ensure the directory exists
    
    filename = f"{state.party_a}_nda_{state.party_b}.docx"
    document_path = os.path.join(document_directory, filename)
    

    # Create the Word document
    document = Document()
    document.add_heading('Corporate Non-Disclosure Agreement (NDA)', 0)
    document.add_paragraph(nda_agreement)
    document.save(document_path)
    
    # Store NDA details in MongoDB
    nda_record = {
        "party_a": state.party_a,
        "party_b": state.party_b,
        "jurisdiction": state.jurisdiction,
        "nda_text": nda_agreement,
        "document_path": document_path,
        "details": nda_details
    }
    nda_collection.insert_one(nda_record)
    
    nda_record.pop("_id", None)
    
     # Insert into MongoDB and get the document ID
    inserted_nda = nda_collection.insert_one(nda_record)
    document_id = str(inserted_nda.inserted_id)  # Convert ObjectId to string
    print(f"Inserted NDA Document ID: {document_id}")
    # Clear the session after response is formed
    sessions.pop(user_id)

    return {
        "nda_details": nda_agreement,
        "document_path": document_path,
        "document_id": document_id  # Returning generated document ID
    }

# Endpoint to process user response and update the session for NDA
@app.post("/nda_process_response")
async def nda_process_response(request: Request, response: dict = Body(..., example={"message": "string"})):
    user_id = request.client.host  # Identify the user
    
    # Retrieve the current conversation state or create a new one
    state = sessions.get(user_id, NDAConversationState())
    
    # Extract the message (user input)
    message = response["message"]

    # Update the session with the correct data based on the current state
    if not state.party_a:
        state.party_a = message
    elif not state.party_b:
        state.party_b = message
    elif not state.jurisdiction:
        state.jurisdiction = message
    elif not state.effective_date:
        state.effective_date = message
    elif not state.term_duration:
        state.term_duration = message
    elif not state.disclosing_party_name:
        state.disclosing_party_name = message
    elif not state.disclosing_party_address:
        state.disclosing_party_address = message
    elif not state.disclosing_party_contact_person:
        state.disclosing_party_contact_person = message
    elif not state.disclosing_party_email:
        state.disclosing_party_email = message
    elif not state.receiving_party_name:
        state.receiving_party_name = message
    elif not state.receiving_party_address:
        state.receiving_party_address = message
    elif not state.receiving_party_contact_person:
        state.receiving_party_contact_person = message
    elif not state.receiving_party_email:
        state.receiving_party_email = message
    elif not state.confidential_information_description:
        state.confidential_information_description = message
    elif not state.purpose:
        state.purpose = message
    elif not state.notice_addresses:
        state.notice_addresses = message

    # Save the updated state in the session
    sessions[user_id] = state

    # Redirect back to chat interaction to ask the next question or finish the conversation
    return await nda_chat_interaction(request)


# ============================================================
# ==================== Lease Agreement API ===================
# ============================================================

# Collection where Lease Agreements will be stored
lease_collection = db["generate_lease_contract"]

# Data model for Lease Agreement Conversation State
class LeaseConversationState(BaseModel):
    party_a: str = None
    party_b: str = None
    jurisdiction: str = None
    agreement_date: str = None
    commencement_date: str = None
    lease_ending_date: str = None
    notice_periods: str = None
    termination_notice_period: str = None
    landlord_signature_date: str = None
    tenant_signature_date: str = None
    witness_signature_date: str = None
    landlord_name: str = None
    landlord_address: str = None
    landlord_contact: str = None
    landlord_email: str = None
    landlord_id: str = None
    tenant_company_name: str = None
    tenant_registered_address: str = None
    tenant_contact_person: str = None
    tenant_contact_number: str = None
    tenant_email: str = None
    tenant_id: str = None
    property_address: str = None
    property_location: str = None
    structure_type: str = None
    area_size: str = None
    facilities: str = None
    permitted_use: str = None
    total_annual_rent: str = None
    installment_amounts: str = None
    payment_frequency: str = None
    payment_method: str = None
    security_deposit_amount: str = None
    security_deposit_conditions: str = None
    late_fee_penalties: str = None
    tax_details: str = None
    lease_duration: str = None
    renewal_options: str = None
    maintenance_responsibilities: str = None
    utilities_responsibilities: str = None
    sublease_terms: str = None
    alterations_policy: str = None
    insurance_requirements: str = None
    compliance_requirements: str = None
    environmental_conditions: str = None
    confidentiality_terms: str = None
    dispute_resolution: str = None

# Function to update session state for Lease Agreement
def update_lease_session(user_id, key, value):
    if user_id not in sessions:
        sessions[user_id] = LeaseConversationState()
    setattr(sessions[user_id], key, value)

# Function to generate Lease Agreement using GPT-3.5 Turbo
def generate_lease_contract(party_a, party_b, jurisdiction, lease_details):
    # Define jurisdiction-specific requirements
    jurisdiction_details = {
        "singapore": {
            "currency": "SGD",
            "id_type": "Company Registration Number",
            "governing_law": "This Agreement shall be governed by and construed in accordance with the laws of Singapore. Parties agree to submit to the exclusive jurisdiction of the Singapore courts.",
            "stamp_duty_note": "Stamp duty is payable on this Agreement, and the Tenant shall bear the cost."
        },
        "uae": {
            "currency": "AED",
            "id_type": "Trade License Number",
            "governing_law": "This Agreement shall be governed by and construed in accordance with the laws of the United Arab Emirates. Parties agree to submit to the exclusive jurisdiction of the UAE courts.",
            "stamp_duty_note": "It is essential to register the lease agreement with the relevant Emirate's authorities (e.g., Ejari system in Dubai) to make it legally enforceable."
        },
        "india": {
            "currency": "INR",
            "id_type": "Corporate Identification Number (CIN)",
            "governing_law": "This Agreement shall be governed by and construed in accordance with the laws of India. Parties agree to submit to the exclusive jurisdiction of the courts in the state where the property is located.",
            "stamp_duty_note": "This Agreement should be executed on appropriate stamp paper as per the state-specific stamp duty rates and registered if required."
        }
    }

    # Standardize the jurisdiction input to lowercase
    jurisdiction_key = jurisdiction.lower()

    # Check if the jurisdiction is supported
    if jurisdiction_key not in jurisdiction_details:
        return {"error": f"Jurisdiction '{jurisdiction}' is not supported."}

    # Get jurisdiction-specific details from the dictionary
    jd = jurisdiction_details[jurisdiction_key]

    # Define standard clauses for corporate lease agreements
    standard_clauses = f"""
    1. **Definitions and Interpretation**: 
       This section provides definitions for terms used throughout the Agreement and rules for interpreting the provisions.

    2. **Grant of Lease**:
       The Landlord hereby leases the premises to the Tenant, and the Tenant accepts the lease, subject to the terms and conditions of this Agreement.

    3. **Term of Lease**:
       Specifies the duration of the lease, including the commencement and expiration dates.

    4. **Rent**:
       Details the rent amount, payment schedule, methods of payment, and any provisions for rent escalation.

    5. **Security Deposit**:
       Outlines the amount of the security deposit, the conditions under which it may be retained or returned, and any interest obligations.

    6. **Use of Premises**:
       Specifies the permitted use of the premises and any restrictions on usage.

    7. **Maintenance and Repairs**:
       Details the responsibilities of both parties regarding the maintenance and repair of the premises.

    8. **Utilities and Services**:
       Specifies which utilities and services the Tenant is responsible for and any obligations of the Landlord.

    9. **Compliance with Laws**:
       The Tenant shall comply with all applicable laws, regulations, and ordinances related to its use of the premises.

    10. **Insurance**:
        The Tenant shall, at its own expense, obtain and maintain comprehensive insurance policies covering public liability, property damage, and any other insurance required by law or deemed necessary.

    11. **Indemnification**:
        The Tenant agrees to indemnify and hold harmless the Landlord from any claims, damages, or liabilities arising out of the Tenant's use of the premises.

    12. **Alterations and Improvements**:
        The Tenant shall not make any alterations or improvements to the premises without the prior written consent of the Landlord.

    13. **Assignment and Subletting**:
        The Tenant shall not assign this Agreement or sublet the premises, in whole or in part, without the prior written consent of the Landlord.

    14. **Default and Remedies**:
        Detailed provisions outlining events of default, notice requirements, and remedies available to the Landlord, including the right to terminate the Agreement and repossess the premises.

    15. **Force Majeure**:
        Neither party shall be liable for any failure to perform its obligations due to causes beyond its reasonable control, including natural disasters, acts of terrorism, or government actions.

    16. **Confidentiality**:
        Both parties agree to keep the terms of this Agreement and any proprietary information confidential, except as required by law.

    17. **Dispute Resolution**:
        {lease_details['dispute_resolution']}.

    18. **Notices**:
        All notices under this Agreement shall be in writing and delivered to the addresses specified herein.

    19. **Entire Agreement**:
        This Agreement constitutes the entire agreement between the parties and supersedes all prior understandings.

    20. **Severability**:
        If any provision of this Agreement is found to be unenforceable, the remainder shall continue in full force and effect.

    21. **Execution**:
        This Agreement may be executed in counterparts, each of which shall be deemed an original.

    22. **Governing Law**:
        {jd['governing_law']}

    23. **Stamp Duty and Registration**:
        {jd['stamp_duty_note']}

    24. **Special Conditions**:
        Any additional terms and conditions mutually agreed upon by the parties.
    """

    # Build the prompt for Bedrock Claude
    import json
    prompt = f"""
Draft a comprehensive Corporate Lease Agreement between {party_a} (Landlord) and {party_b} (Tenant) under the jurisdiction of {jurisdiction.title()}.
The agreement should be very detailed and include all clauses as per the specified jurisdiction. Do not miss anything.

**Agreement Date:** {lease_details['agreement_date']}

**Parties:**
- **Landlord:**
  - Name: {lease_details['landlord_name']}
  - Address: {lease_details['landlord_address']}
  - Contact Number: {lease_details['landlord_contact']}
  - Email: {lease_details['landlord_email']}
  - {jd['id_type']}: {lease_details['landlord_id']}
- **Tenant:**
  - Company Name: {lease_details['tenant_company_name']}
  - Registered Address: {lease_details['tenant_registered_address']}
  - Contact Person: {lease_details['tenant_contact_person']}
  - Contact Number: {lease_details['tenant_contact_number']}
  - Email: {lease_details['tenant_email']}
  - {jd['id_type']}: {lease_details['tenant_id']}

**Premises:**
- Property Address: {lease_details['property_address']}
- Location Details: {lease_details['property_location']}
- Structure Type: {lease_details['structure_type']}
- Area Size: {lease_details['area_size']}
- Facilities Included: {lease_details['facilities']}
- Permitted Use: {lease_details['permitted_use']}

**Lease Term:**
- Lease Duration: {lease_details['lease_duration']}
- Commencement Date: {lease_details['commencement_date']}
- Lease Ending Date: {lease_details['lease_ending_date']}
- Renewal Options: {lease_details['renewal_options']}

**Financial Terms:**
- Total Annual Rent: {jd['currency']} {lease_details['total_annual_rent']}
- Installment Amounts: {jd['currency']} {lease_details['installment_amounts']}
- Payment Frequency: {lease_details['payment_frequency']}
- Payment Method: {lease_details['payment_method']}
- Security Deposit Amount: {jd['currency']} {lease_details['security_deposit_amount']}
- Security Deposit Conditions: {lease_details['security_deposit_conditions']}
- Late Fee Penalties: {jd['currency']} {lease_details['late_fee_penalties']}
- Taxes: {lease_details['tax_details']}

**Responsibilities and Obligations:**
- Maintenance Responsibilities: {lease_details['maintenance_responsibilities']}
- Utilities Responsibilities: {lease_details['utilities_responsibilities']}
- Subleasing Terms: {lease_details['sublease_terms']}
- Alterations and Improvements: {lease_details['alterations_policy']}
- Insurance Requirements: {lease_details['insurance_requirements']}
- Compliance Requirements: {lease_details['compliance_requirements']}
- Environmental Conditions: {lease_details['environmental_conditions']}
- Confidentiality Terms: {lease_details['confidentiality_terms']}
- Notice Period for Breaches: {lease_details['notice_periods']} days
- Termination Notice Period: {lease_details['termination_notice_period']} days

**Standard Clauses:**
{standard_clauses}

**Signatures:**
- Landlord Signature Date: {lease_details['landlord_signature_date']}
- Tenant Signature Date: {lease_details['tenant_signature_date']}
- Witness Signature Date: {lease_details['witness_signature_date']}

Ensure that the agreement includes all standard clauses for corporate lease agreements, adjusted for the specified jurisdiction, and is drafted in clear, formal legal language.
"""

    body = {
        "anthropic_version": "bedrock-2023-05-31",
        "system": "You are a highly skilled legal assistant specializing in drafting comprehensive corporate lease agreements. Provide the full lease agreement based on the details provided, ensuring all clauses are included and compliant with the specified jurisdiction. Generate at least 7000 words.",
        "messages": [
            {"role": "user", "content": [
                {"type": "text", "text": prompt}
            ]}
        ],
        "max_tokens": 4096,
        "temperature": 0.5
    }
    response = client.invoke_model(
        modelId="anthropic.claude-3-sonnet-20240229-v1:0",
        body=json.dumps(body),
        contentType="application/json",
        accept="application/json"
    )
    response_body = response["body"].read()
    try:
        result = json.loads(response_body)
    except Exception as e:
        print("Could not parse JSON:", str(e))
        raise ValueError("Failed to parse Bedrock response as JSON")
    lease_agreement = None
    if "results" in result:
        lease_agreement = result["results"][0]["content"][0]["text"].strip()
    elif "output" in result:
        lease_agreement = result["output"]["content"][0]["text"].strip()
    elif "generation" in result:
        lease_agreement = result["generation"]["content"][0]["text"].strip()
    elif isinstance(result, dict) and "content" in result and isinstance(result["content"], list):
        lease_agreement = result["content"][0].get("text", "").strip()
    elif isinstance(result, str):
        lease_agreement = result.strip()
    else:
        raise ValueError("Cannot find generated lease agreement in Bedrock response")
    return lease_agreement

# Endpoint to handle chat-based interaction for Lease Agreement
@app.post("/lease_chat")
async def lease_chat_interaction(request: Request):
    user_id = request.client.host  # Or another identifier (auth token, etc.)
    
    # Retrieve the current conversation state from session
    state = sessions.get(user_id, LeaseConversationState())
    
    # Check what information is missing and prompt for that
    if not state.party_a:
        return {"message": "Who is the Landlord (party_a)?"}
    elif not state.party_b:
        return {"message": "Who is the Tenant (party_b)?"}
    elif not state.jurisdiction:
        return {"message": "What is the jurisdiction (india, uae, singapore)?"}
    elif not state.agreement_date:
        return {"message": "What is the agreement date?"}
    elif not state.commencement_date:
        return {"message": "What is the lease commencement date?"}
    elif not state.lease_ending_date:
        return {"message": "What is the lease ending date?"}
    elif not state.notice_periods:
        return {"message": "What is the notice period for breaches (in days)?"}
    elif not state.termination_notice_period:
        return {"message": "What is the termination notice period (in days)?"}
    elif not state.landlord_name:
        return {"message": "What is the Landlord's full legal name?"}
    elif not state.landlord_address:
        return {"message": "What is the Landlord's address?"}
    elif not state.landlord_contact:
        return {"message": "What is the Landlord's contact number?"}
    elif not state.landlord_email:
        return {"message": "What is the Landlord's email address?"}
    elif not state.landlord_id:
        return {"message": f"What is the Landlord's ID ({state.jurisdiction})?"}
    elif not state.tenant_company_name:
        return {"message": "What is the Tenant Company's full legal name?"}
    elif not state.tenant_registered_address:
        return {"message": "What is the Tenant Company's registered address?"}
    elif not state.tenant_contact_person:
        return {"message": "Who is the Tenant Company's contact person?"}
    elif not state.tenant_contact_number:
        return {"message": "What is the Tenant Company's contact number?"}
    elif not state.tenant_email:
        return {"message": "What is the Tenant Company's email address?"}
    elif not state.tenant_id:
        return {"message": f"What is the Tenant Company's ID ({state.jurisdiction})?"}
    elif not state.property_address:
        return {"message": "What is the full property address?"}
    elif not state.property_location:
        return {"message": "What are the specific location details of the property?"}
    elif not state.structure_type:
        return {"message": "What is the structure type (e.g., office space, warehouse)?"}
    elif not state.area_size:
        return {"message": "What is the area size (e.g., 5,000 square feet)?"}
    elif not state.facilities:
        return {"message": "What facilities are included?"}
    elif not state.permitted_use:
        return {"message": "What is the permitted use of the premises?"}
    elif not state.total_annual_rent:
        return {"message": f"What is the total annual rent amount (in {state.jurisdiction})?"}
    elif not state.installment_amounts:
        return {"message": f"What are the installment amounts (in {state.jurisdiction})?"}
    elif not state.payment_frequency:
        return {"message": "What is the payment frequency (e.g., monthly, quarterly)?"}
    elif not state.payment_method:
        return {"message": "What is the payment method (e.g., bank transfer)?"}
    elif not state.security_deposit_amount:
        return {"message": f"What is the security deposit amount (in {state.jurisdiction})?"}
    elif not state.security_deposit_conditions:
        return {"message": "What are the conditions under which the security deposit may be forfeited?"}
    elif not state.late_fee_penalties:
        return {"message": f"What are the late fee penalties (in {state.jurisdiction})?"}
    elif not state.tax_details:
        return {"message": "What are the details of any applicable taxes (e.g., GST/VAT)?"}
    elif not state.lease_duration:
        return {"message": "What is the lease duration (e.g., 3 years)?"}
    elif not state.renewal_options:
        return {"message": "What are the renewal options?"}
    elif not state.maintenance_responsibilities:
        return {"message": "What are the maintenance responsibilities?"}
    elif not state.utilities_responsibilities:
        return {"message": "What are the utilities responsibilities?"}
    elif not state.sublease_terms:
        return {"message": "What are the subleasing terms (e.g., allowed with Landlord's consent)?"}
    elif not state.alterations_policy:
        return {"message": "What is the policy on alterations and improvements?"}
    elif not state.insurance_requirements:
        return {"message": "What are the insurance requirements for the Tenant?"}
    elif not state.compliance_requirements:
        return {"message": "What are the compliance requirements with local laws and regulations?"}
    elif not state.environmental_conditions:
        return {"message": "What are any environmental conditions or requirements?"}
    elif not state.confidentiality_terms:
        return {"message": "What are the confidentiality terms?"}
    elif not state.dispute_resolution:
        return {"message": "What is the dispute resolution mechanism (e.g., arbitration, mediation)?"}
    elif not state.landlord_signature_date:
        return {"message": "What is the Landlord's signature date?"}
    elif not state.tenant_signature_date:
        return {"message": "What is the Tenant's signature date?"}
    elif not state.witness_signature_date:
        return {"message": "What is the Witness's signature date?"}
    
    # Once all information is collected, generate the Lease Agreement using GPT-3.5 Turbo
    lease_details = {
        "agreement_date": state.agreement_date,
        "landlord_name": state.landlord_name,
        "landlord_address": state.landlord_address, 
        "landlord_contact": state.landlord_contact,
        "landlord_email": state.landlord_email,
        "landlord_id": state.landlord_id,
        "tenant_company_name": state.tenant_company_name,
        "tenant_registered_address": state.tenant_registered_address,
        "tenant_contact_person": state.tenant_contact_person,
        "tenant_contact_number": state.tenant_contact_number,
        "tenant_email": state.tenant_email,
        "tenant_id": state.tenant_id,
        "property_address": state.property_address,
        "property_location": state.property_location,
        "structure_type": state.structure_type,
        "area_size": state.area_size,
        "facilities": state.facilities,
        "permitted_use": state.permitted_use,
        "lease_duration": state.lease_duration,
        "commencement_date": state.commencement_date,
        "lease_ending_date": state.lease_ending_date,
        "renewal_options": state.renewal_options,
        "total_annual_rent": state.total_annual_rent,
        "installment_amounts": state.installment_amounts,
        "payment_frequency": state.payment_frequency,
        "payment_method": state.payment_method,
        "security_deposit_amount": state.security_deposit_amount,
        "security_deposit_conditions": state.security_deposit_conditions,
        "late_fee_penalties": state.late_fee_penalties,
        "tax_details": state.tax_details,
        "maintenance_responsibilities": state.maintenance_responsibilities,
        "utilities_responsibilities": state.utilities_responsibilities,
        "sublease_terms": state.sublease_terms,
        "alterations_policy": state.alterations_policy,
        "insurance_requirements": state.insurance_requirements,
        "compliance_requirements": state.compliance_requirements,
        "environmental_conditions": state.environmental_conditions,
        "confidentiality_terms": state.confidentiality_terms,
        "notice_periods": state.notice_periods,
        "termination_notice_period": state.termination_notice_period,
        "landlord_signature_date": state.landlord_signature_date,
        "tenant_signature_date": state.tenant_signature_date,
        "witness_signature_date": state.witness_signature_date,
        "dispute_resolution": state.dispute_resolution
    }
    
    lease_agreement = generate_lease_contract(state.party_a, state.party_b, state.jurisdiction, lease_details)

    # Store the lease agreement as a Word document
    document_directory = os.path.join("generated_documents", "lease_contract")
    os.makedirs(document_directory, exist_ok=True)  # Ensure the directory exists
    
    filename = f"{state.party_a}_lease_agreement_{state.party_b}.docx"
    document_path = os.path.join(document_directory, filename)
    
    # Create the Word document
    document = Document()
    document.add_heading('Corporate Lease Agreement', 0)
    document.add_paragraph(lease_agreement)
    document.save(document_path)
    
    # Store Lease Agreement details in MongoDB
    lease_record = {
        "party_a": state.party_a,
        "party_b": state.party_b,
        "jurisdiction": state.jurisdiction,
        "lease_text": lease_agreement,
        "document_path": document_path,
        "details": lease_details
    }
    lease_collection.insert_one(lease_record)
    
    lease_record.pop("_id", None)
    
    # Insert into MongoDB and get the document ID
    inserted_lease = lease_collection.insert_one(lease_record)
    document_id = str(inserted_lease.inserted_id)  # Convert ObjectId to string
    
    # Clear the session after response is formed
    sessions.pop(user_id)

    return {
        "lease_agreement": lease_agreement,
        "document_path": document_path,
        "document_id": document_id  # Returning generated document ID
    }

# Endpoint to process user response and update the session for Lease Agreement
@app.post("/lease_process_response")
async def lease_process_response(request: Request, response: dict = Body(..., example={"message": "string"})):
    user_id = request.client.host  # Identify the user
    
    # Retrieve the current conversation state or create a new one
    state = sessions.get(user_id, LeaseConversationState())
    
    # Extract the message (user input)
    message = response["message"]

    # Update the session with the correct data based on the current state
    if not state.party_a:
        state.party_a = message
    elif not state.party_b:
        state.party_b = message
    elif not state.jurisdiction:
        state.jurisdiction = message
    elif not state.agreement_date:
        state.agreement_date = message
    elif not state.commencement_date:
        state.commencement_date = message
    elif not state.lease_ending_date:
        state.lease_ending_date = message
    elif not state.notice_periods:
        state.notice_periods = message
    elif not state.termination_notice_period:
        state.termination_notice_period = message
    elif not state.landlord_name:
        state.landlord_name = message
    elif not state.landlord_address:
        state.landlord_address = message
    elif not state.landlord_contact:
        state.landlord_contact = message
    elif not state.landlord_email:
        state.landlord_email = message
    elif not state.landlord_id:
        state.landlord_id = message
    elif not state.tenant_company_name:
        state.tenant_company_name = message
    elif not state.tenant_registered_address:
        state.tenant_registered_address = message
    elif not state.tenant_contact_person:
        state.tenant_contact_person = message
    elif not state.tenant_contact_number:
        state.tenant_contact_number = message
    elif not state.tenant_email:
        state.tenant_email = message
    elif not state.tenant_id:
        state.tenant_id = message
    elif not state.property_address:
        state.property_address = message
    elif not state.property_location:
        state.property_location = message
    elif not state.structure_type:
        state.structure_type = message
    elif not state.area_size:
        state.area_size = message
    elif not state.facilities:
        state.facilities = message
    elif not state.permitted_use:
        state.permitted_use = message
    elif not state.total_annual_rent:
        state.total_annual_rent = message
    elif not state.installment_amounts:
        state.installment_amounts = message
    elif not state.payment_frequency:
        state.payment_frequency = message
    elif not state.payment_method:
        state.payment_method = message
    elif not state.security_deposit_amount:
        state.security_deposit_amount = message
    elif not state.security_deposit_conditions:
        state.security_deposit_conditions = message
    elif not state.late_fee_penalties:
        state.late_fee_penalties = message
    elif not state.tax_details:
        state.tax_details = message
    elif not state.lease_duration:
        state.lease_duration = message
    elif not state.renewal_options:
        state.renewal_options = message
    elif not state.maintenance_responsibilities:
        state.maintenance_responsibilities = message
    elif not state.utilities_responsibilities:
        state.utilities_responsibilities = message
    elif not state.sublease_terms:
        state.sublease_terms = message
    elif not state.alterations_policy:
        state.alterations_policy = message
    elif not state.insurance_requirements:
        state.insurance_requirements = message
    elif not state.compliance_requirements:
        state.compliance_requirements = message
    elif not state.environmental_conditions:
        state.environmental_conditions = message
    elif not state.confidentiality_terms:
        state.confidentiality_terms = message
    elif not state.dispute_resolution:
        state.dispute_resolution = message
    elif not state.landlord_signature_date:
        state.landlord_signature_date = message
    elif not state.tenant_signature_date:
        state.tenant_signature_date = message
    elif not state.witness_signature_date:
        state.witness_signature_date = message

    # Save the updated state in the session
    sessions[user_id] = state

    # Redirect back to chat interaction to ask the next question or finish the conversation
    return await lease_chat_interaction(request)



#Endpoint to download the generated document
@app.get("/download-document/{document_id}")
async def download_document(document_id: str):
    try:
        # List of collections to check
        collections = ["generate_nda", "generate_lease_contract", "generate_employee_agree"]

        document_record = None
        for collection in collections:
            document_record = db[collection].find_one({"_id": ObjectId(document_id)})
            if document_record:  # If found, break the loop
                break

        if not document_record:
            raise HTTPException(status_code=404, detail="Document not found in any collection")

        document_path = document_record.get("document_path")

        if not document_path or not os.path.exists(document_path):
            raise HTTPException(status_code=404, detail="File not found on server")

        # Return the file as a downloadable response
        return FileResponse(
            path=document_path,
            filename=os.path.basename(document_path),
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error downloading file: {str(e)}")



#============================below is to show uploaded document history===============================

# Base directory containing subfolders
BASE_DIRECTORY = "uploaded_files"  # Replace with the actual base directory path

# Define the response model
class FileInfo(BaseModel):
    name: str
    path: str
    modified_time: datetime

# Endpoint to fetch the 5 most recent files from a specific folder
@app.get("/recent-files/{folder_name}", response_model=List[FileInfo])
async def get_recent_files(folder_name: str):
    try:
        # Construct the full path to the requested folder
        folder_path = os.path.join(BASE_DIRECTORY, folder_name)

        # Check if the folder exists
        if not os.path.exists(folder_path):
            raise HTTPException(status_code=404, detail=f"Folder '{folder_name}' does not exist")

        # Get all files in the folder with their modification times
        files = [
            {
                "name": f,
                "path": os.path.join(folder_path, f),
                "modified_time": os.path.getmtime(os.path.join(folder_path, f))
            }
            for f in os.listdir(folder_path)
            if os.path.isfile(os.path.join(folder_path, f))
        ]

        if not files:
            raise HTTPException(status_code=404, detail="No files found in the folder")

        # Sort files by modification time in descending order
        recent_files = sorted(files, key=lambda x: x["modified_time"], reverse=True)[:5]

        # Convert to response model
        response = [
            FileInfo(
                name=file["name"],
                path=file["path"],
                modified_time=datetime.fromtimestamp(file["modified_time"])
            )
            for file in recent_files
        ]
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    
#==========================below legal asistant api for query document==============================
# # Initialize ChromaDB client
# chroma_client = chromadb.Client(Settings(
#     persist_directory="chromadb_data"
# ))
# print("ChromaDB client initialized.")

# # Create or get a collection in ChromaDB
# collection_name = "document_embeddings"

# # Document query model
# class DocumentQuery(BaseModel):
#     question: str
#     document_id: str

# # Helper function to extract text from PDF
# def extract_text_from_pdf(file_path):
#     try:
#         with open(file_path, 'rb') as f:
#             pdf_reader = PyPDF2.PdfReader(f)
#             text = ""
#             for page in pdf_reader.pages:
#                 text += page.extract_text()
#             return text
#     except Exception as e:
#         print(f"Exception in extract_text_from_pdf: {str(e)}")
#         traceback.print_exc()
#         raise HTTPException(status_code=400, detail=f"Error extracting text from PDF: {str(e)}")

# # Helper function to extract text from Word document
# def extract_text_from_word(file_path):
#     try:
#         text = docx2txt.process(file_path)
#         return text
#     except Exception as e:
#         print(f"Exception in extract_text_from_word: {str(e)}")
#         traceback.print_exc()
#         raise HTTPException(status_code=400, detail=f"Error extracting text from Word document: {str(e)}")

# # Helper function to chunk the document content
# def chunk_text(text, max_tokens=500):
#     words = text.split()
#     chunks = []
#     current_chunk = []

#     for word in words:
#         current_chunk.append(word)
#         if len(current_chunk) >= max_tokens:
#             chunks.append(' '.join(current_chunk))
#             current_chunk = []

#     if current_chunk:
#         chunks.append(' '.join(current_chunk))

#     print(f"Chunked text into {len(chunks)} chunks.")
#     return chunks

# # Function to generate embeddings for text
# def generate_embeddings(text_list: List[str]) -> List[List[float]]:
#     try:
#         embeddings = []
#         batch_size = 20  #  recommends batching for efficiency

#         for i in range(0, len(text_list), batch_size):
#             batch = text_list[i:i+batch_size]
#             print(f"Generating embeddings for batch of size {len(batch)}.")
#             print(f"Batch content: {batch}")
#             response = client.embeddings.create(
#                 input=batch,
#                 model="text-embedding-ada-002"
#             )
#             print(f"Embedding response: {response}")
#             batch_embeddings = [data.embedding for data in response.data]
#             embeddings.extend(batch_embeddings)

#         print(f"Generated embeddings for {len(text_list)} texts.")
#         return embeddings
#     except Exception as e:
#         print(f"Exception in generate_embeddings: {str(e)}")
#         traceback.print_exc()
#         raise HTTPException(status_code=500, detail=f"Error generating embeddings: {str(e)}")


# # Serve uploaded files
# upload_dir = Path("uploaded_files/query_documents")
# upload_dir.mkdir(parents=True, exist_ok=True)  # Ensure directory exists
# app.mount("/uploaded_files", StaticFiles(directory=upload_dir.parent), name="uploaded_files")

# @app.post("/upload_document/")
# async def upload_document(file: UploadFile = File(...)):
#     try:
#         print(f"Received file: {file.filename}")
#         allowed_content_types = [
#             "application/pdf",
#             "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
#             "application/msword"
#         ]

#         if file.content_type not in allowed_content_types:
#             print(f"Unsupported file type: {file.content_type}")
#             raise HTTPException(status_code=400, detail="Only PDF and Word documents are supported.")

#         # Save the file with its original filename
#         sanitized_filename = file.filename.replace(" ", "_")  # Replace spaces with underscores for URL safety
#         file_path = upload_dir / sanitized_filename

#         # Ensure filename is unique to avoid overwriting
#         if file_path.exists():
#             unique_suffix = f"_{uuid.uuid4()}"
#             file_path = upload_dir / f"{Path(sanitized_filename).stem}{unique_suffix}{Path(sanitized_filename).suffix}"

#         with open(file_path, "wb") as buffer:
#             shutil.copyfileobj(file.file, buffer)
#         print(f"File saved to: {file_path}")

#         if file.content_type == "application/pdf":
#             content = extract_text_from_pdf(file_path)
#         elif file.content_type in ["application/vnd.openxmlformats-officedocument.wordprocessingml.document", "application/msword"]:
#             content = extract_text_from_word(file_path)
#         else:
#             raise HTTPException(status_code=400, detail="Unsupported file type.")

#         print(f"Extracted content length: {len(content)}")
#         print(f"Content preview: {content[:500]}")

#         document_id = str(uuid.uuid4())
#         print(f"Generated document ID: {document_id}")

#         chunks = chunk_text(content)
#         print(f"Number of chunks: {len(chunks)}")

#         embeddings = generate_embeddings(chunks)

#         collection = chroma_client.get_or_create_collection(name=collection_name)
#         print(f"Collection '{collection_name}' accessed.")

#         ids = [f"{document_id}_{idx}" for idx in range(len(chunks))]
#         metadatas = [{"document_id": document_id, "chunk_id": idx} for idx in range(len(chunks))]

#         collection.add(
#             ids=ids,
#             embeddings=embeddings,
#             metadatas=metadatas,
#             documents=chunks
#         )
#         print(f"Added embeddings to ChromaDB collection.")

#         # Construct view document URL
#         view_document_url = f"/uploaded_files/query_documents/{file_path.name}"

#         return {
#             "document_id": document_id,
#             "filename": file.filename,
#             "view_document_url": view_document_url
#         }
#     except HTTPException as he:
#         raise he
#     except Exception as e:
#         print(f"Exception in upload_document: {str(e)}")
#         traceback.print_exc()
#         raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")



# # Endpoint to query document content using RAG with ChromaDB
# @app.post("/query_document/")
# async def query_document(query: DocumentQuery):
#     try:
#         print(f"Received query: {query}")
#         question_embedding_response = client.embeddings.create(
#             input=[query.question],
#             model="text-embedding-ada-002"
#         )
#         print(f"Question embedding response: {question_embedding_response}")
#         question_embedding = question_embedding_response.data[0].embedding

#         collection = chroma_client.get_collection(name=collection_name)
#         print(f"Collection '{collection_name}' accessed.")

#         results = collection.query(
#             query_embeddings=[question_embedding],
#             n_results=3,
#             where={"document_id": query.document_id}
#         )
#         print(f"ChromaDB query results: {results}")

#         if not results['documents'] or not results['documents'][0]:
#             print("No relevant document chunks found.")
#             raise HTTPException(status_code=404, detail="No relevant document chunks found.")

#         top_chunks = results['documents'][0]
#         print(f"Top chunks retrieved: {top_chunks}")

#         context = "\n\n".join(top_chunks)
#         prompt = f"Answer the question based on the context below.\n\nContext: {context}\n\nQuestion: {query.question}\nAnswer:"
#         print(f"Generated prompt: {prompt}")

#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system", "content": "You are an experienced legal professional assistant."},
#                 {"role": "user", "content": prompt}
#             ],
#             temperature=0.7,
#             max_tokens=500
#         )
#         

#         answer = response.choices[0].message.content.strip()
#         return {"question": query.question, "answer": answer}
#     except Exception as e:
#         print(f"Exception in query_document: {str(e)}")
#         traceback.print_exc()
#         raise HTTPException(status_code=500, detail=str(e))

