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
            status = "201" if "201" in operation["responses"] else "200"
            assert operation["responses"][status]["content"]["application/json"]["schema"]
            if ((method in {"patch", "put"} and path not in { "/deliveries/{delivery_id}/assign/{driver_id}", "/deliveries/{delivery_id}/pickup", "/deliveries/{delivery_id}/complete"})
                    or (method == "post" and "/deactivate" not in path and path not in { "/orders/{order_id}/cancel", "/orders/{order_id}/delivery"})):
                assert operation["requestBody"]["content"]["application/json"]["schema"]
                assert "422" in operation["responses"]
            if "{restaurant_id}" in path:
                assert "404" in operation["responses"]


def test_interactive_docs_are_available():
    response = TestClient(app).get("/docs")
    assert response.status_code == 200
    assert "swagger-ui" in response.text


def test_cancellation_documents_a_bodyless_authenticated_action():
    operation = TestClient(app).get("/openapi.json").json()["paths"]["/orders/{order_id}/cancel"]["post"]
    assert "requestBody" not in operation
    assert operation["security"]
    assert {"200", "401", "403", "404", "409", "503"} <= set(operation["responses"])
