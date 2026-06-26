# ============================================================
# AI Timetable Generator
# Foundation University Rawalpindi Campus - Department of Computer Science
# Artificial Intelligence Semester Project (BSCS-4A)
# ============================================================
# Main Entry Point & Genetic Algorithm Core
# ============================================================

import random
import sys
import time

# Import display and data loader modules
from display import print_banner, print_input_summary, display_timetable
from DemoData import load_demo_data

# Ensure stdout handles UTF-8 on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# ---------------------------------------------------------------------------
# GLOBAL CONFIGURATION
# ---------------------------------------------------------------------------
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
PERIODS = ["08:00 - 09:30", "09:30 - 11:00", "11:00 - 12:30", "12:30 - 02:00", "02:00 - 03:30"]

# Build a flat list of all available time slots
TIME_SLOTS = [f"{day} {period}" for day in DAYS for period in PERIODS]

# Genetic Algorithm Parameters
POPULATION_SIZE = 150     # Larger population to handle 18 scheduling units easily
GENERATIONS = 600         # Max generations to search for perfect solution
MUTATION_RATE = 0.20      # Probability of mutation
ELITE_COUNT = 4           # Carry best timetables forward
TOURNAMENT_SIZE = 4       # Selection pressure

# ---------------------------------------------------------------------------
# DATA STORAGE
# ---------------------------------------------------------------------------
courses = []
faculty = {}
rooms = []

# ---------------------------------------------------------------------------
# INPUT HELPERS
# ---------------------------------------------------------------------------
def read_int(prompt, minimum=0, maximum=None):
    """Read an integer with optional lower and upper bounds."""
    while True:
        try:
            value = int(input(prompt).strip())

            if value < minimum:
                print(f"   Please enter a number >= {minimum}.")
                continue

            if maximum is not None and value > maximum:
                print(f"   Please enter a number <= {maximum}.")
                continue

            return value

        except ValueError:
            print("   Invalid number, please try again.")

def read_nonempty(prompt):
    """Read a valid name/text and reject purely numeric input."""
    while True:
        text = input(prompt).strip()

        if not text:
            print("   This cannot be empty, please try again.")
            continue

        # Reject input that consists only of numbers and spaces
        if text.replace(" ", "").isdigit():
            print("   Invalid input. Please enter text, not a number.")
            continue

        return text
    

def choose_time_slots(faculty_name):
    """Let the user pick which time slots a teacher is available in."""
    print(f"\n   Available time slots for {faculty_name}:")
    for i, slot in enumerate(TIME_SLOTS, start=1):
        print(f"     {i:2d}. {slot}")
        # Add a line break after each day's slots (5 slots per day)
        if i % 5 == 0:
            print()
    print("   Enter the slot numbers the teacher is FREE in, separated by spaces.")
    print("   (Press Enter with no input to mark the teacher available in ALL slots.)")

    while True:
        raw = input("   Slots: ").strip()
        if raw == "":
            return set(TIME_SLOTS)  # available everywhere
        try:
            chosen = set()
            for token in raw.split():
                idx = int(token)
                if 1 <= idx <= len(TIME_SLOTS):
                    chosen.add(TIME_SLOTS[idx - 1])
                else:
                    raise ValueError
            if chosen:
                return chosen
            print("   Please choose at least one valid slot.")
        except ValueError:
            print("   Invalid input. Enter slot numbers like: 1 2 5")


# ---------------------------------------------------------------------------
# DATA COLLECTION
# ---------------------------------------------------------------------------
def collect_faculty():
    print("\n" + "=" * 60)
    print("STEP 1 of 3 :  FACULTY / TEACHERS")
    print("=" * 60)
    n = read_int("How many teachers? ", minimum=1, maximum=50)
    for i in range(n):
        print(f"\n-- Teacher #{i + 1} --")
        name = read_nonempty("   Teacher name: ")
        while name in faculty:
            print("   That teacher already exists, enter a different name.")
            name = read_nonempty("   Teacher name: ")
        faculty[name] = choose_time_slots(name)


def collect_rooms():
    print("\n" + "=" * 60)
    print("STEP 2 of 3 :  ROOMS")
    print("=" * 60)

    n = read_int("How many rooms? ", minimum=1, maximum=50)

    for i in range(n):
        print(f"\n-- Room #{i + 1} --")

        name = read_nonempty("   Room name/number: ")

        capacity = read_int(
            "   Seating capacity: ",
            minimum=20,
            maximum=50
        )

        rooms.append({
            "name": name,
            "capacity": capacity
        })

