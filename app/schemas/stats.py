# app/schemas/stats.py
from typing import Dict, Optional
from pydantic import BaseModel


class StatsResponse(BaseModel):
    total_calculations: int
    calculations_by_type: Dict[str, int]
    average_operands: float
    average_result: Optional[float] = None
    min_result: Optional[float] = None
    max_result: Optional[float] = None
    most_used_type: Optional[str] = None