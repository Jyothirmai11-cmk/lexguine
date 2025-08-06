# import os
# from fastapi import FastAPI, UploadFile, File, HTTPException
# from fastapi.middleware.cors import CORSMiddleware
# from civil_law import extract_text_from_pdf, headnote_generator, ipc_classifier_and_reasons, legal_case_researcher

# app = FastAPI()

# # CORS configuration
# origins = ["*"]  # Allow all origins; customize this to allow specific origins

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=origins,  # Specify which origins are allowed
#     allow_credentials=True,
#     allow_methods=["*"],  # Allow all methods (GET, POST, PUT, etc.)
#     allow_headers=["*"],  # Allow all headers
# )

# # FastAPI endpoint for uploading a PDF and generating a headnote
# @app.post("/generate_headnote/")
# async def generate_headnote(file: UploadFile = File(...)):
#     # Log the received file's details for debugging
#     print(f"Received file: {file.filename}")
#     print(f"Content type: {file.content_type}")

#     # Validate the file type
#     if file.content_type != "application/pdf":
#         raise HTTPException(status_code=400, detail="Invalid file type. Please upload a PDF file.")

#     # Create a folder in the current directory to save the uploaded file if it doesn't exist
#     upload_dir = "./uploads"
#     os.makedirs(upload_dir, exist_ok=True)
    
#     # Save the uploaded file temporarily in the current directory
#     temp_file_path = os.path.join(upload_dir, file.filename)
#     try:
#         with open(temp_file_path, "wb") as temp_file:
#             temp_file.write(await file.read())
#         print(f"File saved at: {temp_file_path}")
#     except Exception as e:
#         print(f"Error saving file: {str(e)}")
#         raise HTTPException(status_code=500, detail="Error saving the PDF file.")
    
#     # Extract text from the PDF
#     try:
#         pdf_text = extract_text_from_pdf(temp_file_path)
#         print(f"Extracted text from PDF: {pdf_text[:200]}")  # Print first 200 characters for debug
#     except Exception as e:
#         print(f"Error extracting text from PDF: {str(e)}")
#         raise HTTPException(status_code=500, detail="Error extracting text from PDF file.")
    
#     # Generate headnote using the extracted text
#     try:
#         headnote = headnote_generator(pdf_text)
#     except Exception as e:
#         print(f"Error generating headnote: {str(e)}")
#         raise HTTPException(status_code=500, detail="Error generating headnote.")

#     return {"headnote": headnote}

# # FastAPI endpoint for classifying IPC sections and generating reasons
# @app.post("/classify_ipc/")
# async def classify_ipc(file: UploadFile = File(...)):
#     # Log the received file's details for debugging
#     print(f"Received file: {file.filename}")
#     print(f"Content type: {file.content_type}")

#     # Validate the file type
#     if file.content_type != "application/pdf":
#         raise HTTPException(status_code=400, detail="Invalid file type. Please upload a PDF file.")
    
#     # Create a folder in the current directory to save the uploaded file if it doesn't exist
#     upload_dir = "./uploads"
#     os.makedirs(upload_dir, exist_ok=True)

#     # Save the uploaded file temporarily in the current directory
#     temp_file_path = os.path.join(upload_dir, file.filename)
#     try:
#         with open(temp_file_path, "wb") as temp_file:
#             temp_file.write(await file.read())
#         print(f"File saved at: {temp_file_path}")
#     except Exception as e:
#         print(f"Error saving file: {str(e)}")
#         raise HTTPException(status_code=500, detail="Error saving the PDF file.")
    
#     # Extract text from the PDF
#     try:
#         pdf_text = extract_text_from_pdf(temp_file_path)
#         print(f"Extracted text from PDF: {pdf_text[:200]}")  # Print first 200 characters for debug
#     except Exception as e:
#         print(f"Error extracting text from PDF: {str(e)}")
#         raise HTTPException(status_code=500, detail="Error extracting text from PDF file.")

#     # Classify IPC sections and generate reasons
#     try:
#         ipc_sections, reasons = ipc_classifier_and_reasons(pdf_text)
#     except Exception as e:
#         print(f"Error classifying IPC sections or generating reasons: {str(e)}")
#         raise HTTPException(status_code=500, detail="Error classifying IPC sections or generating reasons.")

#     return {"ipc_sections": ipc_sections, "reasons": reasons}

# # FastAPI endpoint for researching similar legal cases
# @app.post("/research_cases/")
# async def research_cases(file: UploadFile = File(...)):
#     # Log the received file's details for debugging
#     print(f"Received file: {file.filename}")
#     print(f"Content type: {file.content_type}")

#     # Validate the file type
#     if file.content_type != "application/pdf":
#         raise HTTPException(status_code=400, detail="Invalid file type. Please upload a PDF file.")
    
#     # Create a folder in the current directory to save the uploaded file if it doesn't exist
#     upload_dir = "./uploads"
#     os.makedirs(upload_dir, exist_ok=True)

#     # Save the uploaded file temporarily in the current directory
#     temp_file_path = os.path.join(upload_dir, file.filename)
#     try:
#         with open(temp_file_path, "wb") as temp_file:
#             temp_file.write(await file.read())
#         print(f"File saved at: {temp_file_path}")
#     except Exception as e:
#         print(f"Error saving file: {str(e)}")
#         raise HTTPException(status_code=500, detail="Error saving the PDF file.")
    
#     # Extract text from the PDF
#     try:
#         pdf_text = extract_text_from_pdf(temp_file_path)
#         print(f"Extracted text from PDF: {pdf_text[:200]}")  # Print first 200 characters for debug
#     except Exception as e:
#         print(f"Error extracting text from PDF: {str(e)}")
#         raise HTTPException(status_code=500, detail="Error extracting text from PDF file.")

#     # Research similar legal cases
#     try:
#         similar_cases = legal_case_researcher(pdf_text)
#     except Exception as e:
#         print(f"Error researching similar cases: {str(e)}")
#         raise HTTPException(status_code=500, detail="Error researching similar cases.")

#     return {"similar_cases": similar_cases}

#=====================================================================================================

# import os
# from fastapi import FastAPI, UploadFile, File, HTTPException
# from fastapi.middleware.cors import CORSMiddleware
# from civil_law import extract_text_from_pdf, headnote_generator, ipc_classifier_and_reasons, legal_case_researcher, text_summarizer

# app = FastAPI()

# # CORS configuration
# origins = ["*"]  # Allow all origins; customize this to allow specific origins

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=origins,  # Specify which origins are allowed
#     allow_credentials=True,
#     allow_methods=["*"],  # Allow all methods (GET, POST, PUT, etc.)
#     allow_headers=["*"],  # Allow all headers
# )

# # FastAPI endpoint for uploading a PDF and generating a headnote
# @app.post("/generate_headnote/")
# async def generate_headnote(file: UploadFile = File(...)):
#     # Log the received file's details for debugging
#     print(f"Received file: {file.filename}")
#     print(f"Content type: {file.content_type}")

#     # Validate the file type
#     if file.content_type != "application/pdf":
#         raise HTTPException(status_code=400, detail="Invalid file type. Please upload a PDF file.")

#     # Create a folder in the current directory to save the uploaded file if it doesn't exist
#     upload_dir = "./uploads"
#     os.makedirs(upload_dir, exist_ok=True)
    
#     # Save the uploaded file temporarily in the current directory
#     temp_file_path = os.path.join(upload_dir, file.filename)
#     try:
#         with open(temp_file_path, "wb") as temp_file:
#             temp_file.write(await file.read())
#         print(f"File saved at: {temp_file_path}")
#     except Exception as e:
#         print(f"Error saving file: {str(e)}")
#         raise HTTPException(status_code=500, detail="Error saving the PDF file.")
    
#     # Extract text from the PDF
#     try:
#         pdf_text = extract_text_from_pdf(temp_file_path)
#         print(f"Extracted text from PDF: {pdf_text[:200]}")  # Print first 200 characters for debug
#     except Exception as e:
#         print(f"Error extracting text from PDF: {str(e)}")
#         raise HTTPException(status_code=500, detail="Error extracting text from PDF file.")
    
#     # Generate headnote using the extracted text
#     try:
#         headnote = headnote_generator(pdf_text)
#     except Exception as e:
#         print(f"Error generating headnote: {str(e)}")
#         raise HTTPException(status_code=500, detail="Error generating headnote.")

#     return {"headnote": headnote}

# # FastAPI endpoint for classifying IPC sections and generating reasons
# @app.post("/classify_ipc/")
# async def classify_ipc(file: UploadFile = File(...)):
#     # Log the received file's details for debugging
#     print(f"Received file: {file.filename}")
#     print(f"Content type: {file.content_type}")

#     # Validate the file type
#     if file.content_type != "application/pdf":
#         raise HTTPException(status_code=400, detail="Invalid file type. Please upload a PDF file.")
    
#     # Create a folder in the current directory to save the uploaded file if it doesn't exist
#     upload_dir = "./uploads"
#     os.makedirs(upload_dir, exist_ok=True)

#     # Save the uploaded file temporarily in the current directory
#     temp_file_path = os.path.join(upload_dir, file.filename)
#     try:
#         with open(temp_file_path, "wb") as temp_file:
#             temp_file.write(await file.read())
#         print(f"File saved at: {temp_file_path}")
#     except Exception as e:
#         print(f"Error saving file: {str(e)}")
#         raise HTTPException(status_code=500, detail="Error saving the PDF file.")
    
#     # Extract text from the PDF
#     try:
#         pdf_text = extract_text_from_pdf(temp_file_path)
#         print(f"Extracted text from PDF: {pdf_text[:200]}")  # Print first 200 characters for debug
#     except Exception as e:
#         print(f"Error extracting text from PDF: {str(e)}")
#         raise HTTPException(status_code=500, detail="Error extracting text from PDF file.")

#     # Classify IPC sections and generate reasons
#     try:
#         ipc_sections, reasons = ipc_classifier_and_reasons(pdf_text)
#     except Exception as e:
#         print(f"Error classifying IPC sections or generating reasons: {str(e)}")
#         raise HTTPException(status_code=500, detail="Error classifying IPC sections or generating reasons.")

#     return {"ipc_sections": ipc_sections, "reasons": reasons}

# # FastAPI endpoint for researching similar legal cases
# @app.post("/research_cases/")
# async def research_cases(file: UploadFile = File(...)):
#     # Log the received file's details for debugging
#     print(f"Received file: {file.filename}")
#     print(f"Content type: {file.content_type}")

#     # Validate the file type
#     if file.content_type != "application/pdf":
#         raise HTTPException(status_code=400, detail="Invalid file type. Please upload a PDF file.")
    
