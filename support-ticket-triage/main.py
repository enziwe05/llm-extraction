from fastapi import FastAPI 
from pydantic import BaseModel 
from anthropic import AsyncAnthropic
from dotenv import load_dotenv
import json

load_dotenv()
app = FastAPI()
client = AsyncAnthropic()

@app.get("/")
def get_parse():
    return {"status" : "alive"}

class SupportTicket(BaseModel):
    raw_ticket : str

class ParsedTicket(BaseModel):
    support_type : str
    urgency : str
     

@app.post("/support-ticket")
async def post_parse(ticket : SupportTicket):
    response = await client.messages.create(
        model = "claude-haiku-4-5-20251001",
        max_tokens = 100,
        messages = [{"role" : "user", "content" : f"Extract the vauable information and only give me output in JSON in this shape: {{\"support_type\" : \"<support type>\", \"urgency\" : \"<urgency>\"}} heres the text {ticket.raw_ticket}"}]
    )
    intake = response.content[0].text
    start = intake.find("{")
    end = intake.rfind("}")
    clean_json = intake[start:end+1]
    parsed_intake = json.loads(clean_json)
    validated_intake = ParsedTicket(**parsed_intake)
    return validated_intake
 

