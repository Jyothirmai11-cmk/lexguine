
from pdfminer.high_level import extract_text as extract_pdf_text  # For extracting text from PDF
import boto3
import os  # Importing the OS library to access environment variables
from dotenv import load_dotenv  # Importing the dotenv library to load environment variables from a .env file
import io
import docx  # For extracting text from Word (.docx) files
from mongodb_handler import MongoDBHandler  # MongoDB handler for session storage
import uuid

# Load environment variables from .env file
load_dotenv()


aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
aws_region = os.getenv("AWS_REGION")


# Example: Bedrock client (for LLMs, like OpenAI equivalent)
client = boto3.client(
    service_name="bedrock-runtime",
    region_name=aws_region,
    aws_access_key_id=aws_access_key,
    aws_secret_access_key=aws_secret_key
)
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
        print("Calling Claude 3 on Bedrock for headnote generation...")

        body = {
            "anthropic_version": "bedrock-2023-05-31",  # Required for Claude 3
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

        response = client.invoke_model(
            modelId="anthropic.claude-3-sonnet-20240229-v1:0",  # Must be enabled in your region
            contentType="application/json",
            accept="application/json",
            body=json.dumps(body),
        )

        # Parse the Bedrock response
        result = json.loads(response["body"].read())
        answer = result["results"][0]["content"][0]["text"].strip()
        print(f"Received headnote response from Claude 3: {answer}")

        # Store session in MongoDB
        db_handler.set_collection("headnote-generation")
        db_handler.store_session(session_id, {"response": answer})
        print(f"Stored headnote in MongoDB with session ID: {session_id}")

    except Exception as e:
        print(f"Error during Bedrock API call for headnote: {str(e)}")
        raise e

    return answer
# Function to classify IPC sections and generate reasons for them
def ipc_classifier_and_reasons(pdf_text):
    session_id = generate_session_id()  # Generate a session ID
    max_input_tokens = 16385  

    try:
        pdf_text_for_classifier = pdf_text[:max_input_tokens]
        print("Calling OpenAI API for IPC section classification.")
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": """Provide the IPC sections related to an Indian Legal Case."""},
                {"role": "user", "content": pdf_text_for_classifier},
            ],
            temperature=0.7,
            n=1,
            stop=None,
            timeout=30,
        )
        ipc_sections = response.choices[0].message.content.strip()
        print(f"Received IPC sections from OpenAI: {ipc_sections}")
    except Exception as e:
        print(f"Error during OpenAI API call for IPC classification: {str(e)}")
        raise e

    try:
        pdf_text_for_reasons = (pdf_text + "\n" + ipc_sections)[:max_input_tokens]
        print("Calling OpenAI API for reasons related to IPC sections.")
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": """Provide reasons for why the legal case is related to specific IPC sections."""},
                {"role": "user", "content": pdf_text_for_reasons},
            ],
            temperature=0.7,
            n=1,
            stop=None,
            timeout=30,
        )
        reasons = response.choices[0].message.content.strip()
        print(f"Received reasons from OpenAI: {reasons}")

        # Direct call to MongoDBHandler to store session
        db_handler.set_collection("ipc-classifier")
        db_handler.store_session(session_id, {"sections": ipc_sections, "reasons": reasons})
    except Exception as e:
        print(f"Error during OpenAI API call for IPC reasons: {str(e)}")
        raise e

    return ipc_sections, reasons

# Function to generate a list of similar Supreme Court cases based on given case details
def legal_case_researcher(pdf_text):
    session_id = generate_session_id()  # Generate a session ID
    max_input_tokens = 16385
    print(f"Truncating PDF text to {max_input_tokens} tokens for legal case research.")
    pdf_text = pdf_text[:max_input_tokens]

    try:
        print("Calling OpenAI API for legal case research.")
        response = client.chat.completions.create(
            model="gpt-3.5-turbo-1106",
            messages=[
                {"role": "system", "content": """Provide 5 previous Supreme Court cases related to the case."""},
                {"role": "user", "content": pdf_text},
            ],
            temperature=0.7,
            n=1,
            stop=None,
            timeout=30,
        )
        answer = response.choices[0].message.content
        print(f"Received legal case research response from OpenAI: {answer}")

        # Direct call to MongoDBHandler to store session
        db_handler.set_collection("legal-case-research")
        db_handler.store_session(session_id, {"response": answer})
    except Exception as e:
        print(f"Error during OpenAI API call for legal case research: {str(e)}")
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

        print("Calling OpenAI API for document summarization.")
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": """Summarize the document content."""},
                {"role": "user", "content": extracted_text},
            ],
            temperature=0.7,
            n=1,
            stop=None,
            timeout=30,
        )
        summary = response.choices[0].message.content.strip()
        print(f"Received summary from OpenAI: {summary}")

        # Direct call to MongoDBHandler to store session
        db_handler.set_collection("text-summarizer")
        db_handler.store_session(session_id, {"response": summary})
    except Exception as e:
        print(f"Error during OpenAI API call for summarization: {str(e)}")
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
        
        print("Calling OpenAI API for conversation continuation.")
        # Proceed to generate a follow-up response if different
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": """Continue helping the user based on the previous response."""},
                {"role": "user", "content": previous_response},
                {"role": "user", "content": user_input}
            ],
            temperature=0.7,
            n=1,
            stop=None,
            timeout=30,
        )
        follow_up_response = response.choices[0].message.content
        print(f"Follow-up response from OpenAI: {follow_up_response}")

        # Direct call to MongoDBHandler to store session
        db_handler.set_collection("conversation-continuation")
        db_handler.store_session(session_id, {"response": follow_up_response})

    except Exception as e:
        raise ValueError(f"Error in continuing the conversation: {str(e)}")

    return follow_up_response


#=======================================================================================================

