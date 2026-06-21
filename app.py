import email

from flask import Flask, render_template, request, redirect,flash
from GenAI import insights
from database import workers,attendance
from datetime import datetime
from flask import redirect,Response
import csv
import pickle

model = pickle.load(
    open("attendance_model.pkl", "rb")
)
app = Flask(__name__)
app.secret_key = "workforceai123"
current_user_email = ""

@app.route("/")
def home():

    return render_template(
        "landing.html"
    )

@app.route("/register", methods=["POST"])
def register():

    name = request.form["name"]
    email = request.form["email"]
    contractor = request.form["contractor"]
    password=request.form["password"]

    workers.insert_one({
        "name": name,
        "email": email,
        "contractor": contractor,
        "password":password
    })

    return redirect("/loginpage")

@app.route("/loginpage")
def loginpage():
    return render_template("login.html")


@app.route("/registerpage")
def registerpage():
    return render_template("register.html")


@app.route("/login",methods=["POST"])
def login():

    global current_user_email

    email=request.form["email"]
    password=request.form["password"]

    user=workers.find_one({
        "email":email,
        "password":password
    })

    if user:

        current_user_email = email

        records = list(
        attendance.find({
            "worker_email": email
        })
    )

    attendance_days = len(records)

    attendance_percentage = round(
        (attendance_days / 30) * 100,
        2
    )

    latest_record = attendance.find_one(
        {"worker_email": email},
        sort=[("_id",-1)]
    )

    current_shift = "Not Marked"
    status = "Inactive"

    if latest_record:

        current_shift = latest_record.get(
            "shift",
            "Not Marked"
        )

        status = latest_record.get(
            "status",
            "Inactive"
        )

    return render_template(
        "worker_dashboard.html",
        name=user["name"],
        attendance_percentage=attendance_percentage,
        current_shift=current_shift,
        status=status
    )

    flash("Invalid Email or Password")
    return redirect("/loginpage")

@app.route("/attendancepage")
def attendancepage():

    user = workers.find_one({
        "email": current_user_email
    })

    return render_template(
        "attendance.html",
        name=user["name"]
    )


@app.route("/historypage")
def historypage():

    records = attendance.find({
        "worker_email":
        current_user_email
    })
    user = workers.find_one({
    "email": current_user_email
})

    return render_template(
    "history.html",
    records=records,
    name=user["name"]
)
   

from datetime import datetime

@app.route("/checkin", methods=["POST"])
def checkin():

    shift=request.form["shift"]

    attendance.insert_one({

        "worker_email":
        current_user_email,

        "date":
        datetime.now().strftime("%d-%m-%Y"),

        "checkin":
        datetime.now().strftime("%H:%M:%S"),

        "shift":shift,

        "status":"Present"
    })

    flash("Attendance marked successfully!")
    return redirect("/attendancepage")      
@app.route("/checkout", methods=["POST"])
def checkout():

    latest = attendance.find_one(
        {"status":"Present"},
        sort=[("_id",-1)]
    )

    if latest:

        checkout_time = datetime.now()

        today = datetime.now().strftime("%d-%m-%Y")

        checkin_datetime = datetime.strptime(
            today + " " + latest["checkin"],
            "%d-%m-%Y %H:%M:%S"
        )

        working_hours = str(
            checkout_time - checkin_datetime
        ).split(".")[0]

        attendance.update_one(
            {"_id": latest["_id"]},
            {
                "$set":{
                    "checkout":
                    checkout_time.strftime("%H:%M:%S"),

                    "working_hours":
                    working_hours,

                    "status":"Checked Out"
                }
            }
        )

        flash("Checked out successfully!")
        return redirect("/attendancepage")

@app.route("/adminloginpage")
def adminloginpage():

    return render_template(
        "admin_login.html"
    )


@app.route("/adminlogin", methods=["POST"])
def adminlogin():

    email = request.form["email"]
    password = request.form["password"]

    if email == "admin@gmail.com" and password == "admin123":

        return redirect("/admin")

    return "Invalid Admin Login"

@app.route("/admin")
def admin():

    records = attendance.find()

    recent_records = attendance.find().sort("_id",-1).limit(5)

    total_workers = workers.count_documents({})
    total_records = attendance.count_documents({})

    present_count = attendance.count_documents({
        "status":"Present"
    })

    checkout_count = attendance.count_documents({
        "status":"Checked Out"
    })

    return render_template(
        "admin_dashboard.html",
        records=records,
        recent_records=recent_records,
        total_workers=total_workers,
        total_records=total_records,
        present_count=present_count,
        checkout_count=checkout_count,
        name="Admin"
    )
@app.route("/logout")
def logout():

    return redirect("/")