#     # Create a folder in the current directory to save the uploaded file if it doesn't exist
#     upload_dir = "./uploads"
#     os.makedirs(upload_dir, exist_ok=True)

#     # Save the uploaded file temporarily in the current directory
#     temp_file_path = os.path.join(upload_dir, file.filename)
#     try:
#         with open(temp_file_path, "wb") as temp_file:
#             temp_file.write(await file.read())
#         print(f"File saved at: {temp_file_path}")
#     except Exception as e:
#         print(f"Error saving file: {str(e)}")
#         raise HTTPException(status_code=500, detail="Error saving the PDF file.")
    
#     # Extract text from the PDF
#     try:
#         pdf_text = extract_text_from_pdf(temp_file_path)
#         print(f"Extracted text from PDF: {pdf_text[:200]}")  # Print first 200 characters for debug
#     except Exception as e:
#         print(f"Error extracting text from PDF: {str(e)}")
#         raise HTTPException(status_code=500, detail="Error extracting text from PDF file.")

#     # Research similar legal cases
#     try:
#         similar_cases = legal_case_researcher(pdf_text)
#     except Exception as e:
#         print(f"Error researching similar cases: {str(e)}")
#         raise HTTPException(status_code=500, detail="Error researching similar cases.")

#     return {"similar_cases": similar_cases}

# # FastAPI endpoint for summarizing a document
# @app.post("/summarize_document/")
# async def summarize_document(file: UploadFile = File(...)):
#     # Log the received file's details for debugging
#     print(f"Received file: {file.filename}")
#     print(f"Content type: {file.content_type}")

#     # Validate the file type
#     if file.content_type != "application/pdf":
#         raise HTTPException(status_code=400, detail="Invalid file type. Please upload a PDF file.")
    
#     # Create a folder in the current directory to save the uploaded file if it doesn't exist
#     upload_dir = "./uploads"
#     os.makedirs(upload_dir, exist_ok=True)

#     # Save the uploaded file temporarily in the current directory
#     temp_file_path = os.path.join(upload_dir, file.filename)
#     try:
#         with open(temp_file_path, "wb") as temp_file:
#             temp_file.write(await file.read())
#         print(f"File saved at: {temp_file_path}")
#     except Exception as e:
#         print(f"Error saving file: {str(e)}")
#         raise HTTPException(status_code=500, detail="Error saving the PDF file.")
    
#     # Extract text from the PDF
#     try:
#         pdf_text = extract_text_from_pdf(temp_file_path)
#         print(f"Extracted text from PDF: {pdf_text[:200]}")  # Print first 200 characters for debug
#     except Exception as e:
#         print(f"Error extracting text from PDF: {str(e)}")
#         raise HTTPException(status_code=500, detail="Error extracting text from PDF file.")

#     # Summarize the extracted text
#     try:
#         summary = text_summarizer(temp_file_path)
#     except Exception as e:
#         print(f"Error summarizing document: {str(e)}")
#         raise HTTPException(status_code=500, detail="Error summarizing document.")

#     return {"summary": summary}

#==================================================================================================

# import os
# from fastapi import FastAPI, UploadFile, File, HTTPException, Form
# from fastapi.middleware.cors import CORSMiddleware
# from civil_law import extract_text_from_pdf, headnote_generator, ipc_classifier_and_reasons, legal_case_researcher, text_summarizer, continue_conversation

# app = FastAPI()

# # In-memory dictionary to store session-based context (could use a database in production)
# conversations = {}

# # CORS configuration
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Endpoint for generating a headnote
# @app.post("/generate_headnote/")
# async def generate_headnote(file: UploadFile = File(...), session_id: str = Form(...)):
#     if file.content_type != "application/pdf":
#         raise HTTPException(status_code=400, detail="Invalid file type. Please upload a PDF file.")
    
#     upload_dir = "./uploads"
#     os.makedirs(upload_dir, exist_ok=True)
    
#     temp_file_path = os.path.join(upload_dir, file.filename)
#     try:
#         with open(temp_file_path, "wb") as temp_file:
#             temp_file.write(await file.read())
#     except Exception as e:
#         raise HTTPException(status_code=500, detail="Error saving the PDF file.")
    
#     try:
#         pdf_text = extract_text_from_pdf(temp_file_path)
#         headnote = headnote_generator(pdf_text)
#         conversations[session_id] = {"response": headnote}
#     except Exception as e:
#         raise HTTPException(status_code=500, detail="Error generating headnote.")
    
#     return {"headnote": headnote, "session_id": session_id}

# # Endpoint for classifying IPC sections
# @app.post("/classify_ipc/")
# async def classify_ipc(file: UploadFile = File(...), session_id: str = Form(...)):
#     if file.content_type != "application/pdf":
#         raise HTTPException(status_code=400, detail="Invalid file type. Please upload a PDF file.")
    
#     upload_dir = "./uploads"
#     os.makedirs(upload_dir, exist_ok=True)
    
#     temp_file_path = os.path.join(upload_dir, file.filename)
#     try:
#         with open(temp_file_path, "wb") as temp_file:
#             temp_file.write(await file.read())
#     except Exception as e:
#         raise HTTPException(status_code=500, detail="Error saving the PDF file.")
    
#     try:
#         pdf_text = extract_text_from_pdf(temp_file_path)
#         ipc_sections, reasons = ipc_classifier_and_reasons(pdf_text)
#         conversations[session_id] = {"response": ipc_sections + "\n" + reasons}
#     except Exception as e:
#         raise HTTPException(status_code=500, detail="Error classifying IPC sections.")
    
#     return {"ipc_sections": ipc_sections, "reasons": reasons, "session_id": session_id}

# # Endpoint for researching similar legal cases
# @app.post("/research_cases/")
# async def research_cases(file: UploadFile = File(...), session_id: str = Form(...)):
#     if file.content_type != "application/pdf":
#         raise HTTPException(status_code=400, detail="Invalid file type. Please upload a PDF file.")
    
#     upload_dir = "./uploads"
#     os.makedirs(upload_dir, exist_ok=True)
    
#     temp_file_path = os.path.join(upload_dir, file.filename)
#     try:
#         with open(temp_file_path, "wb") as temp_file:
#             temp_file.write(await file.read())
#     except Exception as e:
#         raise HTTPException(status_code=500, detail="Error saving the PDF file.")
    
#     try:
#         pdf_text = extract_text_from_pdf(temp_file_path)
#         similar_cases = legal_case_researcher(pdf_text)
#         conversations[session_id] = {"response": similar_cases}
#     except Exception as e:
#         raise HTTPException(status_code=500, detail="Error researching legal cases.")
    
#     return {"similar_cases": similar_cases, "session_id": session_id}

# # Endpoint for summarizing a document
# @app.post("/summarize_document/")
# async def summarize_document(file: UploadFile = File(...), session_id: str = Form(...)):
#     if file.content_type != "application/pdf":
#         raise HTTPException(status_code=400, detail="Invalid file type. Please upload a PDF file.")
    
#     upload_dir = "./uploads"
#     os.makedirs(upload_dir, exist_ok=True)
    
#     temp_file_path = os.path.join(upload_dir, file.filename)
#     try:
#         with open(temp_file_path, "wb") as temp_file:
#             temp_file.write(await file.read())
#     except Exception as e:
#         raise HTTPException(status_code=500, detail="Error saving the PDF file.")
    
#     try:
#         summary = text_summarizer(temp_file_path)
#         conversations[session_id] = {"response": summary}
#     except Exception as e:
#         raise HTTPException(status_code=500, detail="Error summarizing document.")
    
#     return {"summary": summary, "session_id": session_id}

# # Endpoint for continuing the conversation
# @app.post("/continue_conversation/")
# async def continue_conversation_api(user_input: str = Form(...), session_id: str = Form(...)):
#     print(f"Current sessions: {conversations}")  # Log current sessions
    
#     if session_id not in conversations:
#         raise HTTPException(status_code=400, detail="Session not found.")
    
#     previous_response = conversations[session_id]["response"]
    
#     try:
#         follow_up_response = await continue_conversation(previous_response, user_input)
#         conversations[session_id]["response"] = follow_up_response
#     except Exception as e:
#         print(f"Error continuing conversation: {str(e)}")
#         raise HTTPException(status_code=500, detail=f"Error continuing conversation: {str(e)}")
    
#     return {"response": follow_up_response, "session_id": session_id}

#=====================================================================================================

# import os
# from fastapi import FastAPI, UploadFile, File, HTTPException, Form
# from fastapi.middleware.cors import CORSMiddleware
# from civil_law import (extract_text_from_pdf, headnote_generator, ipc_classifier_and_reasons, 
#                        legal_case_researcher, text_summarizer, continue_conversation)
# from mongodb_handler import MongoDBHandler  # Import the MongoDB handler

# app = FastAPI()

# # MongoDB handler instance for session storage
# db_handler = MongoDBHandler(uri="mongodb://localhost:27017", db_name="chat-session", collection_name="session_id")

# # CORS configuration
# app.add_middleware(
#     CORSMiddleware,mongodb://iicladmin:iiclindia%40123@18.212.60.183:27017/?authSource=admin
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Endpoint for generating a headnote
# @app.post("/generate_headnote/")
# async def generate_headnote(file: UploadFile = File(...), session_id: str = Form(...)):
#     if file.content_type != "application/pdf":
#         raise HTTPException(status_code=400, detail="Invalid file type. Please upload a PDF file.")
    
#     upload_dir = "./uploads"
#     os.makedirs(upload_dir, exist_ok=True)
    
#     temp_file_path = os.path.join(upload_dir, file.filename)
#     try:
#         with open(temp_file_path, "wb") as temp_file:
#             temp_file.write(await file.read())
#         pdf_text = extract_text_from_pdf(temp_file_path)
#         headnote = headnote_generator(pdf_text)
#         db_handler.store_session(session_id, {"response": headnote})  # Store session in MongoDB
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Error during operation: {str(e)}")
    
#     return {"headnote": headnote, "session_id": session_id}

# # Endpoint for classifying IPC sections
# @app.post("/classify_ipc/")
# async def classify_ipc(file: UploadFile = File(...), session_id: str = Form(...)):
#     if file.content_type != "application/pdf":
#         raise HTTPException(status_code=400, detail="Invalid file type. Please upload a PDF file.")
    
#     upload_dir = "./uploads"
#     os.makedirs(upload_dir, exist_ok=True)
    
