from pydantic import BaseModel, Field, ValidationInfo, field_validator
from typing import Annotated, Any, Literal, Union

from app.models.response_area import ResponseArea

class HeaderSettings(BaseModel):
  name: bool = True
  date: bool = True
  period: bool = False

class PrintSettings(BaseModel):
  template: Literal["worksheet", "answer_key"] = "worksheet" 
  font_size: Literal["small", "medium", "large"] = "medium"
  spacing: Literal["compact", "normal", "roomy"] = "normal"
  columns: Literal[1, 2] = 1
  show_answers: bool = False
  header: HeaderSettings=Field(default_factory=HeaderSettings)
  paper: Literal["letter", "a4"] = "letter"

# when a field is omitted => default values are applied
# This is for when "None" value is passed, function replaces it with the field's default
  @field_validator("*", mode="before")
  @classmethod
  def default_if_None(cls, value: Any, info: ValidationInfo) -> Any:
    if value is None and info.field_name:
      field = cls.model_fields[info.field_name]
      if field.default_factory is not None:
        return field.default_factory()
      return field.default
    return value

#-------------The items on worksheet-------------

class ProblemItem(BaseModel):
  kind: Literal["problem"]
  problem_uid: str
  response_area: ResponseArea | None = None

class BlockItem(BaseModel):
  kind: Literal["block"]
  area: ResponseArea
  caption: str | None = Field(default=None, max_length=500)

class TextItem(BaseModel):
  kind: Literal["text"]
  variant: Literal["heading", "body"]
  markdown: str = Field(max_length=1000)

class PageBreakItem(BaseModel):
  kind: Literal["page_break"]

WorksheetItem = Annotated[
  Union[ProblemItem, BlockItem, TextItem, PageBreakItem],
  Field(discriminator="kind")]

class WorksheetLayout(BaseModel):
  items: list[WorksheetItem] = Field(default_factory=list, max_length=300)

class Worksheet(PrintSettings):
  layout: WorksheetLayout | None = None