@app.route("/workerhome")
def workerhome():
    user = workers.find_one({
    "email": current_user_email
    })

    records = list(
    attendance.find({
        "worker_email": current_user_email
    })
    )

    attendance_days = len(records)

    attendance_percentage = round(
    (attendance_days / 30) * 100,
    2
    )

    latest_record = attendance.find_one(
    {"worker_email": current_user_email},
    sort=[("_id",-1)]
    )

    current_shift = "Not Marked"
    status = "Inactive"

    if latest_record:

        current_shift = latest_record.get(
        "shift",
        "Not Marked"
    )

    status = latest_record.get(
        "status",
        "Inactive"
    )

    return render_template(
    "worker_home.html",
    name=user["name"],
    attendance_days=attendance_days,
    attendance_percentage=attendance_percentage,
    current_shift=current_shift,
    status=status
)

@app.route("/workers")
def workers_page():

    all_workers = workers.aggregate([
        {
            "$group": {
                "_id": "$email",
                "name": {"$first": "$name"},
                "email": {"$first": "$email"},
                "contractor": {"$first": "$contractor"}
            }
        }
    ])

    return render_template(
        "workers.html",
        workers=all_workers,
        name="Admin"
    )

@app.route("/attendance-records")
def attendance_records():

    records = attendance.find()

    return render_template(
        "attendance_records.html",
        records=records,
        name="Admin"
    )

@app.route("/reports")
def reports():
            total_workers = workers.count_documents({})
            total_records = attendance.count_documents({})

            present_count = attendance.count_documents({
            "status":"Present"
            })

            checkout_count = attendance.count_documents({
            "status":"Checked Out"
            })

            attendance_percentage = 0

            if total_records > 0:

                attendance_percentage = round(
                (checkout_count / total_records) * 100,
                2
            )

            insights = []

            if attendance_percentage >= 80:

                insights.append(
                "Excellent workforce attendance rate."
            )

            else:

                insights.append(
                "Attendance rate needs improvement."
             )

            if checkout_count > 0:

                insights.append(
                f"{checkout_count} workers completed checkout."
            )

            if present_count > 0:

                insights.append(
                f"{present_count} workers are currently active."
            )

            contractor_data = list(
            workers.aggregate([
            {
            "$group":{
                "_id":"$contractor",
                "count":{"$sum":1}
            }
        }
    ])
)

            working_hours_data = attendance.find({
            "status":"Checked Out"
            })
            return render_template(
    "reports.html",
    total_workers=total_workers,
    total_records=total_records,
    present_count=present_count,
    checkout_count=checkout_count,
    contractor_data=contractor_data,
    working_hours_data=working_hours_data,
    attendance_percentage=attendance_percentage,
    insights=insights,
    name="Admin"
)


@app.route("/delete-worker/<email>")
def delete_worker(email):

    workers.delete_one({
        "email": email
    })

    return redirect("/workers")

@app.route("/download-report")
def download_report():

    records = attendance.find()

    def generate():

        data = []

        data.append([
            "Email",
            "Date",
            "Check In",
            "Check Out",
            "Hours",
            "Shift",
            "Status"
        ])

        for record in records:

            data.append([
                record.get("worker_email",""),
                record.get("date",""),
                record.get("checkin",""),
                record.get("checkout",""),
                record.get("working_hours",""),
                record.get("shift",""),
                record.get("status","")
            ])

        output = ""

        for row in data:

            output += ",".join(
                map(str,row)
            ) + "\n"

        return output

    return Response(
        generate(),
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=attendance_report.csv"
        }
    )

@app.route("/prediction")
def prediction():

    all_workers = workers.find()

    return render_template(
        "prediction.html",
        workers=all_workers,
        name="Admin"
    )
@app.route("/predict-worker", methods=["POST"])
def predict_worker():

    email = request.form["email"]

    records = list(
        attendance.find({
            "worker_email": email
        })
    )

    attendance_days = len(records)

    absent_days = max(
        0,
        30 - attendance_days
    )

    total_hours = 0

    for r in records:

        hours = r.get(
            "working_hours",
            "0:00:00"
        )

        try:

            h = int(
                hours.split(":")[0]
            )

            total_hours += h

        except:

            pass

    avg_hours = (
        total_hours / attendance_days
        if attendance_days > 0
        else 0
    )

    result = model.predict([
        [
            attendance_days,
            absent_days,
            avg_hours
        ]
    ])

    prediction = result[0]

    if prediction == "Regular":

        risk = "Low"

        recommendation = (
            "Excellent attendance record. "
            "Worker is reliable and consistent."
        )

    elif prediction == "Irregular":

        risk = "Medium"

        recommendation = (
            "Attendance needs monitoring. "
            "Worker has moderate absenteeism."
        )

    else:

        risk = "High"

        recommendation = (
            "High absence risk detected. "
            "Immediate attention recommended."
        )

    return render_template(
        "prediction_result.html",
        prediction=prediction,
        risk=risk,
        recommendation=recommendation,
        email=email,
        attendance_days=attendance_days,
        absent_days=absent_days,
        avg_hours=round(avg_hours, 2),
        name="Admin"
    )

    
if __name__ == "__main__":
    app.run(debug=True)




