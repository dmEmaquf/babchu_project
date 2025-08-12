# app/routers/gpt_router.py
@router.post("/generate")
def generate_recommendation(prompt: str):
    return {"recommendation": f"추천 결과 (예시): {prompt}"}
