import random
import pandas as pd

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
ROWS = ["9:15-10:15", "10:15-11:15", "11:15-12:15", "12:15-1:15", "1:15-2:15", "2:15-3:15", "3:15-4:15"]

SUBJECTS = ["AI", "DAA", "STQA", "IoT", "DT"]
LABS = ["AI Lab", "DAA Lab", "STQA Lab", "SBCV Java Lab"]
BATCHES = ["A1", "A2", "A3"]


def make_empty_grid():
    """Create an empty timetable grid: dict[day][row] -> str"""
    return {d: {r: "" for r in ROWS} for d in DAYS}


def rows_to_block_pairs(day: str):
    """
    Return valid 2-hour (2 consecutive rows) lab blocks for the given day.
    - No block may include the weekday break at 12:15–1:15 (Mon–Fri).
    - Tuesday 2:15–4:15 is reserved for PPT (cannot use that block).
    """
    pairs = [
        ("9:15-10:15", "10:15-11:15"),
        ("10:15-11:15", "11:15-12:15"),
        ("1:15-2:15", "2:15-3:15"),
        ("2:15-3:15", "3:15-4:15")
    ]
    if day in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]:
        pairs = [p for p in pairs if p[0] != "12:15-1:15" and p[1] != "12:15-1:15"]
    if day == "Tuesday":
        pairs = [p for p in pairs if not (p[0] == "2:15-3:15" or p[1] == "3:15-4:15")]
    return pairs


def place_fixed(grid):
    """Place fixed sessions: PPT (Tue 2:15–4:15) and VAC (Sat 11:15–1:15)."""
    grid["Tuesday"]["2:15-3:15"] = "PPT"
    grid["Tuesday"]["3:15-4:15"] = "PPT"

    grid["Saturday"]["11:15-12:15"] = "VAC"
    grid["Saturday"]["12:15-1:15"] = "VAC"

    grid["Saturday"]["9:15-10:15"]  = "--"
    grid["Saturday"]["1:15-2:15"]   = "--"
    grid["Saturday"]["2:15-3:15"]   = "--"
    grid["Saturday"]["3:15-4:15"]   = "--"


def place_labs(grid, rng):
    """
    Place 4 lab blocks Mon–Fri. In each block:
      - A1/A2/A3 run different labs in parallel.
      - Across the 4 blocks, each batch gets all 4 labs exactly once.
    Returns True if placed, False otherwise.
    """
    days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    rng.shuffle(days_order)

    if len(days_order) < 4:
        return False
    lab_days = days_order[:4]

    lab_permutations = []
    base = LABS[:]
    for k in range(4):
        lab_permutations.append(base[:])
        base = base[1:] + base[:1]

    for idx, day in enumerate(lab_days):
        valid_blocks = rows_to_block_pairs(day)
        rng.shuffle(valid_blocks)

        placed = False
        for start, end in valid_blocks:
            if grid[day][start] == "" and grid[day][end] == "":
                perm = lab_permutations[idx]
                entry = " | ".join(f"{perm[i]} ({BATCHES[i]})" for i in range(3))
                grid[day][start] = entry
                grid[day][end]   = entry
                placed = True
                break

        if not placed:
            return False

    return True


def place_lectures(grid, rng):
    """
    Place exactly 3 lectures per subject (total 15).
    - Lectures are 1 slot each.
    - May be on any day/slot that is empty.
    - Mon–Fri at 12:15–1:15 is a Break (do not place there).
    - Saturday has no break rule; 12:15–1:15 is normal (but may already be VAC).
    """
    lecture_list = []
    for s in SUBJECTS:
        lecture_list.extend([s, s, s])
    rng.shuffle(lecture_list)

    candidates = []
    for day in DAYS:
        for row in ROWS:
            if day in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"] and row == "12:15-1:15":
                continue
            if day == "Saturday" and grid[day][row] == "--":
                continue
            if grid[day][row] == "":
                candidates.append((day, row))

    i = 0
    for (day, row) in candidates:
        if i >= len(lecture_list):
            break
        grid[day][row] = lecture_list[i]
        i += 1

    if i < len(lecture_list):
        return False
    return True


def finalize_empty_cells(grid):
    """Turn any remaining empty cells into '--', and mark weekday 12:15 as 'Break'."""
    for day in DAYS:
        for row in ROWS:
            if day in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"] and row == "12:15-1:15":
                grid[day][row] = "Break"
            elif grid[day][row] == "":
                grid[day][row] = "--"


def generate_timetable(max_attempts=200, seed=None):
    rng = random.Random(seed)
    for _ in range(max_attempts):
        grid = make_empty_grid()
        place_fixed(grid)

        if not place_labs(grid, rng):
            continue
        if not place_lectures(grid, rng):
            continue

        finalize_empty_cells(grid)
        return grid
    return None


def print_grid(grid):
    df = pd.DataFrame(grid, index=ROWS)[DAYS]
    print("\n TIMETABLE FOR TYCSE_A ")
    print("=" * 120)
    print(df.to_string())
    print("=" * 120)


if __name__ == "__main__":
    timetable = generate_timetable(max_attempts=1000, seed=None)
    if timetable is None:
        print(" Could not generate a valid timetable under current constraints.")
    else:
        print_grid(timetable)