# DataMirror

**웹사이트가 권한을 요청하는 순간, 그 의미를 쉬운 한국어로 알려주는 Chrome 확장 프로그램**입니다.

예를 들어 사이트가 위치를 요청하면 “지금 내 위치를 사용할 수 있어요. 정확도에 따라 주변 지역부터 가까운 건물 수준까지 알 수 있습니다”라고 설명합니다. 사용자는 요청을 건너뛰거나 Chrome의 권한 확인으로 계속할 수 있습니다. **DataMirror의 ‘계속’은 권한 허용이 아닙니다.** 실제 허용 여부는 Chrome의 사이트 설정과 권한창이 결정합니다.

## 설치 및 실행

1. Chrome 주소창에서 `chrome://extensions`를 엽니다.
2. **개발자 모드**를 켭니다.
3. **압축해제된 확장 프로그램을 로드합니다**를 눌러 이 저장소의 `extension` 폴더를 선택합니다. `release/DataMirror-Chrome-Extension.zip`을 압축 해제해 사용해도 됩니다.
4. 권한 요청이 있는 웹사이트를 새로고침하고 카메라, 마이크, 위치 또는 알림 기능을 사용해 봅니다.

별도 서버, Node.js, MobSF, APK가 필요하지 않습니다. 확장 프로그램은 권한 요청 내용이나 사이트 정보를 서버로 보내지 않습니다. 모든 설명은 브라우저 안에서 표시합니다.

## 직접 시연하기

저장소 루트에서 `python -m http.server 8765 --directory demo-site`를 실행하고 Chrome에서 `http://localhost:8765`를 엽니다. 위치, 카메라, 마이크, 알림 버튼을 누르면 DataMirror 설명 카드가 나옵니다. 카메라와 마이크는 장치가 없으면 Chrome 권한 확인 이후 오류가 날 수 있습니다.

## 작동 방식

```text
사이트의 웹 API 호출 → DataMirror 설명 카드 → 사용자가 계속/건너뛰기 선택
                                        └ 계속 → 원래 웹 API 호출 → Chrome의 권한 처리
```

확장 프로그램은 웹페이지의 `getCurrentPosition`, `getUserMedia`, `Notification.requestPermission` 호출을 감지합니다. 사이트 코드와 같은 실행 공간에 있는 작은 감지 코드와, 분리된 공간에 있는 설명 화면으로 구성했습니다. Chrome 권한창을 직접 읽거나 바꾸는 기능은 사용하지 않습니다.

## 현재 지원 범위와 한계

| 지원 기능 | 사이트의 호출 | 설명 |
| --- | --- | --- |
| 위치 | `navigator.geolocation.getCurrentPosition`, `watchPosition` | 현재 위치의 접근 가능 범위 |
| 카메라 | `navigator.mediaDevices.getUserMedia({video: ...})` | 카메라 영상 사용 |
| 마이크 | `navigator.mediaDevices.getUserMedia({audio: ...})` | 마이크 소리 사용 |
| 알림 | `Notification.requestPermission()` | 브라우저 알림 표시 |

- 사이트가 이미 허용받은 권한을 다시 사용하는 경우에도 API를 호출하면 설명이 표시됩니다. Chrome 권한창은 다시 나오지 않을 수 있습니다.
- 사이트가 API 원본 함수를 DataMirror보다 먼저 저장하거나 자체 우회 경로를 사용하면 감지하지 못할 수 있습니다.
- 화면 공유, 클립보드, Bluetooth, USB 등은 이번 버전의 감지 대상이 아닙니다.
- Chrome 내부 페이지와 Chrome Web Store에는 확장 프로그램이 주입되지 않습니다. iframe 안의 요청은 iframe 안에 카드가 표시되어 작게 보일 수 있습니다.
- ‘왜’ 요청하는지는 사이트만 알 수 있습니다. DataMirror의 활용 예시는 **가능한 용도**이며 실제 목적이나 실제 데이터 전송을 확인한 결과가 아닙니다.
- 모든 웹사이트에서 작동하려면 확장 프로그램 설치 시 전체 웹사이트에 대한 읽기/변경 접근 권한 경고가 표시됩니다. 구현은 권한 API 호출과 카드 표시에만 사용하며 네트워크 전송을 하지 않습니다.

## 프로젝트 구성

```text
extension/             현재 Chrome 확장 프로그램 (Manifest V3)
demo-site/             발표·수동 검증용 웹사이트
docs/web-permissions.md 설계, 범위, 개발 과정 및 검증 방법
backend/, frontend/    이전 APK·MobSF 실험 코드 (현재 제품에는 사용하지 않음)
presentation/          이전 APK 기획의 발표 자료 (새 PPT·영상은 추후 작업)
```

처음 제안된 MobSF는 Android APK 정적 분석 도구입니다. **웹사이트의 실시간 권한 요청은 APK 분석 대상이 아니므로 현재 DataMirror에 사용하지 않습니다.** 기존 실험 코드는 참고용으로 남겨 두었습니다.

## 참고 문서

- [Chrome 확장 프로그램 콘텐츠 스크립트](https://developer.chrome.com/docs/extensions/develop/concepts/content-scripts)
- [Chrome Manifest V3 콘텐츠 스크립트](https://developer.chrome.com/docs/extensions/reference/manifest/content-scripts)
- [위치 API](https://developer.mozilla.org/en-US/docs/Web/API/Geolocation/getCurrentPosition)
- [카메라·마이크 API](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia)
- [알림 권한 API](https://developer.mozilla.org/en-US/docs/Web/API/Notification/requestPermission_static)
