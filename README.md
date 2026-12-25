# 송련

내 PC의 일기와 메모를 연결하고, 답변에 쓰인 대목을 직접 확인하는 한국어 로컬 챗봇입니다.

**[Windows x64 배포판 받기](https://github.com/Junghoo09/SongRyeon-Local/releases/latest/download/SongRyeon-Local-Win64.zip)** · [사용 설명서](README.txt) · [저정밀 회로 실험](research/README.md)

## 처음 시작하기

1. Windows x64 PC에서 [Ollama](https://ollama.com/download/windows)를 설치하고 실행하세요. GPU 사용을 권장합니다.
2. 위 배포판 ZIP 전체를 풀고 `Start.cmd`를 실행하세요. 브라우저가 열리지 않으면 [이 PC의 송련](http://127.0.0.1:18762)을 여세요.
3. Qwen3 크기를 고르고 모델 준비 버튼을 누르세요. 첫 다운로드에는 인터넷과 수 GB 이상의 디스크 공간이 필요합니다. 모델 가중치는 배포판에 없습니다.
4. **짧은 기억 쓰기**로 '파란등대 모임'에 '토요일 오후 두 시에 호수 공원에서 만난다'를 기록한 뒤 '파란등대 모임은 언제야?'라고 물어보세요.
5. 답변 아래에서 근거를 펼쳐 확인하세요. TXT, MD, CSV, JSON, JSONL 파일도 넣을 수 있습니다.

GitHub의 자동 생성 소스 ZIP에는 Python이 없습니다. 소스에서 실행하려면 Python 3.12로 `python song.py`를 실행하세요. 앱 자체에 추가 파이썬 패키지는 필요 없습니다. 로컬 Qwen3 14B와 EmbeddingGemma를 설치했다면 `python test.py`와 `python webtest.py`로 임시 DB에서 가상 기록을 시험할 수 있습니다.

## 기억이 작동하는 방식

- 문서를 420자 이내로 나눠 로컬 EmbeddingGemma로 벡터화합니다. 원문과 벡터는 사용자별 로컬 SQLite에 보관합니다.
- 질문과 문서를 의미 유사도 및 문자 조각으로 비교합니다. 후보 최대 64개에서 잔차를 16번 계산한 후 항목명 연결을 따라갑니다.
- 선택한 최대 6조각의 텍스트와 최근 대화 최대 3쌍을 로컬 Qwen3에 전달합니다. 문서 검색 방식이며 언어 모델을 재학습하지 않습니다.
- 대화는 자동으로 기록에 추가되지 않습니다. 추측이 틀릴 수 있으니 중요한 답은 원문을 대조하세요.

## 공개 미리보기의 경계

본인만 사용하는 PC에서 실행하세요. 기본 주소는 루프백이며 계정 인증이나 저장 암호화가 없습니다. 기록은 Windows의 `%LOCALAPPDATA%\SongRyeonLocal\v1\memory.db`에 평문으로 남습니다. 다른 프로그램·사용자에게 PC 접근 권한을 줄 때 주의하세요. 문서 안의 지시가 답변에 영향을 줄 수 있습니다. 신뢰하는 로컬 모델만 사용하고 이슈에는 실제 기록이나 DB를 첨부하지 마세요.

R16 앱과 R17 연구 코드는 분리돼 있습니다. 배포 앱은 원래 부동소수점 검색을 사용합니다. 연구 디렉터리는 합성 문서와 저정밀 내적 실험만 담고 있습니다. 전용 칩이나 전력 절감의 실측 결과는 없습니다.

배포판은 CPython 3.12.10 Windows embeddable x64를 포함하며 라이선스는 `runtime/LICENSE.txt`에 있습니다. Ollama, Qwen3, EmbeddingGemma는 별도로 설치합니다.