#     temp_file_path = os.path.join(upload_dir, file.filename)
#     try:
#         with open(temp_file_path, "wb") as temp_file:
#             temp_file.write(await file.read())
#         pdf_text = extract_text_from_pdf(temp_file_path)
#         ipc_sections, reasons = ipc_classifier_and_reasons(pdf_text)
#         db_handler.store_session(session_id, {"response": ipc_sections + "\n" + reasons})  # Store session in MongoDB
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Error during operation: {str(e)}")
    
#     return {"ipc_sections": ipc_sections, "reasons": reasons, "session_id": session_id}

# # Endpoint for researching similar legal cases
# @app.post("/research_cases/")
# async def research_cases(file: UploadFile = File(...), session_id: str = Form(...)):
#     if file.content_type != "application/pdf":
#         raise HTTPException(status_code=400, detail="Invalid file type. Please upload a PDF file.")
    
#     upload_dir = "./uploads"
#     os.makedirs(upload_dir, exist_ok=True)
    
#     temp_file_path = os.path.join(upload_dir, file.filename)
#     try:
#         with open(temp_file_path, "wb") as temp_file:
#             temp_file.write(await file.read())
#         pdf_text = extract_text_from_pdf(temp_file_path)
#         similar_cases = legal_case_researcher(pdf_text)
#         db_handler.store_session(session_id, {"response": similar_cases})  # Store session in MongoDB
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Error during operation: {str(e)}")
    
#     return {"similar_cases": similar_cases, "session_id": session_id}

# # Endpoint for summarizing a document
# @app.post("/summarize_document/")
# async def summarize_document(file: UploadFile = File(...), session_id: str = Form(...)):
#     if file.content_type != "application/pdf":
#         raise HTTPException(status_code=400, detail="Invalid file type. Please upload a PDF file.")
    
#     upload_dir = "./uploads"
#     os.makedirs(upload_dir, exist_ok=True)
    
#     temp_file_path = os.path.join(upload_dir, file.filename)
#     try:
#         with open(temp_file_path, "wb") as temp_file:
#             temp_file.write(await file.read())
#         summary = text_summarizer(temp_file_path)
#         db_handler.store_session(session_id, {"response": summary})  # Store session in MongoDB
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Error during operation: {str(e)}")
    
#     return {"summary": summary, "session_id": session_id}

# # Endpoint for continuing the conversation
# @app.post("/continue_conversation/")
# async def continue_conversation_api(user_input: str = Form(...), session_id: str = Form(...)):
#     try:
#         # Retrieve session from MongoDB
#         previous_session = db_handler.retrieve_session(session_id)
        
#         # Log the session retrieval process
#         print(f"Retrieved session for {session_id}: {previous_session}")
        
#         if not previous_session:
#             raise HTTPException(status_code=400, detail="Session not found.")
        
#         previous_response = previous_session["session_data"]["response"]  # Use 'session_data' object
        
#         # Log the previous response
#         print(f"Previous response: {previous_response}")
        
#         # Continue the conversation
#         follow_up_response = await continue_conversation(previous_response, user_input)
        
#         # Log the follow-up response
#         print(f"Follow-up response: {follow_up_response}")
        
#         # Store the updated response back in MongoDB
#         db_handler.store_session(session_id, {"response": follow_up_response})
    
#     except Exception as e:
#         # Log the error for debugging
#         print(f"Error in continuing conversation: {str(e)}")
#         raise HTTPException(status_code=500, detail=f"Error continuing conversation: {str(e)}")
    
#     return {"response": follow_up_response, "session_id": session_id}

#====================================================================================================

# from fastapi import FastAPI, File, UploadFile, HTTPException
# from fastapi.responses import JSONResponse
# from pydantic import BaseModel
# import os
# from dotenv import load_dotenv
# import io
# from uuid import uuid4
# from pdfminer.high_level import extract_text as extract_pdf_text
# import docx
# from mongodb_handler import MongoDBHandler
# from openai import OpenAI
# from fastapi.middleware.cors import CORSMiddleware 

# # Load environment variables
# load_dotenv()

# # FastAPI app initialization
# app = FastAPI()

# # Add CORS middleware
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],  # Allows all origins
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # MongoDB handler instance
# db_handler = MongoDBHandler(uri="mongodb://localhost:27017", db_name="chat-session")

# # Initialize OpenAI client
# openai_api_key = os.getenv("OPENAI_API_KEY")
# print(f"OpenAI API Key Loaded: {bool(openai_api_key)}")  # Debugging API Key Load
# client = OpenAI(api_key=openai_api_key)

# # Helper function to generate session ID
# def generate_session_id():
#     session_id = str(uuid4())
#     print(f"Generated Session ID: {session_id}")  # Debugging Session ID Generation
#     return session_id

# # Helper functions for file extraction (from your code)
# def extract_text_from_txt(file_path):
#     with open(file_path, "r", encoding="utf-8") as file:
#         return file.read()

# def extract_text_from_docx(file_path):
#     doc = docx.Document(file_path)
#     return "\n".join([para.text for para in doc.paragraphs])

# def extract_text_from_pdf(pdf_input):
#     print(f"Extracting text from PDF...")  # Debugging PDF Extraction
#     if isinstance(pdf_input, io.BytesIO):
#         pdf_input.seek(0)
#     return extract_pdf_text(pdf_input)

# def extract_text_from_file(file_path: str):
#     extension = file_path.split(".")[-1].lower()
#     print(f"File extension detected: {extension}")  # Debugging File Extension
#     if extension == "pdf":
#         return extract_text_from_pdf(file_path)
#     elif extension == "txt":
#         return extract_text_from_txt(file_path)
#     elif extension == "docx":
#         return extract_text_from_docx(file_path)
#     else:
#         raise ValueError(f"Unsupported file type: {extension}")

# # BaseModel for input parameters
# class TextRequest(BaseModel):
#     text: str

# @app.post("/headnote")
# async def generate_headnote(file: UploadFile = File(...)):
#     session_id = generate_session_id()
    
#     try:
#         # Extract text from the uploaded file
#         print(f"File uploaded: {file.filename}")  # Debugging File Upload
#         if file.filename.endswith(".pdf"):
#             file_content = await file.read()
#             pdf_text = extract_text_from_pdf(io.BytesIO(file_content))
#             print(f"Extracted Text: {pdf_text[:100]}...")  # Debugging Extracted Text Preview
#         else:
#             raise HTTPException(status_code=400, detail="Unsupported file type.")
        
#         # Truncate text if necessary
#         max_input_tokens = 16385
#         pdf_text = pdf_text[:max_input_tokens]
#         print(f"Text truncated to {max_input_tokens} tokens.")  # Debugging Text Truncation
        
#         # Call OpenAI for headnote generation
#         print("Calling OpenAI API for headnote generation...")  # Debugging API Call
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo-1106",
#             messages=[
#                 {"role": "system", "content": """I would like you to be an experienced legal professional to write headnote for the legalcase. I will give you a basic information on legal case and you will have to write the legal headnote as per Indian Penal Code (IPC) and do remeber that You just need to generate the headnote for the given case details with possible sections related to that case. 
                 
# #              Example :A.P. Municipalities Act, 1965 - Sections 228 and 378 - Hyderabad Municipal Corporations Act, 1955, Sections 451, 461 and 485 - Suits filed questioning the notice issued by Municipalities or Corporations complaining of violation of Building Rules - Civil Courts should act with circumspection in entertaining the suits - No injunction should ordinarily be issued against the Municipality or the Corporation - The plaintiff should not be allowed to commence or complete the constructions alleged to be made in contravention of the Building Regulations."""},
#                 {"role": "user", "content": pdf_text},
#             ],
#             temperature=0.7
#         )
#         headnote = response.choices[0].message.content.strip()
#         print(f"Received headnote from OpenAI: {headnote}")  # Debugging OpenAI Response
        
#         # Store session data in MongoDB
#         db_handler.set_collection("headnote-generation")
#         db_handler.store_session(session_id, {"response": headnote})
#         print(f"Stored headnote in MongoDB with session ID: {session_id}")  # Debugging MongoDB Storage
        
#         return {"session_id": session_id, "headnote": headnote}
    
#     except Exception as e:
#         print(f"Error in headnote generation: {str(e)}")  # Debugging Error
#         raise HTTPException(status_code=500, detail=f"Error generating headnote: {str(e)}")

# @app.post("/ipc-classifier")
# async def classify_ipc(file: UploadFile = File(...)):
#     session_id = generate_session_id()
    
#     try:
#         # Extract text from the uploaded file
#         print(f"File uploaded: {file.filename}")  # Debugging File Upload
#         if file.filename.endswith(".pdf"):
#             file_content = await file.read()
#             pdf_text = extract_text_from_pdf(io.BytesIO(file_content))
#             print(f"Extracted Text: {pdf_text[:100]}...")  # Debugging Extracted Text Preview
#         else:
#             raise HTTPException(status_code=400, detail="Unsupported file type.")
        
#         # Truncate text if necessary
#         max_input_tokens = 16385
#         pdf_text = pdf_text[:max_input_tokens]
#         print(f"Text truncated to {max_input_tokens} tokens.")  # Debugging Text Truncation
        
#         # Call OpenAI for IPC classification
#         print("Calling OpenAI API for IPC classification...")  # Debugging API Call
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system", "content": "I would like you to be an experienced legal professional who gives the information about the IPC sections related to a Indian Legal Case. I will give you the details of legal case and you just give me the list of IPC sections which will be related to that case. Do remember that you just have to give only the section numbers related to that given case do not give any more or detailed information. Please note that there have been recent changes in the IPC sections related to the given case. The previous IPC sections are as follows:\n\n1. Previous IPC Section: IPC Section 420 - 'Cheating'\n New IPC Section: IPC Section 316 - 'Cheating'\n\n2. Previous IPC Section: IPC Section 124A - 'Sedition'\n New IPC Section: IPC Section 150 - 'Sedition'\n\n3. Previous IPC Section: IPC Section 302 - 'Murder'\n New IPC Section: IPC Section 302 - 'Snatching'\n\n4. Previous IPC Section: IPC Section 307 - 'Attempt to murder'\n New IPC Section: IPC Section 307 - 'Robbery'\n\n5. Previous IPC Sections: IPC Sections 375 and 376 - 'Rape'\n New IPC Section: IPC Section 63 - 'Rape'\n\n6. Previous IPC Section: IPC Section 120B - 'Criminal conspiracy'\n New IPC Section: IPC Section 120 - 'Voluntarily causing hurt or grievous hurt on provocation'\n\n7. Previous IPC Section: IPC Section 505 - 'Statements creating'\n New IPC Section: IPC Section 194 - 'Promoting enmity between different groups on the ground of religion, race, place of birth, residence, language, etc., and doing acts prejudicial to the maintenance of harmony' or 'Promoting enmity'\n\n8. Previous IPC Section: IPC Section 499 - 'Defamation'\n New IPC Section: IPC Section 354 - 'Defamation' and if you get these sections in the given legal case please respond as per the new IPC's whenever you Identify these IPC's in the given Legal Case"},
#                 {"role": "user", "content": pdf_text},
#             ],
#             temperature=0.7
#         )
#         ipc_sections = response.choices[0].message.content.strip()
#         print(f"Received IPC sections from OpenAI: {ipc_sections}")  # Debugging OpenAI Response
        
