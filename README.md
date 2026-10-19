# MealMeter-BE

MealMeter 백엔드 (FastAPI + SQLite). 프론트엔드는 [MealMeter/MealMeter](https://github.com/MealMeter/MealMeter) 레포에 있어요.

## 실행 방법

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8080
```

- API 문서: http://localhost:8080/docs (여기서 바로 눌러 볼 수 있어요)
- 테스트: `pytest`
- 오늘 메뉴는 나이스 급식 API에서 가져와 SQLite(`mealmeter.db`)에 저장해요.
- 설정은 `.env.example`을 `.env`로 복사해서 바꿔요. 주말처럼 급식이 없는 날 시연하려면 `MEALMETER_TODAY=2026-10-19`처럼 날짜를 고정해요.
