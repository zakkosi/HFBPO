# HFBPO (Human Feedback Bandit Prompt Optimization)

YouTube Shorts 프롬프트 최적화를 위한 강화학습 기반 시스템

## 시스템 개요

```
┌─────────────────────────────────────────────────────────────────────┐
│                         전체 아키텍처                                │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│   [N8N Cloud]                                                       │
│       │                                                             │
│       ▼                                                             │
│   [HFBPO Cloud Run] ◄──────────────────────────────────────┐       │
│       │  https://hfbpo-api-7qtnitbuvq-du.a.run.app         │       │
│       │                                                     │       │
│       ▼                                                     │       │
│   [ShortVideoMaker Cloud Run]                               │       │
│       │  https://short-video-maker-xxx.run.app              │       │
│       │                                                     │       │
│       ▼                                                     │       │
│   [YouTube Upload] ──► [YouTube Analytics] ──► [N8N] ──────┘       │
│       │                      │                                      │
│       ▼                      ▼                                      │
│   [Google Sheets]      reward 계산 후 /reward 호출                  │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

## 핵심 알고리즘

### RAPO (Retrieval-Augmented Prompt Optimization)

```
[토픽 입력] → [Retrieval] → [Selection] → [Generation] → [프롬프트 출력]
     │            │              │              │
     │            │              │              └─ GPT-4로 프롬프트 생성
     │            │              └─ Thompson Sampling으로 최적 조합 선택
     │            └─ 그래프에서 관련 요소 검색 (place, verb, scenario)
     └─ "한강 야경" 같은 토픽
```

### Thompson Sampling (Multi-Armed Bandit)

```python
# 각 조합(place|verb|scenario)마다 Beta 분포 유지
# 성공(좋은 성과) → alpha 증가
# 실패(나쁜 성과) → beta 증가

sample = numpy.random.beta(alpha, beta)  # GPU 불필요!
best_combination = argmax(samples)
```

## 프로젝트 구조

```
HFBPO/
├── src/
│   ├── api/DK/
│   │   └── main.py          # FastAPI 서버 (Cloud Run)
│   ├── core/
│   │   └── rl_agent.py      # Thompson Sampling Bandit
│   ├── generators/
│   │   └── rapo_generator.py # RAPO 파이프라인
│   └── rapo/
│       ├── retriever.py     # 그래프 기반 검색
│       └── graph_builder.py # 그래프 생성 (torch 필요)
├── data/
│   └── graph_output/        # 사전 생성된 그래프 데이터
├── deploy/
│   ├── Dockerfile
│   ├── requirements.txt     # 가벼운 버전 (torch 제외)
│   └── cloudbuild.yaml
├── docs/DK/
│   ├── README.md            # 이 파일
│   └── n8n-api-guide.md     # N8N 연동 가이드
└── deploy-gcp.sh            # 배포 스크립트
```

## GPU 사용 구조

| 컴포넌트 | GPU 필요 | 설명 |
|---------|---------|------|
| Cloud Run API | ❌ | numpy만 사용, Thompson Sampling |
| Graph Builder | ⚡ | SentenceTransformer, 그래프 업데이트 시에만 |

**API 서버는 GPU 없이 동작** - 사전 생성된 그래프 데이터 사용

## API 엔드포인트

### Base URL
```
# Cloud Run (Production)
https://hfbpo-api-7qtnitbuvq-du.a.run.app

# Local (Development)
http://localhost:8888
```

### 1. POST /generate - 프롬프트 생성

```bash
curl -X POST https://hfbpo-api-7qtnitbuvq-du.a.run.app/generate \
  -H "Content-Type: application/json" \
  -d '{"topic": "한강 야경"}'
```

**Response:**
```json
{
  "prompt": "A sweeping aerial shot glides over...",
  "combination_key": "Jungmun Saekdal Beach|follow|breathtaking",
  "place": "Jungmun Saekdal Beach",
  "verb": "follow",
  "scenario": "breathtaking",
  "estimated_reward": 0.99,
  "candidates_count": 75
}
```

### 2. POST /calculate-reward - YouTube Analytics → Reward 변환

```bash
curl -X POST https://hfbpo-api-7qtnitbuvq-du.a.run.app/calculate-reward \
  -H "Content-Type: application/json" \
  -d '{
    "views": 1000,
    "likes": 50,
    "comments": 10,
    "shares": 5,
    "average_watch_percentage": 65,
    "subscribers_gained": 3
  }'
```

### 3. POST /reward - 보상 업데이트 (학습)

```bash
curl -X POST https://hfbpo-api-7qtnitbuvq-du.a.run.app/reward \
  -H "Content-Type: application/json" \
  -d '{
    "combination_key": "han_river|zoom|romantic",
    "reward": 0.72
  }'
```

### 4. GET /stats - 학습 통계

```bash
curl https://hfbpo-api-7qtnitbuvq-du.a.run.app/stats
```

## 로컬 개발 환경

### 1. 가상환경 생성

```bash
cd /mnt/d/Data/00_Personal/YTB/HFBPO/HFBPO
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt  # 전체 (torch 포함)
```

### 2. 서버 실행

```bash
OPENAI_API_KEY=sk-xxx ./venv/bin/uvicorn src.api.DK.main:app --host 0.0.0.0 --port 8888
```

### 3. Swagger 문서

```
http://localhost:8888/docs
```

## Cloud Run 배포

### 1. 사전 조건
- gcloud CLI 설치 및 인증
- Secret Manager에 OPENAI_API_KEY 등록

### 2. 배포 실행

```bash
./deploy-gcp.sh
```

### 3. 수동 배포

```bash
gcloud builds submit --project=dkdk-474008 --config=deploy/cloudbuild.yaml
```

## N8N 워크플로우 연동

### 비디오 생성 플로우

```
[Schedule Trigger] 매일 10:00
        ↓
[Set] topic = "오늘의 토픽"
        ↓
[HTTP Request] POST /generate
        ↓
[Set] prompt, combination_key 추출
        ↓
[HTTP Request] POST ShortVideoMaker /api/video/consistent-shorts
        ↓
[Slack] 완료 알림
```

### 보상 학습 플로우

```
[Schedule Trigger] 매일 18:00
        ↓
[HTTP Request] GET ShortVideoMaker /api/sheet/videos
        ↓
[Loop] 각 비디오
        ↓
    [HTTP Request] GET YouTube Analytics
        ↓
    [HTTP Request] POST /calculate-reward
        ↓
    [HTTP Request] POST /reward
        ↓
[Slack] 완료 알림
```

## 중요: combination_key 흐름

```
HFBPO /generate
    ↓ combination_key 생성 ("place|verb|scenario")
N8N
    ↓ combination_key 전달
ShortVideoMaker /api/video/consistent-shorts
    ↓ metadata에 저장
Google Sheets
    ↓ combinationKey 컬럼에 저장
N8N (보상 업데이트 시)
    ↓ combination_key 읽어서
HFBPO /reward
    ↓ 학습 완료!
```

## 배포 정보

| 항목 | 값 |
|------|-----|
| GCP Project | `dkdk-474008` |
| Service Name | `hfbpo-api` |
| Region | `asia-northeast3` |
| URL | `https://hfbpo-api-7qtnitbuvq-du.a.run.app` |
| Port | `8888` |

---

Last Updated: 2025-11-28
