# import streamlit as st
# import os
# from dotenv import load_dotenv
# import openai
# import io
# from mongodb_handler import MongoDBHandler  # Ensure your MongoDBHandler is accessible
# import uuid
# from pdfminer.high_level import extract_text as extract_pdf_text
# import docx
# from openai import OpenAI 

# # Load environment variables from .env file
# load_dotenv()

# # Initialize OpenAI client
# openai_api_key = os.getenv("OPENAI_API_KEY")
# #print(f"OpenAI API Key Loaded: {bool(openai_api_key)}")  # Debugging API Key Load
# client = OpenAI(api_key=openai_api_key)

# # MongoDB handler instance without default collection
# db_handler = MongoDBHandler(uri="mongodb://localhost:27017", db_name="chat-session")

# # Function to automatically generate session ID
# def generate_session_id():
#     session_id = str(uuid.uuid4())  # Generate a unique session ID
#     return session_id

# # Function to extract text from a PDF file
# def extract_text_from_pdf(file):
#     pdf_text = extract_pdf_text(file)
#     return pdf_text

# # Function to extract text from a DOCX file
# def extract_text_from_docx(file):
#     doc = docx.Document(file)
#     return "\n".join([para.text for para in doc.paragraphs])

# # Function to extract text from TXT file
# def extract_text_from_txt(file):
#     return file.read().decode("utf-8")

# # Generalized function to extract text from any file
# def extract_text_from_file(file):
#     file_extension = file.name.split(".")[-1].lower()
    
#     if file_extension == "pdf":
#         return extract_text_from_pdf(file)
#     elif file_extension == "docx":
#         return extract_text_from_docx(file)
#     elif file_extension == "txt":
#         return extract_text_from_txt(file)
#     else:
#         raise ValueError("Unsupported file format")

# # Function to call OpenAI API for headnote generation
# def headnote_generator(text):
#     session_id = generate_session_id()
#     truncated_text = text[:16385]  # Truncate the text to fit input limits

#     response = client.chat.completions.create(
#         model="gpt-3.5-turbo",
#         messages=[
#             {"role": "system", "content": """I would like you to be an experienced legal professional to write headnote for the legalcase. I will give you a basic information on legal case and you will have to write the legal headnote as per Indian Penal Code (IPC) and do remeber that You just need to generate the headnote for the given case details with possible sections related to that case. 
             
# #              Example :A.P. Municipalities Act, 1965 - Sections 228 and 378 - Hyderabad Municipal Corporations Act, 1955, Sections 451, 461 and 485 - Suits filed questioning the notice issued by Municipalities or Corporations complaining of violation of Building Rules - Civil Courts should act with circumspection in entertaining the suits - No injunction should ordinarily be issued against the Municipality or the Corporation - The plaintiff should not be allowed to commence or complete the constructions alleged to be made in contravention of the Building Regulations."""},
#             {"role": "user", "content": truncated_text}
#         ]
#     )
#     result = response.choices[0].message.content.strip()
    
#     db_handler.set_collection("headnote-generation")
#     db_handler.store_session(session_id, {"response": result})
    
#     return result

# # Function to classify IPC sections and generate reasons
# def ipc_classifier_and_reasons(text):
#     session_id = generate_session_id()
#     truncated_text = text[:16385]  # Truncate the text to fit input limits

