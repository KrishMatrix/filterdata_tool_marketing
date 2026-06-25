import io
import pandas as pd
from flask import Flask, render_template, request, jsonify, send_file

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB limit


def load_and_clean(file_obj, label):
    raw = file_obj.read()

    # Auto-detect delimiter (handles comma, semicolon, tab, etc.)
    # Falls back to latin-1 if the file isn't valid UTF-8
    for encoding in ("utf-8-sig", "latin-1"):
        try:
            df = pd.read_csv(io.BytesIO(raw), sep=None, engine="python", encoding=encoding)
            break
        except Exception:
            continue
    else:
        raise ValueError(f"Could not parse {label}: unsupported encoding or format.")

    if df.empty:
        raise ValueError(f"{label} is empty.")

    # Strip spaces and surrounding quotes from column names, then lowercase
    df.columns = df.columns.str.strip().str.strip('"').str.lower()

    # Normalise known email column name variants
    for alias in ("e-mail", "attendee email", "purchaser email", "e_mail"):
        if alias in df.columns and "email" not in df.columns:
            df = df.rename(columns={alias: "email"})
            break

    if "email" not in df.columns:
        raise ValueError(
            f"No 'email' column in {label}. Found: {list(df.columns)}"
        )

    # Strip spaces and quotes from email values, lowercase
    df["email"] = df["email"].astype(str).str.strip().str.strip('"').str.lower()
    return df


def compare(registered_df, participants_df):
    reg_emails = set(registered_df["email"])
    par_emails = set(participants_df["email"])

    both = reg_emails & par_emails
    reg_only = reg_emails - par_emails
    par_only = par_emails - reg_emails

    attended_registered = registered_df[registered_df["email"].isin(both)]
    registered_not_attended = registered_df[registered_df["email"].isin(reg_only)]
    attended_not_registered = participants_df[participants_df["email"].isin(par_only)]

    return {
        "attended_registered": attended_registered,
        "registered_not_attended": registered_not_attended,
        "attended_not_registered": attended_not_registered,
        "total_registered": len(registered_df),
        "total_participants": len(participants_df),
    }


# In-memory store for last comparison result (single-user tool)
_last_result = {}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/compare", methods=["POST"])
def compare_route():
    global _last_result

    registered_file = request.files.get("registered")
    participants_file = request.files.get("participants")

    if not registered_file or not participants_file:
        return jsonify({"error": "Both CSV files are required."}), 400

    try:
        registered_df = load_and_clean(registered_file.stream, "Registered CSV")
        participants_df = load_and_clean(participants_file.stream, "Participants CSV")
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    result = compare(registered_df, participants_df)
    _last_result = result

    def df_to_list(df):
        return {
            "columns": list(df.columns),
            "rows": df.fillna("").values.tolist(),
        }

    return jsonify(
        {
            "summary": {
                "total_registered": result["total_registered"],
                "total_participants": result["total_participants"],
                "attended_registered": len(result["attended_registered"]),
                "registered_not_attended": len(result["registered_not_attended"]),
                "attended_not_registered": len(result["attended_not_registered"]),
            },
            "tables": {
                "attended_registered": df_to_list(result["attended_registered"]),
                "registered_not_attended": df_to_list(result["registered_not_attended"]),
                "attended_not_registered": df_to_list(result["attended_not_registered"]),
            },
        }
    )


@app.route("/download/<group>")
def download(group):
    valid = {
        "attended_registered",
        "registered_not_attended",
        "attended_not_registered",
    }
    if group not in valid:
        return "Not found", 404

    df = _last_result.get(group)
    if df is None:
        return "No data available. Run a comparison first.", 400

    buf = io.StringIO()
    df.to_csv(buf, index=False)
    buf.seek(0)

    return send_file(
        io.BytesIO(buf.getvalue().encode()),
        mimetype="text/csv",
        as_attachment=True,
        download_name=f"{group}.csv",
    )


if __name__ == "__main__":
    app.run(debug=True)
