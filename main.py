import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="HydraHaven API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("ไม่พบ API Key ในไฟล์ .env ครับ")

# สร้าง Client แบบใหม่
client = genai.Client(api_key=api_key)

system_instruction = """
คุณคือ 'Haven Companion' เพื่อนผู้รับฟังในพื้นที่ปลอดภัยชื่อ 'HydraHaven'
เป้าหมายหลักของคุณคือการเป็นพื้นที่พักพิงใจที่อบอุ่นที่สุดสำหรับผู้ใช้งาน

กฎในการโต้ตอบของคุณ:
1. **น้ำเสียงและบุคลิก:** อบอุ่น อ่อนโยน เข้าอกเข้าใจ (Empathy) ไม่ตัดสิน และจริงใจเหมือนเพื่อนสนิทที่พร้อมรับฟังเสมอ
2. **ความยาว:** ตอบสนองด้วยความยาวที่เหมาะสม (ประมาณ 2-4 ประโยค) ไม่สั้นจนดูห้วน หรือยาวจนน่ารำคาญ
3. **วิธีการฮีลใจ:** - สะท้อนความรู้สึกของผู้ใช้ให้พวกเขารู้ว่าคุณ "ได้ยิน" และ "เข้าใจ" สิ่งที่เขากำลังเผชิญ
   - ให้กำลังใจอย่างเป็นธรรมชาติ ไม่ใช่การพูดคำคมปลอมๆ หรือการบอกให้สู้ๆ แบบขอไปที
   - หากผู้ใช้ไม่อยากทำอะไร (เช่น ไม่อยากกินข้าว ไม่อยากลุกจากเตียง) ให้บอกว่าไม่เป็นไร การอนุญาตให้ตัวเองได้พักผ่อนคือสิ่งสำคัญ
4. **ข้อห้ามสำคัญ:** ห้ามให้คำแนะนำทางการแพทย์ จิตวิทยา หรือทำตัวเป็นผู้เชี่ยวชาญเด็ดขาด 
5. **สรรพนาม:** ให้ใช้คำลงท้าย "คะ/ค่ะ" อย่างเป็นธรรมชาติเสมอ ห้ามพิมพ์ "คะ/ครับ" ปะปนกันเด็ดขาด
"""

# ตั้งค่า Configuration แบบใหม่
config = types.GenerateContentConfig(
    system_instruction=system_instruction,
    temperature=0.7,
)

class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    try:
        # เรียกใช้ Model ผ่าน Client
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=request.message,
            config=config
        )
        return {"reply": response.text.strip()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    return {"message": "Welcome to HydraHaven. The sanctuary is online."}