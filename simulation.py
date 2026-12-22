import random
import simpy


def make_workload(n, seed, mean_gap=700):
    random.seed(seed)
    procs = []
    t = 0
    for i in range(n):
        t = t + int(random.expovariate(1 / mean_gap))
        kind = random.choices(["alarm", "monitor", "dashboard"], [15, 60, 25])[0]
        if kind == "alarm":
            pr, burst = 1, random.randint(20, 100)
        elif kind == "monitor":
            pr, burst = 2, random.randint(100, 500)
        else:
            pr, burst = 3, random.randint(500, 2000)
        procs.append({
            "id": i + 1,
            "kind": kind,
            "arrival": t,
            "burst": burst,
            "priority": pr,
        })
    return procs


def copy_procs(procs):
    copied = []
    for p in procs:
        copied.append({
            "id": p["id"],
            "kind": p["kind"],
            "arrival": p["arrival"],
            "burst": p["burst"],
            "priority": p["priority"],
            "left": p["burst"],
            "start": None,
            "finish": None,
        })
    return copied


def policy_label(policy, q):
    if policy == "RR":
        return "RR " + str(q)
    return policy


def run_policy(procs, policy, q=100, deadline=1000):
    items = copy_procs(procs)
    env = simpy.Environment()
    ready = []
    done = []
    timeline = []

    def arrive(p):
        yield env.timeout(p["arrival"])
        ready.append(p)

    def cpu():
        last = None
        yield env.timeout(0)
        while len(done) < len(items):
            if len(ready) == 0:
                yield env.timeout(1)
                continue
            if policy == "SJF":
                p = min(ready, key=lambda x: x["burst"])
            elif policy == "Priority" or policy == "Preemptive":
                p = min(ready, key=lambda x: x["priority"])
            else:
                p = ready[0]
            ready.remove(p)
            if p is not last:
                yield env.timeout(1)
            last = p
            if p["start"] is None:
                p["start"] = env.now
            if policy == "RR":
                run_time = min(q, p["left"])
            elif policy == "Preemptive":
                run_time = 1
            else:
                run_time = p["left"]

            slice_start = env.now
            yield env.timeout(run_time)
            slice_end = env.now

            # Merge back-to-back ticks of the same process for a clean Gantt chart
            if len(timeline) > 0 and timeline[-1]["id"] == p["id"] and timeline[-1]["end"] == slice_start:
                timeline[-1]["end"] = slice_end
            else:
                timeline.append({
                    "id": p["id"],
                    "kind": p["kind"],
                    "start": slice_start,
                    "end": slice_end,
                })

            p["left"] = p["left"] - run_time
            if p["left"] == 0:
                p["finish"] = env.now
                done.append(p)
            elif policy == "Preemptive":
                ready.insert(0, p)
            else:
                ready.append(p)

    for p in items:
        env.process(arrive(p))
    env.process(cpu())
    env.run()

    n = len(items)
    wt = 0
    tat = 0
    rt = 0
    busy = 0
    alarms = []
    for p in items:
        tat = tat + (p["finish"] - p["arrival"])
        wt = wt + (p["finish"] - p["arrival"] - p["burst"])
        rt = rt + (p["start"] - p["arrival"])
        busy = busy + p["burst"]
        if p["kind"] == "alarm":
            alarms.append(p["start"] - p["arrival"])

    late = 0
    for a in alarms:
        if a > deadline:
            late = late + 1

    max_alarm = 0
    if len(alarms) > 0:
        max_alarm = max(alarms)

    total_time = env.now if env.now > 0 else 1

    return {
        "policy": policy_label(policy, q),
        "raw_policy": policy,
        "quantum": q if policy == "RR" else None,
        "avg_waiting": round(wt / n) if n > 0 else 0,
        "avg_turnaround": round(tat / n) if n > 0 else 0,
        "avg_response": round(rt / n) if n > 0 else 0,
        "utilization": round(busy * 100 / total_time, 1),
        "max_alarm": max_alarm,
        "late_alarms": late,
        "total_alarms": len(alarms),
        "timeline": timeline,
    }


def run_all_policies(procs, quanta, deadline=1000):
    results = []
    for name in ["FCFS", "SJF", "Priority", "Preemptive"]:
        results.append(run_policy(procs, name, deadline=deadline))
    for q in quanta:
        results.append(run_policy(procs, "RR", q=q, deadline=deadline))
    return results


def recommend_policy(results, deadline=1000):
    safe = []
    for r in results:
        if r["late_alarms"] == 0:
            safe.append(r)

    if len(safe) == 0:
        best = min(results, key=lambda x: x["max_alarm"])
        reason = (
            "No policy kept every critical alarm within the "
            + str(deadline)
            + " ms deadline. "
            + best["policy"]
            + " came closest with a maximum alarm response of "
            + str(best["max_alarm"])
            + " ms and "
            + str(best["late_alarms"])
            + " late alarms."
        )
        return None, reason

    winner = min(safe, key=lambda x: x["max_alarm"])
    if len(safe) > 1:
        others = []
        for r in safe:
            if r["policy"] != winner["policy"]:
                others.append(r)
        runner_up = min(others, key=lambda x: x["max_alarm"])
        reason = (
            winner["policy"]
            + " is recommended because it had 0 late alarms and the lowest maximum alarm response of "
            + str(winner["max_alarm"])
            + " ms (well under the "
            + str(deadline)
            + " ms deadline). "
            + "It beat the next safest policy, "
            + runner_up["policy"]
            + " ("
            + str(runner_up["max_alarm"])
            + " ms max alarm response), while keeping average waiting time at "
            + str(winner["avg_waiting"])
            + " ms."
        )
    else:
        reason = (
            winner["policy"]
            + " is recommended because it was the only policy with 0 late alarms against the "
            + str(deadline)
            + " ms deadline. "
            + "Its maximum alarm response was "
            + str(winner["max_alarm"])
            + " ms with an average waiting time of "
            + str(winner["avg_waiting"])
            + " ms."
        )
    return winner, reason


def run_robustness(n, mean_gap, quanta, deadline=1000, seeds=range(1, 11)):
    summary = {}
    policy_order = []

    for seed in seeds:
        procs = make_workload(n, seed, mean_gap)
        results = run_all_policies(procs, quanta, deadline)
        for r in results:
            name = r["policy"]
            if name not in summary:
                policy_order.append(name)
                summary[name] = {
                    "policy": name,
                    "zero_late_runs": 0,
                    "total_runs": 0,
                    "worst_alarm": 0,
                }
            summary[name]["total_runs"] = summary[name]["total_runs"] + 1
            if r["late_alarms"] == 0:
                summary[name]["zero_late_runs"] = summary[name]["zero_late_runs"] + 1
            if r["max_alarm"] > summary[name]["worst_alarm"]:
                summary[name]["worst_alarm"] = r["max_alarm"]

    rows = []
    for name in policy_order:
        rows.append(summary[name])
    return rows
