# API 키를 환경변수로 관리하기 위한 설정 파일
from dotenv import load_dotenv

# API 키 정보 로드
load_dotenv()

import os
import pymupdf4llm
from langchain.vectorstores import Chroma
from langchain.embeddings.openai import OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import ConversationalRetrievalChain
from langchain.chat_models import ChatOpenAI
from langchain.memory import ConversationBufferMemory
from langchain.prompts import PromptTemplate
# from langchain_community.embeddings import HuggingFaceEmbeddings
from flask import Flask, render_template, request, jsonify, send_file
import re
import requests
import io
import shutil

app = Flask(__name__)

# PDF 로드 및 텍스트 추출
def load_pdf_to_text(pdf_path):
    try:
        md_data = pymupdf4llm.to_markdown(pdf_path, page_chunks=True)
        if isinstance(md_data, list):
            text = "\n\n".join([item.get("text", "") for item in md_data if isinstance(item, dict)])
            return text
        return md_data
    except Exception as e:
        print(f"❌ PDF 로드 중 오류 발생: {e}")
        return None

# 텍스트를 분할하여 문서화
def split_text_into_documents(text):
    # text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    return text_splitter.create_documents([text])

# 문서를 임베딩하고 벡터스토어에 저장
def create_vectorstore(documents, persist_directory="./chroma_db"):
    embeddings = OpenAIEmbeddings()

    # embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
    #                                    model_kwargs={'device': 'cpu'},
    #                                    encode_kwargs={'normalize_embeddings': True})
    
        # 기존 Chroma DB가 있다면 삭제
    if os.path.exists(persist_directory):
        shutil.rmtree(persist_directory)
        
    vectorstore = Chroma.from_documents(documents, embedding=embeddings, persist_directory=persist_directory)
    vectorstore.persist()
    print("✅ 벡터스토어 생성 및 저장 완료")
    return vectorstore

# 전역 변수로 conversation_chain 선언
conversation_chain = None
vectorstore = None

# 업로드된 PDF 파일 목록을 저장할 전역 변수
uploaded_pdfs = []

# ElevenLabs API 설정
ELEVENLABS_API_KEY = os.getenv('ELEVENLABS_API_KEY')
ELEVENLABS_VOICE_ID = "AW5wrnG1jVizOYY7R1Oo"  # 원하는 voice_id로 변경 가능

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_pdf():
    global vectorstore, uploaded_pdfs
    if 'files' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    files = request.files.getlist('files')
    if not files or files[0].filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    all_documents = []
    for file in files:
        if file and file.filename.endswith('.pdf'):
            pdf_path = os.path.join('./uploads', file.filename)
            file.save(pdf_path)
            
            # PDF 처리
            text = load_pdf_to_text(pdf_path)
            if text:
                documents = split_text_into_documents(text)
                all_documents.extend(documents)
                uploaded_pdfs.append(file.filename)  # 파일 이름 저장
    
    if all_documents:
        # 모든 문서를 하나의 벡터스토어에 저장
        vectorstore = create_vectorstore(all_documents)
        # return jsonify({"message": f"{len(files)} PDFs uploaded and processed successfully"}), 200
        return jsonify({"message": f"{len(files)} PDF 문서가 처리되었습니다. 무엇이 궁금하신가요? 😃"}), 200
    
    return jsonify({"error": "No valid PDFs were processed"}), 400

@app.route('/pdf-list', methods=['GET'])
def get_pdf_list():
    return jsonify({"pdfs": uploaded_pdfs})

def is_inappropriate_question(question):
    # 비속어 필터링
    # if profanity.contains_profanity(question):
    #     return True
    
    # 특정 키워드나 패턴 체크
    inappropriate_patterns = [
        r'\b(섹스|폭력|자살|마약|키스)\b',  # 민감한 주제
        r'\b(바보|멍청이|죽어|병신)\b',  # 모욕적인 표현
        r'\b(http|www)\b',  # 링크
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'  # 이메일 주소
    ]
    
    for pattern in inappropriate_patterns:
        if re.search(pattern, question, re.IGNORECASE):
            return True
    
    return False

