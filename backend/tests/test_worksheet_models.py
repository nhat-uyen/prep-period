import pytest
from pydantic import ValidationError

from app.models.worksheet import Worksheet

def test_unknown_item_kind_is_rejected():
  with pytest.raises(ValidationError):
    Worksheet.model_validate({"layout": [{"kind": "hexagon"}]})

def test_invalid_column_count_is_rejected():
  with pytest.raises(ValidationError):
    Worksheet.model_validate({"settings": {"columns": 3}, "layout": []})

def test_grid_block_with_zero_step_is_rejected():
  bad_block = {
    "kind": "block",
    "area": {"type": "grid", "x_min": 0, "x_max": 5, "y_min": 0, "y_max": 5, "step": 0},
  }
  with pytest.raises(ValidationError):
    Worksheet.model_validate({"layout": [bad_block]})