# from pdfminer.high_level import extract_text  # Importing the function to extract text from a PDF file
# from openai import OpenAI  # Importing the OpenAI library to interact with OpenAI's API
# import os  # Importing the OS library to access environment variables
# from dotenv import load_dotenv  # Importing the dotenv library to load environment variables from a .env file
# import io

# # Loading environment variables from the .env file
# load_dotenv()  

# # Getting the OpenAI API key from the environment variables
# key = os.environ.get("OPENAI_API_KEY")  
# client = OpenAI(api_key=key)  # Initializing the OpenAI client with the API key

# # Function to extract text from a PDF file-like object or file path
# def extract_text_from_pdf(pdf_input):
#     try:
#         # Check if the input is a file-like object (such as one from an upload)
#         if isinstance(pdf_input, io.BytesIO):
#             pdf_input.seek(0)  # Ensure the pointer is at the beginning of the file
#             pdf_text = extract_text(pdf_input)
#         else:
#             # If it's a file path, extract text normally
#             pdf_text = extract_text(pdf_input)

#         if not pdf_text:
#             raise ValueError("No text could be extracted from the PDF.")
#     except Exception as e:
#         print(f"Error during PDF text extraction: {str(e)}")
#         raise e  # Reraise the exception for further handling
#     return pdf_text

# # Function to generate headnote based on the given PDF text
# def headnote_generator(pdf_text):
#     # Shorten the PDF text if it's too long to avoid exceeding token limits
#     max_input_tokens = 16385  
#     pdf_text = pdf_text[:max_input_tokens]  # Truncate the text to the maximum allowed token limit

#     try:
#         # Making an API call to OpenAI to generate a headnote
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo-1106",  # Model name for the OpenAI completion
#             messages=[
#                 {"role": "system", "content": """I would like you to be an experienced legal professional to write headnote for the legalcase. I will give you a basic information on legal case and you will have to write the legal headnote as per Indian Penal Code (IPC) and do remeber that You just need to generate the headnote for the given case details with possible sections related to that case. 
             
#              Example :A.P. Municipalities Act, 1965 - Sections 228 and 378 - Hyderabad Municipal Corporations Act, 1955, Sections 451, 461 and 485 - Suits filed questioning the notice issued by Municipalities or Corporations complaining of violation of Building Rules - Civil Courts should act with circumspection in entertaining the suits - No injunction should ordinarily be issued against the Municipality or the Corporation - The plaintiff should not be allowed to commence or complete the constructions alleged to be made in contravention of the Building Regulations."""},
#                 {"role": "user", "content": pdf_text},  # Sending the PDF text as input to the model
#             ],
#             temperature=0.7,  # Setting the creativity level of the response
#             n=1,  # Number of completions to generate
#             stop=None,  # No stopping criteria specified
#             timeout=30,  # Setting the API timeout to 30 seconds
#         )
#         answer = response.choices[0].message.content  # Extracting the generated headnote from the response
#     except Exception as e:
#         print(f"Error during OpenAI API call for headnote: {str(e)}")
#         raise e
#     return answer  # Returning the generated headnote

# # Function to classify IPC sections and generate reasons for them
# def ipc_classifier_and_reasons(pdf_text):
#     max_input_tokens = 16385  # Define the maximum token input limit

#     try:
#         # Step 1: Classify the IPC sections
#         pdf_text_for_classifier = pdf_text[:max_input_tokens]  # Truncate the text to the max input tokens
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",  # Model used for classification
#             messages=[
#                 {"role": "system", "content": """I would like you to be an experienced legal professional who gives the information about the IPC sections related to a Indian Legal Case. I will give you the details of legal case and you just give me the list of IPC sections which will be related to that case. Do remember that you just have to give only the section numbers related to that given case do not give any more or detailed information. Please note that there have been recent changes in the IPC sections related to the given case. The previous IPC sections are as follows:\n\n1. Previous IPC Section: IPC Section 420 - 'Cheating'\n New IPC Section: IPC Section 316 - 'Cheating'\n\n2. Previous IPC Section: IPC Section 124A - 'Sedition'\n New IPC Section: IPC Section 150 - 'Sedition'\n\n3. Previous IPC Section: IPC Section 302 - 'Murder'\n New IPC Section: IPC Section 302 - 'Snatching'\n\n4. Previous IPC Section: IPC Section 307 - 'Attempt to murder'\n New IPC Section: IPC Section 307 - 'Robbery'\n\n5. Previous IPC Sections: IPC Sections 375 and 376 - 'Rape'\n New IPC Section: IPC Section 63 - 'Rape'\n\n6. Previous IPC Section: IPC Section 120B - 'Criminal conspiracy'\n New IPC Section: IPC Section 120 - 'Voluntarily causing hurt or grievous hurt on provocation'\n\n7. Previous IPC Section: IPC Section 505 - 'Statements creating'\n New IPC Section: IPC Section 194 - 'Promoting enmity between different groups on the ground of religion, race, place of birth, residence, language, etc., and doing acts prejudicial to the maintenance of harmony' or 'Promoting enmity'\n\n8. Previous IPC Section: IPC Section 499 - 'Defamation'\n New IPC Section: IPC Section 354 - 'Defamation and if you get these sections in the given legal case please respond as per the new IPC's and also mention that these sections are changed as per the Bharatiya Nyaya Sanhita Bill 2023 August at the end whenever you Identify these IPC's in the given Legal Case"""},
#                 {"role": "user", "content": pdf_text_for_classifier},  # Passing the truncated text as input to classify IPC sections
#             ],
#             temperature=0.7,  # Set creativity level
#             n=1,  # Number of completions to generate
#             stop=None,  # No stop sequence defined
#             timeout=30,  # API call timeout
#         )
#         ipc_sections = response.choices[0].message.content.strip()  # Extract and clean the classified IPC sections
#     except Exception as e:
#         print(f"Error during OpenAI API call for IPC classification: {str(e)}")
#         raise e

