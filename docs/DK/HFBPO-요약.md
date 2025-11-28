# HFBPO 프로젝트 요약

> **HFBPO** = Human Feedback Bandit Prompt Optimization

## 1. 프로젝트 개요

AI 동영상 생성(VEO3, NanoBanana)을 위한 **프롬프트 자동 최적화 시스템**.
강화학습(Multi-Armed Bandit)을 사용해 YouTube 성과 데이터 기반으로 최적의 프롬프트 조합을 학습한다.

### 핵심 아이디어
- 수동 프롬프트 작성 대신, 시스템이 YouTube 성과 데이터로부터 학습
- 어떤 프롬프트 요소(장소, 카메라 동작, 분위기)가 좋은 성과를 내는지 자동 파악
- 학습 결과를 바탕으로 점점 더 나은 프롬프트 생성

---

## 2. 시스템 아키텍처

### 작동 흐름 (RAPO 파이프라인)

```
┌─────────────┐
│  토픽 입력   │  예: "한강 야경"
└──────┬──────┘
       ▼
┌─────────────────────────────────────┐
│ [RETRIEVAL] ModifierRetriever       │
│ - 토픽과 관련된 후보 검색            │
│ - 3개 장소 × 5개 동사 × 5개 시나리오  │
│ - 총 75개 조합 생성                  │
└──────┬──────────────────────────────┘
       ▼
┌─────────────────────────────────────┐
│ [SELECTION] RapoBanditAgent         │
│ - Thompson Sampling으로 최적 조합 선택│
│ - 학습된 가중치 기반 확률적 선택      │
└──────┬──────────────────────────────┘
       ▼
┌─────────────────────────────────────┐
│ [GENERATION] RapoGenerator          │
│ - GPT로 자연스러운 프롬프트 작성      │
└──────┬──────────────────────────────┘
       ▼
┌─────────────────────────────────────┐
│ N8N → 영상생성 → YouTube 업로드      │
└──────┬──────────────────────────────┘
       ▼
┌─────────────────────────────────────┐
│ [FEEDBACK] 성과 측정 → Bandit 업데이트│
│ - CTR, 시청시간, 참여도 등 수집       │
│ - 보상값으로 변환 후 가중치 업데이트   │
└─────────────────────────────────────┘
```

---

## 3. 기술 스택

| 구분 | 기술 |
|------|------|
| API 서버 | FastAPI + Uvicorn |
| 강화학습 | Thompson Sampling (Beta 분포) |
| 임베딩 | OpenAI `text-embedding-3-small` |
| 그래프 | NetworkX |
| 데이터 처리 | Pandas, NumPy |
| 외부 연동 | N8N webhook, Google Sheets API, YouTube Analytics API |
| LLM | GPT-4o-mini (프롬프트 다듬기용) |

---

## 4. 핵심 컴포넌트

### 4.1 메인 모듈

| 파일 | 역할 |
|------|------|
| `api.py` | REST API 서버 (generate, reward, stats) |
| `main.py` | CLI 인터페이스 |
| `src/generators/rapo_generator.py` | 메인 오케스트레이터 |
| `src/rapo/retrieve_modifiers.py` | 시맨틱 검색 엔진 |
| `src/core/rl_agent.py` | Thompson Sampling Bandit |
| `src/core/reward_calculator.py` | 성과 지표 → 보상값 변환 |

### 4.2 연동 모듈

| 파일 | 역할 |
|------|------|
| `src/api/server.py` | 대안 API 서버 (Sheets 연동 포함) |
| `src/api/google_sheets_client.py` | Google Sheets 연동 |
| `src/api/analytics_client.py` | YouTube Analytics 연동 |
| `src/ytb_client.py` | YTB Node.js 서버 통신 |

### 4.3 데이터 전처리

| 파일 | 역할 |
|------|------|
| `src/rapo/construct_graph.py` | CSV → 그래프 + 임베딩 생성 (1회성) |
| `data/graph_test1.csv` | 원본 데이터 (78개 예시) |
| `data/graph_output/` | 사전 계산된 임베딩 & 그래프 |

---

## 5. 데이터 구조

### 5.1 사전 계산 데이터 (`data/graph_output/`)

```
data/graph_output/
├── place_to_idx.json          # 장소 딕셔너리 (153개)
├── verb_to_idx.json           # 동사 딕셔너리 (62개)
├── scenario_to_idx.json       # 시나리오 딕셔너리 (81개)
├── place_embed.json           # 장소 임베딩 (384차원)
├── verb_words_embed.json      # 동사 임베딩
├── scenario_words_embed.json  # 시나리오 임베딩
├── graph_place_verb.graphml   # 장소↔동사 그래프 (333 edges)
├── graph_place_scene.graphml  # 장소↔시나리오 그래프 (358 edges)
└── data_info.json             # 통계 정보
```

### 5.2 학습 상태 (`rapo_bandit_state.json`)

