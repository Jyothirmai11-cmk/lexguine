import os
import boto3
from dotenv import load_dotenv
from PyPDF2 import PdfReader
from docx import Document  # Import for handling .docx files
from difflib import unified_diff
from pymongo import MongoClient
import json
from botocore.config import Config


# Load environment variables from the .env file
load_dotenv(encoding='utf-8')

aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
aws_region = os.getenv("AWS_REGION")


# Example: Bedrock client (for LLMs, like OpenAI equivalent)
client = boto3.client(
    service_name="bedrock-runtime",
    region_name=aws_region,
    aws_access_key_id=aws_access_key,
    aws_secret_access_key=aws_secret_key,
    config=Config(read_timeout=120)
)

# Initialize MongoDB client
mongo_client = MongoClient("mongodb://iicladmin:iiclindia%40123@18.212.60.183:27017/?authSource=admin")  # Update with your MongoDB URI
db = mongo_client["chat-session"]  # Database: chat-session

# Function to store a response in the appropriate collection
def store_response(collection_name, data):
    collection = db[collection_name]
    collection.insert_one(data)

# Function to extract text from a PDF file
def extract_text_from_pdf(file_path):
    with open(file_path, 'rb') as f:
        pdf = PdfReader(f)
        text = ""
        for page_num in range(len(pdf.pages)):
            page = pdf.pages[page_num]
            text += page.extract_text()
    return text

# Function to extract text from a .docx file
def extract_text_from_docx(file_path):
    doc = Document(file_path)
    text = []
    for para in doc.paragraphs:
        text.append(para.text)
    return '\n'.join(text)

# Function to read text from a .txt, .pdf, or .docx file
def extract_text_from_file(file_path):
    ext = os.path.splitext(file_path)[-1].lower()
    if ext == '.pdf':
        return extract_text_from_pdf(file_path)
    elif ext == '.txt':
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    elif ext == '.docx':  # New handling for .docx files
        return extract_text_from_docx(file_path)
    else:
        raise ValueError("Unsupported file type. Only .txt, .pdf, .docx supported.")

