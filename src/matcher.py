from collections import deque

FREE = 0

def build_rank(preferences, n):
    """
    rank[p][x] = position of x in p's preference list (smaller = better)
    preferences is 0-indexed list of lists (size n), values 1..n
    """
    rank = [[0] * (n + 1) for _ in range(n + 1)]

    for p in range(1, n + 1):
        pos = 0
        for x in preferences[p - 1]:
            rank[p][x] = pos
            pos += 1

    return rank


def hospital_proposing_gale_shapley(n, hospital_pref, student_pref):
  
    match_hospital = [FREE] * (n+1)  # match_hospital[h] = student. Sets all to free
    match_student  = [FREE] * (n+1)  # match_student[a]  = hospital. Sets all to free

    # For "a prefers h to h'" checks
    student_rank = build_rank(student_pref, n)

    # Track the next applicant each hospital will propose to
    next_proposal_index = [0] * (n+1)

    # while (some hospital is free and hasn’t proposed to every applicant)
    free_hospitals = deque(range(1, n+1))

    while free_hospitals:
        # Choose such a hospital h
        h = free_hospitals.popleft()

        # a = 1st applicant on h's list to whom h has not yet proposed
        a = hospital_pref[h-1][next_proposal_index[h]]
        next_proposal_index[h] += 1

        # if (a is free) assign h and a
        if match_student[a] == FREE:
            match_hospital[h] = a
            match_student[a] = h

        # else if (a prefers h to her/his current assignment h')
        else:
            h_prime = match_student[a]
            if student_rank[a][h] < student_rank[a][h_prime]:
                # assign a and h, and h' has a slot free
                match_hospital[h] = a
                match_student[a] = h
                match_hospital[h_prime] = FREE
                free_hospitals.append(h_prime)
            else:
                # else a rejects h (h stays free)
                free_hospitals.append(h)

    return match_hospital

def main():
    n = int(input().strip())
    hospital_pref = [list(map(int, input().split())) for _ in range(n)]
    student_pref  = [list(map(int, input().split())) for _ in range(n)]

    match_hospital = hospital_proposing_gale_shapley(n, hospital_pref, student_pref)

    for h in range(1, n+1):
        print(h, match_hospital[h])

if __name__ == "__main__":
    main()