#     # Classify IPC sections
#     response_ipc = client.chat.completions.create(
#         model="gpt-3.5-turbo",
#         messages=[
#             {"role": "system", "content": "I would like you to be an experienced legal professional who gives the information about the IPC sections related to a Indian Legal Case. I will give you the details of legal case and you just give me the list of IPC sections which will be related to that case. Do remember that you just have to give only the section numbers related to that given case do not give any more or detailed information. Please note that there have been recent changes in the IPC sections related to the given case. The previous IPC sections are as follows:\n\n1. Previous IPC Section: IPC Section 420 - 'Cheating'\n New IPC Section: IPC Section 316 - 'Cheating'\n\n2. Previous IPC Section: IPC Section 124A - 'Sedition'\n New IPC Section: IPC Section 150 - 'Sedition'\n\n3. Previous IPC Section: IPC Section 302 - 'Murder'\n New IPC Section: IPC Section 302 - 'Snatching'\n\n4. Previous IPC Section: IPC Section 307 - 'Attempt to murder'\n New IPC Section: IPC Section 307 - 'Robbery'\n\n5. Previous IPC Sections: IPC Sections 375 and 376 - 'Rape'\n New IPC Section: IPC Section 63 - 'Rape'\n\n6. Previous IPC Section: IPC Section 120B - 'Criminal conspiracy'\n New IPC Section: IPC Section 120 - 'Voluntarily causing hurt or grievous hurt on provocation'\n\n7. Previous IPC Section: IPC Section 505 - 'Statements creating'\n New IPC Section: IPC Section 194 - 'Promoting enmity between different groups on the ground of religion, race, place of birth, residence, language, etc., and doing acts prejudicial to the maintenance of harmony' or 'Promoting enmity'\n\n8. Previous IPC Section: IPC Section 499 - 'Defamation'\n New IPC Section: IPC Section 354 - 'Defamation and if you get these sections in the given legal case please respond as per the new IPC's whenever you Identify these IPC's in the given Legal Case"},
#             {"role": "user", "content": truncated_text}
#         ]
#     )
#     ipc_sections = response_ipc.choices[0].message.content.strip()

#     # Generate reasons for the IPC sections
#     response_reasons = client.chat.completions.create(
#         model="gpt-3.5-turbo",
#         messages=[
#             {"role": "system", "content": "I would like you to be an experienced legal professional who gives the reasons on why the legal case will come under the particular IPC's. So I will be giving you the information of the legal case and you have to give me 5 reasons on why that particular case is related to that IPC's. Please remember that you just have to give the 5 reasons that sit. Please note that there have been recent changes in the IPC sections related to the given case. The previous IPC sections are as follows:\n\n1. Previous IPC Section: IPC Section 420 - 'Cheating'\n New IPC Section: IPC Section 316 - 'Cheating'\n\n2. Previous IPC Section: IPC Section 124A - 'Sedition'\n New IPC Section: IPC Section 150 - 'Sedition'\n\n3. Previous IPC Section: IPC Section 302 - 'Murder'\n New IPC Section: IPC Section 302 - 'Snatching'\n\n4. Previous IPC Section: IPC Section 307 - 'Attempt to murder'\n New IPC Section: IPC Section 307 - 'Robbery'\n\n5. Previous IPC Sections: IPC Sections 375 and 376 - 'Rape'\n New IPC Section: IPC Section 63 - 'Rape'\n\n6. Previous IPC Section: IPC Section 120B - 'Criminal conspiracy'\n New IPC Section: IPC Section 120 - 'Voluntarily causing hurt or grievous hurt on provocation'\n\n7. Previous IPC Section: IPC Section 505 - 'Statements creating'\n New IPC Section: IPC Section 194 - 'Promoting enmity between different groups on the ground of religion, race, place of birth, residence, language, etc., and doing acts prejudicial to the maintenance of harmony' or 'Promoting enmity'\n\n8. Previous IPC Section: IPC Section 499 - 'Defamation'\n New IPC Section: IPC Section 354 - 'Defamation and if you get these sections in the given legal case please respond as per the new IPC's"},
#             {"role": "user", "content": f"{truncated_text}\nIPC Sections: {ipc_sections}"}
#         ]
#     )
#     reasons = response_reasons.choices[0].message.content.strip()

#     db_handler.set_collection("ipc-classifier")
#     db_handler.store_session(session_id, {"ipc_sections": ipc_sections, "reasons": reasons})
    
#     return ipc_sections, reasons

# # Function to perform legal case research
# def legal_case_researcher(text):
#     session_id = generate_session_id()
#     truncated_text = text[:16385]

#     response = client.chat.completions.create(
#         model="gpt-3.5-turbo",
#         messages=[
#             {"role": "system", "content": "I would like you to be an experienced legal researcher. I will give you the case details and you have to give 5 previous cases along with brief details of the case which are solved by supreme court earlier of the similar type to the case details given along with the probability score for that particular case."},
#             {"role": "user", "content": truncated_text}
#         ]
#     )
#     result = response.choices[0].message.content.strip()
    