def generate_lease_contract(party_a, party_b, jurisdiction):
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
        # Add more jurisdictions as needed
    }
    
    # Define all standard clauses for corporate lease agreements
    standard_clauses = """
1. Definitions and Interpretation:
   This section provides definitions for terms used throughout the Agreement and rules for interpreting the provisions.

2. Grant of Lease:
   The Landlord hereby leases the premises to the Tenant, and the Tenant accepts the lease, subject to the terms and conditions of this Agreement.

3. Term of Lease:
   Specifies the duration of the lease, including the commencement and expiration dates.

4. Rent:
   Details the rent amount, payment schedule, methods of payment, and any provisions for rent escalation.

5. Security Deposit:
   Outlines the amount of the security deposit, the conditions under which it may be retained or returned, and any interest obligations.

6. Use of Premises:
   Specifies the permitted use of the premises and any restrictions on usage.

7. Maintenance and Repairs:
   Details the responsibilities of both parties regarding the maintenance and repair of the premises.

8. Utilities and Services:
   Specifies which utilities and services the Tenant is responsible for and any obligations of the Landlord.

9. Compliance with Laws:
   The Tenant shall comply with all applicable laws, regulations, and ordinances related to its use of the premises.

10. Insurance:
    The Tenant shall, at its own expense, obtain and maintain comprehensive insurance policies covering public liability, property damage, and any other insurance required by law or deemed necessary.

11. Indemnification:
    The Tenant agrees to indemnify and hold harmless the Landlord from any claims, damages, or liabilities arising out of the Tenant's use of the premises.

12. Alterations and Improvements:
    The Tenant shall not make any alterations or improvements to the premises without the prior written consent of the Landlord.

13. Assignment and Subletting:
    The Tenant shall not assign this Agreement or sublet the premises, in whole or in part, without the prior written consent of the Landlord.

14. Default and Remedies:
    Detailed provisions outlining events of default, notice requirements, and remedies available to the Landlord, including the right to terminate the Agreement and repossess the premises.

15. Force Majeure:
    Neither party shall be liable for any failure to perform its obligations due to causes beyond its reasonable control, including natural disasters, acts of terrorism, or government actions.

16. Confidentiality:
    Both parties agree to keep the terms of this Agreement and any proprietary information confidential, except as required by law.

17. Dispute Resolution:
    Any disputes arising out of or in connection with this Agreement shall be resolved through {dispute_resolution} as per the rules of the specified arbitration body in the jurisdiction.

18. Notices:
    All notices under this Agreement shall be in writing and delivered to the addresses specified herein.

19. Entire Agreement:
    This Agreement constitutes the entire agreement between the parties and supersedes all prior understandings.

20. Severability:
    If any provision of this Agreement is found to be unenforceable, the remainder shall continue in full force and effect.

21. Execution:
    This Agreement may be executed in counterparts, each of which shall be deemed an original.

22. Governing Law:
    {governing_law}

23. Stamp Duty and Registration:
    {stamp_duty_note}

24. Special Conditions:
    Any additional terms and conditions mutually agreed upon by the parties.
"""
    
    # Standardize the jurisdiction input to lowercase
    jurisdiction_key = jurisdiction.lower()
    
    # Check if the jurisdiction is supported
    if jurisdiction_key not in jurisdiction_details:
        print(f"Jurisdiction '{jurisdiction}' is not supported.")
        return
    
    # Get jurisdiction-specific details
    jd = jurisdiction_details[jurisdiction_key]
    
    # Collect required information from the user
    print("\nPlease provide the following details for the Corporate Lease Agreement.\n")
    
    # Dates
    agreement_date = input("Agreement Date (e.g., 1st January 2024): ")
    commencement_date = input("Lease Commencement Date: ")
    lease_ending_date = input("Lease Ending Date: ")
    notice_periods = input("Notice Period for Breaches (in days): ")
    termination_notice_period = input("Termination Notice Period (in days): ")
    landlord_signature_date = input("Landlord's Signature Date: ")
    tenant_signature_date = input("Tenant's Signature Date: ")
    witness_signature_date = input("Witness's Signature Date: ")
    
    # Personal Information
    print("\n--- Landlord Information ---")
    landlord_name = input("Landlord's Full Legal Name: ")
    landlord_address = input("Landlord's Address: ")
    landlord_contact = input("Landlord's Contact Number: ")
    landlord_email = input("Landlord's Email Address: ")
    landlord_id = input(f"Landlord's {jd['id_type']}: ")
    
    print("\n--- Tenant Information ---")
    tenant_company_name = input("Tenant Company's Full Legal Name: ")
    tenant_registered_address = input("Tenant Company's Registered Address: ")
    tenant_contact_person = input("Tenant Company's Contact Person: ")
    tenant_contact_number = input("Tenant Company's Contact Number: ")
    tenant_email = input("Tenant Company's Email Address: ")
    tenant_id = input(f"Tenant Company's {jd['id_type']}: ")
    
    # Property Details
    print("\n--- Property Details ---")
    property_address = input("Full Property Address: ")
    property_location = input("Specific Location Details: ")
    structure_type = input("Structure Type (e.g., office space, warehouse): ")
    area_size = input("Area Size (e.g., 5,000 square feet): ")
    facilities = input("Facilities Included: ")
    permitted_use = input("Permitted Use of the Premises: ")
    
    # Financial Details
    print("\n--- Financial Details ---")
    total_annual_rent = input(f"Total Annual Rent Amount (in {jd['currency']}): ")
    installment_amounts = input(f"Installment Amounts (in {jd['currency']}): ")
    payment_frequency = input("Payment Frequency (e.g., quarterly): ")
    payment_method = input("Payment Method (e.g., bank transfer): ")
    security_deposit_amount = input(f"Security Deposit Amount (in {jd['currency']}): ")
    security_deposit_conditions = input("Conditions Under Which the Security Deposit May Be Forfeited: ")
    late_fee_penalties = input(f"Late Fee Penalties (in {jd['currency']}): ")
    tax_details = input("Details of Any Applicable Taxes (e.g., GST/VAT): ")
    
    # Terms and Conditions
    print("\n--- Terms and Conditions ---")
    lease_duration = input("Lease Duration (e.g., 3 years): ")
    renewal_options = input("Renewal Options (e.g., option to renew for another term): ")
    maintenance_responsibilities = input("Maintenance Responsibilities: ")
    utilities_responsibilities = input("Utilities Responsibilities: ")
    sublease_terms = input("Subleasing Terms (e.g., allowed with landlord's consent): ")
    alterations_policy = input("Policy on Alterations and Improvements: ")
    insurance_requirements = input("Insurance Requirements for Tenant: ")
    compliance_requirements = input("Compliance Requirements with Local Laws and Regulations: ")
    environmental_conditions = input("Any Environmental Conditions or Requirements: ")
    confidentiality_terms = input("Confidentiality Terms: ")
    dispute_resolution = input("Dispute Resolution Mechanism (e.g., arbitration, mediation): ")
    
    # Format the standard clauses with jurisdiction-specific and user-provided details
    formatted_clauses = standard_clauses.format(
        governing_law=jd['governing_law'],
        stamp_duty_note=jd['stamp_duty_note'],
        dispute_resolution=dispute_resolution
    )
    
    # Build the prompt for the assistant
    prompt = f"""
Draft a comprehensive Corporate Lease Agreement between {party_a} (Landlord) and {party_b} (Tenant) under the jurisdiction of {jurisdiction.title()}.
The agreement should be very detailed and include all clauses as per the specified jurisdiction. Do not miss anything.

**Agreement Date:** {agreement_date}

**Parties:**
- **Landlord:**
  - Name: {landlord_name}
  - Address: {landlord_address}
  - Contact Number: {landlord_contact}
  - Email: {landlord_email}
  - {jd['id_type']}: {landlord_id}
- **Tenant:**
  - Company Name: {tenant_company_name}
  - Registered Address: {tenant_registered_address}
  - Contact Person: {tenant_contact_person}
  - Contact Number: {tenant_contact_number}
  - Email: {tenant_email}
  - {jd['id_type']}: {tenant_id}

**Premises:**
- Property Address: {property_address}
- Location Details: {property_location}
- Structure Type: {structure_type}
- Area Size: {area_size}
- Facilities Included: {facilities}
- Permitted Use: {permitted_use}

**Lease Term:**
- Lease Duration: {lease_duration}
- Commencement Date: {commencement_date}
- Lease Ending Date: {lease_ending_date}
- Renewal Options: {renewal_options}

**Financial Terms:**
- Total Annual Rent: {jd['currency']} {total_annual_rent}
- Installment Amounts: {jd['currency']} {installment_amounts}
- Payment Frequency: {payment_frequency}
- Payment Method: {payment_method}
- Security Deposit Amount: {jd['currency']} {security_deposit_amount}
- Security Deposit Conditions: {security_deposit_conditions}
- Late Fee Penalties: {jd['currency']} {late_fee_penalties}
- Taxes: {tax_details}

**Responsibilities and Obligations:**
- Maintenance Responsibilities: {maintenance_responsibilities}
- Utilities Responsibilities: {utilities_responsibilities}
- Subleasing Terms: {sublease_terms}
- Alterations and Improvements: {alterations_policy}
- Insurance Requirements: {insurance_requirements}
- Compliance Requirements: {compliance_requirements}
- Environmental Conditions: {environmental_conditions}
- Confidentiality Terms: {confidentiality_terms}
- Notice Period for Breaches: {notice_periods} days
- Termination Notice Period: {termination_notice_period} days

**Standard Clauses:**
{formatted_clauses}

**Signatures:**
- Landlord Signature Date: {landlord_signature_date}
- Tenant Signature Date: {tenant_signature_date}
- Witness Signature Date: {witness_signature_date}

Ensure that the agreement includes all standard clauses for corporate lease agreements, adjusted for the specified jurisdiction, and is drafted in clear, formal legal language.
"""
    
    # # Generate the lease agreement using the assistant
    # import openai

    # # Make sure to set your OpenAI API key
    # openai.api_key = 'YOUR_OPENAI_API_KEY'
    
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a highly skilled legal assistant specializing in drafting comprehensive corporate lease agreements. Provide the full lease agreement based on the details provided, ensuring all clauses are included and compliant with the specified jurisdiction."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=4096,
        temperature=0.5
    )

    lease_agreement = response.choices[0].message.content.strip()
    print("\n--- Generated Corporate Lease Agreement ---\n")
    print(lease_agreement)
    
    # Store the response in the "review_contract" collection
    store_response("generate_lease_contract", {"prompt": prompt, "response": lease_agreement})
    
    # Create a subfolder for 'lease_contract'
    document_directory = os.path.join("generated_documents", "lease_contract")
    os.makedirs(document_directory, exist_ok=True)  # Ensure the directory exists

    # Create a Word document for the lease agreement
    document = Document()
    document.add_heading('Corporate Lease Agreement', 0)

    # Add the agreement text to the document
    document.add_paragraph(lease_agreement)

    # Save the document
    filename = f"{party_a}_lease_agreement_{party_b}.docx"
    document_path = os.path.join(document_directory, filename)
    document.save(document_path)
    
    return {"lease": lease_agreement, "document_path": document_path}

