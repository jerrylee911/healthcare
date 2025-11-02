import tkinter as tk
from tkinter import ttk, messagebox

# ---------------- 계산 함수 ----------------
def bmi(height_cm, weight_kg):
    h = height_cm / 100
    return weight_kg / (h ** 2)

def bmi_cat(b):
    if b < 18.5: return "저체중"
    if b < 23: return "정상"
    if b < 25: return "과체중"
    return "비만"

def bmr_mifflin(age, sex, height_cm, weight_kg):
    base = 10 * weight_kg + 6.25 * height_cm - 5 * age
    return base + 5 if sex == "남" else base - 161

def tdee(bmr, activity_level):
    factors = {"아예 안함":1.2, "주 1~3회 운동":1.375, "주 3~5회 운동":1.55, "주 6~7회 운동":1.725}
    return bmr * factors.get(activity_level, 1.55)

# ---------------- DB ----------------
FOOD_DB = {
    "현미밥": {"kcal":220,"P":4.5,"C":46,"F":1.6},
    "닭가슴살": {"kcal":165,"P":31,"C":0,"F":3.6},
    "사과": {"kcal":95,"P":0.5,"C":25,"F":0.3}
}
ACTIVITY_DB = {"걷기":3.3, "조깅":7.0, "스쿼트":6.0}
ACTIVITY_LEVELS = ["아예 안함","주 1~3회 운동","주 3~5회 운동","주 6~7회 운동"]

