from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from coorporate_law import generate_lease_contract, review_contract, recommend_clauses, identify_risks, legal_lens_proofread, summarize_contract, compare_contract_versions
import os
from coorporate_law import generate_corporate_nda

# Initialize FastAPI app
app = FastAPI()

# Ensure the uploaded_files/review_contract directory exists
UPLOAD_DIR = "uploaded_files/review_contract"
os.makedirs(UPLOAD_DIR, exist_ok=True)

aws_bearer_token_bedrock =os.getenv("AWS_BEARER_TOKEN_BEDROCK")

# Pydantic models for request bodies
class GenerateContractRequest(BaseModel):
    contract_type: str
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

# FastAPI route to handle contract generation
@app.post("/generate-lease-contract")
async def generate_contract_route(request: GenerateContractRequest):
    try:
        # Call the contract generation function with the necessary arguments
        contract_text = generate_lease_contract(
            request.contract_type, request.party_a, request.party_b, request.jurisdiction
        )
        return {"contract": contract_text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
# FastAPI route to handle NDA generation
@app.post("/generate-nda")
async def generate_nda_route(request: GenerateNDARequest):
    try:
        # Call the NDA generation function with the necessary arguments
        nda_text = generate_corporate_nda(
            request.party_a, request.party_b, request.jurisdiction
        )
        return {"nda": nda_text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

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