#     try:
    #     # Step 2: Provide reasons for the classified IPC sections
    #     pdf_text_for_reasons = (pdf_text + "\n" + ipc_sections)[:max_input_tokens]  # Combine PDF text and IPC sections
    #     response = client.chat.completions.create(
    #         model="gpt-3.5-turbo",  # Model for generating reasons
    #         messages=[
    #             {"role": "system", "content": """I would like you to be an experienced legal professional who gives the reasons on why the legal case will come under the particular IPC's. So I will be giving you the information of the legal case and you have to give me 5 reasons on why that particular case is related to that IPC's. Please remember that you just have to give the 5 reasons that sit. Please note that there have been recent changes in the IPC sections related to the given case. The previous IPC sections are as follows:\n\n1. Previous IPC Section: IPC Section 420 - 'Cheating'\n New IPC Section: IPC Section 316 - 'Cheating'\n\n2. Previous IPC Section: IPC Section 124A - 'Sedition'\n New IPC Section: IPC Section 150 - 'Sedition'\n\n3. Previous IPC Section: IPC Section 302 - 'Murder'\n New IPC Section: IPC Section 302 - 'Snatching'\n\n4. Previous IPC Section: IPC Section 307 - 'Attempt to murder'\n New IPC Section: IPC Section 307 - 'Robbery'\n\n5. Previous IPC Sections: IPC Sections 375 and 376 - 'Rape'\n New IPC Section: IPC Section 63 - 'Rape'\n\n6. Previous IPC Section: IPC Section 120B - 'Criminal conspiracy'\n New IPC Section: IPC Section 120 - 'Voluntarily causing hurt or grievous hurt on provocation'\n\n7. Previous IPC Section: IPC Section 505 - 'Statements creating'\n New IPC Section: IPC Section 194 - 'Promoting enmity between different groups on the ground of religion, race, place of birth, residence, language, etc., and doing acts prejudicial to the maintenance of harmony' or 'Promoting enmity'\n\n8. Previous IPC Section: IPC Section 499 - 'Defamation'\n New IPC Section: IPC Section 354 - 'Defamation and if you get these sections in the given legal case please respond as per the new IPC's"""},
    #             {"role": "user", "content": pdf_text_for_reasons},  # Provide the text for reasons generation
    #         ],
    #         temperature=0.7,  # Set creativity level
    #         n=1,  # Number of completions to generate
    #         stop=None,  # No stop sequence defined
    #         timeout=30,  # API call timeout
    #     )
    #     reasons = response.choices[0].message.content.strip()  # Extract and clean the generated reasons
    # except Exception as e:
    #     print(f"Error during OpenAI API call for IPC reasons: {str(e)}")
    #     raise e

    # return ipc_sections, reasons  # Return the classified IPC sections and reasons

# # Function to generate a list of similar Supreme Court cases based on given case details
# def legal_case_researcher(pdf_text):
#     max_input_tokens = 16385
#     pdf_text = pdf_text[:max_input_tokens]  # Truncate the text to the maximum allowed token limit

#     try:
#         # Making an API call to OpenAI to generate previous legal cases and probability scores
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo-1106",  # Model for legal case research
#             messages=[
#                 {"role": "system", "content": """I would like you to be an experienced legal researcher. I will give you the case details and you have to give 5 previous cases along with brief details of the case which are solved by supreme court earlier of the similar type to the case details given along with the probability score for that particular case."""},
#                 {"role": "user", "content": pdf_text},  # Provide the legal case details as input
#             ],
#             temperature=0.7,  # Set creativity level
#             n=1,  # Number of completions to generate
#             stop=None,  # No stop sequence defined
#             timeout=30,  # API call timeout
#         )
#         answer = response.choices[0].message.content  # Extract the generated case details and scores
#     except Exception as e:
#         print(f"Error during OpenAI API call for legal case research: {str(e)}")
#         raise e

#     return answer  # Return the previous cases and probability scores


#====================================================================================================

# from pdfminer.high_level import extract_text as extract_pdf_text  # For extracting text from PDF
# from openai import OpenAI  # Importing the OpenAI library to interact with OpenAI's API
# import os  # Importing the OS library to access environment variables
# from dotenv import load_dotenv  # Importing the dotenv library to load environment variables from a .env file
# import io
# import docx  # For extracting text from Word (.docx) files

# # Loading environment variables from the .env file
# load_dotenv()  

# # Getting the OpenAI API key from the environment variables
# key = os.environ.get("OPENAI_API_KEY")  
# client = OpenAI(api_key=key)  # Initializing the OpenAI client with the API key

# # Function to extract text from a .txt file
# def extract_text_from_txt(file_path):
#     try:
#         with open(file_path, "r", encoding="utf-8") as file:
#             return file.read()
#     except Exception as e:
#         print(f"Error during text extraction from .txt file: {str(e)}")
#         raise e

# # Function to extract text from a .docx file
# def extract_text_from_docx(file_path):
#     try:
#         doc = docx.Document(file_path)
#         return "\n".join([para.text for para in doc.paragraphs])
#     except Exception as e:
#         print(f"Error during text extraction from .docx file: {str(e)}")
#         raise e

# # Function to extract text from a PDF file-like object or file path
# def extract_text_from_pdf(pdf_input):
#     try:
#         if isinstance(pdf_input, io.BytesIO):
#             pdf_input.seek(0)  # Ensure the pointer is at the beginning of the file
#             pdf_text = extract_pdf_text(pdf_input)
#         else:
#             pdf_text = extract_pdf_text(pdf_input)

