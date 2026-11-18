# DataMirror

DataMirror는 **Chrome 확장 프로그램**에서 APK를 선택하면 MobSF 정적 분석으로 선언된 Android 권한을 읽고, 쉬운 한국어로 설명하는 프로토타입입니다. 두 앱의 권한 목록도 비교합니다. 권한 선언은 실제 승인, 데이터 접근, 수집 또는 전송의 증거가 아닙니다.

## Chrome 확장 프로그램 설치

1. 아래 **분석 서버 실행**에 따라 DataMirror API와 MobSF를 시작합니다. 확장 프로그램은 `http://127.0.0.1:8001`의 API 서버에 연결합니다.
2. `cd frontend && npm ci && npm run build`를 실행합니다.
3. Chrome 주소창에 `chrome://extensions`를 입력하고 **개발자 모드**를 켭니다.
4. **압축해제된 확장 프로그램을 로드합니다**를 누르고 이 저장소의 `frontend/dist` 폴더를 선택합니다.
5. Chrome 도구 모음에서 DataMirror 아이콘을 누르면 분석 화면이 새 탭에서 열립니다. APK를 선택하거나 **가상 예시 보기**를 누릅니다.

빌드한 확장 프로그램을 다른 컴퓨터로 옮길 때는 [배포 ZIP](release/DataMirror-Chrome-Extension.zip)을 압축 해제한 폴더를 4단계에서 선택합니다.

확장 프로그램은 Android 기기나 Play 스토어에서 APK를 자동으로 가져오지 않습니다. 사용자가 분석할 APK 파일을 직접 준비해야 합니다. 가상 예시는 실제 앱 분석 결과가 아닙니다.

## 현재 구현 범위

- APK 업로드 후 MobSF `/api/v1/upload` 및 `/api/v1/scan` 호출
- MobSF의 `permissions` 결과를 한국어 설명과 정보 유형으로 변환
- 공통 권한과 각 앱에만 있는 권한 비교
- MobSF 없이 확인할 수 있는 **가상 예시** 화면
- APK 형식과 크기 검사, API 키의 서버 보관

## 분석 서버 실행

Python 3.11 이상과 Node.js 20 이상이 필요합니다. 실제 APK 분석에는 별도로 실행 중인 MobSF가 필요합니다.

Docker가 설치된 Linux에서는 `cp backend/.env.example .env`로 저장소 루트에 `.env` 파일을 만들고 `MOBSF_API_KEY`를 설정한 뒤 `docker compose up --build`로 MobSF, API, 선택적 웹 화면을 함께 실행할 수 있습니다. API는 `127.0.0.1:8001`, 웹 화면은 `http://localhost:8080`입니다. 실제 연구 실험에서는 `compose.yaml`의 MobSF 이미지 태그를 검증한 버전으로 고정하세요.

1. MobSF를 실행합니다. 공식 Docker 이미지의 예시는 아래와 같습니다.

   ```bash
   docker run --rm -p 8000:8000 opensecurity/mobile-security-framework-mobsf:latest
   ```

2. MobSF의 `/api_docs` 화면에서 API 키를 확인합니다. `backend/.env.example`을 참고해 환경 변수를 설정합니다. API 키를 Git에 커밋하지 마세요.

   ```bash
   export MOBSF_URL=http://127.0.0.1:8000
   export MOBSF_API_KEY=your-api-key
   ```

3. API 서버를 실행합니다.

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r backend/requirements.txt
   uvicorn backend.app.main:app --reload --port 8001
   ```

4. 확장 프로그램 개발 중에는 다른 터미널에서 웹 화면을 실행해 `http://localhost:5173`에서 확인할 수 있습니다.

   ```bash
   cd frontend
   npm install
   npm run dev
   ```

PowerShell에서는 `source .venv/bin/activate` 대신 `.venv\Scripts\Activate.ps1`, `export` 대신 `$env:MOBSF_URL=...` 형식을 사용합니다. 화면의 **예시 보기**는 MobSF 없이 동작하며 실제 앱 분석으로 표시되지 않습니다.

## 검증

```bash
python -m unittest discover -s backend/tests -v
cd frontend && npm run build
```

## 구조

```text
backend/app/main.py        HTTP API, 업로드 검사, MobSF 연동
backend/app/permissions.py  결과 정규화와 비교
backend/app/catalog.json   권한별 한국어 설명
frontend/src/             확장 프로그램의 React 화면
frontend/public/          Chrome Manifest V3 및 도구 모음 동작
docs/evaluation.md         정확도·사용성 검증 계획
docs/architecture.md       전체 구조와 기술적 한계
presentation/              5장 발표 PPT, 시연 영상, 발표 대본
```

현재 서버는 APK와 분석 결과를 DataMirror에 영구 저장하지 않습니다. APK는 MobSF로 전달되며 MobSF 자체 저장소의 보존 정책이 적용됩니다. 다중 사용자 공개 서비스로 운영하기 전에는 인증, 요청 제한, 별도 작업 큐, 보존 기간과 삭제 기능이 필요합니다.

## 다음 단계

1. 고정된 MobSF 버전의 실제 테스트 APK로 응답 형식과 권한 추출 정확도를 확인합니다.
2. 권한 설명 목록에 Android 버전별 권한 및 특수 권한을 더하고, 출처와 검토 이력을 기록합니다.
3. 동일한 과제와 APK로 MobSF와 DataMirror의 정답률 및 탐색 시간을 교차 순서로 측정합니다.

측정 과제와 기록 양식은 [사용성·정확도 검증 계획](docs/evaluation.md)에 정리했습니다.

프로그램 구성과 권한 설명의 한계는 [구조 설명](docs/architecture.md)에, 발표용 설명은 [발표 대본](presentation/발표대본.md)에 정리했습니다.

## 참고

- [MobSF 공식 저장소](https://github.com/MobSF/Mobile-Security-Framework-MobSF)
- [MobSF API 구현](https://github.com/MobSF/Mobile-Security-Framework-MobSF/blob/master/mobsf/MobSF/views/api/api_static_analysis.py)
- [Android 권한 개요](https://developer.android.com/guide/topics/permissions/overview)
- [Android 매니페스트 개요](https://developer.android.com/guide/topics/manifest/manifest-intro)