#         # Store session data in MongoDB
#         db_handler.set_collection("ipc-classifier")
#         db_handler.store_session(session_id, {"sections": ipc_sections})
#         print(f"Stored IPC sections in MongoDB with session ID: {session_id}")  # Debugging MongoDB Storage
        
#         return {"session_id": session_id, "ipc_sections": ipc_sections}
    
#     except Exception as e:
#         print(f"Error in IPC classification: {str(e)}")  # Debugging Error
#         raise HTTPException(status_code=500, detail=f"Error classifying IPC: {str(e)}")

# @app.post("/legal-research")
# async def legal_case_research(file: UploadFile = File(...)):
#     session_id = generate_session_id()
    
#     try:
#         # Extract text from the uploaded file
#         print(f"File uploaded: {file.filename}")  # Debugging File Upload
#         if file.filename.endswith(".pdf"):
#             file_content = await file.read()
#             pdf_text = extract_text_from_pdf(io.BytesIO(file_content))
#             print(f"Extracted Text: {pdf_text[:100]}...")  # Debugging Extracted Text Preview
#         else:
#             raise HTTPException(status_code=400, detail="Unsupported file type.")
        
#         # Truncate text if necessary
#         max_input_tokens = 16385
#         pdf_text = pdf_text[:max_input_tokens]
#         print(f"Text truncated to {max_input_tokens} tokens.")  # Debugging Text Truncation
        
#         # Call OpenAI for legal case research
#         print("Calling OpenAI API for legal case research...")  # Debugging API Call
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo-1106",
#             messages=[
#                 {"role": "system", "content": "Provide 5 Supreme Court cases related to the case."},
#                 {"role": "user", "content": pdf_text},
#             ],
#             temperature=0.7
#         )
#         research_result = response.choices[0].message.content.strip()
#         print(f"Received legal research result from OpenAI: {research_result}")  # Debugging OpenAI Response
        
#         # Store session data in MongoDB
#         db_handler.set_collection("legal-case-research")
#         db_handler.store_session(session_id, {"response": research_result})
#         print(f"Stored legal research result in MongoDB with session ID: {session_id}")  # Debugging MongoDB Storage
        
#         return {"session_id": session_id, "research_result": research_result}
    
#     except Exception as e:
#         print(f"Error in legal research: {str(e)}")  # Debugging Error
#         raise HTTPException(status_code=500, detail=f"Error conducting legal case research: {str(e)}")

# @app.post("/text-summarizer")
# async def summarize_text(file: UploadFile = File(...)):
#     session_id = generate_session_id()
    
#     try:
#         # Extract text from the uploaded file
#         print(f"File uploaded: {file.filename}")  # Debugging File Upload
#         if file.filename.endswith(".pdf"):
#             file_content = await file.read()
#             extracted_text = extract_text_from_pdf(io.BytesIO(file_content))
#             print(f"Extracted Text: {extracted_text[:100]}...")  # Debugging Extracted Text Preview
#         else:
#             raise HTTPException(status_code=400, detail="Unsupported file type.")
        
#         # Truncate text if necessary
#         max_input_tokens = 16385
#         extracted_text = extracted_text[:max_input_tokens]
#         print(f"Text truncated to {max_input_tokens} tokens.")  # Debugging Text Truncation
        
#         # Call OpenAI for text summarization
#         print("Calling OpenAI API for text summarization...")  # Debugging API Call
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system", "content": "Summarize the document content."},
#                 {"role": "user", "content": extracted_text},
#             ],
#             temperature=0.7
#         )
#         summary = response.choices[0].message.content.strip()
#         print(f"Received summary from OpenAI: {summary}")  # Debugging OpenAI Response
        
#         # Store session data in MongoDB
#         db_handler.set_collection("text-summarizer")
#         db_handler.store_session(session_id, {"response": summary})
#         print(f"Stored summary in MongoDB with session ID: {session_id}")  # Debugging MongoDB Storage
        
#         return {"session_id": session_id, "summary": summary}
    
#     except Exception as e:
#         print(f"Error in summarizing text: {str(e)}")  # Debugging Error
#         raise HTTPException(status_code=500, detail=f"Error summarizing text: {str(e)}")

# from pydantic import BaseModel

# # Define a Pydantic model for the input
# class ConversationInput(BaseModel):
#     session_id: str
#     user_input: str

# @app.post("/continue-conversation")
# async def continue_chat(conversation: ConversationInput):
#     try:
#         # Log received input for debugging
#         print(f"Received input: session_id={conversation.session_id}, user_input={conversation.user_input}")
        
#         # Retrieve previous session data
#         previous_session = db_handler.retrieve_session(conversation.session_id)

#         if previous_session is None:
#             raise HTTPException(status_code=404, detail=f"Session {conversation.session_id} not found.")
        
#         if "response" not in previous_session:
#             raise HTTPException(status_code=404, detail=f"No previous response found in session {conversation.session_id}.")
        
#         previous_response = previous_session["response"]
#         print(f"Previous response: {previous_response}")  # Debugging Previous Response
        
#         if previous_response == conversation.user_input:
#             print("Same response as previous session. Skipping API call.")  # Debugging Skipped Call
#             return {"session_id": conversation.session_id, "response": previous_response}
        
#         # Call OpenAI for conversation continuation
#         print("Calling OpenAI API for conversation continuation...")  # Debugging API Call
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system", "content": "Continue conversation based on previous response."},
#                 {"role": "user", "content": previous_response},
#                 {"role": "user", "content": conversation.user_input}
#             ],
#             temperature=0.7
#         )
#         follow_up_response = response.choices[0].message.content.strip()
#         print(f"Received follow-up response: {follow_up_response}")  # Debugging OpenAI Response
        
#         # Store session data in MongoDB
#         db_handler.set_collection("conversation-continuation")
#         db_handler.store_session(conversation.session_id, {"response": follow_up_response})
#         print(f"Stored follow-up response in MongoDB with session ID: {conversation.session_id}")  # Debugging MongoDB Storage
        
#         return {"session_id": conversation.session_id, "response": follow_up_response}
    
#     except Exception as e:
#         print(f"Error in continuing conversation: {str(e)}")  # Debugging Error
#         raise HTTPException(status_code=500, detail=f"Error continuing conversation: {str(e)}")

#=======================================================================================================
# from fastapi import FastAPI, File, UploadFile, Form
# from fastapi.responses import JSONResponse
# from pdfminer.high_level import extract_text as extract_pdf_text
# from openai import OpenAI
# import os
# from dotenv import load_dotenv
# import io
# import docx
# import uuid
# from mongodb_handler import MongoDBHandler

# # Load environment variables from .env file
# load_dotenv()

# # Getting the OpenAI API key from the environment variables
# key = os.environ.get("OPENAI_API_KEY")
# client = OpenAI(api_key=key)

# # MongoDB handler instance without default collection
# db_handler = MongoDBHandler(uri="mongodb://localhost:27017", db_name="chat-session")

# # Initialize the FastAPI app
# app = FastAPI()

# # Function to automatically generate session ID
# def generate_session_id():
#     session_id = str(uuid.uuid4())
#     return session_id

# # Function to extract text from .txt file
# def extract_text_from_txt(file):
#     return file.read().decode("utf-8")

# # Function to extract text from .docx file
# def extract_text_from_docx(file):
#     doc = docx.Document(io.BytesIO(file))
#     return "\n".join([para.text for para in doc.paragraphs])

# # Function to extract text from a PDF file-like object
# def extract_text_from_pdf(file):
#     return extract_pdf_text(file)

# # Generalized function to extract text from any file type (.pdf, .docx, .txt)
# def extract_text_from_file(file: UploadFile):
#     extension = file.filename.split(".")[-1].lower()
#     if extension == "pdf":
#         return extract_text_from_pdf(file.file)
#     elif extension == "txt":
#         return extract_text_from_txt(file.file)
#     elif extension == "docx":
#         return extract_text_from_docx(file.file.read())
#     else:
#         raise ValueError(f"Unsupported file type: {extension}")

# # Function to continue the conversation based on previous session
# def continue_conversation(session_id, user_input):
#     try:
#         previous_session = db_handler.retrieve_session(session_id)
#         if not previous_session or "response" not in previous_session:
#             return None
        
#         previous_response = previous_session["response"]
#         if previous_response == user_input:
#             return previous_response
        
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system", "content": "Continue helping the user based on the previous response."},
#                 {"role": "user", "content": previous_response},
#                 {"role": "user", "content": user_input}
#             ],
#             temperature=0.7,
#             n=1,
#             stop=None,
#             timeout=30,
#         )
#         follow_up_response = response.choices[0].message.content
        
#         return follow_up_response
    
#     except Exception as e:
#         return None

# @app.post("/headnote-generator/")
# async def headnote_generator(file: UploadFile, session_id: str = Form(None)):
#     try:
#         pdf_text = extract_text_from_file(file)
#         new_session_id = session_id if session_id else generate_session_id()
        
#         # Check if it's a continuation of a conversation
#         if session_id:
#             continued_response = continue_conversation(session_id, pdf_text)
#             if continued_response:
#                 return {"session_id": session_id, "headnote": continued_response}
        
#         max_input_tokens = 16385
#         pdf_text = pdf_text[:max_input_tokens]
        
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo-1106",
#             messages=[
#                 {"role": "system", "content": "I would like you to be an experienced legal professional to write a headnote for the legal case."},
#                 {"role": "user", "content": pdf_text},
#             ],
#             temperature=0.7,
#             n=1,
#             stop=None,
#             timeout=30,
#         )
#         answer = response.choices[0].message.content
        
#         db_handler.set_collection("headnote-generation")
#         db_handler.store_session(new_session_id, {"response": answer})
#         return {"session_id": new_session_id, "headnote": answer}
    
#     except Exception as e:
#         return JSONResponse(status_code=500, content={"message": str(e)})

# @app.post("/ipc-classifier/")
# async def ipc_classifier_and_reasons(file: UploadFile, session_id: str = Form(None)):
#     try:
#         pdf_text = extract_text_from_file(file)
#         new_session_id = session_id if session_id else generate_session_id()
        
