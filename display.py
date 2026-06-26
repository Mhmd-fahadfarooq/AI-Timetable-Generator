# ============================================================
# AI Timetable Generator — Display Module
# Foundation University Rawalpindi Campus
# Department of Computer Science | BSCS-4A
# ============================================================
# This file handles all console output formatting:
#   - Banner drawing
#   - Input data summary
#   - Section-wise weekly grids
#   - Master weekly grid
#   - Detailed schedule listing
#   - Conflict reporting
# ============================================================

import sys

def print_banner():
    """Print a premium box-drawn program banner with team credits."""
    # Ensure stdout handles UTF-8 box-drawing characters on Windows
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    print()
    print("╔" + "═" * 90 + "╗")
    print("║" + " " * 90 + "║")
    print("║" + "A I   T I M E T A B L E   G E N E R A T O R".center(90) + "║")
    print("║" + ("─" * 45).center(90) + "║")
    print("║" + "Using Genetic Algorithm (AI Optimization Engine)".center(90) + "║")
    print("║" + " " * 90 + "║")
    print("║" + "  Institution:  Foundation University Rawalpindi Campus".ljust(90) + "║")
    print("║" + "  Department:   Department of Computer Science".ljust(90) + "║")
    print("║" + "  Course:       Artificial Intelligence Semester Project (BSCS-4A)".ljust(90) + "║")
    print("║" + "  Instructor:   Mr. Arfan Akbar".ljust(90) + "║")
    print("║" + " " * 90 + "║")
    print("║" + "  Development Team:".ljust(90) + "║")
    print("║" + "    1. M. Abubakkar Ashfaq   (Roll No: 024 | Reg: FUI/FURC/F-24-BSCS-024)".ljust(90) + "║")
    print("║" + "    2. M. Fahad Farooq       (Roll No: 027 | Reg: FUI/FURC/F-24-BSCS-027)".ljust(90) + "║")
    print("║" + "    3. Hamza Shahzad         (Roll No: 031 | Reg: FUI/FURC/F-24-BSCS-031)".ljust(90) + "║")
    print("║" + " " * 90 + "║")
    print("╚" + "═" * 90 + "╝")
    print()


def print_input_summary(courses, faculty, rooms, TIME_SLOTS, DAYS):
    """Print a clean summary of the loaded input resources."""
    print("╔" + "═" * 98 + "╗")
    print("║" + "INPUT DATA SUMMARY".center(98) + "║")
    print("╚" + "═" * 98 + "╝")

    # 1. Rooms Table
    print(f"\n  [ Rooms Available: {len(rooms)} ]")
    print("  " + "┌" + "─" * 20 + "┬" + "─" * 15 + "┐")
    print(f"  │ {'Room Name':<18} │ {'Capacity':<13} │")
    print("  " + "├" + "─" * 20 + "┼" + "─" * 15 + "┤")
    for r in rooms:
        print(f"  │ {r['name']:<18} │ {r['capacity']:<13} │")
    print("  " + "└" + "─" * 20 + "┴" + "─" * 15 + "┘")

    # 2. Faculty & Availability Table
    print(f"\n  [ Faculty & Availability: {len(faculty)} Members ]")
    print("  " + "┌" + "─" * 25 + "┬" + "─" * 45 + "┬" + "─" * 12 + "┐")
    print(f"  │ {'Teacher Name':<23} │ {'Available Days':<43} │ {'Slots Count':<10} │")
    print("  " + "├" + "─" * 25 + "┼" + "─" * 45 + "┼" + "─" * 12 + "┤")
    for name, slots in sorted(faculty.items()):
        # Find which days the teacher is available in
        available_days = []
        for d in DAYS:
            if any(slot.startswith(d) for slot in slots):
                available_days.append(d[:3]) # Shorten name for display
        day_str = ", ".join(available_days) if available_days else "None (Unavailable)"
        print(f"  │ {name:<23} │ {day_str:<43} │ {len(slots):<10} │")
    print("  " + "└" + "─" * 25 + "┴" + "─" * 45 + "┴" + "─" * 12 + "┘")

    # 3. Courses Table
    print(f"\n  [ Courses & Scheduling Units: {len(courses)} Units ]")
    print("  " + "┌" + "─" * 37 + "┬" + "─" * 10 + "┬" + "─" * 10 + "┬" + "─" * 25 + "┬" + "─" * 10 + "┐")
    print(f"  │ {'Course Name':<35} │ {'Code':<8} │ {'Section':<8} │ {'Teacher':<23} │ {'Enrolled':<8} │")
    print("  " + "├" + "─" * 37 + "┼" + "─" * 10 + "┼" + "─" * 10 + "┼" + "─" * 25 + "┼" + "─" * 10 + "┤")
    for c in courses:
        code = c.get("code", "N/A")
        sec = c.get("section", "N/A")
        # If expanded, append lecture number
        lec_num = c.get("lecture_num", "")
        name = c["name"]
        if lec_num:
            name += f" (Lec {lec_num})"
        
        print(f"  │ {name:<35} │ {code:<8} │ {sec:<8} │ {c['teacher']:<23} │ {c['enrolled']:<8} │")
    print("  " + "└" + "─" * 37 + "┴" + "─" * 10 + "┴" + "─" * 10 + "┴" + "─" * 25 + "┴" + "─" * 10 + "┘")

    # 4. Quick Statistics
    total_slots = len(rooms) * len(TIME_SLOTS)
    print(f"\n  Quick Stats:")
    print(f"    - Total lectures to schedule:  {len(courses)}")
    print(f"    - Total available room-slots:  {total_slots}")
    print(f"    - Search space size:           ~{len(TIME_SLOTS)}^{len(courses)} x {len(rooms)}^{len(courses)}")
    print("=" * 102 + "\n")


