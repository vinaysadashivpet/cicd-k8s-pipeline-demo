from flask import Flask, jsonify
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
import time

app = Flask(__name__)

REQUEST_COUNT = Counter(
    "app_requests_total", "Total number of requests", ["endpoint"]
)

START_TIME = time.time()


@app.route("/")
def index():
    REQUEST_COUNT.labels(endpoint="/").inc()
    return jsonify(
        {
            "message": "CI/CD + Kubernetes demo API",
            "uptime_seconds": round(time.time() - START_TIME, 2),
        }
    )


@app.route("/health")
def health():
    REQUEST_COUNT.labels(endpoint="/health").inc()
    return jsonify({"status": "ok"}), 200


@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