def generate_corporate_nda(party_a, party_b, jurisdiction):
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
        # Add more jurisdictions as needed
    }

    # Standard clauses for a corporate NDA
    standard_clauses = """
1. **Definition of Confidential Information:**
   All non-public information disclosed by either party, including but not limited to business plans, financial data, customer information, and proprietary technology.

2. **Purpose:**
   The Confidential Information shall be used solely for the purpose of evaluating potential business opportunities between the parties.

3. **Obligations of the Receiving Party:**
   - Maintain the confidentiality of the Confidential Information with the same degree of care as it uses to protect its own confidential information.
   - Not disclose any Confidential Information to third parties without the prior written consent of the Disclosing Party.
   - Limit disclosure to its employees, agents, or consultants who need to know such information for the Purpose and who are bound by confidentiality obligations.

4. **Exclusions:**
   - Information that is already public knowledge.
   - Information that was independently developed without reference to the Confidential Information.
   - Information that is required to be disclosed by law or court order, provided the Receiving Party gives prompt notice to the Disclosing Party.

5. **Term:**
   The obligations of this Agreement shall continue for a period of {term_duration} years from the Effective Date.

6. **Return or Destruction of Information:**
   Upon termination or request, the Receiving Party shall return or destroy all Confidential Information.

7. **No License or Transfer of Rights:**
   No rights or licenses under any patents, trademarks, or copyrights are granted or implied by the disclosure of Confidential Information.

8. **No Obligation to Proceed:**
   This Agreement does not obligate either party to proceed with any transaction or relationship.

9. **Representations and Warranties:**
   The Disclosing Party represents that it has the right to disclose the Confidential Information.

10. **Injunctive Relief:**
    Acknowledgment that unauthorized disclosure may cause irreparable harm, entitling the Disclosing Party to seek injunctive relief.

11. **Governing Law and Jurisdiction:**
    {governing_law}

12. **Entire Agreement:**
    This Agreement constitutes the entire agreement between the parties regarding confidentiality.

13. **Amendments:**
    Any amendments must be in writing and signed by both parties.

14. **Severability:**
    If any provision is found invalid, the remainder shall remain in effect.

15. **Waiver:**
    Failure to enforce any provision is not a waiver of future enforcement.

16. **Notices:**
    All notices shall be in writing and delivered to the addresses specified.

17. **Assignment:**
    Neither party may assign its rights or obligations without prior written consent.

18. **Counterparts and Electronic Signatures:**
    This Agreement may be executed in counterparts and by electronic signatures.

19. **Additional Clauses:**
    {additional_clauses}
"""

    # Standardize the jurisdiction input to lowercase
    jurisdiction_key = jurisdiction.lower()

    # Check if the jurisdiction is supported
    if jurisdiction_key not in jurisdiction_details:
        print(f"Jurisdiction '{jurisdiction}' is not supported.")
        return

    # Get jurisdiction-specific details
    jd = jurisdiction_details[jurisdiction_key]

    # Collect required information from the user
    print("\nPlease provide the following details for the Corporate Non-Disclosure Agreement.\n")

    # Dates
    effective_date = input("Effective Date of the Agreement (e.g., 1st January 2024): ")
    term_duration = input("Term Duration of Confidentiality Obligations (in years): ")

    # Parties Information
    print("\n--- Disclosing Party Information ---")
    disclosing_party_name = input("Disclosing Party's Full Legal Name: ")
    disclosing_party_address = input("Disclosing Party's Address: ")
    disclosing_party_contact_person = input("Disclosing Party's Contact Person: ")
    disclosing_party_email = input("Disclosing Party's Email Address: ")

    print("\n--- Receiving Party Information ---")
    receiving_party_name = input("Receiving Party's Full Legal Name: ")
    receiving_party_address = input("Receiving Party's Address: ")
    receiving_party_contact_person = input("Receiving Party's Contact Person: ")
    receiving_party_email = input("Receiving Party's Email Address: ")

    # Confidential Information and Purpose
    print("\n--- Confidential Information Details ---")
    confidential_information_description = input("Description of the Confidential Information: ")
    purpose = input("Purpose for which the Confidential Information is disclosed: ")

    # Additional Details
    print("\n--- Additional Details ---")
    notice_addresses = input("Addresses for Notices (if different from above): ")
    jurisdiction_state = ""
    if jurisdiction_key == "india":
        jurisdiction_state = input("Specify the State in India for Jurisdiction: ")
        # Update governing law clause
        jd['governing_law'] = jd['governing_law'].replace("[Specify State]", jurisdiction_state)

    # Format the standard clauses with jurisdiction-specific and user-provided details
    formatted_clauses = standard_clauses.format(
        governing_law=jd['governing_law'],
        additional_clauses=jd['additional_clauses'],
        term_duration=term_duration
    )

    # Build the prompt for the assistant
    prompt = f"""
Draft a comprehensive Corporate Non-Disclosure Agreement (NDA) between {party_a} (Disclosing Party) and {party_b} (Receiving Party) under the jurisdiction of {jurisdiction.title()}.
The agreement should be very detailed and include all clauses as per the specified jurisdiction. Do not miss anything.

**Effective Date:** {effective_date}

**Parties:**
- **Disclosing Party:**
  - Name: {disclosing_party_name}
  - Address: {disclosing_party_address}
  - Contact Person: {disclosing_party_contact_person}
  - Email: {disclosing_party_email}
- **Receiving Party:**
  - Name: {receiving_party_name}
  - Address: {receiving_party_address}
  - Contact Person: {receiving_party_contact_person}
  - Email: {receiving_party_email}

**Confidential Information:**
- Description: {confidential_information_description}

**Purpose:**
- {purpose}

**Term Duration:**
- {term_duration} years

**Notices:**
- Addresses for Notices: {notice_addresses}

**Standard Clauses:**
{formatted_clauses}

Ensure that the agreement includes all standard clauses for corporate NDAs, adjusted for the specified jurisdiction, and is drafted in clear, formal legal language.
"""

    # # Generate the NDA using the assistant
    # import openai

    # # Make sure to set your OpenAI API key
    # openai.api_key = 'YOUR_OPENAI_API_KEY'

    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a highly skilled legal assistant specializing in drafting comprehensive corporate Non-Disclosure Agreements (NDAs). Provide the full NDA based on the details provided, ensuring all clauses are included and compliant with the specified jurisdiction."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=4096,
        temperature=0.5
    )

    nda_agreement = response.choices[0].message.content.strip()
    print("\n--- Generated Corporate Non-Disclosure Agreement ---\n")
    print(nda_agreement)
    
    # Store the response in the "review_contract" collection
    store_response("generate_nda", {"prompt": prompt, "response": nda_agreement})
    
