from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class HistoryItemResponse(BaseModel):
    id: str
    base_letter: str
    harakat: str
    arabic_script: str
    accuracy_score: float
    created_at: str
    user_audio: Optional[str] = None
    ustadz_audio: Optional[str] = None
    top3_predictions: Optional[List[Dict[str, Any]]] = None
    is_reported: bool = False
    user_comment: Optional[str] = None
    is_verified: bool = False
    verified_label: Optional[str] = None
    is_verified_correct: Optional[bool] = None
    admin_notes: Optional[str] = None

class LetterRecommendationResponse(BaseModel):
    base_letter: str
    arabic_script: str
    avg_score: float
    total_trials: int

class DashboardStatsResponse(BaseModel):
    total_latihan: int
    rata_rata_akurasi: float
    streak_hari: int
    huruf_terlemah: List[LetterRecommendationResponse]
    huruf_terkuat: List[LetterRecommendationResponse]
