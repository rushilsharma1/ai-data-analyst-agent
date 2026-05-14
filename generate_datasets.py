import csv
import random
from datetime import date, timedelta

random.seed(42)

# ─────────────────────────────────────────────
# Dataset 1: sales_data.csv
# ─────────────────────────────────────────────

regions = ["North", "South", "East", "West"]
categories = ["Electronics", "Clothing", "Furniture", "Groceries"]

products = {
    "Electronics": ["Smartphone", "Laptop", "Tablet", "Smart TV", "Headphones", "Smartwatch"],
    "Clothing":    ["T-Shirt", "Jeans", "Formal Shirt", "Saree", "Kurta", "Jacket"],
    "Furniture":   ["Office Chair", "Study Desk", "Bookshelf", "Sofa", "Bed Frame", "Wardrobe"],
    "Groceries":   ["Rice (5kg)", "Cooking Oil", "Lentils Pack", "Biscuits Assorted", "Tea Leaves", "Spices Kit"],
}

base_prices = {
    "Smartphone": 18000, "Laptop": 55000, "Tablet": 22000, "Smart TV": 35000,
    "Headphones": 3500, "Smartwatch": 8000,
    "T-Shirt": 499, "Jeans": 1299, "Formal Shirt": 899, "Saree": 2500,
    "Kurta": 799, "Jacket": 1999,
    "Office Chair": 6500, "Study Desk": 8000, "Bookshelf": 4500, "Sofa": 25000,
    "Bed Frame": 18000, "Wardrobe": 22000,
    "Rice (5kg)": 350, "Cooking Oil": 280, "Lentils Pack": 180,
    "Biscuits Assorted": 120, "Tea Leaves": 250, "Spices Kit": 320,
}

sales_reps = {
    "North": ["Arvind Sharma", "Priya Nair", "Deepak Verma"],
    "South": ["Meena Krishnan", "Suresh Babu", "Lakshmi Rajan"],
    "East":  ["Anita Das", "Rajesh Mondal", "Sanjay Ghosh"],
    "West":  ["Rohan Mehta", "Sneha Patil", "Vivek Joshi"],
}

# Seasonal multipliers by month (1=Jan … 12=Dec)
seasonal = {
    "Electronics": [0.8, 0.7, 0.9, 0.9, 1.0, 1.0, 1.0, 1.1, 1.1, 1.2, 1.4, 1.6],
    "Clothing":    [0.9, 0.8, 1.1, 1.2, 0.9, 0.8, 0.7, 0.9, 1.2, 1.4, 1.3, 1.2],
    "Furniture":   [0.8, 0.9, 1.1, 1.2, 1.1, 1.0, 0.9, 0.9, 1.0, 1.1, 1.0, 0.9],
    "Groceries":   [1.0, 1.0, 1.1, 1.1, 1.0, 1.0, 1.1, 1.1, 1.0, 1.0, 1.2, 1.3],
}

region_multipliers = {"North": 1.1, "South": 1.0, "East": 0.9, "West": 1.05}

def random_date_in_month(year, month):
    start = date(year, month, 1)
    if month == 12:
        end = date(year, 12, 31)
    else:
        end = date(year, month + 1, 1) - timedelta(days=1)
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, delta))

sales_rows = []
for _ in range(150):
    month = random.randint(1, 12)
    d = random_date_in_month(2023, month)
    region = random.choice(regions)
    category = random.choice(categories)
    product = random.choice(products[category])
    base = base_prices[product]

    # Price with slight random variation
    unit_price = round(base * random.uniform(0.95, 1.08), 2)

    # Units sold driven by season + region + randomness
    sm = seasonal[category][month - 1]
    rm = region_multipliers[region]
    base_units = {"Electronics": 5, "Clothing": 20, "Furniture": 3, "Groceries": 40}[category]
    units_sold = max(1, int(base_units * sm * rm * random.uniform(0.6, 1.8)))

    # Discount: B2B gets higher discounts; Groceries rarely discounted
    customer_segment = random.choice(["B2B", "B2C"])
    if category == "Groceries":
        discount_pct = round(random.uniform(0, 5), 1)
    elif customer_segment == "B2B":
        discount_pct = round(random.uniform(5, 20), 1)
    else:
        discount_pct = round(random.uniform(0, 15), 1)

    revenue = round(units_sold * unit_price * (1 - discount_pct / 100), 2)
    rep = random.choice(sales_reps[region])

    sales_rows.append({
        "date": d.isoformat(),
        "region": region,
        "product_category": category,
        "product_name": product,
        "units_sold": units_sold,
        "unit_price": unit_price,
        "revenue": revenue,
        "discount_pct": discount_pct,
        "sales_rep": rep,
        "customer_segment": customer_segment,
    })

sales_rows.sort(key=lambda r: r["date"])

sales_path = "/Users/varun/Desktop/ai_data_analysis_agent/starter_ai_agents/ai_data_analysis_agent/sales_data.csv"
with open(sales_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(sales_rows[0].keys()))
    writer.writeheader()
    writer.writerows(sales_rows)

print(f"sales_data.csv written — {len(sales_rows)} rows")


# ─────────────────────────────────────────────
# Dataset 2: student_performance.csv
# ─────────────────────────────────────────────

