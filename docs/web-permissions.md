# DataMirror: 웹 권한 요청 설명기

## 문제와 목표

웹사이트가 ‘위치 사용’, ‘카메라 사용’ 같은 권한을 요청해도 사용자는 허용했을 때 무엇이 가능한지 바로 알기 어렵다. DataMirror는 요청 직전에 쉬운 한국어 설명과 구체적 예시를 보여주어 사용자가 Chrome의 최종 권한 선택을 더 잘 이해하도록 돕는다.

## 범위 결정과 개발 과정

1. 첫 제안은 MobSF로 APK의 AndroidManifest 권한을 읽는 방식이었다.
2. 목표를 **웹사이트에서 발생하는 실시간 권한 요청**으로 바꾸면서 MobSF를 제외했다. MobSF는 Android APK를 분석하는 도구라 웹 API 호출 감지에 쓰이지 않는다.
3. Chrome 콘텐츠 스크립트의 `MAIN` 실행 공간을 사용해 웹사이트의 권한 관련 API 호출을 감싼다. `document_start`에서 주입하여 일반적인 페이지 스크립트보다 먼저 실행한다.
4. 설명 화면은 별도의 `ISOLATED` 실행 공간에서 만든다. 감지 코드와 화면 코드는 브라우저의 DOM 이벤트로 통신한다.
5. 사용자가 ‘계속’을 누르면 원래 API를 호출한다. Chrome이 권한창을 표시하거나 기존 사이트 설정을 적용한다. ‘건너뛰기’를 누르면 사이트에 거절에 해당하는 결과를 돌려준다.

## 왜 Chrome 권한창을 직접 감지하지 않는가

일반 Chrome 확장 프로그램에 모든 사이트의 기본 권한창이 열리기 직전 발생하는 공용 이벤트가 제공되지 않는다. 따라서 이 버전은 권한창 자체가 아니라 **권한을 요구할 수 있는 웹 API 호출**을 감지한다. 이미 권한이 허용되거나 거절된 사이트에서도 API 호출 시 카드가 나올 수 있다. 어떤 API는 권한창 없이 실패할 수도 있다.

## 지원 API와 ‘건너뛰기’ 결과

| API | 표시 내용 | 건너뛰기 결과 |
| --- | --- | --- |
| `geolocation.getCurrentPosition`, `watchPosition` | 위치 | 오류 콜백, 코드 1 |
| `mediaDevices.getUserMedia` | 카메라, 마이크 또는 둘 다 | `NotAllowedError`로 Promise 거절 |
| `Notification.requestPermission` | 알림 | `default` 반환 |

화면의 ‘예:’ 문구는 가능한 활용 사례를 설명한다. 웹사이트의 실제 사용 목적, 수집 여부, 저장 또는 외부 전송 여부를 판정한 것은 아니다.

## 검증

- 시연 페이지의 위치, 카메라, 마이크, 알림 버튼을 실제 Chromium 확장 프로그램 실행 환경에서 눌러 각 설명 카드가 나타나는지 확인했다.
- 네 항목 모두 ‘건너뛰기’가 사이트의 결과 표시로 이어지는지 확인했다.
- 위치 권한을 브라우저 테스트 환경에 부여한 뒤 ‘계속’을 눌러 원래 위치 API가 호출되는지 확인했다.
- 시연용 테스트 페이지: `demo-site/index.html`.

## 남은 보완점

1. 화면 공유, 클립보드, Bluetooth 등 추가 API를 지원한다.
2. iframe 요청은 해당 iframe 안에 카드가 표시되어 잘 보이지 않을 수 있다. 상위 페이지로 전달하는 UI를 검토한다.
3. 사이트가 원본 API를 먼저 저장하거나 화면 코드를 조작하면 감지가 누락되거나 카드가 방해받을 수 있다. Chrome 확장 프로그램의 일반적인 제약 내에서 감지 범위를 넓힌다.
4. 실제 사이트와 사용자를 대상으로 이해도 정답률 및 권한 선택까지 걸린 시간을 측정한다. 정확도 평가에는 Chrome의 실제 권한 상태와 화면 표시를 구분해 기록한다.

## 발표 시연 순서

1. 확장 프로그램 설치 및 시연 사이트 열기.
2. ‘위치 요청하기’를 누르고 카드에 표시된 쉬운 설명 확인.
3. ‘이번 요청 건너뛰기’를 눌러 사이트에 거절 결과가 전달되는 모습 확인.
4. ‘카메라 요청하기’를 누르고 ‘Chrome 권한 확인으로 계속’ 선택.
5. Chrome 권한 선택은 DataMirror와 별도로 진행된다고 설명.

## 근거 문서

- [Chrome 콘텐츠 스크립트](https://developer.chrome.com/docs/extensions/develop/concepts/content-scripts)
- [Chrome 콘텐츠 스크립트 Manifest](https://developer.chrome.com/docs/extensions/reference/manifest/content-scripts)
- [Geolocation.getCurrentPosition](https://developer.mozilla.org/en-US/docs/Web/API/Geolocation/getCurrentPosition)
- [MediaDevices.getUserMedia](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia)
- [Notification.requestPermission](https://developer.mozilla.org/en-US/docs/Web/API/Notification/requestPermission_static)
