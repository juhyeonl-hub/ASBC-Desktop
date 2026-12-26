# ASBC Desktop

아이온2 플레이 중에 전투 기록과 DPS, 펫 결정 획득 현황, 콘텐츠 타이머를 확인할 수 있는 Windows 데스크톱 앱입니다. 캐릭터 성장 목표와 추천 던전도 홈에서 확인할 수 있습니다.

**[Windows 11 x64 설치 파일 다운로드 · Beta 13 · 86.9 MB](https://github.com/juhyeonl-hub/ASBC-Desktop/releases/download/v1.0.0-beta.13/ASBC-Setup-1.0.0-Beta-13.exe)**

[최신 릴리스](https://github.com/juhyeonl-hub/ASBC-Desktop/releases/latest) · [이전 버전과 변경 내역](https://github.com/juhyeonl-hub/ASBC-Desktop/releases) · [화면별 사용 가이드](https://asbc.app/help/)

## 설치하기

1. 위 링크에서 EXE 한 개만 받으세요. 설치할 때 소스 압축 파일은 필요 없습니다.
2. 실시간 수신 기능을 사용하려면 [Npcap 공식 사이트](https://npcap.com/#download)에서 Npcap을 설치하세요. 이미 설치했다면 건너뛰세요.
3. ASBC를 실행하고 필요한 위젯을 켜세요. 기존 사용자는 앱의 자동 업데이트를 이용할 수 있습니다.

Windows 코드 서명이 없는 베타입니다. 보안 기능이 실행을 차단하면 보안 설정을 그대로 유지하세요. 설치 파일을 확인하려면 PowerShell에서 아래 명령을 실행하고 릴리스의 SHA256SUMS.txt와 비교하세요.

    Get-FileHash .\ASBC-Setup-1.0.0-Beta-13.exe -Algorithm SHA256

## 소스와 라이선스

각 릴리스에는 설치본과 대응하는 소스 및 라이선스 자료가 첨부돼 있습니다. GitHub에서 자동 생성한 Source code 압축 파일에는 이 저장소의 공개 검사 도구가 들어 있습니다. 구성 요소별 라이선스와 게임사·제3자 자료의 권리는 각 고지를 따릅니다. 비공개 서버 코드는 포함하지 않습니다.

## 공개된 도구

| 파일 | 역할 |
| --- | --- |
| [assemble.py](build/assemble.py) | 검토된 파일 목록과 원본 해시를 대조해 별도 폴더에 조립 |
| [test_assembly.py](build/test_assembly.py) | 합성 자료를 이용한 재현성, 누락, 변조, 경로 검사 |
| [check_public.py](build/check_public.py) | 공개 허용 파일 목록 확인과 도구 묶음의 반복 빌드 |
| [빌드 안내](BUILD.md) | 로컬 검사와 앱 배포 전 확인 사항 |

Python 3.11 이상과 Git을 사용합니다. 공개 검사는 계정, 게임 설치, 개인 API 키가 필요하지 않습니다.

```sh
python -I -B build/check_public.py
python -I -B build/test_assembly.py
```

[보안 및 개인정보 안내](SECURITY.md)