def collect_courses():
    print("\n" + "=" * 60)
    print("STEP 3 of 3 :  COURSES")
    print("=" * 60)
    print("Tip: courses that share students should be given the same group label")
    print("     (e.g. 'BSCS-4A'). Two courses with the same group will never be")
    print("     scheduled at the same time.")

    faculty_names = list(faculty.keys())
    n = read_int("\nHow many courses? ", minimum=1, maximum=10)
    used_codes = set()  # Track course codes to ensure uniqueness
    
    for i in range(n):
        print(f"\n-- Course #{i + 1} --")
        name = read_nonempty("   Course name: ")
        
        # Course code input with validation
        while True:
            code = read_nonempty("   Course code (e.g., CS-301): ")
            if code in used_codes:
                print(f"   Course code '{code}' already used. Please use a different code.")
                continue
            used_codes.add(code)
            break
        
        enrolled = read_int(
         "   Number of enrolled students: ",
        minimum=20,
        maximum=100
         )   

        # Which student groups take this course (used for clash detection)
        print("   Student group(s) taking this course (space separated,")
        print("   e.g. 'BSCS-4A' or 'BSCS-4A BSCS-4B'):")
        groups = read_nonempty("   Groups: ").split()
        section = groups[0]

        # Assign a teacher
        print("   Choose a teacher for this course:")
        for j, tname in enumerate(faculty_names, start=1):
            print(f"     {j}. {tname}")
        while True:
            choice = read_int("   Teacher number: ", minimum=1)
            if 1 <= choice <= len(faculty_names):
                teacher = faculty_names[choice - 1]
                break
            print("   Invalid teacher number.")

        courses.append({
    "name": name,
    "code": code,
    "enrolled": enrolled,
    "groups": set(groups),
    "section": section,
    "teacher": teacher,
})


# ---------------------------------------------------------------------------
# GENETIC ALGORITHM
# ---------------------------------------------------------------------------
def random_gene(course):
    """Create a random valid gene for a single course assignment."""
    teacher_slots = list(faculty.get(course["teacher"], []))
    # Prefer slots where the teacher is actually available; fallback to any slot
    slot = random.choice(teacher_slots) if teacher_slots else random.choice(TIME_SLOTS)
    room_idx = random.randrange(len(rooms))
    return {"slot": slot, "room": room_idx}


def random_chromosome():
    """Create a complete random candidate timetable chromosome."""
    return [random_gene(course) for course in courses]


def fitness(chromosome):
    """
    Count constraint violations. Lower is better; 0 means perfect.
    
    Penalties:
      - Teacher Clash: same teacher, same slot (weight 3)
      - Room Collision: same room, same slot (weight 3)
      - Group Clash: same student group, same slot (weight 3)
      - Room Overflow: course enrolled > room capacity (weight 2)
      - Teacher Unavailable: teacher not free in assigned slot (weight 2)
    """
    penalty = 0

    teacher_slot_seen = {}   # (teacher, slot) -> count
    room_slot_seen = {}      # (room_idx, slot) -> count
    group_slot_seen = {}     # (group, slot)   -> count

    for course, gene in zip(courses, chromosome):
        slot = gene["slot"]
        room_idx = gene["room"]
        teacher = course["teacher"]

        # Teacher Availability Constraint
        if slot not in faculty.get(teacher, set()):
            penalty += 2

        # Room Capacity Constraint
        if course["enrolled"] > rooms[room_idx]["capacity"]:
            penalty += 2

        # Teacher Clash Tracking
        t_key = (teacher, slot)
        teacher_slot_seen[t_key] = teacher_slot_seen.get(t_key, 0) + 1

        # Room Collision Tracking
        r_key = (room_idx, slot)
        room_slot_seen[r_key] = room_slot_seen.get(r_key, 0) + 1

        # Group Clash Tracking
        for group in course["groups"]:
            g_key = (group, slot)
            group_slot_seen[g_key] = group_slot_seen.get(g_key, 0) + 1

    # Apply penalty weights for clashing resource allocations
    for count in teacher_slot_seen.values():
        if count > 1:
            penalty += 3 * (count - 1)
            
    for count in room_slot_seen.values():
        if count > 1:
            penalty += 3 * (count - 1)
            
    for count in group_slot_seen.values():
        if count > 1:
            penalty += 3 * (count - 1)

    return penalty