#         # Check if it's a continuation of a conversation
#         if session_id:
#             continued_response = continue_conversation(session_id, pdf_text)
#             if continued_response:
#                 return {"session_id": session_id, "ipc_sections_and_reasons": continued_response}
        
#         max_input_tokens = 16385
#         pdf_text_for_classifier = pdf_text[:max_input_tokens]
        
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system", "content": "Provide the IPC sections related to an Indian Legal Case."},
#                 {"role": "user", "content": pdf_text_for_classifier},
#             ],
#             temperature=0.7,
#             n=1,
#             stop=None,
#             timeout=30,
#         )
#         ipc_sections = response.choices[0].message.content.strip()
        
#         pdf_text_for_reasons = (pdf_text + "\n" + ipc_sections)[:max_input_tokens]
        
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system", "content": "Provide reasons for why the legal case is related to specific IPC sections."},
#                 {"role": "user", "content": pdf_text_for_reasons},
#             ],
#             temperature=0.7,
#             n=1,
#             stop=None,
#             timeout=30,
#         )
#         reasons = response.choices[0].message.content.strip()
        
#         db_handler.set_collection("ipc-classifier")
#         db_handler.store_session(new_session_id, {"sections": ipc_sections, "reasons": reasons})
        
#         return {"session_id": new_session_id, "ipc_sections": ipc_sections, "reasons": reasons}
    
#     except Exception as e:
#         return JSONResponse(status_code=500, content={"message": str(e)})

# @app.post("/legal-case-research/")
# async def legal_case_research(file: UploadFile, session_id: str = Form(None)):
#     try:
#         pdf_text = extract_text_from_file(file)
#         new_session_id = session_id if session_id else generate_session_id()
        
#         # Check if it's a continuation of a conversation
#         if session_id:
#             continued_response = continue_conversation(session_id, pdf_text)
#             if continued_response:
#                 return {"session_id": session_id, "research_results": continued_response}
        
#         max_input_tokens = 16385
#         pdf_text = pdf_text[:max_input_tokens]
        
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo-1106",
#             messages=[
#                 {"role": "system", "content": "Provide 5 previous Supreme Court cases related to the case."},
#                 {"role": "user", "content": pdf_text},
#             ],
#             temperature=0.7,
#             n=1,
#             stop=None,
#             timeout=30,
#         )
#         answer = response.choices[0].message.content
        
#         db_handler.set_collection("legal-case-research")
#         db_handler.store_session(new_session_id, {"response": answer})
        
#         return {"session_id": new_session_id, "research_results": answer}
    
#     except Exception as e:
#         return JSONResponse(status_code=500, content={"message": str(e)})

# @app.post("/text-summarizer/")
# async def text_summarizer(file: UploadFile, session_id: str = Form(None)):
#     try:
#         extracted_text = extract_text_from_file(file)
#         new_session_id = session_id if session_id else generate_session_id()
        
#         # Check if it's a continuation of a conversation
#         if session_id:
#             continued_response = continue_conversation(session_id, extracted_text)
#             if continued_response:
#                 return {"session_id": session_id, "summary": continued_response}
        
#         max_input_tokens = 16385
#         extracted_text = extracted_text[:max_input_tokens]
        
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system", "content": "Summarize the document content."},
#                 {"role": "user", "content": extracted_text},
#             ],
#             temperature=0.7,
#             n=1,
#             stop=None,
#             timeout=30,
#         )
#         summary = response.choices[0].message.content.strip()
        
#         db_handler.set_collection("text-summarizer")
#         db_handler.store_session(new_session_id, {"response": summary})
        
#         return {"session_id": new_session_id, "summary": summary}
    
#     except Exception as e:
#         return JSONResponse(status_code=500, content={"message": str(e)})

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=8000)


#===================================================================================================

# from fastapi import FastAPI, File, UploadFile, HTTPException
# from fastapi.responses import JSONResponse
# from pydantic import BaseModel
# import os
# from dotenv import load_dotenv
# import io
# from uuid import uuid4
# from pdfminer.high_level import extract_text as extract_pdf_text
# import docx
# from mongodb_handler import MongoDBHandler
# from openai import OpenAI
# from fastapi.middleware.cors import CORSMiddleware 
# import shutil  # Added for file saving

# # Load environment variables
# load_dotenv()

# # FastAPI app initialization
# app = FastAPI()

# # Add CORS middleware
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],  # Allows all origins
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # MongoDB handler instance
# db_handler = MongoDBHandler(uri="mongodb://localhost:27017", db_name="chat-session")

# # Initialize OpenAI client
# openai_api_key = os.getenv("OPENAI_API_KEY")
# print(f"OpenAI API Key Loaded: {bool(openai_api_key)}")  # Debugging API Key Load
# client = OpenAI(api_key=openai_api_key)

# # Helper function to generate session ID
# def generate_session_id():
#     session_id = str(uuid4())
#     print(f"Generated Session ID: {session_id}")  # Debugging Session ID Generation
#     return session_id

# # Helper function to save the uploaded file
# def save_uploaded_file(upload_file: UploadFile, destination: str):
#     # Create the directory if it does not exist
#     os.makedirs(os.path.dirname(destination), exist_ok=True)
    
#     try:
#         with open(destination, "wb") as buffer:
#             shutil.copyfileobj(upload_file.file, buffer)
#         print(f"File saved successfully to {destination}")  # Debugging File Saving
#     except Exception as e:
#         print(f"Error saving file: {str(e)}")
#         raise HTTPException(status_code=500, detail=f"Error saving file: {str(e)}")

# # Helper functions for file extraction (from your code)
# def extract_text_from_txt(file_path):
#     with open(file_path, "r", encoding="utf-8") as file:
#         return file.read()

# def extract_text_from_docx(file_path):
#     doc = docx.Document(file_path)
#     return "\n".join([para.text for para in doc.paragraphs])

# def extract_text_from_pdf(pdf_input):
#     print(f"Extracting text from PDF...")  # Debugging PDF Extraction
#     if isinstance(pdf_input, io.BytesIO):
#         pdf_input.seek(0)
#     return extract_pdf_text(pdf_input)

# def extract_text_from_file(file_path: str):
#     extension = file_path.split(".")[-1].lower()
#     print(f"File extension detected: {extension}")  # Debugging File Extension
#     if extension == "pdf":
#         return extract_text_from_pdf(file_path)
#     elif extension == "txt":
#         return extract_text_from_txt(file_path)
#     elif extension == "docx":
#         return extract_text_from_docx(file_path)
#     else:
#         raise ValueError(f"Unsupported file type: {extension}")

# # BaseModel for input parameters
# class TextRequest(BaseModel):
#     text: str

# @app.post("/headnote")
# async def generate_headnote(file: UploadFile = File(...)):
#     session_id = generate_session_id()
    
#     # Define the path where the file will be saved (inside headnote folder)
#     save_path = f"./uploaded_files/headnote/{file.filename}"

#     try:
#         # Save the uploaded file to the headnote directory
#         save_uploaded_file(file, save_path)

#         # Extract text from the uploaded file
#         print(f"File uploaded: {file.filename}")  # Debugging File Upload
#         if file.filename.endswith(".pdf"):
#             pdf_text = extract_text_from_pdf(io.BytesIO(open(save_path, 'rb').read()))
#             print(f"Extracted Text: {pdf_text[:100]}...")  # Debugging Extracted Text Preview
#         else:
#             raise HTTPException(status_code=400, detail="Unsupported file type.")
        
#         # Truncate text if necessary
#         max_input_tokens = 16385
#         pdf_text = pdf_text[:max_input_tokens]
#         print(f"Text truncated to {max_input_tokens} tokens.")  # Debugging Text Truncation
        
#         # Call OpenAI for headnote generation
#         print("Calling OpenAI API for headnote generation...")  # Debugging API Call
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo-1106",
#             messages=[
#                 {"role": "system", "content": """I would like you to be an experienced legal professional to write headnote for the legalcase. I will give you a basic information on legal case and you will have to write the legal headnote as per Indian Penal Code (IPC) and do remeber that You just need to generate the headnote for the given case details with possible sections related to that case. 
                 
# #              Example :A.P. Municipalities Act, 1965 - Sections 228 and 378 - Hyderabad Municipal Corporations Act, 1955, Sections 451, 461 and 485 - Suits filed questioning the notice issued by Municipalities or Corporations complaining of violation of Building Rules - Civil Courts should act with circumspection in entertaining the suits - No injunction should ordinarily be issued against the Municipality or the Corporation - The plaintiff should not be allowed to commence or complete the constructions alleged to be made in contravention of the Building Regulations."""},
#                 {"role": "user", "content": pdf_text},
#             ],
#             temperature=0.7
#         )
#         headnote = response.choices[0].message.content.strip()
#         print(f"Received headnote from OpenAI: {headnote}")  # Debugging OpenAI Response
        
#         # Store session data in MongoDB
#         db_handler.set_collection("headnote-generation")
#         db_handler.store_session(session_id, {"response": headnote})
#         print(f"Stored headnote in MongoDB with session ID: {session_id}")  # Debugging MongoDB Storage
        
#         return {"session_id": session_id, "headnote": headnote}
    
#     except Exception as e:
#         print(f"Error in headnote generation: {str(e)}")  # Debugging Error
#         raise HTTPException(status_code=500, detail=f"Error generating headnote: {str(e)}")

# @app.post("/ipc-classifier")
# async def classify_ipc(file: UploadFile = File(...)):
#     session_id = generate_session_id()

#     # Define the path where the file will be saved (inside ipc-classifier folder)
#     save_path = f"./uploaded_files/ipc-classifier/{file.filename}"

#     try:
#         # Ensure content type is correct
#         if file.content_type not in ["application/pdf"]:
#             raise HTTPException(status_code=400, detail="Unsupported file type.")

#         # Save the uploaded file to the ipc-classifier directory
#         save_uploaded_file(file, save_path)

#         # Extract text from the uploaded file
#         print(f"File uploaded: {file.filename}")  # Debugging File Upload
#         if file.filename.endswith(".pdf"):
#             pdf_text = extract_text_from_pdf(io.BytesIO(open(save_path, 'rb').read()))
#             print(f"Extracted Text: {pdf_text[:100]}...")  # Debugging Extracted Text Preview
#         else:
#             raise HTTPException(status_code=400, detail="Unsupported file type.")
        
#         # Truncate text if necessary
#         max_input_tokens = 16385
#         pdf_text = pdf_text[:max_input_tokens]
#         print(f"Text truncated to {max_input_tokens} tokens.")  # Debugging Text Truncation
        
