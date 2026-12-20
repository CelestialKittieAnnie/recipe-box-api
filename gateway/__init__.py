from flask import Flask

from gateway.config import GatewayConfig


def create_app():
    app = Flask(__name__)
    app.config.from_object(GatewayConfig)

    from gateway.routes import gateway_bp

    app.register_blueprint(gateway_bp)
    return app
