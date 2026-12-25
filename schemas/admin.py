from pydantic import BaseModel, ConfigDict
from typing import Optional

class UserRoleUpdateRequest(BaseModel):
    role: str

class LetterCreateRequest(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    base_letter: str
    harakat: str
    pronunciation: str
    arabic_script: str
    model_label: str

class LetterUpdateRequest(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    base_letter: Optional[str] = None
    harakat: Optional[str] = None
    pronunciation: Optional[str] = None
    arabic_script: Optional[str] = None
    model_label: Optional[str] = None

class DatasetPoolCreateRequest(BaseModel):
    evaluation_id: Optional[str] = None
    feedback_id: Optional[str] = None
    verified_label: str
    is_verified_correct: bool = True
    admin_notes: Optional[str] = None

class MarkTrainedRequest(BaseModel):
    dataset_ids: list[int]
    is_trained: bool = True
