# HFBPO 배포 가이드

## 프로젝트 정보

| 항목 | 값 | 변경 시 수정 위치 |
|------|-----|------------------|
| 프로젝트 ID | `dkdk-474008` | `deploy/cloudbuild.yaml`, `deploy-gcp.sh` |
| 서비스 이름 | `hfbpo-api` | `deploy/cloudbuild.yaml`, `deploy-gcp.sh` |
| 리전 | `asia-northeast3` | `deploy/cloudbuild.yaml`, `deploy-gcp.sh` |
| 포트 | `8888` | `deploy/Dockerfile`, `deploy/cloudbuild.yaml` |

---

## Cloud Run 서비스

### 서비스 URL
```
https://hfbpo-api-7qtnitbuvq-du.a.run.app
```

### Service Account
```
550996044521-compute@developer.gserviceaccount.com
```

---

## 환경변수

### Cloud Run에 설정된 환경변수

| 변수명 | 값 | 타입 | 설정 위치 |
|--------|-----|------|----------|
| `OPENAI_API_KEY` | `sk-proj-xxx` | Secret Manager | `cloudbuild.yaml` |
| `GOOGLE_SHEETS_SPREADSHEET_ID` | `1mjCpZ-yzolphxY82Ccu4WWtoIiANJTMjUZFuleJQf5o` | 환경변수 | `cloudbuild.yaml` |

### cloudbuild.yaml 설정 부분
```yaml
- '--set-secrets'
- 'OPENAI_API_KEY=OPENAI_API_KEY:latest'
- '--set-env-vars'
- 'GOOGLE_SHEETS_SPREADSHEET_ID=1mjCpZ-yzolphxY82Ccu4WWtoIiANJTMjUZFuleJQf5o'
```

---

## GCP 설정

### 활성화된 API
```bash
gcloud services enable sheets.googleapis.com --project=dkdk-474008
gcloud services enable drive.googleapis.com --project=dkdk-474008
gcloud services enable run.googleapis.com --project=dkdk-474008
gcloud services enable cloudbuild.googleapis.com --project=dkdk-474008
```

### Secret Manager
```bash
# OPENAI_API_KEY 생성
echo -n 'sk-proj-YOUR_KEY' | gcloud secrets create OPENAI_API_KEY --data-file=- --project=dkdk-474008
```

---

## Google Sheets 설정

### 스프레드시트 정보
- **ID**: `1mjCpZ-yzolphxY82Ccu4WWtoIiANJTMjUZFuleJQf5o`
- **URL**: https://docs.google.com/spreadsheets/d/1mjCpZ-yzolphxY82Ccu4WWtoIiANJTMjUZFuleJQf5o

### 시트 컬럼 구조
| 컬럼 | 설명 |
|------|------|
| Timestamp | 생성 시간 (ISO 형식) |
| VideoID | YouTube 영상 ID |
| Prompt | 생성된 프롬프트 |
| Status | PENDING / DONE |
| CombinationKey | place\|verb\|scenario |
| Reward | 0~1 보상값 |

### Workload Identity 설정
Service Account를 Google Sheets에 **편집자**로 추가:
```
550996044521-compute@developer.gserviceaccount.com
```

---

## 배포 방법

### 방법 1: 스크립트 사용
```bash
cd /mnt/d/Data/00_Personal/YTB/HFBPO/HFBPO
./deploy-gcp.sh
```

### 방법 2: gcloud 직접 실행
```bash
gcloud builds submit \
  --config=deploy/cloudbuild.yaml \
  --project=dkdk-474008 \
  --substitutions=_TAG=v4
```

---

## API 엔드포인트

| 엔드포인트 | 메서드 | 설명 |
|-----------|--------|------|
| `/` | GET | 서비스 정보 |
| `/generate` | GET, POST | 프롬프트 생성 (Thompson Sampling) |
| `/reward` | POST | 단일 보상 업데이트 |
| `/batch-reward` | POST | 다중 보상 업데이트 |
| `/calculate-reward` | POST | Analytics → reward 변환 |
| `/update-policy` | POST | Google Sheets + Analytics 자동 피드백 |
| `/stats` | GET | 밴딧 통계 |

