from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class RequestSchema(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, extra="forbid")


class ResponseSchema(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, validate_by_name=True)
