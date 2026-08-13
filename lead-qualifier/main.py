from fastapi import FastAPI
from pydantic import BaseModel
from anthropic import AsyncAnthropic
from dotenv import load_dotenv
import json 

load_dotenv()
app = FastAPI()
client = AsyncAnthropic()

@app.get("/")
def parse_lead():
    return {"status":"alive"}

class LeadRequest (BaseModel):
    raw_message : str

class QualifiedLead(BaseModel):
    service_type : str 
    urgency : str
    suggested_reply : str

@app.post("/qualify-lead")
async def post_parse (request : LeadRequest):
    response = await client.messages.create(
        model = "claude-haiku-4-5-20251001",
        max_tokens = 100,
        messages = [{"role" : "user", "content" : f"Extract the service type urgency and suggested reply from thethe text, give me output only in JSON  in this shape: {{\"service_type\": \"<service_type>\", \"urgency\": \"<urgency>\", \"suggested_reply\": \"<suggested_reply>\"}} heres the text {request.raw_message}"}]
    )
    intake = response.content[0].text
    start = intake.find("{")
    end = intake.rfind("}")
    clean_json = intake[start:end+1]
    parsed_intake = json.loads(clean_json)
    validated_intake = QualifiedLead(**parsed_intake)
    return validated_intake
 