#         # Call OpenAI for IPC classification
#         print("Calling OpenAI API for IPC classification...")  # Debugging API Call
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system", "content": "I would like you to be an experienced legal professional who gives the information about the IPC sections related to a Indian Legal Case. I will give you the details of legal case and you just give me the list of IPC sections which will be related to that case. Do remember that you just have to give only the section numbers related to that given case do not give any more or detailed information."},
#                 {"role": "user", "content": pdf_text},
#             ],
#             temperature=0.7
#         )
#         ipc_sections = response.choices[0].message.content.strip()
#         print(f"Received IPC sections from OpenAI: {ipc_sections}")  # Debugging OpenAI Response
        
#         # Store session data in MongoDB
#         db_handler.set_collection("ipc-classifier")
#         db_handler.store_session(session_id, {"sections": ipc_sections})
#         print(f"Stored IPC sections in MongoDB with session ID: {session_id}")  # Debugging MongoDB Storage
        
#         return {"session_id": session_id, "ipc_sections": ipc_sections}
    
#     except Exception as e:
#         print(f"Error in IPC classification: {str(e)}")  # Debugging Error
#         raise HTTPException(status_code=500, detail=f"Error classifying IPC: {str(e)}")


# @app.post("/legal-research")
# async def legal_case_research(file: UploadFile = File(...)):
#     session_id = generate_session_id()

#     # Define the path where the file will be saved (inside legal-research folder)
#     save_path = f"./uploaded_files/legal-research/{file.filename}"

#     try:
#         # Save the uploaded file to the legal-research directory
#         save_uploaded_file(file, save_path)

#         # Extract text from the uploaded file
#         print(f"File uploaded: {file.filename}")  # Debugging File Upload
#         if file.filename.endswith(".pdf"):
#             pdf_text = extract_text_from_pdf(io.BytesIO(open(save_path, 'rb').read()))
#             print(f"Extracted Text: {pdf_text[:100]}...")  # Debugging Extracted Text Preview
#         else:
#             raise HTTPException(status_code=400, detail="Unsupported file type.")
        
#         # Truncate text if necessary
#         max_input_tokens = 16385
#         pdf_text = pdf_text[:max_input_tokens]
#         print(f"Text truncated to {max_input_tokens} tokens.")  # Debugging Text Truncation
        
#         # Call OpenAI for legal case research
#         print("Calling OpenAI API for legal case research...")  # Debugging API Call
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo-1106",
#             messages=[
#                 {"role": "system", "content": "Provide 5 Supreme Court cases related to the case."},
#                 {"role": "user", "content": pdf_text},
#             ],
#             temperature=0.7
#         )
#         research_result = response.choices[0].message.content.strip()
#         print(f"Received legal research result from OpenAI: {research_result}")  # Debugging OpenAI Response
        
#         # Store session data in MongoDB
#         db_handler.set_collection("legal-case-research")
#         db_handler.store_session(session_id, {"response": research_result})
#         print(f"Stored legal research result in MongoDB with session ID: {session_id}")  # Debugging MongoDB Storage
        
#         return {"session_id": session_id, "research_result": research_result}
    
#     except Exception as e:
#         print(f"Error in legal research: {str(e)}")  # Debugging Error
#         raise HTTPException(status_code=500, detail=f"Error conducting legal case research: {str(e)}")

# @app.post("/text-summarizer")
# async def summarize_text(file: UploadFile = File(...)):
#     session_id = generate_session_id()

#     # Define the path where the file will be saved (inside text-summarizer folder)
#     save_path = f"./uploaded_files/text-summarizer/{file.filename}"

#     try:
#         # Save the uploaded file to the text-summarizer directory
#         save_uploaded_file(file, save_path)

#         # Extract text from the uploaded file
#         print(f"File uploaded: {file.filename}")  # Debugging File Upload
#         if file.filename.endswith(".pdf"):
#             extracted_text = extract_text_from_pdf(io.BytesIO(open(save_path, 'rb').read()))
#             print(f"Extracted Text: {extracted_text[:100]}...")  # Debugging Extracted Text Preview
#         else:
#             raise HTTPException(status_code=400, detail="Unsupported file type.")
        
#         # Truncate text if necessary
#         max_input_tokens = 16385
#         extracted_text = extracted_text[:max_input_tokens]
#         print(f"Text truncated to {max_input_tokens} tokens.")  # Debugging Text Truncation
        
#         # Call OpenAI for text summarization
#         print("Calling OpenAI API for text summarization...")  # Debugging API Call
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system", "content": "Summarize the document content."},
#                 {"role": "user", "content": extracted_text},
#             ],
#             temperature=0.7
#         )
#         summary = response.choices[0].message.content.strip()
#         print(f"Received summary from OpenAI: {summary}")  # Debugging OpenAI Response
        
#         # Store session data in MongoDB
#         db_handler.set_collection("text-summarizer")
#         db_handler.store_session(session_id, {"response": summary})
#         print(f"Stored summary in MongoDB with session ID: {session_id}")  # Debugging MongoDB Storage
        
#         return {"session_id": session_id, "summary": summary}
    
#     except Exception as e:
#         print(f"Error in summarizing text: {str(e)}")  # Debugging Error
#         raise HTTPException(status_code=500, detail=f"Error summarizing text: {str(e)}")

# from pydantic import BaseModel

# # Define a Pydantic model for the input
# class ConversationInput(BaseModel):
#     session_id: str
#     user_input: str

# @app.post("/continue-conversation")
# async def continue_chat(conversation: ConversationInput):
#     try:
#         # Log received input for debugging
#         print(f"Received input: session_id={conversation.session_id}, user_input={conversation.user_input}")
        
#         # Retrieve previous session data
#         previous_session = db_handler.retrieve_session(conversation.session_id)

#         if previous_session is None:
#             raise HTTPException(status_code=404, detail=f"Session {conversation.session_id} not found.")
        
#         if "response" not in previous_session:
#             raise HTTPException(status_code=404, detail=f"No previous response found in session {conversation.session_id}.")
        
#         previous_response = previous_session["response"]
#         print(f"Previous response: {previous_response}")  # Debugging Previous Response
        
#         if previous_response == conversation.user_input:
#             print("Same response as previous session. Skipping API call.")  # Debugging Skipped Call
#             return {"session_id": conversation.session_id, "response": previous_response}
        
#         # Call OpenAI for conversation continuation
#         print("Calling OpenAI API for conversation continuation...")  # Debugging API Call
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system", "content": "Continue conversation based on previous response."},
#                 {"role": "user", "content": previous_response},
#                 {"role": "user", "content": conversation.user_input}
#             ],
#             temperature=0.7
#         )
#         follow_up_response = response.choices[0].message.content.strip()
#         print(f"Received follow-up response: {follow_up_response}")  # Debugging OpenAI Response
        
#         # Store session data in MongoDB
#         db_handler.set_collection("conversation-continuation")
#         db_handler.store_session(conversation.session_id, {"response": follow_up_response})
#         print(f"Stored follow-up response in MongoDB with session ID: {conversation.session_id}")  # Debugging MongoDB Storage
        
#         return {"session_id": conversation.session_id, "response": follow_up_response}
    
#     except Exception as e:
#         print(f"Error in continuing conversation: {str(e)}")  # Debugging Error
#         raise HTTPException(status_code=500, detail=f"Error continuing conversation: {str(e)}")

#==================================================================================================

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import os
from dotenv import load_dotenv
import io
from uuid import uuid4
from pdfminer.high_level import extract_text as extract_pdf_text
import docx
from mongodb_handler import MongoDBHandler
from openai import OpenAI
from fastapi.middleware.cors import CORSMiddleware
import shutil  # Added for file saving

# Load environment variables
load_dotenv()

# FastAPI app initialization
app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MongoDB handler instance
db_handler = MongoDBHandler(uri="mongodb://iicladmin:iiclindia%40123@18.212.60.183:27017/?authSource=admin", db_name="chat-session")

# Initialize OpenAI client
openai_api_key = os.getenv("OPENAI_API_KEY")
print(f"OpenAI API Key Loaded: {bool(openai_api_key)}")  # Debugging API Key Load
client = OpenAI(api_key=openai_api_key)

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
        return file.read()

def extract_text_from_docx(file_path):
    doc = docx.Document(file_path)
    return "\n".join([para.text for para in doc.paragraphs])

def extract_text_from_pdf(pdf_input):
    print(f"Extracting text from PDF...")  # Debugging PDF Extraction
    if isinstance(pdf_input, io.BytesIO):
        pdf_input.seek(0)
    return extract_pdf_text(pdf_input)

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

# BaseModel for input parameters
class TextRequest(BaseModel):
    text: str

# Define the Pydantic model for conversation continuation input
class ConversationInput(BaseModel):
    session_id: str
    user_input: str

@app.post("/headnote")
async def generate_headnote(file: UploadFile = File(...)):
    session_id = generate_session_id()

    # Define the path where the file will be saved (inside headnote folder)
    save_path = f"./uploaded_files/headnote/{file.filename}"

    try:
        # Save the uploaded file to the headnote directory
        save_uploaded_file(file, save_path)

        # Extract text from the uploaded file
        print(f"File uploaded: {file.filename}")  # Debugging File Upload
        if file.filename.endswith(".pdf"):
            pdf_text = extract_text_from_pdf(io.BytesIO(open(save_path, 'rb').read()))
            print(f"Extracted Text: {pdf_text[:100]}...")  # Debugging Extracted Text Preview
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type.")

        # Truncate text if necessary
        max_input_tokens = 16385
        pdf_text = pdf_text[:max_input_tokens]
        print(f"Text truncated to {max_input_tokens} tokens.")  # Debugging Text Truncation

        # Call OpenAI for headnote generation
        print("Calling OpenAI API for headnote generation...")  # Debugging API Call
        response = client.chat.completions.create(
            model="gpt-3.5-turbo-1106",
            messages=[
                {"role": "system", "content": """I would like you to be an experienced legal professional to write headnote for the legalcase. I will give you a basic information on legal case and you will have to write the legal headnote as per Indian Penal Code (IPC) and do remeber that You just need to generate the headnote for the given case details with possible sections related to that case. 
                 
#              Example :A.P. Municipalities Act, 1965 - Sections 228 and 378 - Hyderabad Municipal Corporations Act, 1955, Sections 451, 461 and 485 - Suits filed questioning the notice issued by Municipalities or Corporations complaining of violation of Building Rules - Civil Courts should act with circumspection in entertaining the suits - No injunction should ordinarily be issued against the Municipality or the Corporation - The plaintiff should not be allowed to commence or complete the constructions alleged to be made in contravention of the Building Regulations."""},
                {"role": "user", "content": pdf_text},
            ],
            temperature=0.7
        )
        headnote = response.choices[0].message.content.strip()
        print(f"Received headnote from OpenAI: {headnote}")  # Debugging OpenAI Response

        # Store session data in MongoDB
        db_handler.set_collection("headnote-generation")
        db_handler.store_session(session_id, {"response": headnote})
        print(f"Stored headnote in MongoDB with session ID: {session_id}")  # Debugging MongoDB Storage

        return {"session_id": session_id, "headnote": headnote}

    except Exception as e:
        print(f"Error in headnote generation: {str(e)}")  # Debugging Error
        raise HTTPException(status_code=500, detail=f"Error generating headnote: {str(e)}")

