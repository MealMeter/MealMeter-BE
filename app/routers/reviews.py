"""역할: 평가 API — 3. 평가 등록 (POST /api/reviews), 별점 수정 (PATCH /api/reviews/{reviewId}).
별점·태그·글자 수·금칙어를 검사하고 한국어 오류 메시지를 보낸다."""
import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException

from ..database import connect
from ..rules import COMMENT_MAX_LENGTH, TAG_FIELDS, has_banned_word
from ..schemas import RatingUpdate, Review, ReviewCreate, ReviewCreated

router = APIRouter(prefix="/api/reviews", tags=["reviews"])


@router.post("", response_model=ReviewCreated, status_code=201)
def create_review(body: ReviewCreate):
    if body.rating is None or not 1 <= body.rating <= 5:
        raise HTTPException(400, "별점은 1점부터 5점까지 골라 주세요.")

    for key, (label, options) in TAG_FIELDS.items():
        value = getattr(body, key)
        if value is not None and value not in options:
            raise HTTPException(400, f"{label} 항목은 {' / '.join(options)} 중에서 골라 주세요.")

    comment = (body.comment or "").strip()
    if len(comment) > COMMENT_MAX_LENGTH:
        raise HTTPException(400, f"의견은 {COMMENT_MAX_LENGTH}자까지 쓸 수 있어요.")
    if has_banned_word(comment):
        raise HTTPException(400, "욕설이나 비방 표현은 등록할 수 없어요.")

    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    edit_token = secrets.token_urlsafe(16)  # 등록한 브라우저만 받는 비밀 값. 별점을 고칠 때 확인한다
    with connect() as conn:
        if conn.execute("SELECT 1 FROM menus WHERE menu_id = ?", (body.menu_id,)).fetchone() is None:
            raise HTTPException(404, "없는 메뉴예요.")
        cursor = conn.execute(
            """
            INSERT INTO reviews
                (menu_id, rating, saltiness, portion, temperature, texture, hygiene, comment, created_at, edit_token)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                body.menu_id, body.rating, body.saltiness, body.portion, body.temperature,
                body.texture, body.hygiene, comment, created_at, edit_token,
            ),
        )
        saved = conn.execute("SELECT * FROM reviews WHERE review_id = ?", (cursor.lastrowid,)).fetchone()
    return dict(saved)


@router.patch("/{review_id}", response_model=Review)
def update_rating(review_id: int, body: RatingUpdate):
    """별점만 고친다. 등록할 때 받은 editToken이 맞아야 한다 (로그인이 없어서 이 값으로 본인을 확인한다)."""
    if body.rating is None or not 1 <= body.rating <= 5:
        raise HTTPException(400, "별점은 1점부터 5점까지 골라 주세요.")

    with connect() as conn:
        row = conn.execute("SELECT edit_token FROM reviews WHERE review_id = ?", (review_id,)).fetchone()
        if row is None:
            raise HTTPException(404, "없는 평가예요.")
        if row["edit_token"] is None or not secrets.compare_digest(row["edit_token"].encode(), body.edit_token.encode()):
            raise HTTPException(403, "이 평가는 고칠 수 없어요.")
        conn.execute("UPDATE reviews SET rating = ? WHERE review_id = ?", (body.rating, review_id))
        saved = conn.execute("SELECT * FROM reviews WHERE review_id = ?", (review_id,)).fetchone()
    return dict(saved)
