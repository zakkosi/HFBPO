# HFBPO N8N API 가이드

## Base URL

```
https://hfbpo-api-7qtnitbuvq-du.a.run.app
 https://hfbpo-api-7qtnitbuvq-du.a.run.app/generate
  https://hfbpo-api-7qtnitbuvq-du.a.run.app/calculate-reward
  https://hfbpo-api-7qtnitbuvq-du.a.run.app/batch-reward
  https://hfbpo-api-7qtnitbuvq-du.a.run.app/stats
  https://hfbpo-api-7qtnitbuvq-du.a.run.app/docs 

  
  
  

```

---s://hfbpo-api-7qtnitbuvq-du.a.run.app/reward
  http

## 엔드포인트 요약

| 메서드 | 엔드포인트 | 설명 |
|-------|-----------|------|
| GET | `/` | 서비스 정보 |
| POST | `/generate` | 토픽 → 프롬프트 생성 |
| POST | `/reward` | 단일 보상 업데이트 |
| POST | `/batch-reward` | 다중 보상 업데이트 |
| POST | `/calculate-reward` | Analytics → reward 변환 |
| GET | `/stats` | 학습 통계 |
| GET | `/docs` | Swagger UI |

---

## 1. POST /generate - 프롬프트 생성

토픽을 입력하면 최적화된 프롬프트 반환

### Full URL
```
https://hfbpo-api-7qtnitbuvq-du.a.run.app/generate
```

### Request
```json
{
  "topic": "한강 야경"
}
```

### Response
```json
{
  "prompt": "A breathtaking night at Han River...",
  "combination_key": "han_river|zoom|romantic",
  "place": "han_river",
  "verb": "zoom",
  "scenario": "romantic",
  "estimated_reward": 0.72,
  "candidates_count": 75
}
```

### N8N HTTP Request 설정

| 필드 | 값 |
|------|-----|
| Method | POST |
| URL | `https://hfbpo-api-7qtnitbuvq-du.a.run.app/generate` |
| Body Content Type | JSON |
| Body | `{"topic": "{{$json.topic}}"}` |

### curl 테스트
```bash
curl -X POST https://hfbpo-api-7qtnitbuvq-du.a.run.app/generate \
  -H "Content-Type: application/json" \
  -d '{"topic": "한강 야경"}'
```

---

## 2. POST /calculate-reward - 보상 계산

YouTube Analytics 데이터를 0~1 reward로 변환

### Full URL
```
https://hfbpo-api-7qtnitbuvq-du.a.run.app/calculate-reward
```

### Request
```json
{
  "views": 1000,
  "likes": 50,
  "comments": 10,
  "shares": 5,
  "average_watch_percentage": 65,
  "subscribers_gained": 3
}
```

### Response
```json
{
  "reward": 0.72,
  "breakdown": {
    "ctr_score": 0.20,
    "watch_score": 0.26,
    "engagement_score": 0.20,
    "growth_score": 0.06
  }
}
```

### N8N HTTP Request 설정

| 필드 | 값 |
|------|-----|
| Method | POST |
| URL | `https://hfbpo-api-7qtnitbuvq-du.a.run.app/calculate-reward` |
| Body Content Type | JSON |
| Body | (아래 참조) |

```json
{
  "views": {{$json.views}},
  "likes": {{$json.likes}},
  "comments": {{$json.comments}},
  "shares": {{$json.shares}},
  "average_watch_percentage": {{$json.averageViewPercentage}},
  "subscribers_gained": {{$json.subscribersGained}}
}
```

### curl 테스트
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

---

## 3. POST /reward - 보상 업데이트

계산된 reward를 Bandit에 적용 (학습)

### Full URL
```
https://hfbpo-api-7qtnitbuvq-du.a.run.app/reward
```

### Request
```json
{
  "combination_key": "han_river|zoom|romantic",
  "reward": 0.72
}
```

