import time
import random

# If your matcher/verifier are in these files, import them:
# Adjust names if your functions are named differently.
from matcher import hospital_proposing_gale_shapley
from verifier import is_valid_matching, is_stable_matching  # or your function names

def random_prefs(n, rng):
    # returns list of n lists, each a permutation of 1..n
    base = list(range(1, n + 1))
    prefs = []
    for _ in range(n):
        row = base[:]           # copy
        rng.shuffle(row)
        prefs.append(row)
    return prefs

def time_one(n, repeats=5, seed=0):
    rng = random.Random(seed)

    matcher_times = []
    verifier_times = []

    for r in range(repeats):
        # new random instance each repeat (but reproducible)
        hospital_pref = random_prefs(n, rng)
        student_pref  = random_prefs(n, rng)

        # ---- time matcher ----
        t0 = time.perf_counter()
        matchH = hospital_proposing_gale_shapley(n, hospital_pref, student_pref)
        t1 = time.perf_counter()
        matcher_times.append(t1 - t0)

        # convert matchH array into (h, s) pairs expected by verifier
        pairs = [(h, matchH[h]) for h in range(1, n + 1)]

        # ---- time verifier (validity + stability) ----
        t2 = time.perf_counter()
        ok, msg, hosp_to_stud, stud_to_hosp = is_valid_matching(n, pairs)
        if not ok:
            raise RuntimeError("Matcher produced invalid output?! " + msg)

        stable_ok, stable_msg = is_stable_matching(
            n, hospital_pref, student_pref, hosp_to_stud, stud_to_hosp
        )
        # stable_ok should be True for Gale–Shapley output
        t3 = time.perf_counter()
        verifier_times.append(t3 - t2)

    # average
    avg_matcher = sum(matcher_times) / len(matcher_times)
    avg_verifier = sum(verifier_times) / len(verifier_times)
    return avg_matcher, avg_verifier

def main():
    ns = [1, 2, 4, 8, 16, 32, 64, 128, 256, 512]
    repeats = 5

    print("n, matcher_seconds, verifier_seconds")
    results = []
    for n in ns:
        avg_m, avg_v = time_one(n, repeats=repeats, seed=123)
        results.append((n, avg_m, avg_v))
        print(f"{n}, {avg_m:.6f}, {avg_v:.6f}")

    # ---- plot ----
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed; skip plotting.")
        return

    x = [r[0] for r in results]
    y_m = [r[1] for r in results]
    y_v = [r[2] for r in results]

    plt.figure()
    plt.plot(x, y_m, marker="o")
    plt.xscale("log", base=2)  # makes doubling n look evenly spaced
    plt.xlabel("n (hospitals/students)")
    plt.ylabel("time (seconds)")
    plt.title("Matcher runtime vs n")
    plt.grid(True)
    plt.savefig("matcher_runtime.png", dpi=200)

    plt.figure()
    plt.plot(x, y_v, marker="o")
    plt.xscale("log", base=2)
    plt.xlabel("n (hospitals/students)")
    plt.ylabel("time (seconds)")
    plt.title("Verifier runtime vs n")
    plt.grid(True)
    plt.savefig("verifier_runtime.png", dpi=200)

    print("\nSaved: matcher_runtime.png and verifier_runtime.png")

if __name__ == "__main__":
    main()
