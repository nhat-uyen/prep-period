from dataclasses import dataclass
from enum import Enum


class Status(str, Enum):
  VERIFIED = "verified"   # model's solution is correct
  MISMATCH = "mismatch"   # model's sollution and validation solution does not match
  UNCHECKED = "unchecked"   # problems cannot be checked


@dataclass(frozen=True)
class Result:
  status: Status
  reason: str = ""

  def as_dict(self) -> dict:
    return {"status": self.status.value, "reason": self.reason}
