from pydantic import BaseModel, model_validator, Field
from typing import Literal, Annotated, Union

#---------- Reponse Area Models -------------

# Notes about these models:
# The discriminator (type) picks the right model, so a bad grid fails with an error about the grid’s fields instead of a confusing union error.
# The limits are guard rails, not product decisions. They keep bad or runaway data (a 500-row table, a grid with step: 0) from reaching the print view. Loosen them if you disagree with a number.
# Old data keeps working because the field is optional with a None default.


class NoneArea(BaseModel):
    type: Literal["none"]

class BlankArea(BaseModel):
    type: Literal["blank"]
    height: Literal["small", "medium", "large"]="medium"

class LinesArea(BaseModel):
    type: Literal["lines"]
    # ge=1 means greater than 1, le=30 means less than 30
    count: int = Field(default=4, ge=1, le=30)

class GridArea(BaseModel):
    type: Literal["grid"]
    x_min: float
    x_max: float
    y_min: float
    y_max: float
    step: float = Field(gt=0)
    show_axes: bool = True

    @model_validator(mode="after")
    def check_bounds(self):
        if self.x_max <= self.x_min or self.y_max <= self.y_min:
            raise ValueError("grid max must be greater than min")
        return self

class NumberLineArea(BaseModel):
    type: Literal["number_line"]
    min: float
    max: float
    step: float = Field(gt=0)

    @model_validator(mode="after")
    def check_bounds(self):
        if self.max <= self.min:
            raise ValueError("number line max must be greater than min")
        return self

class TableArea(BaseModel):
    type: Literal["table"]
    columns: list[str] = Field(min_length=1, max_length=8)
    rows: int = Field(ge=1, le=30)
    prefilled: list[list[str]] | None = None

class MultipleChoiceArea(BaseModel):
    type: Literal["multiple_choice"]
    choices: list[str] = Field(min_length=2, max_length=8)
    layout: Literal["list", "two_column"] = "list"

ResponseArea = Annotated[
    Union[NoneArea, BlankArea, LinesArea, GridArea, NumberLineArea, TableArea, MultipleChoiceArea],
    Field(discriminator="type")
]