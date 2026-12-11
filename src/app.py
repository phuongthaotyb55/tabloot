import os
from datetime import date, timedelta

from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from flask_wtf.csrf import CSRFProtect

from core import find_slots
from db import (
    add_watch,
    delete_watch,
    get_user_by_id,
    get_user_by_token,
    get_user_watches,
    get_venues,
    set_watch_active,
)
from rules import DAYS

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")
app.permanent_session_lifetime = timedelta(days=90) # Set the login to last 3 months

csrf = CSRFProtect(app)
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.getenv("COOKIE_SECURE") == "1"

def current_user():
    user_id = session.get("user_id")
    if user_id is None:
        return None
    return get_user_by_id(user_id)

@app.context_processor
def inject_user():
    return {"me": current_user()}

@app.route("/")
def home():
    return render_template("check.html", venues=get_venues(), slots=None, error=None)
    

@app.route("/check")
def check():
    
    venues = get_venues()

    def show_error(message):
        return render_template("check.html", venues=venues, slots=None, error=message)

    venues_by_id = {str(v["id"]): v for v in venues}
    venue = venues_by_id.get(request.args.get("venue_id"))
    if venue is None:
        return show_error("Please pick a restaurant.")

    watch_date = request.args.get("date")
    if watch_date is None:
        return show_error("Please pick a date")
    try:
        date_formatted = date.fromisoformat(watch_date)
    except ValueError:
        return show_error("That date is not valid!!")
    if date_formatted < date.today():
        return show_error("Please pick a date not in the past")

    time_from = request.args.get("time_from")
    time_to = request.args.get("time_to")
    if not time_from or not time_to:
        return show_error("Please pick both a start and an end time.")
    if time_from >= time_to:
        return show_error("'To' time must be later than the 'From' time.")
    
    try:
        party_size = int(request.args.get("party_size"))
    except (TypeError, ValueError):
        return show_error("Party size must be a number")
    if party_size is None:
        return show_error("Please select how many people.")
    if not 1 <= party_size <=20:
        return show_error("Please pick a party size between 1 and 20")

    watch = {
        "name": venue["name"],
        "platform": venue["platform"],
        "external_id": venue["external_id"],
        "dates": [watch_date],
        "time_from": time_from,
        "time_to": time_to,
        "venue_id": venue["id"]
    }

    try:
        result = find_slots(watch, party_size)
    except Exception as e:
        return show_error(f"Couldn't reach {venue['name']}: {e}")

    slots = result.get(watch_date, [])

    return render_template("check.html", venues=venues, slots=slots, error=None)


@app.route("/watches")
def watches():
    user = current_user()
    if user is None:
        return redirect(url_for("no_access"))
    return render_template("watches.html", watches=get_user_watches(user_id=user["id"]),  venues=get_venues(), days = DAYS)


@app.route("/watches/<int:watch_id>/delete", methods=["POST"])
def delete_this_watch(watch_id):
    user = current_user()
    if user is None:
        return redirect(url_for("no_access"))
    delete_watch(watch_id, user["id"])
    return redirect(url_for("watches"))

@app.route("/watches/<int:watch_id>/toggle", methods = ["POST"])
def toggle_watch(watch_id):
    user = current_user()
    if user is None:
        return redirect(url_for("no_access"))
    active = request.form.get("active") == "true" # Turns the text form sends into Python True/False
    set_watch_active(watch_id, user_id = user["id"], active = active)
    return  redirect(url_for("watches"))

@app.route("/watches", methods=["POST"])
def add_watch_route():
    user = current_user()
    if user is None:
        return redirect(url_for("no_access"))
    venues = get_venues()
    

    def fail(message):
        flash(message, "error")
        return render_template("watches.html", watches=get_user_watches(user_id=user["id"]), venues=venues, days = DAYS)

    venues_by_id = {str(v["id"]): v for v in venues}
    venue = venues_by_id.get(request.form.get("venue_id"))
    if venue is None:
        return fail("Please pick a restaurant.")

    time_from = request.form.get("time_from")
    time_to = request.form.get("time_to")
    if not time_from or not time_to:
        return fail("Please pick both a start and an end time")
    if time_from >= time_to:
        return fail("The 'To' time must be later than the 'From' time")

    try:
        party_size = int(request.form.get("party_size"))
    except (ValueError, TypeError):
        return fail("Party size must be a number")
    if not 1 <= party_size <= 20:
        return fail("Please pick a party size between 1 and 20.")


    if request.form.get("mode") == "dates":
        dates = [d for d in request.form.getlist("dates") if d]
        if not dates:
            return fail("Please pick at least one date.")
        for d in dates:
            try:
                if date.fromisoformat(d) < date.today():
                    return fail(f"{d} is in the past.")
            except ValueError:
                    return fail(f"{d} is not a valid date.")
        day_index, weeks_ahead = None, None

    elif request.form.get("mode") == "weekly":
        try:
            day_index =  int(request.form.get("day_index")) 
        except (ValueError, TypeError):
            return fail("Days should be a number ")
        if not 0 <= day_index <= 6:
            return fail("Days should be a number between 1 and 6")

        try:
            weeks_ahead = int(request.form.get("weeks_ahead"))
        except (ValueError, TypeError):
            return fail("Weeks_ahead must a number ")
        if not 1 <= weeks_ahead <= 42:
            return fail("Weeks_ahead must be a number between 0 and 42")
        
        dates = None

    else:
        return fail("Choose specific dates or every week.")

    add_watch(user["id"], venue["id"], party_size, time_from, time_to, dates, day_index, weeks_ahead)
    
    when = ", ".join(dates) if dates else f"every {DAYS[day_index]} for {weeks_ahead} weeks"
    flash(f"[WATCH ADDED] {venue['name']}: {time_from}–{time_to}, {when}, {party_size} people", "success")

    return redirect(url_for("watches"))

@app.route("/u/<token>")
def login_with_link(token):
    user = get_user_by_token(token)
    if user is None:
        abort(404)                     
    session["user_id"] = user["id"]     # remember this browser = this user
    session.permanent = True            # keep it after the browser closes
    flash(f"Hi {user['name']} 👋", "success")
    return redirect(url_for("watches"))

@app.route("/no-access")
def no_access():
    return render_template("no_access.html"), 403

@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("Logged out! Use your link to log in again.", "success")
    return redirect(url_for("no_access"))

if __name__ == "__main__":
    app.run(debug=True, port = 8000)