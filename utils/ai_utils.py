
import base64, json, os, re
from openai import OpenAI
from dotenv import load_dotenv
from PIL import Image
import io

load_dotenv()
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)

def encode_image(path, max_size=512):
    img = Image.open(path)
    img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=70)
    return base64.b64encode(buffer.getvalue()).decode()

def analyze_video_with_ai(frames):
    images = []
    for path, ts in frames:
        images.append({"type":"text","text":f"Frame at {ts:.1f}s"})
        images.append({"type":"image_url","image_url":{"url":f"data:image/jpeg;base64,{encode_image(path)}"}})

    prompt = [{
        "role":"user",
        "content":[
            {
                "type":"text",
                "text":(
                    "You are a VIDEO DETECTIVE. Return ONLY valid JSON with: "
                    "{overall_summary, timeline:[{time_range,event,details}], actors, objects, cause_effect}"
                )
            },
            *images
        ]
    }]

    resp = client.chat.completions.create(
        model="nvidia/nemotron-nano-12b-v2-vl:free",
        messages=prompt
    )
    txt = resp.choices[0].message.content
    
    # Try to extract JSON from markdown code blocks or other wrapping
    json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', txt, re.DOTALL)
    if json_match:
        txt = json_match.group(1)
    else:
        # Try to find JSON object directly
        json_match = re.search(r'\{.*\}', txt, re.DOTALL)
        if json_match:
            txt = json_match.group(0)
    
    try:
        return json.loads(txt)
    except json.JSONDecodeError:
        # Fallback: return a simple structure with the raw text
        return {
            "overall_summary": txt,
            "timeline": [],
            "actors": [],
            "objects": [],
            "cause_effect": []
        }
