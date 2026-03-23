from flask import Flask, request, jsonify
from model1_predict import predict_model1
from model2_predict import predict_model2
from model3_predict import predict_model3

app = Flask(__name__)


@app.route("/")
def home():
    return "Dwaipayan Pattanaik Cancer ML Project API is running."


@app.route("/model1", methods=["POST"])
def model1_route():
    data = request.get_json(force=True)

    result = predict_model1(
        avg_beta=data["avg_beta"],
        cancer_type=data["cancer_type"]
    )
    return jsonify(result)


@app.route("/model2", methods=["POST"])
def model2_route():
    data = request.get_json(force=True)

    result = predict_model2(
        cancer_type=data["cancer_type"],
        stage_group=data.get("stage_group"),
        stage_clean=data.get("stage_clean"),
        tumor_stage=data.get("tumor_stage"),
        age=data.get("age"),
        smoking_status=data.get("smoking_status")
    )
    return jsonify(result)


@app.route("/model3", methods=["POST"])
def model3_route():
    data = request.get_json(force=True)

    result = predict_model3(
        avg_methylation=data["avg_methylation"],
        tissue_type=data["tissue_type"]
    )
    return jsonify(result)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)