#         if not pdf_text:
#             raise ValueError("No text could be extracted from the PDF.")
#     except Exception as e:
#         print(f"Error during PDF text extraction: {str(e)}")
#         raise e  # Reraise the exception for further handling
#     return pdf_text

# # Generalized function to extract text from any file type (.pdf, .docx, .txt)
# def extract_text_from_file(file_path):
#     extension = file_path.split(".")[-1].lower()

#     if extension == "pdf":
#         return extract_text_from_pdf(file_path)
#     elif extension == "txt":
#         return extract_text_from_txt(file_path)
#     elif extension == "docx":
#         return extract_text_from_docx(file_path)
#     else:
#         raise ValueError(f"Unsupported file type: {extension}")

# # Function to generate headnote based on the given PDF text
# def headnote_generator(pdf_text):
#     # Shorten the PDF text if it's too long to avoid exceeding token limits
#     max_input_tokens = 16385  
#     pdf_text = pdf_text[:max_input_tokens]  # Truncate the text to the maximum allowed token limit

#     try:
#         # Making an API call to OpenAI to generate a headnote
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo-1106",  # Model name for the OpenAI completion
#             messages=[
#                 {"role": "system", "content": """I would like you to be an experienced legal professional to write headnote for the legalcase. I will give you a basic information on legal case and you will have to write the legal headnote as per Indian Penal Code (IPC) and do remeber that You just need to generate the headnote for the given case details with possible sections related to that case. 
             
#              Example :A.P. Municipalities Act, 1965 - Sections 228 and 378 - Hyderabad Municipal Corporations Act, 1955, Sections 451, 461 and 485 - Suits filed questioning the notice issued by Municipalities or Corporations complaining of violation of Building Rules - Civil Courts should act with circumspection in entertaining the suits - No injunction should ordinarily be issued against the Municipality or the Corporation - The plaintiff should not be allowed to commence or complete the constructions alleged to be made in contravention of the Building Regulations."""},
#                 {"role": "user", "content": pdf_text},  # Sending the extracted text as input to the model
#             ],
#             temperature=0.7,  # Setting the creativity level of the response
#             n=1,  # Number of completions to generate
#             stop=None,  # No stopping criteria specified
#             timeout=30,  # Setting the API timeout to 30 seconds
#         )
#         answer = response.choices[0].message.content  # Extracting the generated headnote from the response
#     except Exception as e:
#         print(f"Error during OpenAI API call for headnote: {str(e)}")
#         raise e
#     return answer  # Returning the generated headnote

# # Function to classify IPC sections and generate reasons for them
# def ipc_classifier_and_reasons(pdf_text):
#     max_input_tokens = 16385  # Define the maximum token input limit

#     try:
#         # Step 1: Classify the IPC sections
#         pdf_text_for_classifier = pdf_text[:max_input_tokens]  # Truncate the text to the max input tokens
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",  # Model used for classification
#             messages=[
#                 {"role": "system", "content": """I would like you to be an experienced legal professional who gives the information about the IPC sections related to a Indian Legal Case. I will give you the details of legal case and you just give me the list of IPC sections which will be related to that case. Do remember that you just have to give only the section numbers related to that given case do not give any more or detailed information. Please note that there have been recent changes in the IPC sections related to the given case. The previous IPC sections are as follows:\n\n1. Previous IPC Section: IPC Section 420 - 'Cheating'\n New IPC Section: IPC Section 316 - 'Cheating'\n\n2. Previous IPC Section: IPC Section 124A - 'Sedition'\n New IPC Section: IPC Section 150 - 'Sedition'\n\n3. Previous IPC Section: IPC Section 302 - 'Murder'\n New IPC Section: IPC Section 302 - 'Snatching'\n\n4. Previous IPC Section: IPC Section 307 - 'Attempt to murder'\n New IPC Section: IPC Section 307 - 'Robbery'\n\n5. Previous IPC Sections: IPC Sections 375 and 376 - 'Rape'\n New IPC Section: IPC Section 63 - 'Rape'\n\n6. Previous IPC Section: IPC Section 120B - 'Criminal conspiracy'\n New IPC Section: IPC Section 120 - 'Voluntarily causing hurt or grievous hurt on provocation'\n\n7. Previous IPC Section: IPC Section 505 - 'Statements creating'\n New IPC Section: IPC Section 194 - 'Promoting enmity between different groups on the ground of religion, race, place of birth, residence, language, etc., and doing acts prejudicial to the maintenance of harmony' or 'Promoting enmity'\n\n8. Previous IPC Section: IPC Section 499 - 'Defamation'\n New IPC Section: IPC Section 354 - 'Defamation and if you get these sections in the given legal case please respond as per the new IPC's and also mention that these sections are changed as per the Bharatiya Nyaya Sanhita Bill 2023 August at the end whenever you Identify these IPC's in the given Legal Case"""},
#                 {"role": "user", "content": pdf_text_for_classifier},  # Passing the truncated text as input to classify IPC sections
#             ],
#             temperature=0.7,  # Set creativity level
#             n=1,  # Number of completions to generate
#             stop=None,  # No stop sequence defined
#             timeout=30,  # API call timeout
#         )
#         ipc_sections = response.choices[0].message.content.strip()  # Extract and clean the classified IPC sections
#     except Exception as e:
#         print(f"Error during OpenAI API call for IPC classification: {str(e)}")
#         raise e