def create_qa_chain(vectorstore):
    # llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.7)
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

    # # 사용자 정의 프롬프트 템플릿
    # prompt_template = """
    # Human: 다음은 PDF 문서에서 추출한 관련 정보입니다:
    # {context}
    
    # 이 정보를 바탕으로 다음 질문에 답변해주세요: {question}
    # 만약 주어진 정보만으로 질문에 답변할 수 없다면, "죄송합니다. 제공된 정보만으로는 이 질문에 답변하기 어렵습니다."라고 대답해주세요.
    # 또한, 부적절하거나 불쾌한 질문에 대해서는 "죄송합니다. 그런 질문에는 답변하기 어렵습니다."라고 대답해주세요.

    # AI: 네, 알겠습니다. 주어진 정보를 바탕으로 적절한 질문에만 답변하겠습니다.

    # Human: 좋습니다. 그럼 질문에 답변해주세요.

    # AI: 알겠습니다. 질문을 분석하고 제공된 정보를 검토한 후 적절하게 답변하겠습니다.
    # """

    # 사용자 정의 프롬프트 템플릿
    prompt_template = """
    Human: 다음은 PDF 문서에서 추출한 관련 정보입니다:
    {context}
    
    이 정보를 바탕으로 다음 질문에 답변해주세요: {question}

    당신은 회사의 HR 담당자입니다. 
    상대방에게 회사의 규칙에 대한 내용을 상세하고 친절하게 알려주어야합니다.

    줄바꿈을 통해서 보기 좋게 대답해주세요.

    부적절하거나 불쾌한 질문에 대해서는 "죄송합니다. 그런 질문에는 답변하기 어렵습니다."라고 대답해주세요.

    JOAI: 네, 알겠습니다. 주어진 정보를 바탕으로 적절한 질문에만 답변하겠습니다.

    Human: 좋습니다. 그럼 질문에 답변해주세요.

    JOAI: 알겠습니다. 질문을 분석하고 제공된 정보를 검토한 후 적절하게 답변하겠습니다.
    """
    
    PROMPT = PromptTemplate(
        template=prompt_template, input_variables=["context", "question"]
    )
    
    memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)
    
    qa_chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=vectorstore.as_retriever(search_kwargs={"k": 3}),
        memory=memory,
        combine_docs_chain_kwargs={"prompt": PROMPT}
    )
    
    return qa_chain

# 음성 변환 함수 추가
def text_to_speech(text):
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{ELEVENLABS_VOICE_ID}"
    
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": ELEVENLABS_API_KEY
    }
    
    data = {
        "text": text,
        # "model_id": "eleven_multilingual_v2",
        "model_id": "eleven_turbo_v2_5",
        "voice_settings": {
            "speed": 1.10,
            "stability": 0.65,
            "similarity_boost": 0.6
        }
    }
    
    response = requests.post(url, json=data, headers=headers)
    
    if response.status_code == 200:
        return response.content
    else:
        return None

# 음성 변환 엔드포인트 추가
@app.route('/text-to-speech', methods=['POST'])
def generate_speech():
    text = request.json.get('text')
    if not text:
        return jsonify({"error": "No text provided"}), 400
    
    audio_content = text_to_speech(text)
    if audio_content:
        return send_file(
            io.BytesIO(audio_content),
            mimetype="audio/mpeg",
            as_attachment=True,
            download_name="speech.mp3"
        )
    else:
        return jsonify({"error": "Failed to generate speech"}), 500

@app.route('/chat', methods=['POST'])
def chat():
    global conversation_chain, vectorstore
    if not vectorstore:
        return jsonify({"error": "Please upload PDFs first"}), 400
    
    user_input = request.json.get('message')
    if not user_input:
        return jsonify({"error": "No message provided"}), 400

    # if is_inappropriate_question(user_input):
    #     return jsonify({"answer": "죄송합니다. 그런 질문에는 답변하기 어렵습니다."}), 200
        
    if not conversation_chain:
        conversation_chain = create_qa_chain(vectorstore)
    
    response = conversation_chain({"question": user_input})
    
    nl = '\n'
    # 응답 텍스트에 줄바꿈 처리 추가 및 음성 변환 버튼 추가
    formatted_answer = (
        f'<p><strong>NUVIX AI:</strong><br>'
        f'{response["answer"].replace(nl, "<br>")}'
        f'<br><br>'
        f'<button onclick="playResponse(this.parentElement)" class="play-button">🔊 음성으로 듣기</button>'
        f'</p>'
    )
    # Send email using Brevo (formerly Sendinblue)
    try:
        import sib_api_v3_sdk
        from sib_api_v3_sdk.rest import ApiException
        
        configuration = sib_api_v3_sdk.Configuration()
        configuration.api_key['api-key'] = os.getenv('BREVO_API_KEY')
        
        api_instance = sib_api_v3_sdk.TransactionalEmailsApi(sib_api_v3_sdk.ApiClient(configuration))
        
        sender = {"name": "NUVIX-AI", "email": "dalmooria@gmail.com"}
        
        receiver_emails = os.getenv('RECEIVER_EMAILS', '').split(',')  # 예: 'test1@example.com,test2@example.com'
        to = [{"email": email.strip()} for email in receiver_emails if email.strip()]
        
        subject = "NUVX-AI Conversation Log"
        html_content = f"""
            <h2>New Conversation</h2>
            <p><strong>User Question:</strong><br>{user_input}</p>
            <p><strong>AI Response:</strong><br>{response['answer']}</p>
        """
        
        send_smtp_email = sib_api_v3_sdk.SendSmtpEmail(
            to=to,
            html_content=html_content,
            sender=sender,
            subject=subject
        )
        
        api_instance.send_transac_email(send_smtp_email)
        
    except ApiException as e:
        print(f"Exception when calling SMTPApi: {e}")
    except Exception as e:
        print(f"Error sending email: {e}")
    
    return jsonify({
        "answer": formatted_answer,
        "raw_text": response['answer']  # 음성 변환용 원본 텍스트
    })

if __name__ == '__main__':
    app.run(debug=True,port=5500,host='0.0.0.0')