#     db_handler.set_collection("legal-case-research")
#     db_handler.store_session(session_id, {"response": result})
    
#     return result

# # Function to summarize the text
# def text_summarizer(text):
#     session_id = generate_session_id()
#     truncated_text = text[:16385]

#     response = client.chat.completions.create(
#         model="gpt-3.5-turbo",
#         messages=[
#             {"role": "system", "content": "Summarize the following text."},
#             {"role": "user", "content": truncated_text}
#         ]
#     )
#     summary = response.choices[0].message.content.strip()

#     db_handler.set_collection("text-summarizer")
#     db_handler.store_session(session_id, {"response": summary})

#     return summary

# # Function to continue a conversation
# def continue_conversation(session_id, user_input):
#     previous_session = db_handler.retrieve_session(session_id)
#     if not previous_session or "response" not in previous_session:
#         raise ValueError(f"Session {session_id} or response not found.")
    
#     previous_response = previous_session["response"]

#     response = client.chat.completions.create(
#         model="gpt-3.5-turbo",
#         messages=[
#             {"role": "system", "content": "Continue the conversation."},
#             {"role": "user", "content": previous_response},
#             {"role": "user", "content": user_input}
#         ]
#     )
#     follow_up_response = response.choices[0].message.content.strip()

#     db_handler.set_collection("conversation-continuation")
#     db_handler.store_session(session_id, {"response": follow_up_response})

#     return follow_up_response

# # Streamlit Application Interface
# st.title("Legal Document Assistant")

# # File uploader
# uploaded_file = st.file_uploader("Upload a document", type=["pdf", "docx", "txt"])

# if uploaded_file is not None:
#     # Extract and display text
#     extracted_text = extract_text_from_file(uploaded_file)
#     st.text_area("Extracted Text", extracted_text, height=300)

#     # Headnote generation button
#     if st.button("Generate Headnote"):
#         with st.spinner("Generating headnote..."):
#             headnote = headnote_generator(extracted_text)
#             st.success("Headnote generated successfully!")
#             st.text_area("Generated Headnote", headnote, height=200)

# # IPC Classifier
# if st.checkbox("Classify IPC Sections"):
#     if uploaded_file is not None:
#         with st.spinner("Classifying IPC Sections and Generating Reasons..."):
#             ipc_sections, reasons = ipc_classifier_and_reasons(extracted_text)
#             st.write(f"IPC Sections: {ipc_sections}")
#             st.write(f"Reasons: {reasons}")

# # Legal Case Research
# if st.checkbox("Research Similar Supreme Court Cases"):
#     if uploaded_file is not None:
#         with st.spinner("Researching legal cases..."):
#             research_result = legal_case_researcher(extracted_text)
#             st.write(f"Similar Supreme Court Cases: {research_result}")

# # Text Summarization
# if st.checkbox("Summarize Text"):
#     if uploaded_file is not None:
#         with st.spinner("Summarizing text..."):
#             summary = text_summarizer(extracted_text)
#             st.write(f"Summary: {summary}")

# # Session Retrieval and Conversation Continuation
# st.header("Continue Previous Conversation")
# session_id_input = st.text_input("Enter Session ID")

# if session_id_input and st.button("Continue Conversation"):
#     user_input = st.text_area("Your message", height=100)
#     if user_input:
#         with st.spinner("Continuing conversation..."):
#             follow_up_response = continue_conversation(session_id_input, user_input)
#             st.write(f"Follow-up response: {follow_up_response}")


#=====================================================================================================

# import streamlit as st
# import os
# from dotenv import load_dotenv
# import openai
# import io
# from mongodb_handler import MongoDBHandler  # Ensure your MongoDBHandler is accessible
# import uuid
# from pdfminer.high_level import extract_text as extract_pdf_text
# import docx
# from openai import OpenAI

# # Load environment variables from .env file
# load_dotenv()

# # Initialize OpenAI client
# openai_api_key = os.getenv("OPENAI_API_KEY")
# client = OpenAI(api_key=openai_api_key)

# # MongoDB handler instance without default collection
# db_handler = MongoDBHandler(uri="mongodb://localhost:27017", db_name="chat-session")

