# linux-hardening-checker

리눅스 보안 설정을 점검하고 결과를 Markdown 표로 만드는 도구입니다.
설정을 읽기만 하며 자동으로 바꾸지 않습니다. Python 표준 라이브러리만 사용합니다.

## 사용법

```bash
python3 checker.py
python3 checker.py -o report.md
```

## 점검 항목

- [x] `/etc/shadow` 권한
- [x] SSH root 로그인 차단
- [ ] `/etc/passwd` 권한
- [ ] UID가 0인 계정
- [ ] 비밀번호 최대 사용 기간
- [ ] SUID 파일 목록

## 한계

`sshd_config`에 `Include`나 `Match`가 있으면 최종 값을 판단하지 않고 "확인 필요"로 표시합니다.

Ubuntu와 Debian은 `/etc/shadow`가 기본 640(shadow 그룹 읽기)이라 "취약"으로 나옵니다. 600으로 바꾸면 화면 잠금 해제처럼 shadow 그룹을 쓰는 기능에 영향이 있을 수 있어, 조치 전에 확인이 필요합니다.

## 주의

본인이 관리하거나 점검을 허가받은 서버에서만 사용하세요.
점검 결과에는 서버의 약점이 담기므로 실제 서버의 보고서는 공개하지 마세요.