### Response
```json
{
  "success": true,
  "message": "보상 0.72 적용됨",
  "combination_key": "han_river|zoom|romantic",
  "new_alpha": 1.72,
  "new_beta": 1.28
}
```

### N8N HTTP Request 설정

| 필드 | 값 |
|------|-----|
| Method | POST |
| URL | `https://hfbpo-api-7qtnitbuvq-du.a.run.app/reward` |
| Body Content Type | JSON |
| Body | `{"combination_key": "{{$json.combinationKey}}", "reward": {{$json.reward}}}` |

### curl 테스트
```bash
curl -X POST https://hfbpo-api-7qtnitbuvq-du.a.run.app/reward \
  -H "Content-Type: application/json" \
  -d '{"combination_key": "han_river|zoom|romantic", "reward": 0.72}'
```

---

## 4. POST /batch-reward - 다중 보상 업데이트

여러 비디오 한번에 업데이트

### Full URL
```
https://hfbpo-api-7qtnitbuvq-du.a.run.app/batch-reward
```

### Request
```json
{
  "rewards": [
    {"combination_key": "han_river|zoom|romantic", "reward": 0.72},
    {"combination_key": "namsan|dolly|dreamy", "reward": 0.65}
  ]
}
```

### Response
```json
{
  "success": true,
  "updated_count": 2,
  "failed": []
}
```

### curl 테스트
```bash
curl -X POST https://hfbpo-api-7qtnitbuvq-du.a.run.app/batch-reward \
  -H "Content-Type: application/json" \
  -d '{
    "rewards": [
      {"combination_key": "han_river|zoom|romantic", "reward": 0.72},
      {"combination_key": "namsan|dolly|dreamy", "reward": 0.65}
    ]
  }'
```

---

## 5. GET /stats - 통계 조회

학습된 조합 통계

### Full URL
```
https://hfbpo-api-7qtnitbuvq-du.a.run.app/stats
```

### Response
```json
{
  "total_learned_combinations": 15,
  "retriever_stats": {
    "places": 153,
    "verbs": 62,
    "scenarios": 81
  },
  "top_10": [
    {"combination": "han_river|zoom|romantic", "expected_reward": 0.85}
  ]
}
```

### curl 테스트
```bash
curl https://hfbpo-api-7qtnitbuvq-du.a.run.app/stats
```

---

## N8N 워크플로우 예시

### 워크플로우 1: 비디오 생성

```
[Schedule Trigger] 매일 10:00
        ↓
[Set] topic = "오늘의 토픽"
        ↓
[HTTP Request] POST https://hfbpo-api-7qtnitbuvq-du.a.run.app/generate
        ↓
[Set] prompt, combination_key 추출
        ↓
[HTTP Request] POST ShortVideoMaker /api/video/consistent-shorts
        ↓
[Slack] 완료 알림
```

### 워크플로우 2: 보상 학습

```
[Schedule Trigger] 매일 18:00
        ↓
[HTTP Request] GET ShortVideoMaker /api/sheet/videos
        ↓
[Loop] 각 비디오
        ↓
    [HTTP Request] GET YouTube Analytics
        ↓
    [HTTP Request] POST https://hfbpo-api-7qtnitbuvq-du.a.run.app/calculate-reward
        ↓
    [HTTP Request] POST https://hfbpo-api-7qtnitbuvq-du.a.run.app/reward
        ↓
[Slack] 완료 알림
```

---

## combination_key 흐름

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
    ↓ Thompson Sampling 학습!
```

---

## Swagger 문서

```
https://hfbpo-api-7qtnitbuvq-du.a.run.app/docs
```

---

## 배포 정보

| 항목 | 값 |
|------|-----|
| GCP Project | `dkdk-474008` |
| Service Name | `hfbpo-api` |
| Region | `asia-northeast3` |
| URL | `https://hfbpo-api-7qtnitbuvq-du.a.run.app` |

---

Last Updated: 2025-11-28