# # Function to automatically generate session ID
# def generate_session_id():
#     session_id = str(uuid.uuid4())  # Generate a unique session ID
#     return session_id

# # Function to extract text from a PDF file
# def extract_text_from_pdf(file):
#     pdf_text = extract_pdf_text(file)
#     return pdf_text

# # Function to extract text from a DOCX file
# def extract_text_from_docx(file):
#     doc = docx.Document(file)
#     return "\n".join([para.text for para in doc.paragraphs])

# # Function to extract text from TXT file
# def extract_text_from_txt(file):
#     return file.read().decode("utf-8")

# # Generalized function to extract text from any file
# def extract_text_from_file(file):
#     file_extension = file.name.split(".")[-1].lower()

#     if file_extension == "pdf":
#         return extract_text_from_pdf(file)
#     elif file_extension == "docx":
#         return extract_text_from_docx(file)
#     elif file_extension == "txt":
#         return extract_text_from_txt(file)
#     else:
#         raise ValueError("Unsupported file format")

# # Function to call OpenAI API for headnote generation
# def headnote_generator(text):
#     session_id = generate_session_id()
#     truncated_text = text[:16385]  # Truncate the text to fit input limits

#     response = client.chat.completions.create(
#         model="gpt-3.5-turbo",
#         messages=[
#             {"role": "system", "content": """I would like you to be an experienced legal professional to write headnote for the legalcase. I will give you a basic information on legal case and you will have to write the legal headnote as per Indian Penal Code (IPC) and do remeber that You just need to generate the headnote for the given case details with possible sections related to that case. 
             
# #              Example :A.P. Municipalities Act, 1965 - Sections 228 and 378 - Hyderabad Municipal Corporations Act, 1955, Sections 451, 461 and 485 - Suits filed questioning the notice issued by Municipalities or Corporations complaining of violation of Building Rules - Civil Courts should act with circumspection in entertaining the suits - No injunction should ordinarily be issued against the Municipality or the Corporation - The plaintiff should not be allowed to commence or complete the constructions alleged to be made in contravention of the Building Regulations."""},
#             {"role": "user", "content": truncated_text}
#         ]
#     )
#     result = response.choices[0].message.content.strip()
    
#     db_handler.set_collection("headnote-generation")
#     db_handler.store_session(session_id, {"response": result})
    
#     return result

# # Function to classify IPC sections and generate reasons
# def ipc_classifier_and_reasons(text):
#     session_id = generate_session_id()
#     truncated_text = text[:16385]  # Truncate the text to fit input limits

#     # Classify IPC sections
#     response_ipc = client.chat.completions.create(
#         model="gpt-3.5-turbo",
#         messages=[
#             {"role": "system", "content": "I would like you to be an experienced legal professional who gives the information about the IPC sections related to a Indian Legal Case. I will give you the details of legal case and you just give me the list of IPC sections which will be related to that case. Do remember that you just have to give only the section numbers related to that given case do not give any more or detailed information. Please note that there have been recent changes in the IPC sections related to the given case. The previous IPC sections are as follows:\n\n1. Previous IPC Section: IPC Section 420 - 'Cheating'\n New IPC Section: IPC Section 316 - 'Cheating'\n\n2. Previous IPC Section: IPC Section 124A - 'Sedition'\n New IPC Section: IPC Section 150 - 'Sedition'\n\n3. Previous IPC Section: IPC Section 302 - 'Murder'\n New IPC Section: IPC Section 302 - 'Snatching'\n\n4. Previous IPC Section: IPC Section 307 - 'Attempt to murder'\n New IPC Section: IPC Section 307 - 'Robbery'\n\n5. Previous IPC Sections: IPC Sections 375 and 376 - 'Rape'\n New IPC Section: IPC Section 63 - 'Rape'\n\n6. Previous IPC Section: IPC Section 120B - 'Criminal conspiracy'\n New IPC Section: IPC Section 120 - 'Voluntarily causing hurt or grievous hurt on provocation'\n\n7. Previous IPC Section: IPC Section 505 - 'Statements creating'\n New IPC Section: IPC Section 194 - 'Promoting enmity between different groups on the ground of religion, race, place of birth, residence, language, etc., and doing acts prejudicial to the maintenance of harmony' or 'Promoting enmity'\n\n8. Previous IPC Section: IPC Section 499 - 'Defamation'\n New IPC Section: IPC Section 354 - 'Defamation and if you get these sections in the given legal case please respond as per the new IPC's whenever you Identify these IPC's in the given Legal Case"},
#             {"role": "user", "content": truncated_text}
#         ]
#     )
#     ipc_sections = response_ipc.choices[0].message.content.strip()

