#!/usr/bin/env python3
"""리눅스 보안 설정 점검 도구. 설정을 읽기만 하고 바꾸지 않는다."""
import argparse
import stat
from datetime import datetime
from pathlib import Path

GOOD, BAD, SKIP = "양호", "취약", "확인 필요"


def check_shadow_permission(root):
    """/etc/shadow에는 비밀번호 해시가 있으므로 권한이 600 이하여야 한다."""
    path = root / "etc/shadow"
    try:
        mode = stat.S_IMODE(path.stat().st_mode)
    except OSError as e:
        return SKIP, f"파일을 확인할 수 없음: {e.strerror}"
    return (BAD if mode & ~0o600 else GOOD), f"현재 권한 {mode:03o}"


def check_ssh_root_login(root):
    """root 계정의 SSH 직접 로그인을 막아야 한다."""
    path = root / "etc/ssh/sshd_config"
    try:
        lines = path.read_text(errors="replace").splitlines()
    except OSError as e:
        return SKIP, f"파일을 확인할 수 없음: {e.strerror}"
    for line in lines:
        words = line.split("#", 1)[0].replace("=", " ").split()
        if not words:
            continue
        key = words[0].lower()
        # Include나 Match가 있으면 이 파일만 읽어서는 최종 값을 알 수 없다.
        if key in ("include", "match"):
            return SKIP, f"{words[0]} 구문이 있음. 'sudo sshd -T'로 최종 값을 확인"
        if key == "permitrootlogin" and len(words) > 1:
            value = words[1].lower()
            return (GOOD if value == "no" else BAD), f"PermitRootLogin {value}"
    return SKIP, "PermitRootLogin 설정이 없어 기본값이 적용됨"


# TODO: 점검 함수를 만들고 여기에 한 줄씩 추가하기
# 후보: /etc/passwd 권한, UID가 0인 계정, 비밀번호 최대 사용 기간, SUID 파일 목록
CHECKS = [
    ("/etc/shadow 권한", check_shadow_permission, "chmod 600 /etc/shadow"),
    ("SSH root 로그인 차단", check_ssh_root_login, "sshd_config에 PermitRootLogin no 설정"),
]


def make_report(root):
    rows = [
        "# 리눅스 보안 점검 결과", "",
        f"점검 시각: {datetime.now():%Y-%m-%d %H:%M}", "",
        "| 항목 | 결과 | 근거 | 조치 방법 |", "|---|---|---|---|",
    ]
    for name, check, fix in CHECKS:
        result, reason = check(root)
        rows.append(f"| {name} | {result} | {reason} | {'-' if result == GOOD else fix} |")
    return "\n".join(rows) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("/"), help="점검할 루트 경로 (테스트용)")
    parser.add_argument("-o", "--output", type=Path, help="보고서를 저장할 .md 파일")
    args = parser.parse_args()
    report = make_report(args.root)
    if args.output:
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report, end="")
