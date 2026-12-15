"""OpenAPI metadata for behavior enforced by the HTTP adapters."""

from typing import Any

from fastapi import FastAPI

from mimir_backend.session_guard import COOKIE

SESSION_SECURITY: dict[str, Any] = {
    "security": [{"bearerAuth": []}, {"cookieAuth": []}]
}
BROWSER_MUTATION: dict[str, Any] = {
    "parameters": [
        {"$ref": "#/components/parameters/BrowserCSRF"},
        {"$ref": "#/components/parameters/BrowserOrigin"},
    ]
}
SESSION_MUTATION = SESSION_SECURITY | BROWSER_MUTATION
PRIVATE_HEADERS = {"Cache-Control": {"$ref": "#/components/headers/NoStore"}}
LOGIN_HEADERS = PRIVATE_HEADERS | {
    "Set-Cookie": {"$ref": "#/components/headers/SessionCookie"}
}
LOGOUT_HEADERS = PRIVATE_HEADERS | {
    "Set-Cookie": {"$ref": "#/components/headers/ExpiredSessionCookie"}
}


class MimirAPI(FastAPI):
    """Expose generated schema metadata offline while keeping docs routes disabled."""

    def openapi(self) -> dict[str, Any]:
        if self.openapi_schema is not None:
            return self.openapi_schema
        schema = super().openapi()
        # S01-AUTH describes the credential guard and PostgreSQL session policy.
        schema["x-mimir-authentication"] = {
            "session_model": "opaque",
            "transports": {"cli": "bearerAuth", "web": "cookieAuth"},
            "mutually_exclusive": True,
            "stored_client_type_binding": True,
            "idle_days": 30,
            "absolute_days": 90,
            "implicit_renewal": True,
            "refresh_endpoint": False,
            "csrf_header": "X-Mimir-CSRF",
            "csrf_value": "1",
            "browser_https_required": True,
            "exact_trusted_origin": True,
            "trusted_host_required": True,
            "credentialed_cross_origin": False,
        }
        components = schema.setdefault("components", {})
        components["securitySchemes"] = {
            "bearerAuth": {"type": "http", "scheme": "bearer"},
            "cookieAuth": {
                "type": "apiKey",
                "in": "cookie",
                "name": COOKIE,
                "description": "HTTPS-only web-issued session. Bearer and cookie are mutually exclusive.",
            },
        }
        components["parameters"] = {
            "BrowserCSRF": {
                "name": "X-Mimir-CSRF",
                "in": "header",
                "required": False,
                "schema": {"type": "string", "const": "1"},
                "description": "Required only for browser mutations, including web login and logout.",
                "x-mimir-browser-requirement": {
                    "clients": ["web"],
                    "mutations": "required",
                    "authenticated_get": "not_required",
                    "cli": "not_required",
                },
            },
            "BrowserOrigin": {
                "name": "Origin",
                "in": "header",
                "required": False,
                "schema": {"type": "string"},
                "description": "Browser mutations require the exact configured trusted origin.",
                "x-mimir-browser-requirement": {
                    "clients": ["web"],
                    "mutations": "exact_configured_origin_required",
                    "authenticated_get": "reject_unauthorized_if_present",
                    "trust_from_host_or_forwarded": False,
                },
            },
        }
        cookie = {
            "name": COOKIE,
            "http_only": True,
            "secure": True,
            "same_site": "Strict",
            "path": "/",
            "domain": None,
            "required_for": "web",
            "forbidden_for": "cli",
            "transport": "https",
        }
        components["headers"] = {
            "NoStore": {
                "required": True,
                "schema": {"type": "string", "const": "no-store"},
            },
            "SessionCookie": {
                "schema": {"type": "string"},
                "x-mimir-cookie": cookie
                | {
                    "max_age": "positive_bounded_by_remaining_absolute_seconds",
                },
            },
            "ExpiredSessionCookie": {
                "schema": {"type": "string"},
                "x-mimir-cookie": cookie | {"max_age": 0},
            },
        }
        return schema