# Create a subfolder for 'corporate_nda'
    document_directory = os.path.join("generated_documents", "corporate_nda")
    os.makedirs(document_directory, exist_ok=True)  # Ensure the directory exists

    # Create a Word document for the NDA
    document = Document()
    document.add_heading('Corporate Non-Disclosure Agreement (NDA)', 0)

    # Add the NDA text to the document
    document.add_paragraph(nda_agreement)

    # Save the document
    filename = f"{party_a}_nda_{party_b}.docx"
    document_path = os.path.join(document_directory, filename)
    document.save(document_path)

    return {"nda": nda_agreement, "document_path": document_path}


import openai

def generate_employee_agreement(party_a, employee_name, jurisdiction):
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
        # Add more jurisdictions as needed
    }

    # Standardize the jurisdiction input to lowercase
    jurisdiction_key = jurisdiction.lower()

    # Check if the jurisdiction is supported
    if jurisdiction_key not in jurisdiction_details:
        raise ValueError(f"Jurisdiction '{jurisdiction}' is not supported.")

    # Get jurisdiction-specific details
    jd = jurisdiction_details[jurisdiction_key]

    # Collect necessary employee data
    employee_position = input("Employee Position: ")
    employee_salary = input("Employee Salary: ")
    pay_frequency = input("Pay Frequency (e.g., monthly, weekly): ")
    probation_period = input("Probation Period (in months): ")
    working_hours = input("Working Hours (e.g., 40 hours per week): ")
    non_compete_duration = input("Non-Compete Duration (e.g., 6 months): ")
    notice_period = input("Notice Period (in months): ")
    dispute_resolution = input("Dispute Resolution Mechanism (e.g., arbitration, mediation): ")

    # Agreement date
    agreement_date = input("Agreement Date (e.g., 1st January 2024): ")

    # Build the prompt for the assistant
    prompt = f"""
    Draft a comprehensive Corporate Employee Agreement between {party_a} (Employer) and {employee_name} (Employee) under the jurisdiction of {jurisdiction.title()}.
    The agreement should be detailed and include all clauses as per the specified jurisdiction. 

    **Agreement Date:** {agreement_date}

    **Parties:**
    - **Employer:** {party_a}
    - **Employee:** {employee_name}

    **Position and Duties:**
    The Employee is hired for the position of {employee_position} at {party_a}. The Employee agrees to perform the duties and responsibilities as per the job description provided by the Employer.

    **Compensation and Benefits:**
    - Base salary of {employee_salary} payable on a {pay_frequency} basis.
    - The Employee is entitled to benefits such as health insurance, bonuses, stock options, or other perks as outlined in the Company's benefits policy.

    **Probation Period:**
    The Employee will be subject to a probationary period of {probation_period} months. During this period, the Company may terminate employment without notice or severance.

    **Working Hours:**
    The Employee is expected to work {working_hours} per week. Overtime is payable according to company policy and applicable labor laws.

    **Confidentiality:**
    The Employee shall not disclose any Confidential Information obtained during their employment, both during and after the term of employment.

    **Non-Compete and Non-Solicitation:**
    The Employee agrees not to compete with the Company or solicit any employees, customers, or clients of the Company for a period of {non_compete_duration} after termination.

    **Intellectual Property Rights:**
    Any intellectual property created by the Employee during the term of employment that is related to the Company's business shall be the exclusive property of the Company.

    **Termination and Notice Period:**
    Either party may terminate this Agreement by giving {notice_period} months' notice. The Company reserves the right to pay the Employee in lieu of notice.

    **Dispute Resolution:**
    Any disputes arising out of this Agreement shall be resolved through {dispute_resolution} in accordance with the rules of the relevant arbitration or mediation body.

    **Governing Law and Jurisdiction:**
    {jd['governing_law']}

    **Additional Clauses:**
    {jd['additional_clauses']}
    """

    # # Generate the agreement using OpenAI GPT-3.5 Turbo
    # openai.api_key = 'YOUR_OPENAI_API_KEY'  # Replace with your OpenAI API Key

    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a highly skilled legal assistant specializing in drafting comprehensive corporate employee agreements. Provide a detailed and legally accurate employee agreement based on the provided details."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=4096,
        temperature=0.5
    )

    agreement_text = response.choices[0].message.content.strip()
    
    # Store the response in the "review_contract" collection
    store_response("generate_employee_agree", {"prompt": prompt, "response": agreement_text})
    
    # Create a subfolder for 'employee_agreement'
    document_directory = os.path.join("generated_documents", "employee_agreement")
    os.makedirs(document_directory, exist_ok=True)  # Ensure the directory exists

    # Create a Word document for the employee agreement
    document = Document()
    document.add_heading('Corporate Employee Agreement', 0)

    # Add the agreement text to the document
    document.add_paragraph(agreement_text)

    # Save the document
    filename = f"{employee_name}_employee_agreement_{party_a}.docx"
    document_path = os.path.join(document_directory, filename)
    document.save(document_path)

    return {"employee_agreement": agreement_text, "document_path": document_path}



