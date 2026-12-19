from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, PlainSerializer
from pydantic.alias_generators import to_camel

# Pydantic sends Decimal as a JSON string; values are already rounded, so the
# float conversion happens only at the JSON boundary.
Score = Annotated[Decimal, PlainSerializer(float, return_type=float)]


class RequestSchema(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, extra="forbid")


class ResponseSchema(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel, validate_by_name=True, from_attributes=True
    )