```json
{
  "honeymoon suite|pans across|magical ambiance": {
    "alpha": 5.2,
    "beta": 1.8
  },
  "han river|dolly in|romantic": {
    "alpha": 3.1,
    "beta": 2.4
  }
}
```

---

## 6. API 엔드포인트

### 6.1 `api.py` (메인)

| 메서드 | 경로 | 설명 |
|--------|------|------|
| POST | `/generate` | 프롬프트 생성 (N8N 전송 옵션) |
| POST | `/reward` | 보상 피드백 수신 |
| GET | `/stats` | 상위 조합 통계 조회 |

### 6.2 요청/응답 예시

```bash
# 프롬프트 생성
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"topic": "한강 야경", "send_to_n8n": true}'

# 응답
{
  "prompt": "A dreamlike urban landscape...",
  "combination_key": "han river|dolly in|romantic",
  "place": "han river",
  "verb": "dolly in",
  "scenario": "romantic",
  "estimated_reward": 0.581,
  "candidates_count": 75,
  "n8n_sent": true
}
```

---

## 7. 강화학습: Thompson Sampling

### 알고리즘 원리

```python
# 각 조합별로:
alpha = 성공 횟수 (좋은 성과)
beta = 실패 횟수 (나쁜 성과)

# Beta 분포에서 샘플링
sampled_value = random.beta(alpha, beta)

# 가장 높은 샘플값을 가진 조합 선택
best = argmax(sampled_values)

# YouTube 성과 측정 후 업데이트 (reward: 0~1)
alpha += reward
beta += (1 - reward)
```

### 왜 Thompson Sampling인가?
- **탐색(Exploration)**: 불확실한 조합도 시도
- **활용(Exploitation)**: 검증된 좋은 조합 선호
- 데이터가 쌓일수록 자동으로 균형 조절

---

## 8. 보상 계산 공식

YouTube 성과 지표를 0~1 보상값으로 변환:

```
보상 = 0.20 × CTR
     + 0.40 × 시청시간비율
     + 0.20 × 참여도(좋아요/댓글/공유)
     + 0.10 × 감정점수
     + 0.10 × 구독자증가율
```

---

## 9. RAPO의 혁신점

### 기존 방식의 문제
- 765개 스타일 조합 중 **랜덤** 선택
- 입력: "한강 야경" → 출력: "princess bedroom + anime style" (무관함)

### RAPO 해결책
1. **검색(Retrieval)**: 토픽 임베딩과 유사한 후보만 필터링
2. **선택(Selection)**: 필터링된 75개 중 Bandit이 최적 선택
3. **생성(Generation)**: GPT가 자연스러운 문장으로 다듬기

---

## 10. 프로젝트 구조

```
HFBPO/
├── api.py                    # 메인 REST API
├── main.py                   # CLI 인터페이스
├── requirements.txt          # 의존성
├── src/
│   ├── rapo/
│   │   ├── construct_graph.py    # 그래프 빌더 (1회성)
│   │   └── retrieve_modifiers.py # 시맨틱 검색
│   ├── core/
│   │   ├── rl_agent.py           # Thompson Sampling
│   │   └── reward_calculator.py  # 보상 계산
│   ├── generators/
│   │   ├── rapo_generator.py     # 메인 생성기
│   │   └── gpt_generator.py      # GPT 폴백
│   ├── api/
│   │   ├── server.py             # 대안 API
│   │   ├── google_sheets_client.py
│   │   └── analytics_client.py
│   └── ytb_client.py             # YTB 서버 클라이언트
├── data/
│   ├── graph_test1.csv           # 원본 데이터
│   └── graph_output/             # 임베딩 & 그래프
└── docs/
    └── DK/                       # 문서
```

---

## 11. 환경 변수

```env
OPENAI_API_KEY=sk-...           # 임베딩 & GPT용
N8N_WEBHOOK_URL=https://...     # N8N 트리거
YOUTUBE_API_KEY=...             # Analytics API
GOOGLE_SHEETS_CREDENTIALS_JSON  # 서비스 계정
```

---

## 12. 실행 방법

### CLI 모드
```bash
python main.py
# 토픽 입력: 디즈니 공주 신혼방 투어
# → 프롬프트 생성 → N8N 전송 여부 선택
```

### API 서버 모드
```bash
uvicorn api:app --reload --port 8000
```

---

## 요약

HFBPO는 **YouTube 동영상 프롬프트 최적화를 위한 강화학습 시스템**이다.

1. **시맨틱 검색**으로 토픽 관련 프롬프트 요소 추출
2. **Thompson Sampling**으로 최적 조합 선택
3. **GPT**로 자연스러운 프롬프트 생성
4. **YouTube Analytics 피드백**으로 지속적 학습

**목표**: 토픽 → 프롬프트 → 영상 → YouTube → 성과 측정 → 학습 → 더 나은 프롬프트
