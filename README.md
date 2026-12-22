# ASBC Desktop

Windows용 ASBC의 **파일 조립 도구와 배포 전 검사 절차**를 관리하는 저장소입니다. 앱 소스, 설치 파일, 게임 자료는 게시하지 않았습니다. 이 저장소에서 ASBC를 내려받거나 실행할 수는 없습니다.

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

## 라이선스와 외부 자료

이 단계에서는 ASBC 앱에 대한 공개 라이선스를 부여하지 않았습니다. 오픈소스 코드의 원래 조건과 게임사·제3자 자료의 권리를 구분합니다. 파일 목록과 해시를 검증해도 재배포 권한이 생기지는 않습니다. 앱 소스와 제3자 파일은 검토가 끝날 때까지 이 저장소의 게시 대상에서 제외합니다.

## Code signing policy

서명 신청 전 준비 단계입니다. 서명 제공자가 확정되지 않았으며 서명된 릴리스가 없습니다. [SignPath Foundation 요건](https://signpath.org/terms)을 기준으로 전체 소스와 의존성의 공개 가능 여부, 빌드 출처, 담당자와 수동 승인 절차를 확인한 뒤 배포를 결정합니다. 공개 검사에는 외부 서비스용 인증 정보나 서명 권한을 부여하지 않습니다.

[보안 및 개인정보 안내](SECURITY.md)