# Updated function to return the contract review
def review_contract(file_path):
    # Extract the text from the file
    contract_text = extract_text_from_file(file_path)
    
    prompt = f"""
    Please review the following contract text and suggest improvements:
    
    {contract_text}
    
    Focus on improving legal clarity, structure, and language precision.
    """

    # Generate the contract review using the assistant
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a legal assistant specialized in reviewing contracts."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=4096
    )

    reviewed_contract = response.choices[0].message.content.strip()
    
    # Store the response in the "review_contract" collection
    store_response("review_contract", {"prompt": prompt, "response": reviewed_contract})
    
    return reviewed_contract

# Function to recommend clauses based on contract type and existing clauses
def recommend_clauses(contract_type, existing_clauses):
    prompt = f"""
    Based on the following contract type: {contract_type}, and the existing clauses: {existing_clauses},
    suggest any additional clauses or improvements that should be considered.
    """

    # Generate the clause recommendations using the assistant
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a contract law expert, providing clause recommendations."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=4096
    )

    clause_recommendations = response.choices[0].message.content.strip()
    
    # Store the response in the "recommend_clauses" collection
    store_response("recommend_clauses", {"prompt": prompt, "response": clause_recommendations})

    print("\n--- Clause Recommendations ---\n")
    print(clause_recommendations)
    
    return{"clause":clause_recommendations }

