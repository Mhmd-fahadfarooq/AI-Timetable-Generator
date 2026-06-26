# ============================================================
# AI Timetable Generator — Demo Data Loader
# Foundation University Rawalpindi Campus
# Department of Computer Science | BSCS-4A
# ============================================================
# This file defines the rich demo data from the previous project
# and provides a function to populate it into the GA structures.
# ============================================================

def load_demo_data(courses, faculty, rooms, TIME_SLOTS):
    """
    Populate sample data so the program can be demonstrated quickly.
    
    This includes:
      - 5 Rooms with realistic seating capacities
      - 6 Faculty members with limited availability sets
      - 10 Courses (5 for BSCS-4A, 5 for BSCS-4B) with lectures_per_week
      
    Courses with lectures_per_week > 1 are expanded into individual
    scheduling units inside the global courses list so they are scheduled
    separately, keeping the GA logic untouched.
    """
    # 1. Rooms definition
    rooms.clear()
    rooms.extend([
        {"name": "Room-1", "capacity": 60},
        {"name": "Room-2", "capacity": 50},
        {"name": "Room-3", "capacity": 45},
        {"name": "Room-4", "capacity": 35},
        {"name": "Lab-1", "capacity": 30},
    ])

    # 2. Faculty availability definition
    # Maps teacher name to the list of days they are available.
    # We will generate their slot availability from these days.
    faculty_days = {
        "Mr. Arfan Akbar": ["Monday", "Tuesday", "Thursday"],
        "Dr. Sarah Ahmed": ["Monday", "Wednesday", "Thursday"],
        "Mr. Usman Ali": ["Tuesday", "Friday"],
        "Dr. Faisal Khan": ["Tuesday", "Wednesday", "Friday"],
        "Ms. Amna Rizvi": ["Monday", "Wednesday"],
        "Mr. Tariq Mahmood": ["Tuesday", "Thursday"],
    }

    faculty.clear()
    for name, days in faculty_days.items():
        # Match time slots that start with any of the teacher's available days
        available_slots = set()
        for slot in TIME_SLOTS:
            for day in days:
                if slot.startswith(day):
                    available_slots.add(slot)
        faculty[name] = available_slots

    # 3. Courses definition (5 for BSCS-4A, 5 for BSCS-4B)
    raw_courses = [
        # -------- BSCS-4A Courses --------
        {
            "name": "AI",
            "code": "CS-301",
            "section": "BSCS-4A",
            "teacher": "Mr. Arfan Akbar",
            "enrolled": 45,
            "lectures_per_week": 2,
        },
        {
            "name": "DB",
            "code": "CS-302",
            "section": "BSCS-4A",
            "teacher": "Dr. Sarah Ahmed",
            "enrolled": 45,
            "lectures_per_week": 2,
        },
        {
            "name": "OS",
            "code": "CS-303",
            "section": "BSCS-4A",
            "teacher": "Mr. Usman Ali",
            "enrolled": 45,
            "lectures_per_week": 2,
        },
        {
            "name": "DC",
            "code": "CS-304",
            "section": "BSCS-4A",
            "teacher": "Dr. Faisal Khan",
            "enrolled": 40,
            "lectures_per_week": 2,
        },
        {
            "name": "TW",
            "code": "HU-201",
            "section": "BSCS-4A",
            "teacher": "Ms. Amna Rizvi",
            "enrolled": 45,
            "lectures_per_week": 1,
        },
        # -------- BSCS-4B Courses --------
        {
            "name": "AI",
            "code": "CS-301",
            "section": "BSCS-4B",
            "teacher": "Mr. Arfan Akbar",
            "enrolled": 40,
            "lectures_per_week": 2,
        },
        {
            "name": "DB",
            "code": "CS-302",
            "section": "BSCS-4B",
            "teacher": "Dr. Sarah Ahmed",
            "enrolled": 40,
            "lectures_per_week": 2,
        },
        {
            "name": "OS",
            "code": "CS-303",
            "section": "BSCS-4B",
            "teacher": "Mr. Usman Ali",
            "enrolled": 40,
            "lectures_per_week": 2,
        },
        {
            "name": "DC",
            "code": "CS-304",
            "section": "BSCS-4B",
            "teacher": "Dr. Faisal Khan",
            "enrolled": 40,
            "lectures_per_week": 2,
        },
        {
            "name": "PS",
            "code": "HU-202",
            "section": "BSCS-4B",
            "teacher": "Mr. Tariq Mahmood",
            "enrolled": 40,
            "lectures_per_week": 1,
        },
    ]

    # Expand courses based on lectures_per_week
    courses.clear()
    for rc in raw_courses:
        for lec_idx in range(rc["lectures_per_week"]):
            # The GA expects course elements to have:
            # - name: name of the course
            # - enrolled: number of enrolled students
            # - groups: set of group strings for conflict checking
            # - teacher: teacher name
            # Plus we store custom fields to help display.py
            courses.append({
                "name": rc["name"],
                "code": rc["code"],
                "section": rc["section"],
                "lecture_num": lec_idx + 1,
                "enrolled": rc["enrolled"],
                "groups": {rc["section"]},
                "teacher": rc["teacher"]
            })
