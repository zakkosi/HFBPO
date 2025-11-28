# HFBPO N8N 빠른 참조

바로 복사해서 N8N에 붙여넣기

---

## 엔드포인트 목록

| 메서드 | URL | 설명 |
|-------|-----|------|
| GET | `https://hfbpo-api-7qtnitbuvq-du.a.run.app/generate?topic=한강야경` | 프롬프트 생성 |
| POST | `https://hfbpo-api-7qtnitbuvq-du.a.run.app/generate` | 프롬프트 생성 |
| POST | `https://hfbpo-api-7qtnitbuvq-du.a.run.app/calculate-reward` | 보상 계산 |
| POST | `https://hfbpo-api-7qtnitbuvq-du.a.run.app/reward` | 보상 업데이트 |
| POST | `https://hfbpo-api-7qtnitbuvq-du.a.run.app/batch-reward` | 다중 보상 업데이트 |
| GET | `https://hfbpo-api-7qtnitbuvq-du.a.run.app/stats` | 통계 조회 |
| GET | `https://hfbpo-api-7qtnitbuvq-du.a.run.app/docs` | Swagger UI |

---

## 1. 프롬프트 생성 (GET) - 가장 간단

### N8N HTTP Request 설정

```
Method: GET
URL: https://hfbpo-api-7qtnitbuvq-du.a.run.app/generate?topic={{$json.topic}}
```

### 브라우저 테스트 (복사해서 붙여넣기)

```
https://hfbpo-api-7qtnitbuvq-du.a.run.app/generate?topic=한강야경
```

```
https://hfbpo-api-7qtnitbuvq-du.a.run.app/generate?topic=서울타워
```

```
https://hfbpo-api-7qtnitbuvq-du.a.run.app/generate?topic=부산해운대
```

### 응답 예시

```json
{
  "prompt": "A sweeping aerial shot...",
  "combination_key": "han_river|zoom|romantic",
  "place": "han_river",
  "verb": "zoom",
  "scenario": "romantic",
  "estimated_reward": 0.97,
  "candidates_count": 75
}
```

---

## 2. 프롬프트 생성 (POST)

### N8N HTTP Request 설정

```
Method: POST
URL: https://hfbpo-api-7qtnitbuvq-du.a.run.app/generate
Body Content Type: JSON
Body:
{
  "topic": "{{$json.topic}}"
}
```

### curl 테스트

```bash
curl -X POST https://hfbpo-api-7qtnitbuvq-du.a.run.app/generate \
  -H "Content-Type: application/json" \
  -d '{"topic": "한강 야경"}'
```

---

## 3. 보상 계산 (POST)

YouTube Analytics → 0~1 reward 변환

### N8N HTTP Request 설정

```
Method: POST
URL: https://hfbpo-api-7qtnitbuvq-du.a.run.app/calculate-reward
Body Content Type: JSON
Body:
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

### 응답 예시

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

---

## 4. 보상 업데이트 (POST) - 학습!

### N8N HTTP Request 설정

```
Method: POST
URL: https://hfbpo-api-7qtnitbuvq-du.a.run.app/reward
Body Content Type: JSON
Body:
{
  "combination_key": "{{$json.combinationKey}}",
  "reward": {{$json.reward}}
}
```

### curl 테스트

```bash
curl -X POST https://hfbpo-api-7qtnitbuvq-du.a.run.app/reward \
  -H "Content-Type: application/json" \
  -d '{"combination_key": "han_river|zoom|romantic", "reward": 0.72}'
```

### 응답 예시

```json
{
  "success": true,
  "message": "보상 0.72 적용됨",
  "combination_key": "han_river|zoom|romantic",
  "new_alpha": 1.72,
  "new_beta": 1.28
}
```

---

## 5. 다중 보상 업데이트 (POST)

### N8N HTTP Request 설정

```
Method: POST
URL: https://hfbpo-api-7qtnitbuvq-du.a.run.app/batch-reward
Body Content Type: JSON
Body:
{
  "rewards": [
    {"combination_key": "{{$json.items[0].combinationKey}}", "reward": {{$json.items[0].reward}}},
    {"combination_key": "{{$json.items[1].combinationKey}}", "reward": {{$json.items[1].reward}}}
  ]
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

## 6. 통계 조회 (GET)

### N8N HTTP Request 설정

```
Method: GET
URL: https://hfbpo-api-7qtnitbuvq-du.a.run.app/stats
```

### 브라우저 테스트

```
https://hfbpo-api-7qtnitbuvq-du.a.run.app/stats
```

### 응답 예시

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

---

## N8N 워크플로우 예시

### 비디오 생성 플로우

```
[Schedule Trigger]
    ↓
[Set Node] topic = "한강 야경"
    ↓
[HTTP Request]
  - Method: GET
  - URL: https://hfbpo-api-7qtnitbuvq-du.a.run.app/generate?topic={{$json.topic}}
    ↓
[Set Node] prompt = {{$json.prompt}}, combinationKey = {{$json.combination_key}}
    ↓
[HTTP Request] ShortVideoMaker API
```

### 보상 학습 플로우

```
[Schedule Trigger]
    ↓
[HTTP Request] GET YouTube Analytics
    ↓
[HTTP Request]
  - Method: POST
  - URL: https://hfbpo-api-7qtnitbuvq-du.a.run.app/calculate-reward
  - Body: { views, likes, comments, ... }
    ↓
[HTTP Request]
  - Method: POST
  - URL: https://hfbpo-api-7qtnitbuvq-du.a.run.app/reward
  - Body: { combination_key, reward }
```

---

## combination_key 흐름

```
1. /generate 호출 → combination_key 받음 (예: "han_river|zoom|romantic")
2. ShortVideoMaker에 전달 → metadata에 저장
3. Google Sheets에 저장 → combinationKey 컬럼
4. 나중에 /reward 호출할 때 이 키 사용
```

---

## Swagger UI (API 테스트)

```
https://hfbpo-api-7qtnitbuvq-du.a.run.app/docs
```

---

Last Updated: 2025-11-28
