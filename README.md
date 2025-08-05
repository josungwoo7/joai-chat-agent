# JOAI Chat Agent (jo-ai)

JOAI Chat Agent는 PDF 문서를 기반으로 한 RAG(Retrieval-Augmented Generation) 시스템을 활용한 AI 챗봇입니다. HR 담당자 역할을 하며, 업로드된 PDF 문서의 내용을 바탕으로 질문에 답변하고, 음성으로도 응답을 제공합니다.

## 🚀 주요 기능

- **PDF 문서 처리**: 다중 PDF 파일 업로드 및 텍스트 추출
- **RAG 기반 질의응답**: 업로드된 문서를 기반으로 한 정확한 답변 제공
- **음성 답변**: ElevenLabs API를 통한 텍스트-음성 변환(TTS)
- **대화 기록**: 모든 대화 내용을 이메일로 자동 전송
- **웹 인터페이스**: 사용자 친화적인 Bootstrap 기반 UI

## 🛠 기술 스택

### Backend
- **Python 3.x**
- **Flask**: 웹 애플리케이션 프레임워크
- **LangChain**: LLM 체인 및 RAG 구현
- **ChromaDB**: 벡터 데이터베이스
- **OpenAI GPT-4o-mini**: 언어 모델
- **OpenAI Embeddings**: 텍스트 임베딩

### 외부 API
- **OpenAI API**: 언어 모델 및 임베딩
- **ElevenLabs API**: 텍스트-음성 변환
- **Brevo (Sendinblue)**: 이메일 전송

### Frontend
- **HTML5/CSS3**
- **Bootstrap 5.3**: UI 프레임워크
- **jQuery**: JavaScript 라이브러리
- **Bootstrap Icons**: 아이콘

### 문서 처리
- **pymupdf4llm**: PDF 텍스트 추출

## 📋 요구사항

### Python 패키지
```
dotenv
pymupdf4llm
flask
requests
sib_api_v3_sdk
langchain-community==0.3.19
langchain-core==0.3.44
langchain-text-splitters==0.3.6
langchain-teddynote==0.3.42
chromadb==0.6.3
```

### 환경 변수
`env.sample` 파일을 참고하여 `.env` 파일에 다음 API 키들을 설정해야 합니다:
```env
OPENAI_API_KEY=your_openai_api_key
ELEVENLABS_API_KEY=your_elevenlabs_api_key
BREVO_API_KEY=your_brevo_api_key
RECEIVER_EMAILS=email1@example.com,email2@example.com
```

## 🔧 설치 및 실행

### 1. 저장소 클론
```bash
git clone https://github.com/yourusername/jo-ai.git
cd jo-ai
```

### 2. 가상환경 생성 및 활성화
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 3. 패키지 설치
```bash
pip install -r requirements.txt
```

### 4. 환경 변수 설정
`env.sample` 파일을 `.env`로 복사하고 실제 API 키들을 설정합니다:
```bash
cp env.sample .env
```
그런 다음 `.env` 파일을 편집하여 실제 API 키들을 입력합니다.

### 5. 애플리케이션 실행
```bash
python app.py
```

애플리케이션은 `http://localhost:5500`에서 실행됩니다.

## 📖 사용 방법

### 1. PDF 업로드
- 웹 인터페이스에서 PDF 파일(들)을 선택
- "Upload" 버튼을 클릭하여 문서 처리

### 2. 질문하기
- 업로드 완료 후 채팅창에 질문 입력
- AI가 업로드된 문서를 기반으로 답변 제공

### 3. 음성 듣기
- AI 답변 옆의 "🔊 음성으로 듣기" 버튼 클릭
- ElevenLabs TTS로 생성된 음성 재생

## 🏗 프로젝트 구조

```
jo-ai/
├── app.py                 # 메인 애플리케이션
├── requirements.txt       # Python 패키지 의존성
├── Dockerfile            # Docker 설정
├── env.sample            # 환경 변수 템플릿
├── .env                  # 환경 변수 (생성 필요)
├── templates/
│   └── index.html        # 웹 인터페이스
├── uploads/              # 업로드된 PDF 저장
├── chroma_db/           # ChromaDB 벡터 데이터베이스
└── README.md
```

## 🔄 Docker 실행

```bash
# Docker 이미지 빌드
docker build -t jo-ai .

# Docker 컨테이너 실행
docker run -p 5500:5500 --env-file .env jo-ai
```

## 📧 이메일 알림

모든 대화는 자동으로 설정된 이메일 주소로 전송됩니다:
- 사용자 질문
- AI 답변
- 타임스탬프

## ⚙️ 주요 설정

### LLM 설정
- 모델: `gpt-4o-mini`
- Temperature: 0.7
- 검색 결과: 상위 3개 문서

### 문서 분할
- Chunk 크기: 500자
- Chunk 겹침: 50자

### TTS 설정
- 모델: `eleven_turbo_v2_5`
- 속도: 1.10
- 안정성: 0.65

## 🛡️ 보안 고려사항

- API 키는 환경 변수로 관리
- 부적절한 질문 필터링 기능 포함
- 업로드 파일 형식 제한 (PDF만)

## 🤝 기여하기

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 라이선스

이 프로젝트는 MIT 라이선스를 따릅니다.

## 📞 문의

문제가 있거나 문의사항이 있으시면 이슈를 등록해주세요.