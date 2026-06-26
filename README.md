# 🗓️ AI Timetable Generator

A **Genetic Algorithm-powered** university timetable scheduling system that automatically generates conflict-free class schedules. Built as an Artificial Intelligence semester project for the **Department of Computer Science, Foundation University Rawalpindi Campus (BSCS-4A)**.

---

## ✨ Features

- Automatically schedules courses across a 5-day, 5-period weekly timetable
- Enforces key academic scheduling constraints:
  - No teacher teaches two classes at the same time
  - No room is double-booked
  - No student group has two classes at the same time
  - Room capacity is not exceeded
  - Teachers are only assigned during their available hours
- Supports **multiple lectures per week** per course (expanded into separate scheduling units)
- Two modes: **interactive console input** or **preloaded demo data**
- Early termination when a perfect, zero-conflict schedule is found

---

## 📁 Project Structure

```
AI-Timetable-Generator/
├── main.py        # Core logic: data collection, Genetic Algorithm, program entry point
├── display.py     # Output rendering: banner, input summary, timetable display
├── DemoData.py    # Preloaded department data for quick demonstration
└── .gitignore
```

---

## 🚀 Getting Started

### Prerequisites

- Python **3.7+**
- No external dependencies — uses only the Python standard library (`random`, `sys`, `time`)

### Run the Program

```bash
git clone https://github.com/Mhmd-fahadfarooq/AI-Timetable-Generator.git
cd AI-Timetable-Generator
python main.py
```

### Choose a Mode

When prompted, select one of two options:

```
1. Enter custom faculty, rooms, and courses via console
2. Load pre-configured department demo data
```

**Option 1** walks you through entering teachers (with availability), rooms (with capacity), and courses (with enrolled students, groups, and assigned teacher) step by step.

**Option 2** instantly loads the demo dataset (6 teachers, 5 rooms, 10 courses across BSCS-4A and BSCS-4B) and runs the algorithm immediately.

---

## 🧬 How the Genetic Algorithm Works

The scheduler uses a **Genetic Algorithm (GA)** to search for an optimal timetable.

### Representation

Each **chromosome** represents a complete candidate timetable — one **gene** per course, where each gene stores:
- `slot` — a day + time period (e.g., `Monday 08:00 - 09:30`)
- `room_idx` — index of the assigned room

### Fitness Function

Lower score = better schedule. A score of **0** means no conflicts.

| Constraint Violation | Penalty |
|---|---|
| Teacher double-booked in the same slot | 3 per extra class |
| Room double-booked in the same slot | 3 per extra class |
| Student group has two classes at once | 3 per extra class |
| Enrolled students exceed room capacity | 2 per course |
| Teacher assigned outside available hours | 2 per course |

### Evolution Parameters

| Parameter | Value |
|---|---|
| Population Size | 150 |
| Max Generations | 600 |
| Mutation Rate | 20% |
| Elite Count (carry-forward) | 4 |
| Tournament Size | 4 |
| Crossover | Single-point |

The algorithm prints progress every 50 generations and stops early when a zero-penalty schedule is found.

---

## 📅 Schedule Space

- **Days:** Monday – Friday
- **Periods:** 08:00–09:30 · 09:30–11:00 · 11:00–12:30 · 12:30–14:00 · 14:00–15:30
- **Total slots:** 25 per week
- **Supported scale:** up to 10 courses, 50 teachers, 50 rooms

---

## 🗂️ Demo Data

The preloaded demo (`DemoData.py`) simulates a real CS department schedule:

**Faculty** (6 teachers with specific day-based availability):
- Mr. Arfan Akbar, Dr. Sarah Ahmed, Mr. Usman Ali
- Dr. Faisal Khan, Ms. Amna Rizvi, Mr. Tariq Mahmood

**Rooms** (5 rooms, 30–60 seat capacity):
- Room-1 (60), Room-2 (50), Room-3 (45), Room-4 (35), Lab-1 (30)

**Courses** (10 total — 5 for BSCS-4A, 5 for BSCS-4B):
- AI (CS-301), DB (CS-302), OS (CS-303), DC (CS-304), TW/PS (HU-201/202)
- Most courses have **2 lectures per week**, automatically expanded into separate scheduling units

---

## 🖥️ Sample Output

```
 Generation  1 │ Best Penalty:  12 │ Elapsed: 0.04s
 Generation 50 │ Best Penalty:   3 │ Elapsed: 1.82s
 Generation 98 │ Best Penalty:   0 │ Elapsed: 3.61s

 [Success] Conflict-free timetable found at Generation 98!

┌─────────────────────────────────────────────────────┐
│              GENERATED TIMETABLE                    │
├──────────┬───────────────┬────────────┬─────────────┤
│ Course   │ Slot          │ Room       │ Teacher     │
├──────────┼───────────────┼────────────┼─────────────┤
│ AI L1    │ Mon 08:00–... │ Room-1     │ Mr. Arfan   │
│ DB L1    │ Wed 09:30–... │ Room-2     │ Dr. Sarah   │
│ ...      │ ...           │ ...        │ ...         │
└──────────┴───────────────┴────────────┴─────────────┘
```

---

## 🏫 Project Info

| Field | Detail |
|---|---|
| Institution | Foundation University Rawalpindi Campus |
| Department | Computer Science |
| Class | BSCS-4A |
| Subject | Artificial Intelligence |
| Type | Semester Project |

---

## 📄 License

This project is open source and available for educational use.
