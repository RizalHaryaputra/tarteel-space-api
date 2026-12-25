import json
from typing import List
from fastapi import APIRouter, Depends
from api.deps import get_db, get_current_user
from schemas.history import HistoryItemResponse, DashboardStatsResponse

router = APIRouter(prefix="/history", tags=["Riwayat & Dashboard"])

@router.get("/", response_model=List[HistoryItemResponse])
def get_history(
    limit: int = 20,
    offset: int = 0,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db),
):
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT e.id, h.base_letter, h.harakat, h.arabic_script,
               e.accuracy_score,
               CAST(e.created_at AS CHAR) AS created_at,
               e.top3_predictions,
               e.audio_path AS user_audio, h.audio_url AS ustadz_audio,
               e.is_verified,
               uf.id AS feedback_id,
               uf.comment AS user_comment,
               dp.verified_label,
               dp.is_verified_correct,
               dp.admin_notes,
               vh.base_letter AS verified_base_letter,
               vh.harakat AS verified_harakat,
               vh.arabic_script AS verified_arabic_script
        FROM evaluations e
        JOIN hijaiyah_letters h ON e.letter_id = h.id
        LEFT JOIN user_feedbacks uf ON uf.evaluation_id = e.id
        LEFT JOIN dataset_pool dp ON dp.evaluation_id = e.id
        LEFT JOIN hijaiyah_letters vh ON vh.model_label = dp.verified_label
        WHERE e.user_id = %s
        ORDER BY e.created_at DESC
        LIMIT %s OFFSET %s
        """,
        (current_user["id"], limit, offset)
    )
    results = cursor.fetchall()
    for row in results:
        if row.get("top3_predictions"):
            try:
                row["top3_predictions"] = json.loads(row["top3_predictions"])
            except Exception:
                row["top3_predictions"] = []
        else:
            row["top3_predictions"] = []

        row["is_reported"] = bool(row.get("feedback_id"))
        row["is_verified"] = bool(row.get("is_verified") or row.get("verified_label"))

        if row.get("verified_base_letter"):
            row["verified_label"] = f"{row['verified_base_letter']} {row['verified_harakat']} ({row['verified_arabic_script']})"

        if row.get("is_verified_correct") is not None:
            row["is_verified_correct"] = bool(row["is_verified_correct"])

    return results

@router.get("/weekly")
def get_weekly_scores(current_user: dict = Depends(get_current_user), db=Depends(get_db)):
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT
            DATE(created_at) AS tanggal,
            ROUND(AVG(accuracy_score), 2) AS rata_rata,
            COUNT(*) AS jumlah_latihan
        FROM evaluations
        WHERE user_id = %s
          AND created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
        GROUP BY DATE(created_at)
        ORDER BY tanggal ASC
        """,
        (current_user["id"],)
    )
    return cursor.fetchall()

@router.get("/dashboard", response_model=DashboardStatsResponse)
def get_dashboard(current_user: dict = Depends(get_current_user), db=Depends(get_db)):
    cursor = db.cursor(dictionary=True)
    uid = current_user["id"]

    cursor.execute(
        "SELECT COUNT(*) AS total, ROUND(AVG(accuracy_score),2) AS avg_score FROM evaluations WHERE user_id=%s",
        (uid,)
    )
    stats = cursor.fetchone()

    cursor.execute(
        """
        SELECT h.base_letter, h.arabic_script, ROUND(AVG(e.accuracy_score),2) AS avg_score, COUNT(*) AS total_trials
        FROM evaluations e JOIN hijaiyah_letters h ON e.letter_id = h.id
        WHERE e.user_id = %s
        GROUP BY h.base_letter, h.arabic_script
        ORDER BY COUNT(*) >= 3 DESC, avg_score ASC LIMIT 3
        """, (uid,)
    )
    lemah_rows = cursor.fetchall()

    cursor.execute(
        """
        SELECT h.base_letter, h.arabic_script, ROUND(AVG(e.accuracy_score),2) AS avg_score, COUNT(*) AS total_trials
        FROM evaluations e JOIN hijaiyah_letters h ON e.letter_id = h.id
        WHERE e.user_id = %s
        GROUP BY h.base_letter, h.arabic_script
        ORDER BY COUNT(*) >= 3 DESC, avg_score DESC LIMIT 3
        """, (uid,)
    )
    kuat_rows = cursor.fetchall()

    cursor.execute(
        """
        SELECT COUNT(DISTINCT DATE(created_at)) AS streak
        FROM evaluations
        WHERE user_id = %s AND created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
        """, (uid,)
    )
    streak_row = cursor.fetchone()

    return DashboardStatsResponse(
        total_latihan=stats["total"] or 0,
        rata_rata_akurasi=stats["avg_score"] or 0.0,
        streak_hari=streak_row["streak"] or 0,
        huruf_terlemah=lemah_rows,
        huruf_terkuat=kuat_rows,
    )