#     try:
#         # Step 2: Provide reasons for the classified IPC sections
#         pdf_text_for_reasons = (pdf_text + "\n" + ipc_sections)[:max_input_tokens]  # Combine PDF text and IPC sections
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",  # Model for generating reasons
#             messages=[
#                 {"role": "system", "content": """I would like you to be an experienced legal professional who gives the reasons on why the legal case will come under the particular IPC's. So I will be giving you the information of the legal case and you have to give me 5 reasons on why that particular case is related to that IPC's. Please remember that you just have to give the 5 reasons that sit. Please note that there have been recent changes in the IPC sections related to the given case. The previous IPC sections are as follows:\n\n1. Previous IPC Section: IPC Section 420 - 'Cheating'\n New IPC Section: IPC Section 316 - 'Cheating'\n\n2. Previous IPC Section: IPC Section 124A - 'Sedition'\n New IPC Section: IPC Section 150 - 'Sedition'\n\n3. Previous IPC Section: IPC Section 302 - 'Murder'\n New IPC Section: IPC Section 302 - 'Snatching'\n\n4. Previous IPC Section: IPC Section 307 - 'Attempt to murder'\n New IPC Section: IPC Section 307 - 'Robbery'\n\n5. Previous IPC Sections: IPC Sections 375 and 376 - 'Rape'\n New IPC Section: IPC Section 63 - 'Rape'\n\n6. Previous IPC Section: IPC Section 120B - 'Criminal conspiracy'\n New IPC Section: IPC Section 120 - 'Voluntarily causing hurt or grievous hurt on provocation'\n\n7. Previous IPC Section: IPC Section 505 - 'Statements creating'\n New IPC Section: IPC Section 194 - 'Promoting enmity between different groups on the ground of religion, race, place of birth, residence, language, etc., and doing acts prejudicial to the maintenance of harmony' or 'Promoting enmity'\n\n8. Previous IPC Section: IPC Section 499 - 'Defamation'\n New IPC Section: IPC Section 354 - 'Defamation and if you get these sections in the given legal case please respond as per the new IPC's"""},
#                 {"role": "user", "content": pdf_text_for_reasons},  # Provide the text for reasons generation
#             ],
#             temperature=0.7,  # Set creativity level
#             n=1,  # Number of completions to generate
#             stop=None,  # No stop sequence defined
#             timeout=30,  # API call timeout
#         )
#         reasons = response.choices[0].message.content.strip()  # Extract and clean the generated reasons
#     except Exception as e:
#         print(f"Error during OpenAI API call for IPC reasons: {str(e)}")
#         raise e

#     return ipc_sections, reasons  # Return the classified IPC sections and reasons

# # Function to generate a list of similar Supreme Court cases based on given case details
# def legal_case_researcher(pdf_text):
#     max_input_tokens = 16385
#     pdf_text = pdf_text[:max_input_tokens]  # Truncate the text to the maximum allowed token limit

#     try:
#         # Making an API call to OpenAI to generate previous legal cases and probability scores
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo-1106",  # Model for legal case research
#             messages=[
#                 {"role": "system", "content": """I would like you to be an experienced legal researcher. I will give you the case details and you have to give 5 previous cases along with brief details of the case which are solved by supreme court earlier of the similar type to the case details given along with the probability score for that particular case."""},
#                 {"role": "user", "content": pdf_text},  # Provide the legal case details as input
#             ],
#             temperature=0.7,  # Set creativity level
#             n=1,  # Number of completions to generate
#             stop=None,  # No stop sequence defined
#             timeout=30,  # API call timeout
#         )
#         answer = response.choices[0].message.content  # Extract the generated case details and scores
#     except Exception as e:
#         print(f"Error during OpenAI API call for legal case research: {str(e)}")
#         raise e

#     return answer  # Return the previous cases and probability scores

#===================================================================================================

# from pdfminer.high_level import extract_text as extract_pdf_text  # For extracting text from PDF
# from openai import OpenAI  # Importing the OpenAI library to interact with OpenAI's API
# import os  # Importing the OS library to access environment variables
# from dotenv import load_dotenv  # Importing the dotenv library to load environment variables from a .env file
# import io
# import docx  # For extracting text from Word (.docx) files

# # Loading environment variables from the .env file
# load_dotenv()  

# # Getting the OpenAI API key from the environment variables
# key = os.environ.get("OPENAI_API_KEY")  
# client = OpenAI(api_key=key)  # Initializing the OpenAI client with the API key

# # Function to extract text from a .txt file
# def extract_text_from_txt(file_path):
#     try:
#         with open(file_path, "r", encoding="utf-8") as file:
#             return file.read()
#     except Exception as e:
#         print(f"Error during text extraction from .txt file: {str(e)}")
#         raise e

# # Function to extract text from a .docx file
# def extract_text_from_docx(file_path):
#     try:
#         doc = docx.Document(file_path)
#         return "\n".join([para.text for para in doc.paragraphs])
#     except Exception as e:
#         print(f"Error during text extraction from .docx file: {str(e)}")
#         raise e

# # Function to extract text from a PDF file-like object or file path
# def extract_text_from_pdf(pdf_input):
#     try:
#         if isinstance(pdf_input, io.BytesIO):
#             pdf_input.seek(0)  # Ensure the pointer is at the beginning of the file
#             pdf_text = extract_pdf_text(pdf_input)
#         else:
#             pdf_text = extract_pdf_text(pdf_input)

#         if not pdf_text:
#             raise ValueError("No text could be extracted from the PDF.")
#     except Exception as e:
#         print(f"Error during PDF text extraction: {str(e)}")
#         raise e  # Reraise the exception for further handling
#     return pdf_text

