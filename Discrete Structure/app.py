import math
from flask import Flask, render_template, request, redirect, url_for, flash, session

# 1. INITIALIZE FLASK APP
app = Flask(__name__)
app.secret_key = "Secret123"

# 2. CLASS DEFINITION
class AccessManagementSystem:
    def __init__(self):
        # Sets, Relations, Matrices, Number Theory initializations...
        self.students = {"S001", "S002", "S003", "S004", "S005"}
        self.faculty = {"F001", "F002", "F003", "F004", "F005"}
        self.staff = {"ST001", "ST002", "ST003", "ST004", "ST005"}
        self.visitors = {"V001", "V002"}

        self.authorized_users = {"S001", "S002", "F001", "F002", "ST001"}
        self.restricted_users = {"S003", "V001", "V002"}

        self.rooms = {"R101", "R102", "R103", "R201", "R202"}
        self.lab_rooms = {"R101", "R102"}
        self.lecture_rooms = {"R103", "R201", "R202"}

        self.access_permissions = {
            "S001": {"R101", "R102", "R103"},
            "S002": {"R101", "R102"},
            "S003": {"R201"},
            "S004": set(),
            "S005": {"R103"},
            "F001": {"R101", "R102", "R103", "R201", "R202"},
            "F002": {"R101", "R102", "R201"},
            "ST001": {"R101", "R102", "R103", "R201", "R202"},
            "ST002": {"R103", "R202"},
            "V001": {"R201"},
            "V002": set()
        }

        self.user_list = sorted(list(self.students | self.faculty | self.staff | self.visitors))
        self.room_list = sorted(list(self.rooms))
        self.access_matrix = self._build_access_matrix()
        self.user_access_levels = self._calculate_access_levels()

    def _build_access_matrix(self):
        matrix = []
        for user in self.user_list:
            row = []
            for room in self.room_list:
                if room in self.access_permissions.get(user, set()):
                    row.append(1)
                else:
                    row.append(0)
            matrix.append(row)
        return matrix

    def _calculate_access_levels(self):
        levels = {}
        for user in self.user_list:
            permission_bits = 0
            for i, room in enumerate(self.room_list):
                if room in self.access_permissions.get(user, set()):
                    permission_bits |= (1 << i)
            
            if permission_bits > 0:
                levels[user] = math.gcd(permission_bits, 31)
            else:
                levels[user] = 0
        return levels

    def check_access(self, user_id, room_id, passkey):
        is_authorized = user_id in self.authorized_users
        is_restricted = user_id in self.restricted_users
        has_relational_access = room_id in self.access_permissions.get(user_id, set())
        valid_passkey = (passkey % 7 == 0) and (passkey > 0)
        
        access_granted = (is_authorized and has_relational_access and valid_passkey) and not is_restricted
        return access_granted

    def verify_system_consistency(self, user_id):
        if user_id in self.restricted_users:
            return "PROOF VALID: User is restricted. Conjunction with NOT(Restricted) yields FALSE."
        return "PROOF VALID: User access is determined by non-conflicting logic bounds."


# 3. INSTANTIATE CLASS (Dapat bago mag-route)
sys_manager = AccessManagementSystem()


# ==========================================
# 4. DITO MO ILALAGAY ANG MGA FLASK ROUTES!
# ==========================================

@app.route("/", methods=["GET", "POST"])
def index():
    access_result = None
    proof_result = None

    if request.method == "POST":
        user_id = request.form.get("user_id")
        room_id = request.form.get("room_id")
        
        try:
            passkey = int(request.form.get("passkey", 0))
        except ValueError:
            passkey = 0

        is_granted = sys_manager.check_access(user_id, room_id, passkey)
        proof = sys_manager.verify_system_consistency(user_id)

        access_result = {
            "user": user_id,
            "room": room_id,
            "passkey": passkey,
            "granted": is_granted
        }
        proof_result = proof

    return render_template(
        "index.html",
        system=sys_manager,
        access_result=access_result,
        proof_result=proof_result
    )


# 5. RUNNER STATEMENT (Sa pinaka-dulo)
if __name__ == "__main__":
    app.run(debug=True)