# ---------------- 앱 클래스 ----------------
class HealthApp:
    def __init__(self, root):
        self.root = root
        root.title("🌿 건강 관리 프로그램")
        root.geometry("520x680")
        root.resizable(False, False)

        self.day = {"foods": [], "activities": []}

        # 스타일(간단)
        style = ttk.Style(root)
        # 플랫폼에 따라 테마가 다르므로 안전한 기본 테마 사용
        try:
            style.theme_use('clam')
        except:
            pass

        # 타이틀
        title = ttk.Label(root, text="🌿 건강 관리 도우미", font=("Helvetica", 18, "bold"))
        title.pack(pady=(12,6))

        # --- 기본정보 프레임 ---
        info_frame = ttk.LabelFrame(root, text="기본 정보", padding=10)
        info_frame.pack(fill="x", padx=12, pady=6)

        ttk.Label(info_frame, text="이름").grid(row=0, column=0, sticky="w")
        self.name_e = ttk.Entry(info_frame); self.name_e.grid(row=0, column=1, padx=6, pady=4)

        ttk.Label(info_frame, text="나이").grid(row=1, column=0, sticky="w")
        self.age_e = ttk.Entry(info_frame); self.age_e.grid(row=1, column=1, padx=6, pady=4)

        ttk.Label(info_frame, text="성별").grid(row=2, column=0, sticky="w")
        self.sex_cb = ttk.Combobox(info_frame, values=["남","여"], width=12); self.sex_cb.set("남"); self.sex_cb.grid(row=2, column=1, padx=6, pady=4)

        ttk.Label(info_frame, text="키(cm)").grid(row=0, column=2, sticky="w")
        self.height_e = ttk.Entry(info_frame); self.height_e.grid(row=0, column=3, padx=6, pady=4)

        ttk.Label(info_frame, text="몸무게(kg)").grid(row=1, column=2, sticky="w")
        self.weight_e = ttk.Entry(info_frame); self.weight_e.grid(row=1, column=3, padx=6, pady=4)

        ttk.Label(info_frame, text="활동수준").grid(row=2, column=2, sticky="w")
        self.activity_cb = ttk.Combobox(info_frame, values=ACTIVITY_LEVELS, width=18); self.activity_cb.set("주 3~5회 운동"); self.activity_cb.grid(row=2, column=3, padx=6, pady=4)

        calc_btn = ttk.Button(info_frame, text="계산하기", command=self.calculate_all)
        calc_btn.grid(row=3, column=0, columnspan=4, pady=(8,0), sticky="ew")

        self.result_lbl = ttk.Label(info_frame, text="", foreground="#0a5")
        self.result_lbl.grid(row=4, column=0, columnspan=4, pady=(8,0))

        # --- 식단 프레임 ---
        food_frame = ttk.LabelFrame(root, text="🍚 식단 추가", padding=10)
        food_frame.pack(fill="x", padx=12, pady=6)

        ttk.Label(food_frame, text="음식").grid(row=0, column=0, sticky="w")
        self.food_cb = ttk.Combobox(food_frame, values=list(FOOD_DB.keys()), width=18); self.food_cb.set("현미밥"); self.food_cb.grid(row=0,column=1,padx=6)
        ttk.Label(food_frame, text="인분").grid(row=0,column=2,sticky="w")
        self.serv_e = ttk.Entry(food_frame, width=6); self.serv_e.insert(0,"1"); self.serv_e.grid(row=0,column=3,padx=6)

        add_food_btn = ttk.Button(food_frame, text="추가", command=self.add_food)
        add_food_btn.grid(row=1, column=0, columnspan=4, pady=(8,0), sticky="ew")

        self.food_listbox = tk.Listbox(food_frame, height=5)
        self.food_listbox.grid(row=2, column=0, columnspan=4, sticky="ew", pady=(8,0))

        # --- 운동 프레임 ---
        act_frame = ttk.LabelFrame(root, text="🏃 운동 추가", padding=10)
        act_frame.pack(fill="x", padx=12, pady=6)

        ttk.Label(act_frame, text="운동").grid(row=0, column=0, sticky="w")
        self.act_cb = ttk.Combobox(act_frame, values=list(ACTIVITY_DB.keys()), width=18); self.act_cb.set("걷기"); self.act_cb.grid(row=0,column=1,padx=6)
        ttk.Label(act_frame, text="분").grid(row=0,column=2,sticky="w")
        self.min_e = ttk.Entry(act_frame, width=6); self.min_e.insert(0,"30"); self.min_e.grid(row=0,column=3,padx=6)

        add_act_btn = ttk.Button(act_frame, text="추가", command=self.add_activity)
        add_act_btn.grid(row=1, column=0, columnspan=4, pady=(8,0), sticky="ew")

        self.act_listbox = tk.Listbox(act_frame, height=5)
        self.act_listbox.grid(row=2, column=0, columnspan=4, sticky="ew", pady=(8,0))

        # --- 요약 프레임 ---
        sum_frame = ttk.LabelFrame(root, text="📊 오늘 요약", padding=10)
        sum_frame.pack(fill="x", padx=12, pady=6)

        self.total_lbl = ttk.Label(sum_frame, text="아직 입력된 항목이 없습니다.")
        self.total_lbl.pack()

        show_btn = ttk.Button(sum_frame, text="합계보기", command=self.show_totals)
        show_btn.pack(pady=6, fill="x")

        # 하단 도움말
        hint = ttk.Label(root, text="※ 음식은 DB 내 항목만 지원. 직접 입력 기능은 요청 시 추가합니다.", font=("Helvetica", 9))
        hint.pack(side="bottom", pady=8)

    # ---------- 기능들 ----------
    def calculate_all(self):
        try:
            name = self.name_e.get().strip() or "사용자"
            age = int(self.age_e.get())
            sex = self.sex_cb.get()
            h = float(self.height_e.get())
            w = float(self.weight_e.get())
            act = self.activity_cb.get()

            b = bmi(h, w)
            bmr = bmr_mifflin(age, sex, h, w)
            kcal = tdee(bmr, act)
            self.result_lbl.config(text=f"{name} | BMI={b:.1f} ({bmi_cat(b)}) | BMR={bmr:.0f} | TDEE={kcal:.0f} kcal")
        except Exception as e:
            messagebox.showerror("입력 오류", "나이/키/몸무게를 정확히 입력했는지 확인하세요.\n\n에러: " + str(e))

    def add_food(self):
        name = self.food_cb.get()
        try:
            serv = float(self.serv_e.get())
        except:
            messagebox.showerror("입력 오류", "인분은 숫자로 입력하세요.")
            return
        if name not in FOOD_DB:
            messagebox.showerror("오류", "선택한 음식이 DB에 없습니다.")
            return
        base = FOOD_DB[name]
        entry = {k: base[k]*serv for k in base}
        entry["name"] = name
        self.day["foods"].append(entry)
        self.food_listbox.insert(tk.END, f"{name} x{serv} → {entry['kcal']:.0f} kcal")

    def add_activity(self):
        name = self.act_cb.get()
        try:
            minutes = int(self.min_e.get())
            weight = float(self.weight_e.get())
        except:
            messagebox.showerror("입력 오류", "시간(분)과 몸무게를 정확히 입력하세요.")
            return
        met = ACTIVITY_DB.get(name, 4.0)
        burn = met * weight * (minutes/60)
        self.day["activities"].append({"name":name, "minutes":minutes, "kcal_out":burn})
        self.act_listbox.insert(tk.END, f"{name} {minutes}분 → {burn:.0f} kcal")

    def show_totals(self):
        T = {"kcal_in":0,"P":0,"C":0,"F":0,"kcal_out":0,"minutes":0}
        for f in self.day["foods"]:
            T["kcal_in"] += f["kcal"]; T["P"] += f["P"]; T["C"] += f["C"]; T["F"] += f["F"]
        for a in self.day["activities"]:
            T["kcal_out"] += a["kcal_out"]; T["minutes"] += a["minutes"]
        self.total_lbl.config(text=f"섭취: {T['kcal_in']:.0f} kcal (P{T['P']:.1f} C{T['C']:.1f} F{T['F']:.1f})\n"
                                     f"소모: {T['kcal_out']:.0f} kcal / {T['minutes']}분\n"
                                     f"순칼로리: {T['kcal_in'] - T['kcal_out']:.0f} kcal")

# ---------------- 실행 ----------------
if __name__ == "__main__":
    root = tk.Tk()
    app = HealthApp(root)
    root.mainloop()