# # Generalized function to extract text from any file type (.pdf, .docx, .txt)
# def extract_text_from_file(file_path):
#     extension = file_path.split(".")[-1].lower()

#     if extension == "pdf":
#         return extract_text_from_pdf(file_path)
#     elif extension == "txt":
#         return extract_text_from_txt(file_path)
#     elif extension == "docx":
#         return extract_text_from_docx(file_path)
#     else:
#         raise ValueError(f"Unsupported file type: {extension}")

# # Function to generate a headnote based on the given PDF text
# def headnote_generator(pdf_text):
#     # Shorten the PDF text if it's too long to avoid exceeding token limits
#     max_input_tokens = 16385  
#     pdf_text = pdf_text[:max_input_tokens]  # Truncate the text to the maximum allowed token limit

#     try:
#         # Making an API call to OpenAI to generate a headnote
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo-1106",  # Model name for the OpenAI completion
#             messages=[
#                 {"role": "system", "content": """I would like you to be an experienced legal professional to write a headnote for the legal case. I will give you basic information on a legal case, and you will have to write the legal headnote as per the Indian Penal Code (IPC)."""},
#                 {"role": "user", "content": pdf_text},  # Sending the extracted text as input to the model
#             ],
#             temperature=0.7,  # Setting the creativity level of the response
#             n=1,  # Number of completions to generate
#             stop=None,  # No stopping criteria specified
#             timeout=30,  # Setting the API timeout to 30 seconds
#         )
#         answer = response.choices[0].message.content  # Extracting the generated headnote from the response
#     except Exception as e:
#         print(f"Error during OpenAI API call for headnote: {str(e)}")
#         raise e
#     return answer  # Returning the generated headnote

# # Function to classify IPC sections and generate reasons for them
# def ipc_classifier_and_reasons(pdf_text):
#     max_input_tokens = 16385  # Define the maximum token input limit

#     try:
#         # Step 1: Classify the IPC sections
#         pdf_text_for_classifier = pdf_text[:max_input_tokens]  # Truncate the text to the max input tokens
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",  # Model used for classification
#             messages=[
#                 {"role": "system", "content": """I would like you to be an experienced legal professional who provides the IPC sections related to an Indian Legal Case."""},
#                 {"role": "user", "content": pdf_text_for_classifier},  # Passing the truncated text as input to classify IPC sections
#             ],
#             temperature=0.7,  # Set creativity level
#             n=1,  # Number of completions to generate
#             stop=None,  # No stop sequence defined
#             timeout=30,  # API call timeout
#         )
#         ipc_sections = response.choices[0].message.content.strip()  # Extract and clean the classified IPC sections
#     except Exception as e:
#         print(f"Error during OpenAI API call for IPC classification: {str(e)}")
#         raise e

#     try:
#         # Step 2: Provide reasons for the classified IPC sections
#         pdf_text_for_reasons = (pdf_text + "\n" + ipc_sections)[:max_input_tokens]  # Combine PDF text and IPC sections
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",  # Model for generating reasons
#             messages=[
#                 {"role": "system", "content": """I would like you to be an experienced legal professional who provides reasons for why the legal case is related to specific IPC sections."""},
#                 {"role": "user", "content": pdf_text_for_reasons},  # Provide the text for reasons generation
#             ],
#             temperature=0.7,  # Set creativity level
#             n=1,  # Number of completions to generate
#             stop=None,  # No stop sequence defined
#             timeout=30,  # API call timeout
#         )
#         reasons = response.choices[0].message.content.strip()  # Extract and clean the generated reasons
#     except Exception as e:
#         print(f"Error during OpenAI API call for IPC reasons: {str(e)}")
#         raise e

#     return ipc_sections, reasons  # Return the classified IPC sections and reasons

# # Function to generate a list of similar Supreme Court cases based on given case details
# def legal_case_researcher(pdf_text):
#     max_input_tokens = 16385
#     pdf_text = pdf_text[:max_input_tokens]  # Truncate the text to the maximum allowed token limit

#     try:
#         # Making an API call to OpenAI to generate previous legal cases and probability scores
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo-1106",  # Model for legal case research
#             messages=[
#                 {"role": "system", "content": """I would like you to be an experienced legal researcher. I will give you the case details, and you have to provide 5 previous Supreme Court cases along with brief details and probability scores."""},
#                 {"role": "user", "content": pdf_text},  # Provide the legal case details as input
#             ],
#             temperature=0.7,  # Set creativity level
#             n=1,  # Number of completions to generate
#             stop=None,  # No stop sequence defined
#             timeout=30,  # API call timeout
#         )
#         answer = response.choices[0].message.content  # Extract the generated case details and scores
#     except Exception as e:
#         print(f"Error during OpenAI API call for legal case research: {str(e)}")
#         raise e

#     return answer  # Return the previous cases and probability scores

# # Function to summarize text from a file
# def text_summarizer(file_path):
#     # Extract the text from the file using the generalized extraction function
#     try:
#         extracted_text = extract_text_from_file(file_path)
        
#         # Shorten the extracted text if it's too long to avoid exceeding token limits
#         max_input_tokens = 16385
#         extracted_text = extracted_text[:max_input_tokens]
        
#         # Making an API call to OpenAI to summarize the document
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",  # Model used for summarization
#             messages=[
#                 {"role": "system", "content": """You are an expert document summarizer. I will provide you with the content of a document, and you will summarize it in a concise and coherent manner. The summary should highlight the key points and main ideas of the document without losing any essential information."""},
#                 {"role": "user", "content": extracted_text},  # Sending the extracted text to be summarized
#             ],
#             temperature=0.7,  # Set creativity level
#             n=1,  # Number of summaries to generate
#             stop=None,  # No stop sequence defined
#             timeout=30,  # API call timeout
#         )
        
