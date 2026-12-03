from fastapi.testclient import TestClient
from pydantic import BaseModel


def get[R: BaseModel](
    client: TestClient,
    url: str,
    query: BaseModel,
    response: type[R],
) -> R:
    result = client.get(url, params=query.model_dump(mode="json"))
    result.raise_for_status()
    return response.model_validate_json(result.content)
