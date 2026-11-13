from fastapi.testclient import TestClient

from app.main import app


def test_api_documentation_describes_every_operation():
    response = TestClient(app).get("/openapi.json")
    assert response.status_code == 200
    schema = response.json()
    methods = {"get", "post", "patch", "put", "delete"}

    for path, operations in schema["paths"].items():
        for method, operation in operations.items():
            if method not in methods:
                continue
            assert operation.get("description"), (method, path)
            assert operation.get("summary"), (method, path)
            for parameter in operation.get("parameters", []):
                assert parameter.get("description"), (path, parameter["name"])
            status = "201" if method == "post" and "/deactivate" not in path else "200"
            assert operation["responses"][status]["content"]["application/json"]["schema"]
            if method in {"patch", "put"} or (method == "post" and "/deactivate" not in path):
                assert operation["requestBody"]["content"]["application/json"]["schema"]
                assert "422" in operation["responses"]
            if "{restaurant_id}" in path:
                assert "404" in operation["responses"]


def test_interactive_docs_are_available():
    response = TestClient(app).get("/docs")
    assert response.status_code == 200
    assert "swagger-ui" in response.text