#         # Extract and return the generated summary
#         summary = response.choices[0].message.content.strip()
        
#     except Exception as e:
#         print(f"Error during OpenAI API call for summarization: {str(e)}")
#         raise e
    
#     return summary  # Returning the summarized text

#=======================================================================================================

# from pdfminer.high_level import extract_text as extract_pdf_text  # For extracting text from PDF
# from openai import OpenAI  # Importing the OpenAI library to interact with OpenAI's API
# import os  # Importing the OS library to access environment variables
# from dotenv import load_dotenv  # Importing the dotenv library to load environment variables from a .env file
# import io
# import docx  # For extracting text from Word (.docx) files
# from fastapi import FastAPI, UploadFile, File, HTTPException, Form

# # Loading environment variables from the .env file
# load_dotenv()  

# # Getting the OpenAI API key from the environment variables
# key = os.environ.get("OPENAI_API_KEY")  
# client = OpenAI(api_key=key)  # Initializing the OpenAI client with the API key

# # In-memory dictionary to store session-based context
# conversations = {}

# app = FastAPI()

# # Function to extract text from a .txt file
# def extract_text_from_txt(file_path):
#     try:
#         with open(file_path, "r", encoding="utf-8") as file:
#             return file.read()
#     except Exception as e:
#         print(f"Error during text extraction from .txt file: {str(e)}")
#         raise e

# # Function to extract text from a .docx file
# def extract_text_from_docx(file_path):
#     try:
#         doc = docx.Document(file_path)
#         return "\n".join([para.text for para in doc.paragraphs])
#     except Exception as e:
#         print(f"Error during text extraction from .docx file: {str(e)}")
#         raise e

# # Function to extract text from a PDF file-like object or file path
# def extract_text_from_pdf(pdf_input):
#     try:
#         if isinstance(pdf_input, io.BytesIO):
#             pdf_input.seek(0)  # Ensure the pointer is at the beginning of the file
#             pdf_text = extract_pdf_text(pdf_input)
#         else:
#             pdf_text = extract_pdf_text(pdf_input)

#         if not pdf_text:
#             raise ValueError("No text could be extracted from the PDF.")
#     except Exception as e:
#         print(f"Error during PDF text extraction: {str(e)}")
#         raise e  # Reraise the exception for further handling
#     return pdf_text

# # Generalized function to extract text from any file type (.pdf, .docx, .txt)
# def extract_text_from_file(file_path):
#     extension = file_path.split(".")[-1].lower()

#     if extension == "pdf":
#         return extract_text_from_pdf(file_path)
#     elif extension == "txt":
#         return extract_text_from_txt(file_path)
#     elif extension == "docx":
#         return extract_text_from_docx(file_path)
#     else:
#         raise ValueError(f"Unsupported file type: {extension}")

# # Function to generate a headnote based on the given PDF text
# def headnote_generator(pdf_text):
#     max_input_tokens = 16385  
#     pdf_text = pdf_text[:max_input_tokens]  # Truncate the text to the maximum allowed token limit

#     try:
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo-1106",  # Model name for the OpenAI completion
#             messages=[
#                 {"role": "system", "content": """I would like you to be an experienced legal professional to write a headnote for the legal case. I will give you basic information on a legal case, and you will have to write the legal headnote as per the Indian Penal Code (IPC)."""},
#                 {"role": "user", "content": pdf_text},  # Sending the extracted text as input to the model
#             ],
#             temperature=0.7,
#             n=1,
#             stop=None,
#             timeout=30,
#         )
#         answer = response.choices[0].message.content
#     except Exception as e:
#         print(f"Error during OpenAI API call for headnote: {str(e)}")
#         raise e
#     return answer

# # Function to classify IPC sections and generate reasons for them
# def ipc_classifier_and_reasons(pdf_text):
#     max_input_tokens = 16385  

