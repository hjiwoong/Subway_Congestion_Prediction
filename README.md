# 적용 방법

## 1. 파일 복사

- `templates/index.html` → 프로젝트의 `templates/index.html`
- `static/login.html` → 프로젝트의 `static/login.html`
- `static/signup.html` → 프로젝트의 `static/signup.html`
- `static/css/site.css` → 프로젝트의 `static/css/site.css`
- `static/js/layout.js` → 프로젝트의 `static/js/layout.js`
- `static/js/auth.js` → 프로젝트의 `static/js/auth.js`

기존 `index_1.html`은 이전 한강 주차장 프로젝트 파일이므로 삭제해도 됩니다.

## 2. user.py 확인

다음 import가 실제로 활성화되어 있어야 합니다.

```python
from auth.password import hash_password, verify_password
```

또는 현재 프로젝트에서 사용하는 경로가 `utils.security`라면:

```python
from utils.security import hash_password, verify_password
```

둘 중 하나만 사용하세요.

## 3. main.py 확인

`main_page_routes.txt` 내용을 참고해 `/`와 `/admin` 라우트를
`if __name__ == "__main__":`보다 위에 배치하세요.

## 4. 실행

```powershell
python main.py
```

접속:
- 메인: http://127.0.0.1:8000/
- 로그인: http://127.0.0.1:8000/static/login.html
- 회원가입: http://127.0.0.1:8000/static/signup.html
- API 문서: http://127.0.0.1:8000/docs

## 참고

로그인 API 응답이 현재 `{ "access_token": "..." }` 형태이므로 이에 맞춰 구현했습니다.
JWT 안에 `role` 값이 들어 있으면 관리자 계정 로그인 시 `/admin`으로 이동합니다.
