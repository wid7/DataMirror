# DataMirror

DataMirror는 APK의 **선언된 Android 권한**을 MobSF 정적 분석 결과에서 읽어 쉬운 한국어로 보여주고, 두 앱의 권한 목록을 비교하는 초기 프로토타입입니다. 선언은 실제 권한 승인, 데이터 접근, 수집 또는 전송의 증거가 아닙니다.

## 현재 구현 범위

- APK 업로드 후 MobSF `/api/v1/upload` 및 `/api/v1/scan` 호출
- MobSF의 `permissions` 결과를 한국어 설명과 정보 유형으로 변환
- 공통 권한과 각 앱에만 있는 권한 비교
- MobSF 없이 확인할 수 있는 **가상 예시** 화면
- APK 형식과 크기 검사, API 키의 서버 보관

## 실행

Python 3.11 이상과 Node.js 20 이상이 필요합니다. 실제 APK 분석에는 별도로 실행 중인 MobSF가 필요합니다.

Docker가 설치된 Linux에서는 `cp backend/.env.example .env`로 저장소 루트에 `.env` 파일을 만들고 `MOBSF_API_KEY`를 설정한 뒤 `docker compose up --build`로 MobSF, API, 화면을 함께 실행할 수도 있습니다. 이 경우 화면 주소는 `http://localhost:8080`입니다. 실제 연구 실험에서는 `compose.yaml`의 MobSF 이미지 태그를 검증한 버전으로 고정하세요.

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

4. 다른 터미널에서 화면을 실행하고 `http://localhost:5173`을 엽니다.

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
frontend/src/             React 화면
docs/evaluation.md         정확도·사용성 검증 계획
```

현재 서버는 APK와 분석 결과를 DataMirror에 영구 저장하지 않습니다. APK는 MobSF로 전달되며 MobSF 자체 저장소의 보존 정책이 적용됩니다. 다중 사용자 공개 서비스로 운영하기 전에는 인증, 요청 제한, 별도 작업 큐, 보존 기간과 삭제 기능이 필요합니다.

## 다음 단계

1. 고정된 MobSF 버전의 실제 테스트 APK로 응답 형식과 권한 추출 정확도를 확인합니다.
2. 권한 설명 목록에 Android 버전별 권한 및 특수 권한을 더하고, 출처와 검토 이력을 기록합니다.
3. 동일한 과제와 APK로 MobSF와 DataMirror의 정답률 및 탐색 시간을 교차 순서로 측정합니다.

측정 과제와 기록 양식은 [사용성·정확도 검증 계획](docs/evaluation.md)에 정리했습니다.

## 참고

- [MobSF 공식 저장소](https://github.com/MobSF/Mobile-Security-Framework-MobSF)
- [MobSF API 구현](https://github.com/MobSF/Mobile-Security-Framework-MobSF/blob/master/mobsf/MobSF/views/api/api_static_analysis.py)
- [Android 권한 개요](https://developer.android.com/guide/topics/permissions/overview)
- [Android 매니페스트 개요](https://developer.android.com/guide/topics/manifest/manifest-intro)
