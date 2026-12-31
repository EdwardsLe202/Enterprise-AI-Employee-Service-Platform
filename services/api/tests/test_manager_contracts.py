"""Keep the documented operations aligned with the cookie and write contract."""

from app.main import app


def test_manager_openapi():
    spec = app.openapi()
    assert spec["components"]["securitySchemes"]["PortalSession"]["name"] == "portal_session"
    contracts = [
        ("get", "/me", 200),
        ("get", "/manager/onboarding", 200),
        ("get", "/employees/{employee_id}/onboarding", 200),
        ("post", "/tasks/{task_id}/complete", 200),
        ("get", "/hr/employees", 200),
        ("get", "/hr/directory", 200),
        ("post", "/hr/employees", 201),
        ("get", "/hr/employees/{employee_id}", 200),
        ("post", "/hr/employees/{employee_id}/assignments", 201),
        ("post", "/auth/local-hr", 204),
        ("post", "/auth/local-manager", 204),
    ]
    for method, path, success in contracts:
        op = spec["paths"]["/api/v1" + path][method]
        assert op["tags"] and op["summary"] and op["description"]
        assert str(success) in op["responses"]
        if success != 204:
            assert op["security"] == [{"PortalSession": []}]
            assert "schema" in op["responses"][str(success)]["content"]["application/json"]
        if method == "post":
            assert op["requestBody"]["required"]
            if success != 204:
                assert {
                    p["name"] for p in op["parameters"] if p["in"] == "header" and p["required"]
                } == {"X-CSRF-Token", "Idempotency-Key"}
                assert "409" in op["responses"]
        for code, response in op["responses"].items():
            if int(code) >= 400:
                assert response["content"]["application/json"]["schema"]["$ref"].endswith(
                    "ErrorBody"
                )