@app.post("/ipc-classifier")
async def classify_ipc(file: UploadFile = File(...)):
    session_id = generate_session_id()

    # Define the path where the file will be saved (inside ipc-classifier folder)
    save_path = f"./uploaded_files/ipc-classifier/{file.filename}"

    try:
        # Ensure content type is correct
        if file.content_type not in ["application/pdf"]:
            raise HTTPException(status_code=400, detail="Unsupported file type.")

        # Save the uploaded file to the ipc-classifier directory
        save_uploaded_file(file, save_path)

        # Extract text from the uploaded file
        print(f"File uploaded: {file.filename}")  # Debugging File Upload
        if file.filename.endswith(".pdf"):
            pdf_text = extract_text_from_pdf(io.BytesIO(open(save_path, 'rb').read()))
            print(f"Extracted Text: {pdf_text[:100]}...")  # Debugging Extracted Text Preview
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type.")

        # Truncate text if necessary
        max_input_tokens = 16385
        pdf_text = pdf_text[:max_input_tokens]
        print(f"Text truncated to {max_input_tokens} tokens.")  # Debugging Text Truncation

        # Call OpenAI for IPC classification
        print("Calling OpenAI API for IPC classification...")  # Debugging API Call
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": """I would like you to be an experienced legal professional who provides both the relevant IPC sections and the reasons for their applicability based on the details of a given Indian legal case. First, you will identify the relevant IPC sections for the case. After identifying the sections, you will provide 5 reasons why the case is related to those particular IPC sections.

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