#     # Generate reasons for the IPC sections
#     response_reasons = client.chat.completions.create(
#         model="gpt-3.5-turbo",
#         messages=[
#             {"role": "system", "content": "I would like you to be an experienced legal professional who gives the reasons on why the legal case will come under the particular IPC's. So I will be giving you the information of the legal case and you have to give me 5 reasons on why that particular case is related to that IPC's. Please remember that you just have to give the 5 reasons that sit. Please note that there have been recent changes in the IPC sections related to the given case. The previous IPC sections are as follows:\n\n1. Previous IPC Section: IPC Section 420 - 'Cheating'\n New IPC Section: IPC Section 316 - 'Cheating'\n\n2. Previous IPC Section: IPC Section 124A - 'Sedition'\n New IPC Section: IPC Section 150 - 'Sedition'\n\n3. Previous IPC Section: IPC Section 302 - 'Murder'\n New IPC Section: IPC Section 302 - 'Snatching'\n\n4. Previous IPC Section: IPC Section 307 - 'Attempt to murder'\n New IPC Section: IPC Section 307 - 'Robbery'\n\n5. Previous IPC Sections: IPC Sections 375 and 376 - 'Rape'\n New IPC Section: IPC Section 63 - 'Rape'\n\n6. Previous IPC Section: IPC Section 120B - 'Criminal conspiracy'\n New IPC Section: IPC Section 120 - 'Voluntarily causing hurt or grievous hurt on provocation'\n\n7. Previous IPC Section: IPC Section 505 - 'Statements creating'\n New IPC Section: IPC Section 194 - 'Promoting enmity between different groups on the ground of religion, race, place of birth, residence, language, etc., and doing acts prejudicial to the maintenance of harmony' or 'Promoting enmity'\n\n8. Previous IPC Section: IPC Section 499 - 'Defamation'\n New IPC Section: IPC Section 354 - 'Defamation and if you get these sections in the given legal case please respond as per the new IPC's"},
#             {"role": "user", "content": f"{truncated_text}\nIPC Sections: {ipc_sections}"}
#         ]
#     )
#     reasons = response_reasons.choices[0].message.content.strip()

#     db_handler.set_collection("ipc-classifier")
#     db_handler.store_session(session_id, {"ipc_sections": ipc_sections, "reasons": reasons})
    
#     return ipc_sections, reasons

# # Function to perform legal case research
# def legal_case_researcher(text):
#     session_id = generate_session_id()
#     truncated_text = text[:16385]

#     response = client.chat.completions.create(
#         model="gpt-3.5-turbo",
#         messages=[
#             {"role": "system", "content": "I would like you to be an experienced legal researcher. I will give you the case details and you have to give 5 previous cases along with brief details of the case which are solved by supreme court earlier of the similar type to the case details given along with the probability score for that particular case."},
#             {"role": "user", "content": truncated_text}
#         ]
#     )
#     result = response.choices[0].message.content.strip()
    
#     db_handler.set_collection("legal-case-research")
#     db_handler.store_session(session_id, {"response": result})
    
#     return result

# # Function to summarize the text
# def text_summarizer(text):
#     session_id = generate_session_id()
#     truncated_text = text[:16385]

#     response = client.chat.completions.create(
#         model="gpt-3.5-turbo",
#         messages=[
#             {"role": "system", "content": "Summarize the following text."},
#             {"role": "user", "content": truncated_text}
#         ]
#     )
#     summary = response.choices[0].message.content.strip()

#     db_handler.set_collection("text-summarizer")
#     db_handler.store_session(session_id, {"response": summary})

#     return summary

# # Chat interface for headnote generator
# def headnote_chat_interface(extracted_text):
#     st.header("Headnote Generator Chat")
#     if 'headnote_chat_history' not in st.session_state:
#         st.session_state.headnote_chat_history = [
#             {"role": "user", "content": extracted_text}
#         ]