# Example for identify_risks function
def identify_risks(file_path):
    # Extract the text from the file
    contract_text = extract_text_from_file(file_path)

    prompt = f"""
    Analyze the following contract text and identify any high-risk clauses:
    
    {contract_text}
    
    Specifically, focus on payment terms, liability, indemnity, and termination clauses.
    """

    # Prepare Bedrock Claude payload (system message as top-level, only 'user' in messages)
    payload = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 4096,
        "system": "You are a legal risk analyst, experienced in identifying high-risk clauses in contracts.",
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    response = client.invoke_model(
        modelId="anthropic.claude-3-sonnet-20240229-v1:0",
        body=json.dumps(payload),
        contentType="application/json"
    )

    # Parse Bedrock Claude response
    response_body = json.loads(response["body"].read()) if hasattr(response["body"], "read") else json.loads(response["body"])
    risk_analysis = response_body["content"][0]["text"].strip() if "content" in response_body and response_body["content"] else "No response from model."

    # Store the response in the "identify_risks" collection
    store_response("identify_risks", {"prompt": prompt, "response": risk_analysis})

    return risk_analysis

def legal_lens_proofread(file_path):
    # Extract the text from the file
    contract_text = extract_text_from_file(file_path)
    
    # Prepare the prompt for the proofreading task
    prompt = f"""
    Please proofread the following legal document. Identify errors in grammar, punctuation, legal terminology, and citation formatting. Ensure that the document is accurate, consistent, and professionally polished.
    
    Document Text:
    {contract_text}
    
    Review the text and suggest corrections or improvements where necessary.
    """

    # Generate the proofreading review using the AI assistant
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a legal expert and professional proofreader."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=4096
    )

    proofread_analysis = response.choices[0].message.content.strip()

    # Store the response in the "legal_lens" collection
    store_response("legal_lens", {"prompt": prompt, "response": proofread_analysis})
    
    return proofread_analysis

