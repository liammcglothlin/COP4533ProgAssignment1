#!/usr/bin/env python3
r"""
Stable Matching Verifier (Hospitals ↔ Students)

This program checks a proposed matching for TWO things:

1) VALIDITY:
   - Each hospital appears exactly once
   - Each student appears exactly once
   - IDs are in the range 1..n

2) STABILITY:
   There is NO blocking pair (h, s) such that:
     - hospital h prefers student s over its current match, AND
     - student s prefers hospital h over its current match

How to run (file-based):
  python src/verifier.py data/example.in data/example.out

How to run (pipe-based, optional):
  Get-Content data/example.out | python src/verifier.py data/example.in
  (Linux/Git Bash/CMD can do: python src/verifier.py data/example.in < data/example.out)
"""

import sys


# -----------------------
# Small parsing utilities
# -----------------------

def line_to_int_list(text_line: str):
    """Convert a whitespace-separated line into a list of ints. Blank line -> []"""
    text_line = text_line.strip()
    if text_line == "":
        return []
    return [int(token) for token in text_line.split()]


# -----------------------
# Reading preference input
# -----------------------

def load_preferences(input_path: str):
    """
    Reads the preference file:
      line 1: n
      next n lines: hospital preference lists
      next n lines: student preference lists

    Returns: n, hospital_prefs, student_prefs
    """
    with open(input_path, "r", encoding="utf-8") as f:
        all_lines = [ln.strip() for ln in f.readlines()]

    # remove empty lines
    all_lines = [ln for ln in all_lines if ln != ""]
    if not all_lines:
        raise ValueError("Preference file is empty.")

    n = int(all_lines[0])
    if n <= 0:
        raise ValueError("n must be positive.")

    required_lines = 1 + 2 * n
    if len(all_lines) < required_lines:
        raise ValueError(f"Preference file incomplete: expected {required_lines} non-empty lines, got {len(all_lines)}.")

    hosp_block = all_lines[1:1 + n]
    stud_block = all_lines[1 + n:1 + 2 * n]

    hospital_prefs = [line_to_int_list(ln) for ln in hosp_block]
    student_prefs  = [line_to_int_list(ln) for ln in stud_block]

    # sanity check: each row must be a permutation of 1..n
    must_be = set(range(1, n + 1))
    for hid in range(1, n + 1):
        row = hospital_prefs[hid - 1]
        if len(row) != n or set(row) != must_be:
            raise ValueError(f"Invalid hospital preference list for hospital {hid}.")
    for sid in range(1, n + 1):
        row = student_prefs[sid - 1]
        if len(row) != n or set(row) != must_be:
            raise ValueError(f"Invalid student preference list for student {sid}.")

    return n, hospital_prefs, student_prefs


def make_rank_table(pref_lists, n: int):
    """
    rank_table[p][x] = position of x in p's preference list
    smaller number = more preferred
    """
    rank_table = [[0] * (n + 1) for _ in range(n + 1)]
    for p in range(1, n + 1):
        pos = 0
        for choice in pref_lists[p - 1]:
            rank_table[p][choice] = pos
            pos += 1
    return rank_table


# -----------------------
# Reading the proposed matching
# -----------------------

def load_matching_file(match_path: str, n: int):
    """Reads exactly n lines of 'hospital student' from a file."""
    with open(match_path, "r", encoding="utf-8") as f:
        raw_lines = [ln.strip() for ln in f.readlines()]

    raw_lines = [ln for ln in raw_lines if ln != ""]
    pairs = []
    for ln in raw_lines:
        nums = line_to_int_list(ln)
        if len(nums) != 2:
            raise ValueError(f"Bad matching line (expected 2 ints): '{ln}'")
        pairs.append((nums[0], nums[1]))

    if len(pairs) != n:
        raise ValueError(f"Matching file must contain exactly {n} pairs, got {len(pairs)}.")

    return pairs