#     for chat in st.session_state.headnote_chat_history:
#         if chat['role'] == 'user':
#             st.write(f"**You:** {chat['content']}")
#         else:
#             st.write(f"**Assistant:** {chat['content']}")

#     user_input = st.text_input("You:", key="headnote_user_input")
#     if user_input:
#         st.session_state.headnote_chat_history.append({'role': 'user', 'content': user_input})
#         with st.spinner("Generating response..."):
#             response = headnote_generator(user_input)
#             st.session_state.headnote_chat_history.append({'role': 'assistant', 'content': response})
#             st.experimental_rerun()

# # Chat interface for IPC classifier and reasons
# def ipc_classifier_chat_interface(extracted_text):
#     st.header("IPC Classifier and Reasons Chat")
#     if 'ipc_classifier_chat_history' not in st.session_state:
#         st.session_state.ipc_classifier_chat_history = [
#             {"role": "user", "content": extracted_text}
#         ]

#     for chat in st.session_state.ipc_classifier_chat_history:
#         if chat['role'] == 'user':
#             st.write(f"**You:** {chat['content']}")
#         else:
#             st.write(f"**Assistant:** {chat['content']}")

#     user_input = st.text_input("You:", key="ipc_classifier_user_input")
#     if user_input:
#         st.session_state.ipc_classifier_chat_history.append({'role': 'user', 'content': user_input})
#         with st.spinner("Classifying IPC Sections and Generating Reasons..."):
#             ipc_sections, reasons = ipc_classifier_and_reasons(user_input)
#             response = f"**IPC Sections:** {ipc_sections}\n\n**Reasons:** {reasons}"
#             st.session_state.ipc_classifier_chat_history.append({'role': 'assistant', 'content': response})
#             st.experimental_rerun()

# # Chat interface for legal case researcher
# def legal_case_researcher_chat_interface(extracted_text):
#     st.header("Legal Case Researcher Chat")
#     if 'legal_case_chat_history' not in st.session_state:
#         st.session_state.legal_case_chat_history = [
#             {"role": "user", "content": extracted_text}
#         ]

#     for chat in st.session_state.legal_case_chat_history:
#         if chat['role'] == 'user':
#             st.write(f"**You:** {chat['content']}")
#         else:
#             st.write(f"**Assistant:** {chat['content']}")

#     user_input = st.text_input("You:", key="legal_case_user_input")
#     if user_input:
#         st.session_state.legal_case_chat_history.append({'role': 'user', 'content': user_input})
#         with st.spinner("Researching legal cases..."):
#             response = legal_case_researcher(user_input)
#             st.session_state.legal_case_chat_history.append({'role': 'assistant', 'content': response})
#             st.experimental_rerun()

# # Chat interface for text summarizer
# def text_summarizer_chat_interface(extracted_text):
#     st.header("Text Summarizer Chat")
#     if 'summarizer_chat_history' not in st.session_state:
#         st.session_state.summarizer_chat_history = [
#             {"role": "user", "content": extracted_text}
#         ]

#     for chat in st.session_state.summarizer_chat_history:
#         if chat['role'] == 'user':
#             st.write(f"**You:** {chat['content']}")
#         else:
#             st.write(f"**Assistant:** {chat['content']}")

#     user_input = st.text_input("You:", key="summarizer_user_input")
#     if user_input:
#         st.session_state.summarizer_chat_history.append({'role': 'user', 'content': user_input})
#         with st.spinner("Summarizing text..."):
#             summary = text_summarizer(user_input)
#             st.session_state.summarizer_chat_history.append({'role': 'assistant', 'content': summary})
#             st.experimental_rerun()

# # Streamlit Application Interface
# st.title("Legal Document Assistant")

# # File uploader
# uploaded_file = st.file_uploader("Upload a document", type=["pdf", "docx", "txt"])

# if uploaded_file is not None:
#     # Extract and display text
#     extracted_text = extract_text_from_file(uploaded_file)
#     st.text_area("Extracted Text", extracted_text, height=200)