### 테스트 명령어
```bash
# 서비스 정보
curl https://hfbpo-api-7qtnitbuvq-du.a.run.app/

# 프롬프트 생성
curl -X POST https://hfbpo-api-7qtnitbuvq-du.a.run.app/generate \
  -H "Content-Type: application/json" \
  -d '{"topic": "한강 야경"}'

# 보상 업데이트
curl -X POST https://hfbpo-api-7qtnitbuvq-du.a.run.app/reward \
  -H "Content-Type: application/json" \
  -d '{"combination_key": "place|verb|scenario", "reward": 0.8}'

# 자동 피드백 루프
curl -X POST https://hfbpo-api-7qtnitbuvq-du.a.run.app/update-policy
```

---

## 파일 구조

```
HFBPO/
├── deploy/
│   ├── Dockerfile           # Docker 이미지 설정
│   ├── cloudbuild.yaml      # Cloud Build 설정
│   └── requirements.txt     # Python 의존성
├── src/
│   ├── api/
│   │   ├── DK/
│   │   │   └── main.py      # FastAPI 서버 (배포용)
│   │   ├── google_sheets_client.py
│   │   └── analytics_client.py
│   ├── core/
│   │   ├── rl_agent.py      # Thompson Sampling Bandit
│   │   └── reward_calculator.py
│   ├── generators/
│   │   └── rapo_generator.py
│   └── rapo/
│       └── retrieve_modifiers.py
├── data/
│   └── graph_output/        # 임베딩 & 그래프 데이터
├── deploy-gcp.sh            # 배포 스크립트
└── api.py                   # 로컬 테스트용 서버
```

---

## 프로젝트 명 변경 시 체크리스트

### 1. GCP 프로젝트 ID 변경
- [ ] `deploy/cloudbuild.yaml` - `$PROJECT_ID` 또는 substitutions
- [ ] `deploy-gcp.sh` - `PROJECT_ID` 변수

### 2. 서비스 이름 변경
- [ ] `deploy/cloudbuild.yaml` - `_SERVICE_NAME`
- [ ] `deploy-gcp.sh` - `SERVICE_NAME` 변수

### 3. Google Sheets ID 변경
- [ ] `deploy/cloudbuild.yaml` - `GOOGLE_SHEETS_SPREADSHEET_ID`
- [ ] 새 시트에 Service Account 편집자 추가

### 4. Secret Manager
- [ ] 새 프로젝트에 `OPENAI_API_KEY` 생성
```bash
gcloud secrets create OPENAI_API_KEY --data-file=- --project=NEW_PROJECT_ID
```

### 5. API 활성화
```bash
gcloud services enable sheets.googleapis.com --project=NEW_PROJECT_ID
gcloud services enable drive.googleapis.com --project=NEW_PROJECT_ID
gcloud services enable run.googleapis.com --project=NEW_PROJECT_ID
gcloud services enable cloudbuild.googleapis.com --project=NEW_PROJECT_ID
```

---

## 강화학습 데이터 흐름

```
┌─────────────────────────────────────────────────────────────┐
│                        /generate                             │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐   │
│  │ graph_output │ → │ Thompson     │ → │ GPT 프롬프트  │   │
│  │ (로컬 파일)   │    │ Sampling     │    │ 생성         │   │
│  └──────────────┘    └──────────────┘    └──────────────┘   │
└─────────────────────────────────────────────────────────────┘
                              ↓
                    rapo_bandit_state.json (alpha/beta 저장)
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                      /update-policy                          │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐   │
│  │ Google       │ → │ YouTube      │ → │ Bandit       │   │
│  │ Sheets       │    │ Analytics    │    │ 업데이트     │   │
│  │ (PENDING)    │    │ (성과 수집)   │    │ (학습)       │   │
│  └──────────────┘    └──────────────┘    └──────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## 버전 히스토리

| 버전 | 날짜 | 변경 내용 |
|------|------|----------|
| v1 | 2025-11-28 | 초기 배포 |
| v2 | 2025-12-03 | /update-policy 추가, Google Sheets 환경변수 |
| v3 | 2025-12-03 | Workload Identity 적용 (google-auth) |
