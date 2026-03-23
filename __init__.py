# app.py
from flask import Flask
from api.routes import scrape_bp

def create_app():
    app = Flask(__name__)

    # Register blueprints
    app.register_blueprint(scrape_bp)

    # You can also add a status endpoint here or in a separate blueprint
    @app.route('/status')
    def status():
        return {"status": "ok"}

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)