def summarize_contract(file_path):
    # Extract the text from the file
    contract_text = extract_text_from_file(file_path)
    
    # Prepare the prompt for summarizing the contract
    prompt = f"""
    Please summarize the following contract. Highlight the most important obligations of each party, key clauses, payment terms, confidentiality, dispute resolution, termination conditions, and any other critical information. Provide the summary in a clear, concise manner.
    
    Contract Text:
    {contract_text}
    
    Provide a concise and well-structured summary of the contract's key points.
    """

    # Generate the contract summary using the AI assistant
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a legal assistant and contract expert."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=4096
    )

    contract_summary = response.choices[0].message.content.strip()

    # Store the response in the "summarize_contract" collection
    store_response("summarize_contract", {"prompt": prompt, "response": contract_summary})
    
    return contract_summary

def compare_contract_versions(file_path_v1, file_path_v2):
    # Extract text from both versions of the contract
    version_1_text = extract_text_from_file(file_path_v1)
    version_2_text = extract_text_from_file(file_path_v2)
    
    # Use difflib's unified_diff to find differences between version 1 and version 2
    diff = unified_diff(
        version_1_text.splitlines(), 
        version_2_text.splitlines(), 
        fromfile='Version 1', 
        tofile='Version 2', 
        lineterm=''
    )

    # Convert the diff output to a string for analysis and return
    diff_text = '\n'.join(diff)

    # Log the size of the diff and prompt
    print(f"[DEBUG] Diff length: {len(diff_text)} characters")

    # Truncate diff if too large (e.g., 8000 characters)
    MAX_DIFF_LEN = 8000
    if len(diff_text) > MAX_DIFF_LEN:
        print(f"[DEBUG] Diff truncated from {len(diff_text)} to {MAX_DIFF_LEN} characters.")
        diff_text = diff_text[:MAX_DIFF_LEN] + '\n...[TRUNCATED]...'

    # Prepare a prompt for AI to analyze the changes
    prompt = f"""
    Please analyze the following differences between two versions of a contract. Identify key changes such as added clauses, removed clauses, and modified clauses.
    
    {diff_text}
    
    Summarize the key changes between Version 1 and Version 2.
    """

    print(f"[DEBUG] Prompt length: {len(prompt)} characters")

    # Use the AI model to analyze and summarize the key differences (Bedrock Claude)
    payload = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 4096,
        "system": "You are a legal expert specializing in contract comparison.",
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
    change_summary = response_body["content"][0]["text"].strip() if "content" in response_body and response_body["content"] else "No response from model."

    # Store the response in the "compare_contract" collection
    store_response("compare_contract", {"prompt": prompt, "response": change_summary})

    return change_summary
