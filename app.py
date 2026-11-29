from flask import Flask, render_template, request, send_file
import io
from excel_exporter import export_module_to_excel

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/export-excel", methods=["POST"])
def export_excel():
    data = request.get_json(force=True)
    sub_module = data.get("subModule", "")
    payload = data.get("payload", {})
    lang = data.get("lang", "ID")
    
    excel_buf = export_module_to_excel(sub_module, payload, lang=lang)
    filename = f"{sub_module}_report.xlsx"
    return send_file(
        excel_buf,
        as_attachment=True,
        download_name=filename,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

if __name__ == "__main__":
    app.run(debug=True)
