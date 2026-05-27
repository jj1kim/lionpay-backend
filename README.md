# LionPay Backend

멋사 동아리원 사이에서 활동 기여도에 따라 *멋사 코인*을 주고받는 가상 지갑
서비스의 백엔드.

> 이 레포에는 4단계 챌린지를 위한 결함이 의도적으로 내장되어 있습니다.

## 기술 스택

- Backend: Django 5 + Django REST Framework + djangorestframework-simplejwt (JWT)
- Project name: `seminar` (작년 가이드와 동일)
- DB: SQLite (로컬) / MySQL (배포 — 작년 가이드 4-d step 참조)
- WSGI: gunicorn

## 환경변수

`.env.example`를 복사해 `.env` 생성 후 값 채움:

- `SECRET_KEY` — Django 시크릿 키. 임의의 긴 문자열로 교체

## 로컬 실행

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# .env의 SECRET_KEY를 임의의 긴 문자열로 교체
python manage.py migrate
python manage.py runserver
```

기본 포트 `http://localhost:8000`. API endpoint는 `/api/...` 아래에 있음
(예: `/api/auth/signup/`, `/api/transfer/`).

## AWS 배포

**작년 AWS 배포 가이드** ("4. 배포해보자!" 페이지)를 그대로 따라가면 됩니다.
가이드의 블로그 서비스 자리에 본 레포(`lionpay-backend`)를 대입하면 모든 step이
그대로 작동합니다.

- 가이드의 `11th-week-back` → `lionpay-backend`
- 추가 환경변수: 없음
- 추가 requirements 패키지: 없음

## API 요약

| Method | Path | 인증 | 설명 |
|---|---|---|---|
| POST | `/api/auth/signup/` | X | email/name/password로 회원가입. 1000 LionCoin 지급 |
| POST | `/api/auth/login/` | X | JWT 토큰 발급 |
| GET | `/api/users/me/` | O | 본인 정보 + 잔액 |
| GET | `/api/users/<id>/` | O | 다른 사용자 정보 |
| GET | `/api/users/?q=<keyword>` | O | 송금 대상 검색 |
| POST | `/api/transfer/` | O | 송금: `{ to_user_id, amount, memo }` |
| GET | `/api/transactions/` | O | 내 거래 내역 |
