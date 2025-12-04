# NANO BANANA → VEO3 처리 흐름

## 개요

N8N에서 `/api/video/nano-banana/to-veo3` 엔드포인트로 요청 시 처리되는 흐름을 정리.

---

## Input 구조

```json
{
  "youtube_upload": {
    "enabled": true,
    "channelName": "ATT",
    "title": "Morning Magic: Kids Rush Into a Colorful Park",
    "privacy": "public",
    "categoryId": "22"
  },
  "elevenlabs_config": {
    "model_id": "eleven_multilingual_v2",
    "voice_settings": {
      "stability": 0.7,
      "similarity_boost": 0.8,
      "speed": 1.05,
      "style": "narration"
    }
  },
  "timeline": {
    "scenes": [
      {
        "id": "scene_1",
        "duration": 8,
        "text": "(confident) ...",
        "image_prompt": "..."
      },
      {
        "id": "scene_2",
        "duration": 8,
        "text": "(excited) ...",
        "image_prompt": "..."
      }
    ]
  }
}
```

---

## 영상 길이 처리

| 항목 | 값 | 설명 |
|------|-----|------|
| Scene 개수 | 2 | `timeline.scenes` 배열 길이 |
| Scene 당 길이 | 8초 | 각 scene의 `duration` 값 |
| 총 영상 길이 | **16초** | `sceneCount × duration` |

### 영상 길이 결정 방식

1. N8N에서 `timeline.scenes[].duration` 값으로 결정
2. VEO3는 각 scene의 duration에 맞춰 영상 생성 (보통 8초)
3. 최종 영상 = Scene 1 + Scene 2 concat

---

## TTS 처리

### nano-banana-to-veo3 모드에서 TTS 사용됨!

**VEO3 비디오 생성 후 → ElevenLabs TTS로 오디오 교체**

| 단계 | 처리 | 설명 |
|------|------|------|
| 1 | VEO3 비디오 생성 | 각 scene 별로 8초 영상 생성 |
| 2 | ElevenLabs TTS | scene.text 기반 음성 생성 |
| 3 | 오디오 교체 | VEO3 원본 오디오 → TTS 오디오 |
| 4 | Whisper 자막 | TTS 오디오에서 자막 추출 |
| 5 | Remotion 렌더링 | 자막 오버레이 추가 |

### elevenlabs_config 설정

```json
{
  "model_id": "eleven_multilingual_v2",
  "voice_settings": {
    "stability": 0.7,
    "similarity_boost": 0.8,
    "speed": 1.05,
    "style": "narration"
  },
  "voice": "pNInz6obpgDQGcFmaJgB"
}
```

| 파라미터 | 값 | 설명 |
|----------|-----|------|
| `model_id` | eleven_multilingual_v2 | 다국어 모델 |
| `stability` | 0.7 | 음성 안정성 (높을수록 일관성) |
| `similarity_boost` | 0.8 | 원본 음성 유사도 |
| `speed` | 1.05 | 음성 속도 (1.0 = 기본) |
| `style` | narration | 나레이션 스타일 |
| `voice` | pNInz6obpgDQGcFmaJgB | Adam 음성 ID |

### TTS 텍스트 소스

scene의 `text` 필드에서 가져옴:

```json
{
  "scenes": [
    {
      "id": "scene_1",
      "text": "(confident) In a vibrant galaxy...",
      "duration": 8
    }
  ]
}
```

- `(confident)`, `(excited)` 등의 감정 태그는 ElevenLabs가 해석
- 영어/한국어 모두 지원 (eleven_multilingual_v2)

---

## 처리 타임라인

```
09:20:31 | NANO BANANA → VEO3 video queued
         ↓
09:20:51 | 🎬 Starting VEO3 (Scene 1)
09:21:42 | ✅ VEO3 Scene 1 완료 (50초 소요)
09:21:42 | ✅ Video downloaded (8.1 MB)
         ↓
09:21:57 | 🎬 Starting VEO3 (Scene 2)
09:22:48 | ✅ VEO3 Scene 2 완료 (50초 소요)
09:22:48 | ✅ Video downloaded (7.6 MB)
         ↓
┌─────────────────────────────────────────┐
│  09:22:48 ~ 09:24:14 (1분 26초)         │
│  - ElevenLabs TTS 생성                  │
│  - Whisper 자막 추출                    │
│  - Remotion 렌더링 (자막 오버레이)      │
│  - FFmpeg 비디오 합성                   │
└─────────────────────────────────────────┘
         ↓
09:24:14 | ✅ Video uploaded to GCS
09:24:16 | 📊 Video logged to Sheets
09:24:17 | ✅ YouTube upload completed
09:24:18 | 📊 Sheet updated (YouTube ID: VDkEV3WZcxQ)
```

**총 소요 시간: ~4분**

### 단계별 소요 시간

| 단계 | 소요 시간 | 설명 |
|------|----------|------|
| VEO3 Scene 1 | ~50초 | Google VEO3 API |
| VEO3 Scene 2 | ~50초 | Google VEO3 API |
| TTS + 자막 + 렌더링 | ~86초 | ElevenLabs + Whisper + Remotion |
| 업로드 | ~4초 | GCS + YouTube |
| **총합** | **~4분** | |

---

## 처리 단계 요약

```
1. Request 수신
   └── N8N → /api/video/nano-banana/to-veo3

2. Queue 추가
   └── videoId 생성 (cmiinjnu000030es62mv7ajye)

3. NANO BANANA 이미지 생성
   └── 각 scene의 image_prompt로 일관된 이미지 생성

4. VEO3 비디오 생성 (scene별)
   ├── Scene 1: 8초 영상 (~50초 소요)
   └── Scene 2: 8초 영상 (~50초 소요)

5. TTS 오디오 생성
   ├── ElevenLabs TTS (scene.text 기반)
   └── Adam 음성, eleven_multilingual_v2 모델

6. 자막 생성
   └── Whisper STT로 TTS 오디오에서 자막 추출

7. 비디오 합성
   ├── VEO3 비디오 오디오 → TTS 오디오 교체
   ├── Remotion으로 자막 오버레이 추가
   └── Scene 1 + Scene 2 concat → 16초 최종 영상

8. 업로드
   ├── GCS 업로드
   ├── Google Sheets 기록
   └── YouTube 업로드 (public)
```

---

## 출력 결과

| 항목 | 값 |
|------|-----|
| videoId | `cmiinjnu000030es62mv7ajye` |
| YouTube ID | `VDkEV3WZcxQ` |
| 영상 길이 | 16초 |
| Scene 개수 | 2 |
| Privacy | public |
| Channel | ATT |

---

## N8N 설정 예시

### HTTP Request 노드

```
Method: POST
URL: https://short-video-maker-550996044521.us-central1.run.app/api/video/nano-banana/to-veo3

Body:
{
  "youtube_upload": {
    "enabled": true,
    "channelName": "ATT",
    "privacy": "public"
  },
  "timeline": {
    "scenes": [
      {"id": "scene_1", "duration": 8, "image_prompt": "..."},
      {"id": "scene_2", "duration": 8, "image_prompt": "..."}
    ]
  }
}
```

---

## 주의사항

1. **TTS 미사용**: nano-banana-to-veo3 모드에서는 `elevenlabs_config`가 있어도 TTS 생성 안함
2. **영상 길이**: scene duration 합계가 60초 이하여야 YouTube Shorts 인정
3. **VEO3 시간**: 각 scene 당 약 50초 소요 (Google API 처리 시간)
4. **Privacy**: 기본값이 `unlisted`이므로 `public` 명시 필요

---

Last Updated: 2025-11-28