#     # Let the user select the functionality
#     functionality = st.selectbox("Select a functionality", [
#         "Headnote Generator",
#         "IPC Classifier and Reasons",
#         "Legal Case Researcher",
#         "Text Summarizer"
#     ])

#     if functionality == "Headnote Generator":
#         headnote_chat_interface(extracted_text)
#     elif functionality == "IPC Classifier and Reasons":
#         ipc_classifier_chat_interface(extracted_text)
#     elif functionality == "Legal Case Researcher":
#         legal_case_researcher_chat_interface(extracted_text)
#     elif functionality == "Text Summarizer":
#         text_summarizer_chat_interface(extracted_text)

#=================================================================================================================
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
import os
import uuid
from typing import List, Optional
from mongodb_handler import MongoDBHandler  # Ensure your MongoDBHandler is accessible
from pdfminer.high_level import extract_text as extract_pdf_text
import docx
from openai import OpenAI
import uvicorn

# Load environment variables from .env file
load_dotenv()

# Initialize OpenAI client
openai_api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=openai_api_key)

# Initialize FastAPI app
app = FastAPI()

# MongoDB handler instance without default collection
db_handler = MongoDBHandler(uri="mongodb://localhost:27017", db_name="chat-session")

# Function to automatically generate session ID
def generate_session_id():
    session_id = str(uuid.uuid4())  # Generate a unique session ID
    return session_id

# Function to extract text from a PDF file
def extract_text_from_pdf(file):
    pdf_text = extract_pdf_text(file)
    return pdf_text

# Function to extract text from a DOCX file
def extract_text_from_docx(file):
    doc = docx.Document(file)
    return "\n".join([para.text for para in doc.paragraphs])

# Function to extract text from TXT file
def extract_text_from_txt(file):
    return file.read().decode("utf-8")

# Generalized function to extract text from any file
def extract_text_from_file(file: UploadFile):
    file_extension = file.filename.split(".")[-1].lower()

    if file_extension == "pdf":
        return extract_text_from_pdf(file.file)
    elif file_extension == "docx":
        return extract_text_from_docx(file.file)
    elif file_extension == "txt":
        return extract_text_from_txt(file.file)
    else:
        raise ValueError("Unsupported file format")

# Function to call OpenAI API for headnote generation
def headnote_generator(text):
    session_id = generate_session_id()
    truncated_text = text[:16385]  # Truncate the text to fit input limits

    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": """I would like you to be an experienced legal professional to write headnote for the legalcase. I will give you a basic information on legal case and you will have to write the legal headnote as per Indian Penal Code (IPC) and do remeber that You just need to generate the headnote for the given case details with possible sections related to that case. 
                 
#              Example :A.P. Municipalities Act, 1965 - Sections 228 and 378 - Hyderabad Municipal Corporations Act, 1955, Sections 451, 461 and 485 - Suits filed questioning the notice issued by Municipalities or Corporations complaining of violation of Building Rules - Civil Courts should act with circumspection in entertaining the suits - No injunction should ordinarily be issued against the Municipality or the Corporation - The plaintiff should not be allowed to commence or complete the constructions alleged to be made in contravention of the Building Regulations."""},
            {"role": "user", "content": truncated_text}
        ]
    )
    result = response.choices[0].message.content.strip()
    
    db_handler.set_collection("headnote-generation")
    db_handler.store_session(session_id, {"response": result})
    
    return result

