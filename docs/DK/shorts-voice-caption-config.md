# YouTube Shorts 음성 & 자막 설정 가이드

## 개요

ElevenLabs TTS에 YouTube Shorts/TikTok/Instagram Reels에 최적화된 음성을 추가하고, 자막 스타일을 TikTok 스타일로 업데이트했습니다.

---

## 1. Shorts 전용 음성 (ElevenLabs)

### 여성 음성 (Female)

| 이름 | Voice ID | 특징 |
|------|----------|------|
| **Brittney** | `kPzsL2i3teMYv0FxEYQ6` | 소셜 미디어 전문, 밝고 활기참 |
| **Arfa** | `N8CqI3qXFmT0tJHnzlrq` | Reels/Shorts 최적화! 빠르고 에너지 넘침 |
| **Anika** | `ecp3DWciuUyW7BYM7II1` | Sweet & Lively, 표현력 풍부 |
| **Ashley** | `bxiObU1YDrf7lrFAyV99` | YouTube/TikTok 전용, 젊고 활기참 |

### 남성 음성 (Male)

| 이름 | Voice ID | 특징 |
|------|----------|------|
| **Axl** | `baRq1qg6PxLsnSQ04d8c` | 에너지 넘침, 시네마틱, **추천!** |
| **Arthur** | `TtRFBnwQdH1k01vR0hMz` | 소셜 미디어 최적화, 다이나믹 |
| **Aiden** | `dyTPmGzuLaJM15vpN3DS` | Happy Video 전문, 밝은 목소리 |
| **Snap** | `gWaDC0oXAheKoZfljzuI` | Vibrant Energy, 짧은 콘텐츠에 적합 |
| **ASH** | `2TgCsDinEcLJ95vqmLKm` | YouTube 전문, 자연스럽고 열정적 |

### 기본 추천

- **여성**: `Arfa` - Reels/Shorts 최적화
- **남성**: `Axl` - 에너지 넘치는 시네마틱 음성

---

## 2. N8N에서 음성 지정하기

### elevenlabs_config에서 voice 지정

```json
{
  "elevenlabs_config": {
    "model_id": "eleven_multilingual_v2",
    "voice": "baRq1qg6PxLsnSQ04d8c",  // Axl voice ID
    "voice_settings": {
      "stability": 0.7,
      "similarity_boost": 0.8,
      "speed": 1.05
    }
  }
}
```

### 음성 이름으로 지정 (지원 예정)

```json
{
  "elevenlabs_config": {
    "voice_name": "Axl"
  }
}
```

---

## 3. 자막 스타일 (TikTok Style)

### 변경 사항

| 항목 | 이전 | 변경 후 |
|------|------|---------|
| 폰트 | Barlow Condensed | **Montserrat** (모던) |
| 굵기 | bold | **900** (최대 굵기) |
| 테두리 | 2px | **4px** (더 두꺼움) |
| 그림자 | 10px | **20px + 40px** (이중 그림자) |
| 하이라이트 색상 | blue | **#FFEB3B** (노란색) |
| 팝업 효과 | 없음 | **scale(1.15)** |
| 위치 (bottom) | 100px | **150px** (Shorts 안전 영역) |

### 사용 가능한 하이라이트 색상

```
yellow:  #FFEB3B  (기본값) - 에너지 넘침
green:   #00E676  - 신선함
pink:    #FF4081  - 눈에 띔
cyan:    #00BCD4  - 시원함
orange:  #FF9800  - 따뜻함
purple:  #E040FB  - 세련됨
white:   #FFFFFF  - 기본
```

### N8N에서 색상 지정

```json
{
  "video_config": {
    "captionBackgroundColor": "#FF4081",  // 핫 핑크
    "captionPosition": "bottom"
  }
}
```

---

## 4. Cloud Run 환경 변수

현재 설정:

```
TTS_PROVIDER=elevenlabs
ELEVENLABS_API_KEY=sk_5d8b001ca785fd2ea...
```

### 로컬 .env 설정

```bash
TTS_PROVIDER=elevenlabs
ELEVENLABS_API_KEY=your_api_key_here
```

---

## 5. ElevenLabs API 사용량

- **모델**: `eleven_multilingual_v2` (다국어 지원)
- **과금**: 문자 수 기반
- **한국어**: 지원됨

### 비용 최적화 팁

1. 짧은 문장 사용 (Shorts니까!)
2. 불필요한 공백/특수문자 제거
3. 감정 태그 활용: `(excited)`, `(confident)` 등

---

## 6. 테스트 예시

### N8N HTTP Request

```json
{
  "format_type": "n8n_raw",
  "title": "Test Shorts Voice",
  "video_config": {
    "orientation": "portrait",
    "captionBackgroundColor": "#FFEB3B",
    "captionPosition": "bottom"
  },
  "elevenlabs_config": {
    "voice": "baRq1qg6PxLsnSQ04d8c",
    "voice_settings": {
      "speed": 1.1
    }
  },
  "timeline": {
    "scenes": [
      {
        "id": "scene_1",
        "duration": 8,
        "text": "(excited) This is a test of the new Shorts-optimized voice!",
        "image_prompt": "modern cityscape at night"
      }
    ]
  }
}
```

---

## 7. 파일 변경 목록

### 수정된 파일

1. `src/short-creator/libraries/elevenlabs-tts/ElevenLabsTTS.ts`
   - Shorts 전용 음성 9개 추가
   - `getShortsVoices()` 메서드 추가
   - `getDefaultShortsVoice()` 메서드 추가
   - `getVoiceById()`, `getVoiceByName()` 메서드 추가

2. `src/components/videos/PortraitVideo.tsx`
   - TikTok 스타일 자막으로 변경
   - Montserrat 폰트 추가
   - 팝업 효과 및 색상 팔레트 추가
   - Shorts 안전 영역 적용

---

Last Updated: 2025-11-30
