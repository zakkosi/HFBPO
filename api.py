"""
HFBPO FastAPI Server
- /generate: 토픽 → 프롬프트 생성 → N8N 전송
- /reward: YouTube 성과 피드백 수신
"""
import os
import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv

from src.generators.rapo_generator import RapoGenerator

load_dotenv("YTB/.env")

app = FastAPI(title="HFBPO API", description="Human Feedback Bandit Prompt Optimization")

# Generator 로드 (서버 시작 시 한 번만)
generator = RapoGenerator()

# N8N Webhook URL
N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL", "https://cgxr.app.n8n.cloud/webhook/video-trigger")


class GenerateRequest(BaseModel):
    topic: str
    send_to_n8n: bool = True


class GenerateResponse(BaseModel):
    prompt: str
    combination_key: str
    place: str
    verb: str
    scenario: str
    estimated_reward: float
    candidates_count: int
    n8n_sent: bool = False


class RewardRequest(BaseModel):
    combination_key: str
    reward: float  # 0~1


class RewardResponse(BaseModel):
    success: bool
    message: str


@app.get("/")
def root():
    return {
        "service": "HFBPO",
        "description": "Human Feedback Bandit Prompt Optimization",
        "endpoints": {
            "/generate": "POST - 토픽으로 프롬프트 생성",
            "/reward": "POST - 성과 보상 피드백",
            "/stats": "GET - 밴딧 통계"
        }
    }


@app.post("/generate", response_model=GenerateResponse)
def generate_prompt(req: GenerateRequest):
    """토픽을 받아 프롬프트 생성"""
    if not req.topic.strip():
        raise HTTPException(status_code=400, detail="토픽이 비어있습니다")

    result = generator.generate(topic=req.topic)

    n8n_sent = False
    if req.send_to_n8n:
        try:
            # 프롬프트 문장만 전송
            payload = {"prompt": result["prompt"]}
            response = requests.post(
                N8N_WEBHOOK_URL,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            n8n_sent = response.status_code == 200
        except Exception as e:
            print(f"[API] N8N 전송 실패: {e}")

    return GenerateResponse(
        prompt=result["prompt"],
        combination_key=result["combination_key"],
        place=result["place"],
        verb=result["verb"],
        scenario=result["scenario"],
        estimated_reward=result["estimated_reward"],
        candidates_count=result["candidates_count"],
        n8n_sent=n8n_sent
    )


@app.post("/reward", response_model=RewardResponse)
def update_reward(req: RewardRequest):
    """YouTube 성과 피드백으로 보상 업데이트"""
    if not req.combination_key:
        raise HTTPException(status_code=400, detail="combination_key가 비어있습니다")

    if not 0.0 <= req.reward <= 1.0:
        raise HTTPException(status_code=400, detail="reward는 0~1 사이여야 합니다")

    try:
        generator.update_reward(req.combination_key, req.reward)
        return RewardResponse(
            success=True,
            message=f"보상 {req.reward} 적용됨: {req.combination_key}"
        )
    except Exception as e:
        return RewardResponse(
            success=False,
            message=f"오류: {str(e)}"
        )


@app.get("/stats")
def get_stats():
    """밴딧 통계"""
    top_combinations = generator.get_top_combinations(10)
    return {
        "total_learned_combinations": len(generator.bandit.combinations),
        "top_10": top_combinations
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