def collect_conflicts(chromosome, courses, rooms, faculty):
    """Return a list of human-readable conflict descriptions for a timetable."""
    conflicts = []
    teacher_slot = {}
    room_slot = {}
    group_slot = {}

    for course, gene in zip(courses, chromosome):
        slot = gene["slot"]
        room_idx = gene["room"]
        teacher = course["teacher"]
        # Include section and lecture number for clearer names
        lec_suffix = f" L{course['lecture_num']}" if "lecture_num" in course else ""
        sec_prefix = f"[{course['section']}] " if "section" in course else ""
        cname = f"{sec_prefix}{course['name']}{lec_suffix}"

        # Teacher availability check
        if slot not in faculty.get(teacher, set()):
            conflicts.append(f"Availability: {teacher} is not available for '{cname}' at {slot}.")
        
        # Room capacity check
        if course["enrolled"] > rooms[room_idx]["capacity"]:
            conflicts.append(
                f"Capacity: Room {rooms[room_idx]['name']} (cap {rooms[room_idx]['capacity']}) "
                f"is too small for '{cname}' ({course['enrolled']} students)."
            )

        teacher_slot.setdefault((teacher, slot), []).append(cname)
        room_slot.setdefault((rooms[room_idx]['name'], slot), []).append(cname)
        for group in course["groups"]:
            group_slot.setdefault((group, slot), []).append(cname)

    # Clash verification (more than 1 course assigned to same resource at same slot)
    for (teacher, slot), clist in teacher_slot.items():
        if len(clist) > 1:
            conflicts.append(f"Teacher Clash: {teacher} at {slot} assigned to {', '.join(clist)}")
    for (room, slot), clist in room_slot.items():
        if len(clist) > 1:
            conflicts.append(f"Room Clash: {room} at {slot} assigned to {', '.join(clist)}")
    for (group, slot), clist in group_slot.items():
        if len(clist) > 1:
            conflicts.append(f"Student Group Clash: {group} at {slot} assigned to {', '.join(clist)}")

    return conflicts


