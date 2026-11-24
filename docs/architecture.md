# 이전 APK 기획 문서

이 문서는 초기 MobSF·APK 실험에 관한 기록입니다. 현재 Chrome 웹 권한 요청 설명기의 구조는 [web-permissions.md](web-permissions.md)를 참고하세요.

# DataMirror 구조와 동작

## 실행 흐름

1. 사용자가 Chrome 확장 프로그램 탭에서 APK를 선택한다.
2. 확장 프로그램이 `POST /api/analyze`로 APK를 로컬 DataMirror API에 보낸다.
3. API는 확장자, 파일 크기, ZIP 구조와 `AndroidManifest.xml` 존재를 확인한다.
4. API가 서버에 저장된 MobSF API 키로 APK를 MobSF에 업로드하고 정적 분석을 시작한다.
5. MobSF 응답의 `permissions` 목록을 DataMirror의 설명 데이터(`catalog.json`)와 연결한다.
6. 화면에 권한별 쉬운 설명과 원래 권한명을 함께 표시한다. 두 앱의 결과가 있으면 공통 권한과 각 앱에만 있는 권한을 비교한다.

```text
Chrome 확장 프로그램 → 로컬 DataMirror API → MobSF
        ↑                       ↓
        └──── 한국어 설명과 비교 결과 ────┘
```

Chrome 확장 프로그램은 화면과 파일 선택을 담당한다. MobSF API 키는 서버의 환경 변수에만 둔다. MobSF는 기존 오픈소스 분석 엔진이고, DataMirror 팀의 개발 부분은 확장 프로그램 화면, API 연결, 권한 설명 데이터, 비교 기능과 검증 계획이다.

## 설명 문장의 범위

`ACCESS_FINE_LOCATION`을 예로 들면 “허용하면 앱이 내 현재 위치를 자세히 알 수 있어요”라고 표시한다. Android 설정에서 대략적 위치만 허용할 수 있으므로 실제 정확도는 달라진다. 건물 단위로 반드시 식별된다고 단정하지 않는다.

권한명만 보고 앱 개발자가 **왜** 그 권한을 요청했는지는 알 수 없다. 특정 기능에 필수인지 판단하려면 앱 기능 설명과 코드 동작을 추가로 확인해야 한다. DataMirror는 현재 권한이 제공할 수 있는 접근 가능성을 설명한다.

## 남은 검증

- 실제 APK와 고정된 MobSF 버전으로 권한 추출을 확인해야 한다.
- Android 버전, `targetSdkVersion`, 사용자 설정에 따라 달라지는 권한 동작을 설명 데이터에 반영해야 한다.
- 사용성 평가에서 기존 MobSF 화면보다 의미 이해도와 탐색 시간이 개선되는지 측정해야 한다.
- 공개 서비스로 확장하려면 인증, 요청 제한, 분석 큐, APK 보존·삭제 정책이 필요하다.

## 근거

- [MobSF REST API 구현](https://github.com/MobSF/Mobile-Security-Framework-MobSF/blob/master/mobsf/MobSF/views/api/api_static_analysis.py)
- [Chrome 확장 프로그램의 교차 출처 요청](https://developer.chrome.com/docs/extensions/develop/concepts/network-requests)
- [Android 위치 권한](https://developer.android.com/develop/sensors-and-location/location/permissions)