def tournament_selection(population, scores):
    """Pick a candidate chromosome using tournament selection."""
    best_candidate = None
    best_score = None
    for _ in range(TOURNAMENT_SIZE):
        idx = random.randrange(len(population))
        if best_candidate is None or scores[idx] < best_score:
            best_candidate = population[idx]
            best_score = scores[idx]
    return best_candidate


def crossover(parent_a, parent_b):
    """Single-point crossover combining two parent chromosomes."""
    if len(parent_a) < 2:
        return list(parent_a)
    point = random.randrange(1, len(parent_a))
    child = parent_a[:point] + parent_b[point:]
    return [dict(gene) for gene in child]


def mutate(chromosome):
    """Randomly mutate one or two genes in a chromosome."""
    num_mutations = random.randint(1, 2)
    for _ in range(num_mutations):
        idx = random.randrange(len(chromosome))
        chromosome[idx] = random_gene(courses[idx])
    return chromosome


def run_genetic_algorithm():
    """Evolve populations of candidate timetables toward a 0-conflict solution."""
    population = [random_chromosome() for _ in range(POPULATION_SIZE)]
    
    best_chromosome = None
    best_score = None
    
    start_time = time.time()
    
    print("\n  Evolution Progress:")
    print("  " + "─" * 40)
    
    for gen in range(1, GENERATIONS + 1):
        scores = [fitness(ch) for ch in population]
        
        # Track the absolute best schedule
        gen_best_idx = min(range(len(population)), key=lambda i: scores[i])
        if best_score is None or scores[gen_best_idx] < best_score:
            best_score = scores[gen_best_idx]
            best_chromosome = [dict(gene) for gene in population[gen_best_idx]]
            
        # Perfect conflict-free timetable found - early stop
        if best_score == 0:
            print(f"\n  [Success] Conflict-free timetable found at Generation {gen}!")
            break
            
        # Select next generation using elitism
        ranked_indices = sorted(range(len(population)), key=lambda i: scores[i])
        next_population = [[dict(gene) for gene in population[idx]] for idx in ranked_indices[:ELITE_COUNT]]
        
        # Perform crossover & mutation
        while len(next_population) < POPULATION_SIZE:
            parent_a = tournament_selection(population, scores)
            parent_b = tournament_selection(population, scores)
            child = crossover(parent_a, parent_b)
            if random.random() < MUTATION_RATE:
                child = mutate(child)
            next_population.append(child)
            
        population = next_population
        
        if gen % 50 == 0 or gen == 1:
            elapsed = time.time() - start_time
            print(f"    Generation {gen:3d} │ Best Penalty: {best_score:2d} │ Elapsed: {elapsed:.2f}s")
            
    total_time = time.time() - start_time
    print("  " + "─" * 40)
    print(f"  Execution Completed. Total Time: {total_time:.2f}s")
    
    return best_chromosome, best_score



# ---------------------------------------------------------------------------
# MAIN PROGRAM FLOW
# ---------------------------------------------------------------------------
def main():
    # Set seed for reproducibility of GA results (remove for randomized behavior)
    random.seed(42)

    print_banner()

    print("Choose Data Entry Option:")
    print("  1. Enter custom faculty, rooms, and courses via console")
    print("  2. Load pre-configured department demo data")
    
    # Validate input - keep asking until user enters 1 or 2
    while True:
        choice = input("\nYour Choice (1/2): ").strip()
        if choice in ["1", "2"]:
            break
        else:
            print("  ❌ Invalid choice! Please enter 1 or 2.")
    
    if choice == "2":
        load_demo_data(courses, faculty, rooms, TIME_SLOTS)
        print("\n[Info] Loaded department demo data successfully.")
    else:  # choice == "1"
        collect_faculty()
        collect_rooms()
        collect_courses()

    # Show summary of resources
    print_input_summary(courses, faculty, rooms, TIME_SLOTS, DAYS)
    
    print("\nRunning Genetic Algorithm Evolvability Engine...")
    best_schedule, best_penalty = run_genetic_algorithm()
    
    # Render final generated results
    display_timetable(best_schedule, courses, rooms, faculty, DAYS, PERIODS, TIME_SLOTS)


if __name__ == "__main__":
    main()
