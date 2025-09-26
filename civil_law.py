
from pdfminer.high_level import extract_text as extract_pdf_text  # For extracting text from PDF
import boto3
import os  # Importing the OS library to access environment variables
from dotenv import load_dotenv  # Importing the dotenv library to load environment variables from a .env file
import io
import docx  # For extracting text from Word (.docx) files
from mongodb_handler import MongoDBHandler  # MongoDB handler for session storage
import uuid
from fastapi import FastAPI
app = FastAPI()
# ...your routes...
# Load environment variables from .env file
load_dotenv()


aws_bearer_token_bedrock =os.getenv("AWS_BEARER_TOKEN_BEDROCK")


# Create an Amazon Bedrock client
client = boto3.client(
    service_name="bedrock-runtime",
    region_name="us-east-1" 
)


# Define the model and message
model_id = "us.anthropic.claude-opus-4-20250514-v1:0"
messages = [{"role": "user", "content": [{"text": "Hello"}]}]

# MongoDB handler instance without default collection
db_handler = MongoDBHandler(uri="mongodb://iicladmin:iiclindia%40123@18.212.60.183:27017/?authSource=admin", db_name="chat-session")

# Function to automatically generate session ID
def generate_session_id():
    session_id = str(uuid.uuid4())  # Generate a unique session ID
    print(f"Generated session ID: {session_id}")
    return session_id

# Function to extract text from a .txt file
def extract_text_from_txt(file_path):
    try:
        print(f"Extracting text from .txt file: {file_path}")
        with open(file_path, "r", encoding="utf-8") as file:
            return file.read()
    except Exception as e:
        print(f"Error during text extraction from .txt file: {str(e)}")
        raise e

# Function to extract text from a .docx file
def extract_text_from_docx(file_path):
    try:
        print(f"Extracting text from .docx file: {file_path}")
        doc = docx.Document(file_path)
        return "\n".join([para.text for para in doc.paragraphs])
    except Exception as e:
        print(f"Error during text extraction from .docx file: {str(e)}")
        raise e

# Function to extract text from a PDF file-like object or file path
def extract_text_from_pdf(pdf_input):
    try:
        print(f"Extracting text from PDF file: {pdf_input}")
        if isinstance(pdf_input, io.BytesIO):
            pdf_input.seek(0)  # Ensure the pointer is at the beginning of the file
            pdf_text = extract_pdf_text(pdf_input)
        else:
            pdf_text = extract_pdf_text(pdf_input)

        if not pdf_text:
            raise ValueError("No text could be extracted from the PDF.")
    except Exception as e:
        print(f"Error during PDF text extraction: {str(e)}")
        raise e
    return pdf_text

# Generalized function to extract text from any file type (.pdf, .docx, .txt)
def extract_text_from_file(file_path):
    extension = file_path.split(".")[-1].lower()
    print(f"Extracting text from file: {file_path} with extension: {extension}")

    if extension == "pdf":
        return extract_text_from_pdf(file_path)
    elif extension == "txt":
        return extract_text_from_txt(file_path)
    elif extension == "docx":
        return extract_text_from_docx(file_path)
    else:
        raise ValueError(f"Unsupported file type: {extension}")
import json
import boto3

client = boto3.client("bedrock-runtime", region_name="us-east-1")  # Use a supported region

