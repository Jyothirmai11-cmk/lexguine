import streamlit as st
import os
from dotenv import load_dotenv
import boto3


# Load the .env file
load_dotenv()


# Create an Amazon Bedrock client
client = boto3.client(
    service_name="bedrock-runtime",
    region_name="us-east-1" 
)


# Define the model and message
model_id = "us.anthropic.claude-opus-4-20250514-v1:0"
messages = [{"role": "user", "content": [{"text": "Hello"}]}]

if not client:
    st.error("aws Key not found in .env file.")
else:
    aws_key = client
    st.title("Lease Contract Generator")

    st.write("aws API Key set from .env.")

    # Proceed to collect the necessary inputs
    with st.form(key='lease_form'):
        st.header("Contract Details")

        contract_type = st.text_input("Contract Type", value="Lease Agreement")
        party_a = st.text_input("Party A (e.g., Landlord)")
        party_b = st.text_input("Party B (e.g., Tenant)")
        jurisdiction = st.selectbox("Jurisdiction", ["Singapore", "UAE", "India"])

        # Dates
        st.subheader("Dates")
        agreement_date = st.date_input("Agreement Date")
        commencement_date = st.date_input("Lease Commencement Date")
        lease_ending_date = st.date_input("Lease Ending Date")
        notice_periods = st.number_input("Notice Period for Breaches (in days)", min_value=0)
        termination_notice_period = st.number_input("Termination Notice Period (in days)", min_value=0)
        landlord_signature_date = st.date_input("Landlord's Signature Date")
        tenant_signature_date = st.date_input("Tenant's Signature Date")
        witness_signature_date = st.date_input("Witness's Signature Date")

        # Personal Information
        st.subheader("Landlord Information")
        landlord_name = st.text_input("Landlord's Full Legal Name")
        landlord_address = st.text_input("Landlord's Address")
        landlord_contact = st.text_input("Landlord's Contact Number")

        # The ID type depends on jurisdiction
        if jurisdiction.lower() == "singapore":
            id_type = "NRIC/Passport number"
        elif jurisdiction.lower() == "uae":
            id_type = "Emirates ID/Passport number"
        elif jurisdiction.lower() == "india":
            id_type = "Aadhaar/PAN No."
        else:
            id_type = "Identification Number"

        landlord_id = st.text_input(f"Landlord's {id_type}")

        st.subheader("Tenant Information")
        tenant_name = st.text_input("Tenant's Full Legal Name")
        tenant_address = st.text_input("Tenant's Address")
        tenant_contact = st.text_input("Tenant's Contact Number")
        tenant_id = st.text_input(f"Tenant's {id_type}")

        # Property Details
        st.subheader("Property Details")
        property_address = st.text_input("Full Property Address")
        property_location = st.text_input("Specific Location Details")
        structure_type = st.text_input("Structure Type (e.g., 2-bedroom apartment)")
        area_size = st.text_input("Area Size (e.g., 1,500 square feet)")
        furniture_appliances = st.text_input("Included Furniture and Appliances")

        # Financial Details
        st.subheader("Financial Details")
        if jurisdiction.lower() == "singapore":
            currency = "SGD"
        elif jurisdiction.lower() == "uae":
            currency = "AED"
        elif jurisdiction.lower() == "india":
            currency = "INR"
        else:
            currency = "Currency"

        total_annual_rent = st.text_input(f"Total Annual Rent Amount (in {currency})")
        installment_amounts = st.text_input(f"Installment Amounts (in {currency})")
        payment_frequency = st.text_input("Payment Frequency (e.g., monthly)")
        payment_method = st.text_input("Payment Method (e.g., bank transfer)")
        security_deposit_amount = st.text_input(f"Security Deposit Amount (in {currency})")
        late_fee_penalties = st.text_input(f"Late Fee Penalties (in {currency})")

        # Terms and Conditions
        st.subheader("Terms and Conditions")
        lease_duration = st.text_input("Lease Duration (e.g., 12 months)")
        renewal_options = st.text_input("Renewal Options (e.g., option to renew for another year)")
        pet_policy = st.text_input("Pet Policy (e.g., pets allowed/not allowed)")
        maintenance_responsibilities = st.text_input("Maintenance Responsibilities")

        submit_button = st.form_submit_button(label='Generate Lease Agreement')

    if submit_button:
        jurisdiction_details = {
            "singapore": {
                "currency": "SGD",
                "id_type": "NRIC/Passport number",
                "additional_clauses": "",
                "stamp_duty_note": ""
            },
            "uae": {
                "currency": "AED",
                "id_type": "Emirates ID/Passport number",
                "additional_clauses": "It is essential to register the lease agreement with the relevant Emirate's authorities (e.g., Ejari system in Dubai) to make it legally enforceable.",
                "stamp_duty_note": ""
            },
            "india": {
                "currency": "INR",
                "id_type": "Aadhaar/PAN No.",
                "additional_clauses": "It is essential to register the lease agreement if the duration exceeds 11 months, as per the Registration Act, 1908.",
                "stamp_duty_note": "This Agreement should be executed on appropriate stamp paper as per the state-specific stamp duty rates and registered if required."
            }
        }

        jurisdiction_key = jurisdiction.lower()
        if jurisdiction_key not in jurisdiction_details:
            st.error(f"Jurisdiction '{jurisdiction}' is not supported.")
            st.stop()

        jd = jurisdiction_details[jurisdiction_key]

        prompt = f"""
Draft a {contract_type} between {party_a} and {party_b} under the jurisdiction of {jurisdiction.title()}.
Include key clauses like payment terms, confidentiality, dispute resolution, and termination.

Lease agreement details:

1. Property description:
Property Address: {property_address}
Location Details: {property_location}
Structure Type: {structure_type}
Area Size: {area_size}
Included Furniture and Appliances: {furniture_appliances}

2. Security deposit:
Security Deposit Amount: {jd['currency']} {security_deposit_amount}

3. Notice period:
Notice Period for Breaches: {notice_periods} days
Termination Notice Period: {termination_notice_period} days

4. Parties involved:
Landlord:
- Name: {landlord_name}
- Address: {landlord_address}
- Contact Number: {landlord_contact}
- ID: {landlord_id}

Tenant:
- Name: {tenant_name}
- Address: {tenant_address}
- Contact Number: {tenant_contact}
- ID: {tenant_id}

5. Restrictions and rules:
Pet Policy: {pet_policy}
Maintenance Responsibilities: {maintenance_responsibilities}

6. Rent and payment:
Total Annual Rent: {jd['currency']} {total_annual_rent}
Installment Amounts: {jd['currency']} {installment_amounts}
Payment Frequency: {payment_frequency}
Payment Method: {payment_method}
Late Fee Penalties: {jd['currency']} {late_fee_penalties}

7. Lease term:
Lease Duration: {lease_duration}
Renewal Options: {renewal_options}

8. Commencement date:
Commencement Date: {commencement_date}

Additional Clauses:
{jd['additional_clauses']}
{jd['stamp_duty_note']}

Signatures:

Landlord Signature Date: {landlord_signature_date}
Tenant Signature Date: {tenant_signature_date}
Witness Signature Date: {witness_signature_date}
"""

        # Generate lease agreement without exception handling
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a legal assistant specialized in drafting detailed contracts."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=4096
        )

        lease_agreement = response.choices[0].message.content.strip()
        st.header("Generated Lease Agreement")
        st.write(lease_agreement)

        # Optionally, provide a download button
        st.download_button(
            label="Download Lease Agreement",
            data=lease_agreement,
            file_name='lease_agreement.txt',
            mime='text/plain'
        )