#     try:
#         pdf_text_for_classifier = pdf_text[:max_input_tokens]
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system", "content": """I would like you to be an experienced legal professional who provides the IPC sections related to an Indian Legal Case."""},
#                 {"role": "user", "content": pdf_text_for_classifier},
#             ],
#             temperature=0.7,
#             n=1,
#             stop=None,
#             timeout=30,
#         )
#         ipc_sections = response.choices[0].message.content.strip()
#     except Exception as e:
#         print(f"Error during OpenAI API call for IPC classification: {str(e)}")
#         raise e

#     try:
#         pdf_text_for_reasons = (pdf_text + "\n" + ipc_sections)[:max_input_tokens]
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system", "content": """I would like you to be an experienced legal professional who provides reasons for why the legal case is related to specific IPC sections."""},
#                 {"role": "user", "content": pdf_text_for_reasons},
#             ],
#             temperature=0.7,
#             n=1,
#             stop=None,
#             timeout=30,
#         )
#         reasons = response.choices[0].message.content.strip()
#     except Exception as e:
#         print(f"Error during OpenAI API call for IPC reasons: {str(e)}")
#         raise e

#     return ipc_sections, reasons

# # Function to generate a list of similar Supreme Court cases based on given case details
# def legal_case_researcher(pdf_text):
#     max_input_tokens = 16385
#     pdf_text = pdf_text[:max_input_tokens]

#     try:
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo-1106",
#             messages=[
#                 {"role": "system", "content": """I would like you to be an experienced legal researcher. I will give you the case details, and you have to provide 5 previous Supreme Court cases along with brief details and probability scores."""},
#                 {"role": "user", "content": pdf_text},
#             ],
#             temperature=0.7,
#             n=1,
#             stop=None,
#             timeout=30,
#         )
#         answer = response.choices[0].message.content
#     except Exception as e:
#         print(f"Error during OpenAI API call for legal case research: {str(e)}")
#         raise e

#     return answer

# # Function to summarize text from a file
# def text_summarizer(file_path):
#     try:
#         extracted_text = extract_text_from_file(file_path)
#         max_input_tokens = 16385
#         extracted_text = extracted_text[:max_input_tokens]

#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system", "content": """You are an expert document summarizer. I will provide you with the content of a document, and you will summarize it in a concise and coherent manner. The summary should highlight the key points and main ideas of the document without losing any essential information."""},
#                 {"role": "user", "content": extracted_text},
#             ],
#             temperature=0.7,
#             n=1,
#             stop=None,
#             timeout=30,
#         )
#         summary = response.choices[0].message.content.strip()

#     except Exception as e:
#         print(f"Error during OpenAI API call for summarization: {str(e)}")
#         raise e
    
#     return summary

# # Example usage of the summarizer
# @app.post("/summarize_document/")
# async def summarize_document(file: UploadFile = File(...), session_id: str = Form(...)):
#     print(f"Received file: {file.filename}")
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
#         raise HTTPException(status_code=500, detail="Error summarizing the document.")

#     return {"summary": summary, "session_id": session_id}

# # Endpoint for continuing the conversation
# @app.post("/continue_conversation/")
# async def continue_conversation(user_input: str = Form(...), session_id: str = Form(...)):
#     try:
#         if session_id not in conversations:
#             raise HTTPException(status_code=400, detail="Session not found.")
        
#         previous_response = conversations[session_id]["response"]
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system", "content": """You are an expert assistant. Continue helping the user based on the previous response."""},
#                 {"role": "user", "content": previous_response},
#                 {"role": "user", "content": user_input}
#             ],
#             temperature=0.7,
#             n=1,
#             stop=None,
#             timeout=30,
#         )
#         follow_up_response = response.choices[0].message.content
#         conversations[session_id]["response"] = follow_up_response

#     except Exception as e:
#         raise HTTPException(status_code=500, detail="Error in continuing the conversation.")

#     return {"response": follow_up_response, "session_id": session_id}


#==================================================================================================

# from pdfminer.high_level import extract_text as extract_pdf_text  # For extracting text from PDF
# from openai import OpenAI  # Importing the OpenAI library to interact with OpenAI's API
# import os  # Importing the OS library to access environment variables
# from dotenv import load_dotenv  # Importing the dotenv library to load environment variables from a .env file
# import io
# import docx  # For extracting text from Word (.docx) files
# from mongodb_handler import MongoDBHandler  # MongoDB handler for session storage

# # Load environment variables from .env file
# load_dotenv()

# # Getting the OpenAI API key from the environment variables
# key = os.environ.get("OPENAI_API_KEY")
# client = OpenAI(api_key=key)  # Initialize the OpenAI client with the API key

# # MongoDB handler instance for storing and retrieving session data
# db_handler = MongoDBHandler(uri="mongodb://localhost:27017", db_name="chat-session", collection_name="session_id")

# # Function to extract text from a .txt file
# def extract_text_from_txt(file_path):
#     try:
#         with open(file_path, "r", encoding="utf-8") as file:
#             return file.read()
#     except Exception as e:
#         print(f"Error during text extraction from .txt file: {str(e)}")
#         raise e

# # Function to extract text from a .docx file
# def extract_text_from_docx(file_path):
#     try:
#         doc = docx.Document(file_path)
#         return "\n".join([para.text for para in doc.paragraphs])
#     except Exception as e:
#         print(f"Error during text extraction from .docx file: {str(e)}")
#         raise e

# # Function to extract text from a PDF file-like object or file path
# def extract_text_from_pdf(pdf_input):
#     try:
#         if isinstance(pdf_input, io.BytesIO):
#             pdf_input.seek(0)  # Ensure the pointer is at the beginning of the file
#             pdf_text = extract_pdf_text(pdf_input)
#         else:
#             pdf_text = extract_pdf_text(pdf_input)

#         if not pdf_text:
#             raise ValueError("No text could be extracted from the PDF.")
#     except Exception as e:
#         print(f"Error during PDF text extraction: {str(e)}")
#         raise e
#     return pdf_text

# # Generalized function to extract text from any file type (.pdf, .docx, .txt)
# def extract_text_from_file(file_path):
#     extension = file_path.split(".")[-1].lower()

#     if extension == "pdf":
#         return extract_text_from_pdf(file_path)
#     elif extension == "txt":
#         return extract_text_from_txt(file_path)
#     elif extension == "docx":
#         return extract_text_from_docx(file_path)
#     else:
#         raise ValueError(f"Unsupported file type: {extension}")

# # Function to generate a headnote based on the given PDF text
# def headnote_generator(pdf_text):
#     max_input_tokens = 16385  
#     pdf_text = pdf_text[:max_input_tokens]  # Truncate the text to the maximum allowed token limit

#     try:
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo-1106",
#             messages=[
#                 {"role": "system", "content": """I would like you to be an experienced legal professional to write a headnote for the legal case. I will give you basic information on a legal case, and you will have to write the legal headnote as per the Indian Penal Code (IPC)."""},
#                 {"role": "user", "content": pdf_text},
#             ],
#             temperature=0.7,
#             n=1,
#             stop=None,
#             timeout=30,
#         )
#         answer = response.choices[0].message.content
#     except Exception as e:
#         print(f"Error during OpenAI API call for headnote: {str(e)}")
#         raise e
#     return answer

# # Function to classify IPC sections and generate reasons for them
# def ipc_classifier_and_reasons(pdf_text):
#     max_input_tokens = 16385  

#     try:
#         pdf_text_for_classifier = pdf_text[:max_input_tokens]
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system", "content": """I would like you to be an experienced legal professional who provides the IPC sections related to an Indian Legal Case."""},
#                 {"role": "user", "content": pdf_text_for_classifier},
#             ],
#             temperature=0.7,
#             n=1,
#             stop=None,
#             timeout=30,
#         )
#         ipc_sections = response.choices[0].message.content.strip()
#     except Exception as e:
#         print(f"Error during OpenAI API call for IPC classification: {str(e)}")
#         raise e

#     try:
#         pdf_text_for_reasons = (pdf_text + "\n" + ipc_sections)[:max_input_tokens]
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system", "content": """I would like you to be an experienced legal professional who provides reasons for why the legal case is related to specific IPC sections."""},
#                 {"role": "user", "content": pdf_text_for_reasons},
#             ],
#             temperature=0.7,
#             n=1,
#             stop=None,
#             timeout=30,
#         )
#         reasons = response.choices[0].message.content.strip()
#     except Exception as e:
#         print(f"Error during OpenAI API call for IPC reasons: {str(e)}")
#         raise e

#     return ipc_sections, reasons

# # Function to generate a list of similar Supreme Court cases based on given case details
# def legal_case_researcher(pdf_text):
#     max_input_tokens = 16385
#     pdf_text = pdf_text[:max_input_tokens]

#     try:
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo-1106",
#             messages=[
#                 {"role": "system", "content": """I would like you to be an experienced legal researcher. I will give you the case details, and you have to provide 5 previous Supreme Court cases along with brief details and probability scores."""},
#                 {"role": "user", "content": pdf_text},
#             ],
#             temperature=0.7,
#             n=1,
#             stop=None,
#             timeout=30,
#         )
#         answer = response.choices[0].message.content
#     except Exception as e:
#         print(f"Error during OpenAI API call for legal case research: {str(e)}")
#         raise e

#     return answer

# # Function to summarize text from a file
# def text_summarizer(file_path):
#     try:
#         extracted_text = extract_text_from_file(file_path)
#         max_input_tokens = 16385
#         extracted_text = extracted_text[:max_input_tokens]

#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system", "content": """You are an expert document summarizer. I will provide you with the content of a document, and you will summarize it in a concise and coherent manner. The summary should highlight the key points and main ideas of the document without losing any essential information."""},
#                 {"role": "user", "content": extracted_text},
#             ],
#             temperature=0.7,
#             n=1,
#             stop=None,
#             timeout=30,
#         )
#         summary = response.choices[0].message.content.strip()

#     except Exception as e:
#         print(f"Error during OpenAI API call for summarization: {str(e)}")
#         raise e
    
#     return summary

# # Function to continue the conversation based on previous session
# def continue_conversation(session_id, user_input):
#     try:
#         # Retrieve the session data from MongoDB
#         previous_session = db_handler.retrieve_session(session_id)
#         if not previous_session or "response" not in previous_session:
#             raise ValueError("Session or response not found.")
        
#         previous_response = previous_session["response"]
#         response = client.chat.completions.create(
#             model="gpt-3.5-turbo",
#             messages=[
#                 {"role": "system", "content": """You are an expert assistant. Continue helping the user based on the previous response."""},
#                 {"role": "user", "content": previous_response},
#                 {"role": "user", "content": user_input}
#             ],
#             temperature=0.7,
#             n=1,
#             stop=None,
#             timeout=30,
#         )
#         follow_up_response = response.choices[0].message.content

#         # Update session with the latest response
#         db_handler.store_session(session_id, {"response": follow_up_response})

#     except Exception as e:
#         raise ValueError(f"Error in continuing the conversation: {str(e)}")

#     return follow_up_response

#===================================================================================================

from pdfminer.high_level import extract_text as extract_pdf_text  # For extracting text from PDF
from openai import OpenAI  # Importing the OpenAI library to interact with OpenAI's API
import os  # Importing the OS library to access environment variables
from dotenv import load_dotenv  # Importing the dotenv library to load environment variables from a .env file
import io
import docx  # For extracting text from Word (.docx) files
from mongodb_handler import MongoDBHandler  # MongoDB handler for session storage
import uuid

# Load environment variables from .env file
load_dotenv()

# Getting the OpenAI API key from the environment variables
key = os.environ.get("OPENAI_API_KEY")
client = OpenAI(api_key=key)  # Initialize the OpenAI client with the API key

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

# Function to generate a headnote based on the given PDF text
def headnote_generator(pdf_text):
    session_id = generate_session_id()  # Generate a session ID
    max_input_tokens = 16385  
    print(f"Truncating PDF text to {max_input_tokens} tokens for headnote generation.")
    pdf_text = pdf_text[:max_input_tokens]  # Truncate the text to the maximum allowed token limit

    try:
        print("Calling OpenAI API for headnote generation.")
        response = client.chat.completions.create(
            model="gpt-3.5-turbo-1106",
            messages=[
                {"role": "system", "content": """I would like you to be an experienced legal professional to write a headnote for the legal case."""},
                {"role": "user", "content": pdf_text},
            ],
            temperature=0.7,
            n=1,
            stop=None,
            timeout=30,
        )
        answer = response.choices[0].message.content
        print(f"Received headnote response from OpenAI: {answer}")

        # Direct call to MongoDBHandler to store session
        db_handler.set_collection("headnote-generation")
        db_handler.store_session(session_id, {"response": answer})
    except Exception as e:
        print(f"Error during OpenAI API call for headnote: {str(e)}")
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

