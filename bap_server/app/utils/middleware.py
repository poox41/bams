"""
WSGI中间件
"""


def registry_wsgi_middleware(app):
    """注册"""
    # flask app 注册中间件事改写wsgi_app
    app.wsgi_app = CorsMiddleware(app.wsgi_app, credentials=True)
    return app


class CorsMiddleware(object):
    """CORS WSGI Middleware"""

    def __init__(
        self, application, origin="*", credentials=False, headers=["*"], methods=["*"], expose_headers=[], max_age=600
    ):
        self.application = application

        self.cors_headers = [("Access-Control-Allow-Origin", origin)]
        if credentials:
            self.cors_headers.append(("Access-Control-Allow-Credentials", "true"))

        self.cors_preflight_headers = [
            ("Access-Control-Allow-Headers", ", ".join(headers)),
            ("Access-Control-Allow-Methods", ", ".join(methods)),
            ("Access-Control-Max-Age", str(max_age)),
        ]

        self.cors_non_preflight_headers = [("Access-Control-Expose-Headers", ", ".join(expose_headers))]

    def __call__(self, environ, start_response):
        # 是个options方法就返回200
        if environ.get("REQUEST_METHOD", "").lower() == "options":
            start_response("200 OK", self.cors_headers + self.cors_preflight_headers)
            return []

        # 天际 cors headers
        def wrapped_start_response(status, headers):
            start_response(status, headers + self.cors_headers + self.cors_non_preflight_headers)

        return self.application(environ, wrapped_start_response)