# Function to generate a headnote based on the given PDF text
def headnote_generator(pdf_text):
    session_id = generate_session_id()  # Generate a session ID
    max_input_tokens = 16385
    print(f"Truncating PDF text to {max_input_tokens} tokens for headnote generation.")
    pdf_text = pdf_text[:max_input_tokens]  # Truncate text if needed

    try:
        print("Calling Bedrock Claude for headnote generation...")
        payload = {
            "anthropic_version": "amazon.titan-embed-text-v2:0",
            "system": "You are an experienced legal professional writing headnotes according to Indian Penal Code (IPC).",
            "messages": [
                {"role": "user", "content": [
                    {"type": "text", "text": pdf_text}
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
        response_body = json.loads(response["body"].read()) if hasattr(response["body"], "read") else json.loads(response["body"])
        # Claude 3 returns 'content' as a list of dicts with 'text' key
        if "content" in response_body and response_body["content"] and isinstance(response_body["content"], list):
            answer = response_body["content"][0]["text"].strip()
        elif "results" in response_body and response_body["results"] and "content" in response_body["results"][0]:
            answer = response_body["results"][0]["content"][0]["text"].strip()
        else:
            answer = "No response from model."
        print(f"Received headnote response from Bedrock Claude: {answer}")

        # Store session in MongoDB
        db_handler.set_collection("headnote-generation")
        db_handler.store_session(session_id, {"response": answer})
        print(f"Stored headnote in MongoDB with session ID: {session_id}")

    except Exception as e:
        print(f"Error during Bedrock Claude API call for headnote: {str(e)}")
        raise e

    return answer
# Function to classify IPC sections and generate reasons for them
def ipc_classifier_and_reasons(pdf_text):
    session_id = generate_session_id()  # Generate a session ID
    max_input_tokens = 16385

    try:
        pdf_text_for_classifier = pdf_text[:max_input_tokens]
        print("Calling Bedrock Claude for IPC section classification.")
        payload_sections = {
            "anthropic_version": "amazon.titan-embed-text-v2:0",
            "system": "Provide the IPC sections related to an Indian Legal Case.",
            "messages": [
                {"role": "user", "content": [
                    {"type": "text", "text": pdf_text_for_classifier}
                ]}
            ],
            "max_tokens": 1024,
            "temperature": 0.7
        }
        response_sections = client.invoke_model(
            modelId="anthropic.claude-3-sonnet-20240229-v1:0",
            body=json.dumps(payload_sections),
            contentType="application/json",
            accept="application/json"
        )
        response_body_sections = json.loads(response_sections["body"].read()) if hasattr(response_sections["body"], "read") else json.loads(response_sections["body"])
        if "content" in response_body_sections and response_body_sections["content"] and isinstance(response_body_sections["content"], list):
            ipc_sections = response_body_sections["content"][0]["text"].strip()
        elif "results" in response_body_sections and response_body_sections["results"] and "content" in response_body_sections["results"][0]:
            ipc_sections = response_body_sections["results"][0]["content"][0]["text"].strip()
        else:
            ipc_sections = "No response from model."
        print(f"Received IPC sections from Bedrock Claude: {ipc_sections}")
    except Exception as e:
        print(f"Error during Bedrock Claude API call for IPC classification: {str(e)}")
        raise e

    try:
        pdf_text_for_reasons = (pdf_text + "\n" + ipc_sections)[:max_input_tokens]
        print("Calling Bedrock Claude for reasons related to IPC sections.")
        payload_reasons = {
            "anthropic_version": "amazon.titan-embed-text-v2:0",
            "system": "Provide reasons for why the legal case is related to specific IPC sections.",
            "messages": [
                {"role": "user", "content": [
                    {"type": "text", "text": pdf_text_for_reasons}
                ]}
            ],
            "max_tokens": 1024,
            "temperature": 0.7
        }
        response_reasons = client.invoke_model(
            modelId="anthropic.claude-3-sonnet-20240229-v1:0",
            body=json.dumps(payload_reasons),
            contentType="application/json",
            accept="application/json"
        )
        response_body_reasons = json.loads(response_reasons["body"].read()) if hasattr(response_reasons["body"], "read") else json.loads(response_reasons["body"])
        if "content" in response_body_reasons and response_body_reasons["content"] and isinstance(response_body_reasons["content"], list):
            reasons = response_body_reasons["content"][0]["text"].strip()
        elif "results" in response_body_reasons and response_body_reasons["results"] and "content" in response_body_reasons["results"][0]:
            reasons = response_body_reasons["results"][0]["content"][0]["text"].strip()
        else:
            reasons = "No response from model."
        print(f"Received reasons from Bedrock Claude: {reasons}")

        # Direct call to MongoDBHandler to store session
        db_handler.set_collection("ipc-classifier")
        db_handler.store_session(session_id, {"sections": ipc_sections, "reasons": reasons})
    except Exception as e:
        print(f"Error during Bedrock Claude API call for IPC reasons: {str(e)}")
        raise e

    return ipc_sections, reasons

# Function to generate a list of similar Supreme Court cases based on given case details
def legal_case_researcher(pdf_text):
    session_id = generate_session_id()  # Generate a session ID
    max_input_tokens = 16385
    print(f"Truncating PDF text to {max_input_tokens} tokens for legal case research.")
    pdf_text = pdf_text[:max_input_tokens]

    try:
        print("Calling Bedrock Claude for legal case research.")
        payload = {
            "anthropic_version": "amazon.titan-embed-text-v2:0",
            "system": "Provide 5 previous Supreme Court cases related to the case.",
            "messages": [
                {"role": "user", "content": [
                    {"type": "text", "text": pdf_text}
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
        response_body = json.loads(response["body"].read()) if hasattr(response["body"], "read") else json.loads(response["body"])
        if "content" in response_body and response_body["content"] and isinstance(response_body["content"], list):
            answer = response_body["content"][0]["text"].strip()
        elif "results" in response_body and response_body["results"] and "content" in response_body["results"][0]:
            answer = response_body["results"][0]["content"][0]["text"].strip()
        else:
            answer = "No response from model."
        print(f"Received legal case research response from Bedrock Claude: {answer}")

        # Direct call to MongoDBHandler to store session
        db_handler.set_collection("legal-case-research")
        db_handler.store_session(session_id, {"response": answer})
    except Exception as e:
        print(f"Error during Bedrock Claude API call for legal case research: {str(e)}")
        raise e

    return answer

# Function to summarize text from a file
def text_summarizer(file_path):
    session_id = generate_session_id()  # Generate a session ID
    try:
        print(f"Extracting text from file: {file_path}")
        extracted_text = extract_text_from_file(file_path)
        max_input_tokens = 16385
        extracted_text = extracted_text[:max_input_tokens]
        print(f"Truncated text for summarization: {extracted_text[:100]}...")  # Preview the first 100 characters

        print("Calling Bedrock Claude for document summarization.")
        payload = {
            "anthropic_version": "amazon.titan-embed-text-v2:0",
            "max_tokens": 4096,
            "system": "Summarize the document content.",
            "messages": [
                {"role": "user", "content": extracted_text}
            ]
        }
        response = client.invoke_model(
            modelId="anthropic.claude-3-sonnet-20240229-v1:0",
            body=json.dumps(payload),
            contentType="application/json"
        )
        response_body = json.loads(response["body"].read()) if hasattr(response["body"], "read") else json.loads(response["body"])
        summary = response_body["content"][0]["text"].strip() if "content" in response_body and response_body["content"] else "No response from model."
        print(f"Received summary from Bedrock Claude: {summary}")

        # Direct call to MongoDBHandler to store session
        db_handler.set_collection("text-summarizer")
        db_handler.store_session(session_id, {"response": summary})
    except Exception as e:
        print(f"Error during Bedrock Claude API call for summarization: {str(e)}")
        raise e
    
    return summary

# Function to continue the conversation based on previous session
def continue_conversation(session_id, user_input):
    try:
        print(f"Retrieving previous session {session_id} from MongoDB.")
        # Retrieve the session data from MongoDB
        previous_session = db_handler.retrieve_session(session_id)
        if not previous_session or "response" not in previous_session:
            raise ValueError(f"Session {session_id} or response not found.")
        
        previous_response = previous_session["response"]

        print(f"Previous response: {previous_response}")
        print(f"User input: {user_input}")

        # Skip storing if the response hasn't changed
        if previous_response == user_input:
            print("Same response as previous session. Skipping storage.")
            return previous_response
        
        print("Calling Bedrock Claude for conversation continuation.")
        payload = {
            "anthropic_version": "amazon.titan-embed-text-v2:0",
            "system": "Continue helping the user based on the previous response.",
            "messages": [
                {"role": "user", "content": [
                    {"type": "text", "text": previous_response}
                ]},
                {"role": "user", "content": [
                    {"type": "text", "text": user_input}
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
        response_body = json.loads(response["body"].read()) if hasattr(response["body"], "read") else json.loads(response["body"])
        if "content" in response_body and response_body["content"] and isinstance(response_body["content"], list):
            follow_up_response = response_body["content"][0]["text"].strip()
        elif "results" in response_body and response_body["results"] and "content" in response_body["results"][0]:
            follow_up_response = response_body["results"][0]["content"][0]["text"].strip()
        else:
            follow_up_response = "No response from model."
        print(f"Follow-up response from Bedrock Claude: {follow_up_response}")

        # Direct call to MongoDBHandler to store session
        db_handler.set_collection("conversation-continuation")
        db_handler.store_session(session_id, {"response": follow_up_response})

    except Exception as e:
        raise ValueError(f"Error in continuing the conversation: {str(e)}")

    return follow_up_response


#=======================================================================================================