For any given case, you must first identify the IPC sections (only section numbers) relevant to the case, and then, for each IPC section, provide 5 concise reasons explaining why the case is related to the identified IPC sections. Ensure that you respond as per the new IPC sections whenever applicable."""},
                {"role": "user", "content": pdf_text},
            ],
            temperature=0.7
        )
        ipc_sections = response.choices[0].message.content.strip()
        print(f"Received IPC sections from OpenAI: {ipc_sections}")  # Debugging OpenAI Response

        # Store session data in MongoDB
        db_handler.set_collection("ipc-classifier")
        db_handler.store_session(session_id, {"sections": ipc_sections})  # Make sure it's stored in the right collection
        print(f"Stored IPC sections in MongoDB with session ID: {session_id}")  # Debugging MongoDB Storage

        return {"session_id": session_id, "ipc_sections": ipc_sections}

    except Exception as e:
        print(f"Error in IPC classification: {str(e)}")  # Debugging Error
        raise HTTPException(status_code=500, detail=f"Error classifying IPC: {str(e)}")

@app.post("/legal-research")
async def legal_case_research(file: UploadFile = File(...)):
    session_id = generate_session_id()

    # Define the path where the file will be saved (inside legal-research folder)
    save_path = f"./uploaded_files/legal-research/{file.filename}"

    try:
        # Save the uploaded file to the legal-research directory
        save_uploaded_file(file, save_path)

        # Extract text from the uploaded file
        print(f"File uploaded: {file.filename}")  # Debugging File Upload
        if file.filename.endswith(".pdf"):
            pdf_text = extract_text_from_pdf(io.BytesIO(open(save_path, 'rb').read()))
            print(f"Extracted Text: {pdf_text[:100]}...")  # Debugging Extracted Text Preview
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type.")

        # Truncate text if necessary
        max_input_tokens = 16385
        pdf_text = pdf_text[:max_input_tokens]
        print(f"Text truncated to {max_input_tokens} tokens.")  # Debugging Text Truncation

        # Call OpenAI for legal case research
        print("Calling OpenAI API for legal case research...")  # Debugging API Call
        response = client.chat.completions.create(
            model="gpt-3.5-turbo-1106",
            messages=[
                {"role": "system", "content": "I would like you to be an experienced legal researcher. I will give you the case details and you have to give 5 previous cases along with brief details of the case which are solved by supreme court earlier of the similar type to the case details given along with the probability score for that particular case."},
                {"role": "user", "content": pdf_text},
            ],
            temperature=0.7
        )
        research_result = response.choices[0].message.content.strip()
        print(f"Received legal research result from OpenAI: {research_result}")  # Debugging OpenAI Response

        # Store session data in MongoDB
        db_handler.set_collection("legal-case-research")
        db_handler.store_session(session_id, {"response": research_result})
        print(f"Stored legal research result in MongoDB with session ID: {session_id}")  # Debugging MongoDB Storage

        return {"session_id": session_id, "research_result": research_result}

    except Exception as e:
        print(f"Error in legal research: {str(e)}")  # Debugging Error
        raise HTTPException(status_code=500, detail=f"Error conducting legal case research: {str(e)}")

@app.post("/text-summarizer")
async def summarize_text(file: UploadFile = File(...)):
    session_id = generate_session_id()

    # Define the path where the file will be saved (inside text-summarizer folder)
    save_path = f"./uploaded_files/text-summarizer/{file.filename}"

    try:
        # Save the uploaded file to the text-summarizer directory
        save_uploaded_file(file, save_path)

        # Extract text from the uploaded file
        print(f"File uploaded: {file.filename}")  # Debugging File Upload
        if file.filename.endswith(".pdf"):
            extracted_text = extract_text_from_pdf(io.BytesIO(open(save_path, 'rb').read()))
            print(f"Extracted Text: {extracted_text[:100]}...")  # Debugging Extracted Text Preview
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type.")

        # Truncate text if necessary
        max_input_tokens = 16385
        extracted_text = extracted_text[:max_input_tokens]
        print(f"Text truncated to {max_input_tokens} tokens.")  # Debugging Text Truncation

        # Call OpenAI for text summarization
        print("Calling OpenAI API for text summarization...")  # Debugging API Call
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Summarize the document content."},
                {"role": "user", "content": extracted_text},
            ],
            temperature=0.7
        )
        summary = response.choices[0].message.content.strip()
        print(f"Received summary from OpenAI: {summary}")  # Debugging OpenAI Response

        # Store session data in MongoDB
        db_handler.set_collection("text-summarizer")
        db_handler.store_session(session_id, {"response": summary})
        print(f"Stored summary in MongoDB with session ID: {session_id}")  # Debugging MongoDB Storage

        return {"session_id": session_id, "summary": summary}

    except Exception as e:
        print(f"Error in summarizing text: {str(e)}")  # Debugging Error
        raise HTTPException(status_code=500, detail=f"Error summarizing text: {str(e)}")

# IPC Classifier Conversation Continuation
@app.post("/continue-conversation-ipc")
async def continue_ipc_conversation(conversation: ConversationInput):
    try:
        # Log received input for debugging
        print(f"Received input for IPC: session_id={conversation.session_id}, user_input={conversation.user_input}")

        # Set collection and retrieve previous session data
        db_handler.set_collection("ipc-classifier")  # Ensure the correct collection is set
        previous_session = db_handler.retrieve_session(conversation.session_id)

        if previous_session is None:
            print(f"Session {conversation.session_id} not found in collection ipc-classifier")  # Added logging
            raise HTTPException(status_code=404, detail=f"Session {conversation.session_id} not found.")

        if "sections" not in previous_session:  # Corrected to check for 'sections' key
            print(f"No previous sections found in session {conversation.session_id}")
            raise HTTPException(status_code=404, detail=f"No previous sections found in session {conversation.session_id}.")

        previous_sections = previous_session["sections"]
        print(f"Previous IPC sections: {previous_sections}")  # Debugging Previous Sections

        if previous_sections == conversation.user_input:
            print("Same sections as previous session. Skipping API call.")
            return {"session_id": conversation.session_id, "response": previous_sections}

        # Call OpenAI for conversation continuation specifically for IPC Classifier
        print("Calling OpenAI API for IPC conversation continuation...")
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Continue the IPC classification conversation based on previous sections."},
                {"role": "user", "content": previous_sections},
                {"role": "user", "content": conversation.user_input}
            ],
            temperature=0.7
        )
        follow_up_response = response.choices[0].message.content.strip()
        print(f"Received follow-up IPC response: {follow_up_response}")

        # Store the new response under 'sections'
        db_handler.store_session(conversation.session_id, {"sections": follow_up_response})
        print(f"Stored follow-up IPC response in MongoDB with session ID: {conversation.session_id}")

        return {"session_id": conversation.session_id, "response": follow_up_response}

    except Exception as e:
        print(f"Error in continuing IPC conversation: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error continuing IPC conversation: {str(e)}")

# Legal Research Conversation Continuation
@app.post("/continue-conversation-legal-research")
async def continue_legal_research_conversation(conversation: ConversationInput):
    try:
        # Log received input for debugging
        print(f"Received input for Legal Research: session_id={conversation.session_id}, user_input={conversation.user_input}")

        # Set collection and retrieve previous session data
        db_handler.set_collection("legal-case-research")  # Ensure the correct collection is set
        previous_session = db_handler.retrieve_session(conversation.session_id)

        if previous_session is None:
            print(f"Session {conversation.session_id} not found in collection legal-case-research")  # Added logging
            raise HTTPException(status_code=404, detail=f"Session {conversation.session_id} not found.")

        if "response" not in previous_session:  # Corrected to check for 'response' key
            print(f"No previous response found in session {conversation.session_id}")
            raise HTTPException(status_code=404, detail=f"No previous response found in session {conversation.session_id}.")

        previous_response = previous_session["response"]
        print(f"Previous Legal Research response: {previous_response}")  # Debugging Previous Response

        if previous_response == conversation.user_input:
            print("Same response as previous session. Skipping API call.")
            return {"session_id": conversation.session_id, "response": previous_response}

        # Call OpenAI for conversation continuation specifically for Legal Research
        print("Calling OpenAI API for Legal Research conversation continuation...")
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Continue the legal research conversation based on previous response."},
                {"role": "user", "content": previous_response},
                {"role": "user", "content": conversation.user_input}
            ],
            temperature=0.7
        )
        follow_up_response = response.choices[0].message.content.strip()
        print(f"Received follow-up Legal Research response: {follow_up_response}")

        # Store session data in MongoDB
        db_handler.store_session(conversation.session_id, {"response": follow_up_response})
        print(f"Stored follow-up Legal Research response in MongoDB with session ID: {conversation.session_id}")

        return {"session_id": conversation.session_id, "response": follow_up_response}

    except Exception as e:
        print(f"Error in continuing Legal Research conversation: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error continuing Legal Research conversation: {str(e)}")


#=========================================below is query doc api code======================================================

from fastapi import FastAPI, File, UploadFile, HTTPException
from pydantic import BaseModel
import openai
import os
import PyPDF2
import uuid
from pymongo import MongoClient
from openai import OpenAI
import shutil  # For saving files locally
from pathlib import Path  # For handling file paths

# # Initialize FastAPI app
# app = FastAPI()

# # Initialize OpenAI client
# openai_api_key = os.getenv("OPENAI_API_KEY")
# print(f"OpenAI API Key Loaded: {bool(openai_api_key)}")  # Debugging API Key Load
# client = OpenAI(api_key=openai_api_key)

# MongoDB connection
MONGO_URI = os.getenv("MONGO_URI", "mongodb://iicladmin:iiclindia%40123@18.212.60.183:27017/?authSource=admin")
mongo_client = MongoClient(MONGO_URI)
db = mongo_client['chat-session']
collection = db['query_document_id']

# Document query model
class DocumentQuery(BaseModel):
    question: str
    document_id: str

# Helper function to extract text from PDF
def extract_text_from_pdf(file):
    try:
        pdf_reader = PyPDF2.PdfReader(file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text()
        return text
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error extracting text from PDF: {str(e)}")

# Helper function to chunk the document content
def chunk_text(text, max_tokens=1500):
    words = text.split()
    chunks = []
    current_chunk = []

    for word in words:
        current_chunk.append(word)
        if len(" ".join(current_chunk)) > max_tokens:
            chunks.append(" ".join(current_chunk))
            current_chunk = []
    
    # Append any remaining text as the last chunk
    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks

# Function to query GPT-3.5 with chunked content
def query_gpt_3_5_with_chunks(question: str, document_content: str):
    chunks = chunk_text(document_content)
    responses = []

    for chunk in chunks:
        messages = [
            {"role": "system", "content": "You are a experienced legal professional helpfull assistant.dont give long answer"},
            {"role": "user", "content": f"Based on the following document, answer the question below:\n\nDocument: {chunk}\n\nQuestion: {question}"}
        ]
        
        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                temperature=0.7,
                max_tokens=500
            )
            responses.append(response.choices[0].message.content.strip())
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    # Combine all responses from chunks
    return " ".join(responses)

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

# Endpoint to query document content using GPT-3.5 (with chunking)
@app.post("/query_document/")
async def query_document(query: DocumentQuery):
    try:
        # Retrieve the document content from MongoDB
        document = collection.find_one({"_id": query.document_id})
        if not document:
            raise HTTPException(status_code=404, detail="Document not found.")

        document_content = document['content']

        # Query GPT-3.5 with the document content and question
        answer = query_gpt_3_5_with_chunks(query.question, document_content)
        return {"question": query.question, "answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))




#=============================below is corporate law api=============================================

from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from coorporate_law import generate_lease_contract, review_contract, recommend_clauses, identify_risks, legal_lens_proofread, summarize_contract, compare_contract_versions, generate_corporate_nda, generate_employee_agreement 
import os

# # Initialize FastAPI app
# app = FastAPI()

# Ensure the uploaded_files/review_contract directory exists
UPLOAD_DIR = "uploaded_files/review_contract"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Pydantic models for request bodies
class GenerateContractRequest(BaseModel):
    #contract_type: str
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

# # FastAPI route to handle contract generation
# @app.post("/generate-lease-contract")
# async def generate_contract_route(request: GenerateContractRequest):
#     try:
#         # Call the contract generation function with the necessary arguments
#         contract_text = generate_lease_contract(
#             request.party_a, request.party_b, request.jurisdiction
#         )
#         return {"contract": contract_text}
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))
    

# # FastAPI route to handle NDA generation
# @app.post("/generate_corporate_nda")
# async def generate_nda_route(request: GenerateNDARequest):
#     try:
#         # Call the NDA generation function with the necessary arguments
#         nda_text = generate_corporate_nda(
#             request.party_a, request.party_b, request.jurisdiction
#         )
#         return {"nda": nda_text}
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))
    
    
# # FastAPI route to handle employee agreement generation
# @app.post("/generate-employee-agreement")
# async def generate_employee_agreement_route(request: GenerateEmployeeAgreementRequest):
#     try:
#         # Call the employee agreement generation function with the necessary arguments
#         agreement_text = generate_employee_agreement(
#             request.party_a, request.employee_name, request.jurisdiction
#         )
#         return {"agreement": agreement_text}
#     except ValueError as ve:
#         raise HTTPException(status_code=400, detail=str(ve))
#     except Exception as e:
#         raise HTTPException(status_code=500, detail="An internal error occurred.")

# FastAPI route to review a contract (accepts file upload)
@app.post("/review-contract")
async def review_contract_route(file: UploadFile = File(...)):
    try:
        # Save the uploaded file in the uploaded_files/review_contract directory
        file_location = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_location, "wb") as buffer:
            buffer.write(await file.read())

        # Call the review contract function with the file path
        reviewed_contract = review_contract(file_location)
        return {"reviewed_contract": reviewed_contract}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# FastAPI route to recommend clauses
@app.post("/recommend-clauses")
async def recommend_clauses_route(request: RecommendClausesRequest):
    try:
        # Call the recommend clauses function with the necessary arguments
        additional_clauses = recommend_clauses(request.contract_type, request.existing_clauses)
        return {"additional_clauses": additional_clauses}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# FastAPI route to identify risks in a contract (accepts file upload)
@app.post("/identify-risks")
async def identify_risks_route(file: UploadFile = File(...)):
    try:
        # Save the uploaded file in the uploaded_files/review_contract directory
        file_location = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_location, "wb") as buffer:
            buffer.write(await file.read())

        # Call the identify risks function with the file path
        risks = identify_risks(file_location)
        return {"risks": risks}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@app.post("/legal-lens")
async def legal_lens_route(file: UploadFile = File(...)):
    try:
        # Save the uploaded file in the uploaded_files/review_contract directory
        file_location = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_location, "wb") as buffer:
            buffer.write(await file.read())

        # Call the legal lens proofread function with the file path
        proofread_report = legal_lens_proofread(file_location)
        return {"proofread_report": proofread_report}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@app.post("/summarize-contract")
async def summarize_contract_route(file: UploadFile = File(...)):
    try:
        # Save the uploaded file in the uploaded_files/review_contract directory
        file_location = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_location, "wb") as buffer:
            buffer.write(await file.read())

        # Call the summarize_contract function with the file path
        contract_summary = summarize_contract(file_location)
        return {"contract_summary": contract_summary}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/compare-contracts")
async def compare_contracts_route(file_v1: UploadFile = File(...), file_v2: UploadFile = File(...)):
    try:
        # Save both uploaded files
        file_location_v1 = os.path.join(UPLOAD_DIR, file_v1.filename)
        file_location_v2 = os.path.join(UPLOAD_DIR, file_v2.filename)
        
        # Save both contract files
        with open(file_location_v1, "wb") as buffer:
            buffer.write(await file_v1.read())
        
        with open(file_location_v2, "wb") as buffer:
            buffer.write(await file_v2.read())

        # Call the compare_contract_versions function to analyze the differences
        changes_summary = compare_contract_versions(file_location_v1, file_location_v2)
        return {"changes_summary": changes_summary}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# #==========================below is code for employee agreement api=====================================

import os
from fastapi import FastAPI, Request, Body
from pydantic import BaseModel
from docx import Document
import openai
from pymongo import MongoClient
from dotenv import load_dotenv
from fastapi.responses import FileResponse
# # Load environment variables (ensure your .env file contains OPENAI_API_KEY and MongoDB URI)
# load_dotenv()

# # Initialize FastAPI app
# app = FastAPI()

# # Getting the OpenAI API key from the environment variables
# openai_api_key = os.environ.get("OPENAI_API_KEY")
# openai.api_key = openai_api_key

# Initialize MongoDB client and define the database
mongo_client = MongoClient("mongodb://iicladmin:iiclindia%40123@18.212.60.183:27017/?authSource=admin")
db = mongo_client["chat-session"]  # Replace with your actual database name

# In-memory storage to simulate session (use a database or persistent storage for production)
sessions = {}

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

    # Call OpenAI's GPT-3.5 Turbo API to generate the agreement
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a highly skilled legal assistant specializing in drafting comprehensive corporate employee agreements. Provide a detailed and legally accurate employee agreement based on the provided details. Generate at least 7000 words."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=4096,
        temperature=0.5
    )

    agreement_text = response.choices[0].message.content.strip()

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

    # Call the GPT-3.5 Turbo model to generate the agreement text and store it in MongoDB
    agreement_response = generate_employee_agreement(agreement_details)

    # Clear the session after response is formed
    sessions.pop(user_id)

    return {
        "agreement_details": agreement_details,
        "document_path": agreement_response["document_path"],
        "agreement_text": agreement_response["agreement_text"],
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

    # Call OpenAI's GPT-3.5 Turbo API to generate the NDA
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a highly skilled legal assistant specializing in drafting comprehensive corporate Non-Disclosure Agreements (NDAs). Provide the full NDA based on the details provided, ensuring all clauses are included and compliant with the specified jurisdiction. Generate at least 7500 words."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=4096,
        temperature=0.5
    )

    nda_agreement = response.choices[0].message.content.strip()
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
    
    # Clear the session after response is formed
    sessions.pop(user_id)

    return {"nda_details": nda_agreement, "document_path": document_path}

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

    # Build the prompt for GPT-3.5 Turbo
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

    # Call OpenAI GPT-3.5 Turbo API to generate the agreement
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a highly skilled legal assistant specializing in drafting comprehensive corporate lease agreements. Provide the full lease agreement based on the details provided, ensuring all clauses are included and compliant with the specified jurisdiction. Generate at least 7000 words."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=4096,
        temperature=0.5
    )

    lease_agreement = response.choices[0].message.content.strip()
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
    
    # Clear the session after response is formed
    sessions.pop(user_id)

    return {"lease_agreement": lease_agreement, "document_path": document_path}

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

# ============================================================
# ======================== End of Code =======================
# ============================================================


