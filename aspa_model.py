# Simplified upstream ASPA path validation.
# Synthetic provider records; no signed RPKI objects.
# Valid and Unknown accepted; Invalid rejected.
# This is an offline model, not live router enforcement.

import csv

def validate(path, records):
    unknown = False

    for provider, customer in zip(path, path[1:]):
        if customer not in records:
            unknown = True
        elif provider not in records[customer]:
            return "Invalid"

    return "Unknown" if unknown else "Valid"

assert validate([65015,65016],
                {65016:{65015}}) == "Valid"

assert validate([65015,65011],
                {65011:{0}}) == "Invalid"

assert validate([65015,65016],
                {}) == "Unknown"

rows = []

for condition in ["Complete", "Missing backup provider"]:

    records = {
        65011: {0},
        65012: {0},
        65013: {0},
        65014: {0},
        65016: {65015},
        65017: {65015},
        65018: {65015, 65011}
    }

    # Hypothetical backup-provider authorization case.
    if condition == "Missing backup provider":
        records[65018] = {65011}

    for mode in ["S0", "S1", "S2", "S3"]:
        leaks = 0
        legitimate = 0
        rejected = 0

        for receiver in [65012, 65014]:
            for origin in records:
                if origin == receiver:
                    continue

                leak = origin in [
                    65011,65012,65013,65014
                ]

                status = validate(
                    [65015, origin], records
                )

                blocked = (
                    (mode in ["S1","S3"] and leak)
                    or
                    (mode in ["S2","S3"]
                     and status == "Invalid")
                )

                if not blocked and leak:
                    leaks += 1
                elif not blocked:
                    legitimate += 1
                elif not leak:
                    rejected += 1

        rows.append([
            condition,mode,leaks,
            legitimate,rejected
        ])

header = [
    "Provider condition","Scenario",
    "Leaks accepted","Legitimate accepted",
    "Legitimate rejected"
]

with open("results/aspa_model.csv","w",
          newline="") as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(rows)

print("SIMULATED RESULTS ONLY")
print("Scenario | Leaks | Valid | Rejected")

for row in rows:
    print(*row, sep=" | ")