# Function to classify IPC sections and generate reasons
def ipc_classifier_and_reasons(text):
    session_id = generate_session_id()
    truncated_text = text[:16385]  # Truncate the text to fit input limits

    # Classify IPC sections
    response_ipc = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "I would like you to be an experienced legal professional who gives the information about the IPC sections related to a Indian Legal Case. I will give you the details of legal case and you just give me the list of IPC sections which will be related to that case. Do remember that you just have to give only the section numbers related to that given case do not give any more or detailed information. Please note that there have been recent changes in the IPC sections related to the given case. The previous IPC sections are as follows:\n\n1. Previous IPC Section: IPC Section 420 - 'Cheating'\n New IPC Section: IPC Section 316 - 'Cheating'\n\n2. Previous IPC Section: IPC Section 124A - 'Sedition'\n New IPC Section: IPC Section 150 - 'Sedition'\n\n3. Previous IPC Section: IPC Section 302 - 'Murder'\n New IPC Section: IPC Section 302 - 'Snatching'\n\n4. Previous IPC Section: IPC Section 307 - 'Attempt to murder'\n New IPC Section: IPC Section 307 - 'Robbery'\n\n5. Previous IPC Sections: IPC Sections 375 and 376 - 'Rape'\n New IPC Section: IPC Section 63 - 'Rape'\n\n6. Previous IPC Section: IPC Section 120B - 'Criminal conspiracy'\n New IPC Section: IPC Section 120 - 'Voluntarily causing hurt or grievous hurt on provocation'\n\n7. Previous IPC Section: IPC Section 505 - 'Statements creating'\n New IPC Section: IPC Section 194 - 'Promoting enmity between different groups on the ground of religion, race, place of birth, residence, language, etc., and doing acts prejudicial to the maintenance of harmony' or 'Promoting enmity'\n\n8. Previous IPC Section: IPC Section 499 - 'Defamation'\n New IPC Section: IPC Section 354 - 'Defamation' and if you get these sections in the given legal case please respond as per the new IPC's whenever you Identify these IPC's in the given Legal Case"},
            {"role": "user", "content": truncated_text}
        ]
    )
    ipc_sections = response_ipc.choices[0].message.content.strip()

    # Generate reasons for the IPC sections
    response_reasons = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "I would like you to be an experienced legal professional who gives the reasons on why the legal case will come under the particular IPC's. So I will be giving you the information of the legal case and you have to give me 5 reasons on why that particular case is related to that IPC's. Please remember that you just have to give the 5 reasons that's it. Please note that there have been recent changes in the IPC sections related to the given case..."},  # The rest of the prompt as before
            {"role": "user", "content": f"{truncated_text}\nIPC Sections: {ipc_sections}"}
        ]
    )
    reasons = response_reasons.choices[0].message.content.strip()

    db_handler.set_collection("ipc-classifier")
    db_handler.store_session(session_id, {"ipc_sections": ipc_sections, "reasons": reasons})
    
    return ipc_sections, reasons

# Function to perform legal case research
def legal_case_researcher(text):
    session_id = generate_session_id()
    truncated_text = text[:16385]

    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "I would like you to be an experienced legal researcher. I will give you the case details and you have to give 5 previous cases along with brief details of the case which are solved by supreme court earlier of the similar type to the case details given along with the probability score for that particular case."},
            {"role": "user", "content": truncated_text}
        ]
    )
    result = response.choices[0].message.content.strip()
    
    db_handler.set_collection("legal-case-research")
    db_handler.store_session(session_id, {"response": result})
    
    return result

# Function to summarize the text
def text_summarizer(text):
    session_id = generate_session_id()
    truncated_text = text[:16385]

    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "Summarize the following text."},
            {"role": "user", "content": truncated_text}
        ]
    )
    summary = response.choices[0].message.content.strip()

    db_handler.set_collection("text-summarizer")
    db_handler.store_session(session_id, {"response": summary})

    return summary

# Endpoint for file upload and text extraction
@app.post("/extract-text/")
async def extract_text_endpoint(file: UploadFile = File(...)):
    try:
        extracted_text = extract_text_from_file(file)
        return {"extracted_text": extracted_text}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Endpoint for headnote generation
@app.post("/generate-headnote/")
async def generate_headnote_endpoint(text: str = Form(...)):
    try:
        result = headnote_generator(text)
        return {"headnote": result}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Endpoint for IPC classifier and reasons
@app.post("/ipc-classifier/")
async def ipc_classifier_endpoint(text: str = Form(...)):
    try:
        ipc_sections, reasons = ipc_classifier_and_reasons(text)
        return {"ipc_sections": ipc_sections, "reasons": reasons}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Endpoint for legal case researcher
@app.post("/legal-case-research/")
async def legal_case_research_endpoint(text: str = Form(...)):
    try:
        result = legal_case_researcher(text)
        return {"research_result": result}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Endpoint for text summarization
@app.post("/summarize-text/")
async def summarize_text_endpoint(text: str = Form(...)):
    try:
        summary = text_summarizer(text)
        return {"summary": summary}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Run the app with Uvicorn
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