def load_matching_from_stdin(n: int):
    """
    Reads n lines of 'hospital student' from stdin (piped input).
    Blank lines are ignored.
    """
    pairs = []
    for ln in sys.stdin:
        ln = ln.strip()
        if ln == "":
            continue
        nums = line_to_int_list(ln)
        if len(nums) != 2:
            raise ValueError(f"Bad matching line (expected 2 ints): '{ln}'")
        pairs.append((nums[0], nums[1]))
        if len(pairs) == n:
            break

    if len(pairs) != n:
        raise ValueError(f"Matching incomplete on stdin: expected {n} pairs, got {len(pairs)}.")

    return pairs


# -----------------------
# Validity + Stability checks
# -----------------------

def is_valid_matching(n: int, proposed_pairs):
    """
    Validity rules:
      - hospitals are 1..n and appear once
      - students are 1..n and appear once

    Returns:
      (ok, message, hosp_to_stud, stud_to_hosp)
    """
    hosp_to_stud = [0] * (n + 1)
    stud_to_hosp = [0] * (n + 1)

    used_hospitals = set()
    used_students = set()

    for (hid, sid) in proposed_pairs:
        if hid < 1 or hid > n:
            return False, f"INVALID: hospital id out of range: {hid}", hosp_to_stud, stud_to_hosp
        if sid < 1 or sid > n:
            return False, f"INVALID: student id out of range: {sid}", hosp_to_stud, stud_to_hosp

        if hid in used_hospitals:
            return False, f"INVALID: hospital {hid} appears more than once", hosp_to_stud, stud_to_hosp
        if sid in used_students:
            return False, f"INVALID: student {sid} appears more than once", hosp_to_stud, stud_to_hosp

        used_hospitals.add(hid)
        used_students.add(sid)
        hosp_to_stud[hid] = sid
        stud_to_hosp[sid] = hid

    if len(used_hospitals) != n:
        return False, "INVALID: not all hospitals are matched", hosp_to_stud, stud_to_hosp
    if len(used_students) != n:
        return False, "INVALID: not all students are matched", hosp_to_stud, stud_to_hosp

    return True, "VALID", hosp_to_stud, stud_to_hosp


def is_stable_matching(n: int, hospital_prefs, student_prefs, hosp_to_stud, stud_to_hosp):
    """
    A blocking pair (h, s) exists if:
      hospital h prefers s over hosp_to_stud[h]
      AND
      student s prefers h over stud_to_hosp[s]
    """
    hospital_rank = make_rank_table(hospital_prefs, n)
    student_rank  = make_rank_table(student_prefs, n)

    for hid in range(1, n + 1):
        current_student = hosp_to_stud[hid]

        # check any student that hospital hid likes MORE than its current student
        for sid in range(1, n + 1):
            if hospital_rank[hid][sid] < hospital_rank[hid][current_student]:
                current_hospital_for_sid = stud_to_hosp[sid]
                if student_rank[sid][hid] < student_rank[sid][current_hospital_for_sid]:
                    return False, f"UNSTABLE: blocking pair exists (hospital {hid}, student {sid})"

    return True, "STABLE"


# -----------------------
# Main entrypoint
# -----------------------

def main():
    # Need at least the preference file
    if len(sys.argv) < 2:
        sys.stderr.write("Usage: verifier.py <preferences.in> [matching.out]\n")
        sys.exit(2)

    prefs_path = sys.argv[1]
    n, hosp_prefs, stud_prefs = load_preferences(prefs_path)

    # Matching can come from a file OR piped stdin (same as original behavior)
    if len(sys.argv) >= 3:
        match_pairs = load_matching_file(sys.argv[2], n)
    else:
        match_pairs = load_matching_from_stdin(n)

    ok, msg, hosp_to_stud, stud_to_hosp = is_valid_matching(n, match_pairs)
    if not ok:
        print(msg)
        return

    stable_ok, stable_msg = is_stable_matching(n, hosp_prefs, stud_prefs, hosp_to_stud, stud_to_hosp)
    if stable_ok:
        print("VALID STABLE")
    else:
        print(stable_msg)


if __name__ == "__main__":
    main()