first_names_male = [
    "Aarav", "Arjun", "Rahul", "Vikram", "Kiran", "Suresh", "Rohit", "Nikhil",
    "Aditya", "Sanjay", "Deepak", "Manish", "Kartik", "Pranav", "Yash",
    "Harsh", "Amit", "Rajesh", "Varun", "Shubham", "Ankit", "Gaurav",
    "Tarun", "Vivek", "Siddharth", "Rishabh", "Akash", "Dev", "Neeraj", "Mohit",
]
first_names_female = [
    "Priya", "Sneha", "Ananya", "Pooja", "Neha", "Divya", "Riya", "Shreya",
    "Kavya", "Meera", "Swati", "Ankita", "Simran", "Nandini", "Isha",
    "Tanvi", "Komal", "Sonal", "Preeti", "Lakshmi", "Geeta", "Bhavna",
    "Pallavi", "Aishwarya", "Kritika", "Sakshi", "Mansi", "Deepika", "Harsha", "Vaishnavi",
]
last_names = [
    "Sharma", "Verma", "Nair", "Iyer", "Patel", "Mehta", "Gupta", "Singh",
    "Joshi", "Das", "Reddy", "Kumar", "Rao", "Pillai", "Malhotra",
    "Bhat", "Saxena", "Mishra", "Tiwari", "Pandey", "Ghosh", "Mukherjee",
    "Sinha", "Patil", "Kulkarni", "Desai", "Chaudhary", "Banerjee", "Chatterjee", "Kapoor",
]

departments = ["CS", "ECE", "ME", "CE", "MBA"]
dept_weights  = [0.30, 0.25, 0.18, 0.15, 0.12]   # CS & ECE larger

# Department-level baseline GPA (out of 10)
dept_gpa_base = {"CS": 7.2, "ECE": 6.9, "ME": 6.7, "CE": 6.8, "MBA": 7.0}

student_rows = []
used_ids = set()

for i in range(120):
    gender = random.choice(["Male", "Female"])
    if gender == "Male":
        fname = random.choice(first_names_male)
    else:
        fname = random.choice(first_names_female)
    lname = random.choice(last_names)
    name = f"{fname} {lname}"

    # Unique student ID
    while True:
        sid = f"STU{random.randint(1000, 9999)}"
        if sid not in used_ids:
            used_ids.add(sid)
            break

    dept = random.choices(departments, weights=dept_weights, k=1)[0]
    semester = random.randint(1, 8)
    age = 18 + (semester // 2) + random.randint(0, 2)

    # Attendance: skewed towards 70-95%
    attendance_pct = round(random.betavariate(7, 2) * 40 + 60, 1)   # range ~60-100

    # GPA correlates with attendance
    gpa_base = dept_gpa_base[dept]
    attendance_bonus = (attendance_pct - 75) * 0.03   # +/- up to ~0.75
    gpa = round(min(10.0, max(4.0, gpa_base + attendance_bonus + random.gauss(0, 0.6))), 2)

    # Assignments submitted (out of 10)
    assign_prob = min(1.0, attendance_pct / 100 + 0.05)
    assignments_submitted = min(10, max(0, int(random.gauss(assign_prob * 10, 1.5))))

    # Projects completed (0-4)
    projects_completed = random.choices([0, 1, 2, 3, 4], weights=[5, 15, 35, 30, 15], k=1)[0]

    # Internship more likely for higher semesters and better GPA
    intern_prob = 0.2 + (semester / 8) * 0.4 + (gpa - 5) * 0.05
    internship = "Yes" if random.random() < intern_prob else "No"

    # Placement correlated with GPA
    if semester < 7:
        placement_status = "In Progress"
    else:
        if gpa >= 8.0:
            placement_status = random.choices(["Placed", "Not Placed", "In Progress"],
                                               weights=[75, 10, 15], k=1)[0]
        elif gpa >= 6.5:
            placement_status = random.choices(["Placed", "Not Placed", "In Progress"],
                                               weights=[50, 25, 25], k=1)[0]
        else:
            placement_status = random.choices(["Placed", "Not Placed", "In Progress"],
                                               weights=[25, 50, 25], k=1)[0]

    student_rows.append({
        "student_id": sid,
        "name": name,
        "age": age,
        "gender": gender,
        "department": dept,
        "semester": semester,
        "gpa": gpa,
        "attendance_pct": attendance_pct,
        "assignments_submitted": assignments_submitted,
        "projects_completed": projects_completed,
        "internship": internship,
        "placement_status": placement_status,
    })

student_path = "/Users/varun/Desktop/ai_data_analysis_agent/starter_ai_agents/ai_data_analysis_agent/student_performance.csv"
with open(student_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(student_rows[0].keys()))
    writer.writeheader()
    writer.writerows(student_rows)

print(f"student_performance.csv written — {len(student_rows)} rows")


# ── Quick preview ──────────────────────────────
import csv as _csv

print("\n--- sales_data.csv (first 5 rows) ---")
with open(sales_path) as f:
    for i, row in enumerate(_csv.DictReader(f)):
        if i >= 5: break
        print(dict(row))

print("\n--- student_performance.csv (first 5 rows) ---")
with open(student_path) as f:
    for i, row in enumerate(_csv.DictReader(f)):
        if i >= 5: break
        print(dict(row))