def display_timetable(chromosome, courses, rooms, faculty, DAYS, PERIODS, TIME_SLOTS):
    """
    Display the generated timetable organized by student section and as a master timetable.
    """
    # Group scheduling units by section
    sections = {}
    for course, gene in zip(courses, chromosome):
        sec = course.get("section", "General")
        sections.setdefault(sec, [])
        
        # Parse day and period index from slot string
        slot_str = gene["slot"]
        day_idx = 0
        slot_idx = 0
        for idx, d in enumerate(DAYS):
            if slot_str.startswith(d):
                day_idx = idx
                period_str = slot_str[len(d):].strip()
                if period_str in PERIODS:
                    slot_idx = PERIODS.index(period_str)
                break
                
        sections[sec].append({
            "course_name": course["name"],
            "course_code": course.get("code", course["name"][:10]),
            "section": sec,
            "teacher": course["teacher"],
            "day": DAYS[day_idx],
            "day_idx": day_idx,
            "time_slot": PERIODS[slot_idx],
            "slot_idx": slot_idx,
            "room": rooms[gene["room"]]["name"],
            "lecture_num": course.get("lecture_num", 1)
        })

    # 1. Print Timetable for each section (exactly like the previous project)
    for section in sorted(sections.keys()):
        print()
        print("=" * 125)
        print(f"  WEEKLY TIMETABLE: {section}")
        print("=" * 125)

        # Build a grid: grid[(day_idx, slot_idx)] = entry
        grid = {}
        for entry in sections[section]:
            key = (entry["day_idx"], entry["slot_idx"])
            grid[key] = entry

        # Print column headers (time slots)
        print()
        header = f"  {'Day':<8}"
        for slot in PERIODS:
            header += f"| {slot:<21}"
        print(header)
        print("  " + "-" * 125)

        # Print each row (one per day)
        for d_idx in range(len(DAYS)):
            row = f"  {DAYS[d_idx][:3].upper():<8}"
            for s_idx in range(len(PERIODS)):
                key = (d_idx, s_idx)
                if key in grid:
                    entry = grid[key]
                    cell = f"{entry['course_name']}/{entry['room']}"
                    row += f"| {cell:<21}"
                else:
                    row += f"| {'  ---':<21}"
            print(row)
        print("  " + "-" * 125)

       # ============================================================
    # 2. MASTER DEPARTMENT-WIDE TIMETABLE
    # ============================================================
    print()
    print("=" * 125)
    print("  MASTER DEPARTMENT-WIDE TIMETABLE: (Section/Room)")
    print("=" * 125)

    # Build master grid
    master_grid = {}

    for sec in sections:
        for entry in sections[sec]:
            key = (entry["day_idx"], entry["slot_idx"])
            master_grid.setdefault(key, []).append(entry)

    # Header
    print()
    header = f"  {'Day':<8}"
    for slot in PERIODS:
        header += f"| {slot:<21}"
    print(header)

    print("  " + "-" * 125)

    # One row per section occupying a slot
    for d_idx in range(len(DAYS)):

        # maximum number of simultaneous sections that day
        max_rows = max(
            len(master_grid.get((d_idx, s_idx), []))
            for s_idx in range(len(PERIODS))
        )

        max_rows = max(max_rows, 1)

        for row_num in range(max_rows):

            if row_num == 0:
                row = f"  {DAYS[d_idx][:3].upper():<8}"
            else:
                row = " " * 10

            for s_idx in range(len(PERIODS)):

                entries = master_grid.get((d_idx, s_idx), [])

                if row_num < len(entries):
                    e = entries[row_num]
                    cell = f"{e['section']}/{e['room']}/{e['course_name']}"
                elif row_num == 0:
                    cell = "---"
                else:
                    cell = ""

                row += f"| {cell:<21}"

            print(row)

        print()
        
    print("  " + "-" * 125)

    # 3. Detailed Schedule
    detail_box_width = 115
    print("\n" + "╔" + "═" * detail_box_width + "╗")
    print("║ DETAILED WEEKLY SCHEDULE LISTING".center(detail_box_width) + "║")
    print("╚" + "═" * detail_box_width + "╝")
    print(f"  {'Time Slot':<26} │ {'Course Name':<35} │ {'Sec':<8} │ {'Teacher':<20} │ {'Room':<12}")
    print("  " + "─" * (detail_box_width - 5))

    # Sort detailed schedule chronologically
    def slot_sort_key(pair):
        course, gene = pair
        slot_str = gene["slot"]
        day_idx = 99
        period_idx = 99
        for idx, d in enumerate(DAYS):
            if slot_str.startswith(d):
                day_idx = idx
                period_str = slot_str[len(d):].strip()
                if period_str in PERIODS:
                    period_idx = PERIODS.index(period_str)
                break
        return (day_idx, period_idx)

    sorted_pairs = sorted(zip(courses, chromosome), key=slot_sort_key)
    for course, gene in sorted_pairs:
        room = rooms[gene["room"]]
        lec_suffix = f" (L{course['lecture_num']})" if "lecture_num" in course else ""
        print(f"  {gene['slot']:<26} │ {course['name'] + lec_suffix:<35} │ {course.get('section', 'N/A'):<8} │ {course['teacher']:<20} │ {room['name']:<12}")
    print("  " + "─" * (detail_box_width - 5))

    # 4. Conflict Report
    conflicts = collect_conflicts(chromosome, courses, rooms, faculty)
    print("\n" + "╔" + "═" * detail_box_width + "╗")
    print("║ SYSTEM CONFLICTS & CONSTRAINTS REPORT".center(detail_box_width) + "║")
    print("╚" + "═" * detail_box_width + "╝")

    if not conflicts:
        print()
        print("  ╔" + "═" * (detail_box_width - 24) + "╗")
        print("  ║      🎉 PERFECT TIMETABLE GENERATED! Zero clashes or warnings detected.        ║")
        print("  ╚" + "═" * (detail_box_width - 24) + "╝")
        print()
    else:
        print(f"\n  [ WARNING ] Best schedule evolved has a penalty score and {len(conflicts)} remaining conflict(s):\n")
        for conflict in conflicts:
            print(f"   * {conflict}")
        print()
        print("  Recommendation: Try rerun or tweak mutation rate/generations in main.py.")
        print()

