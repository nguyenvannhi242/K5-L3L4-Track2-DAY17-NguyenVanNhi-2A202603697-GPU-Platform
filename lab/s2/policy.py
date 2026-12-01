"""Section 2 · autoscaling policies.  YOU EDIT THIS FILE (policy_queue).

A policy is called every DECIDE_EVERY seconds with an observation and a dict it may use
as memory. It returns the number of workers it wants (the controller clamps to [MIN, MAX]).

    Obs fields:
      t            seconds since start
      waiting      tasks in the queue, not started
      running      tasks being served right now
      ready        workers that finished cold start and take work
      starting     workers still in cold start (they cost money, serve nothing)
      cpu          mean CPU utilisation of ready workers, 0..1
      cold_s       cold start of one worker, seconds (from your Section 1 result)
      capacity     tasks/s one ready worker can serve
"""
from __future__ import annotations

import math
from dataclasses import dataclass

MIN_WORKERS, MAX_WORKERS = 1, 16
DECIDE_EVERY = 5


@dataclass
class Obs:
    t: float
    waiting: int
    running: int
    ready: int
    starting: int
    cpu: float
    cold_s: float
    capacity: float


def policy_cpu(obs: Obs, mem: dict) -> int:
    """Baseline, shaped like the Kubernetes HPA: desired = ceil(current * metric / target),
    tolerance 10 %, scale-down only after the recommendation has stayed lower for 30 s."""
    target, tol, window = 0.60, 0.10, 30
    current = obs.ready + obs.starting
    ratio = obs.cpu / target
    desired = current if abs(ratio - 1) <= tol else math.ceil(current * ratio)
    hist = mem.setdefault("recs", [])
    hist.append((obs.t, desired))
    mem["recs"] = hist = [(t, d) for t, d in hist if obs.t - t <= window]
    if desired < current:
        desired = max(d for _, d in hist)
    return desired


def policy_queue(obs: Obs, mem: dict) -> int:
    """Plan capacity to serve estimated arrivals and drain the backlog."""
    current = obs.ready + obs.starting
    previous_t, previous_waiting = mem.get("last_queue", (obs.t - DECIDE_EVERY, 0))
    mem["last_queue"] = (obs.t, obs.waiting)
    elapsed = max(1.0, obs.t - previous_t)
    arrival_rate = max(0.0, obs.running + (obs.waiting - previous_waiting) / elapsed)

    # Only ready workers provide capacity now. Approximate the workers already
    # starting as becoming available halfway through the new workers' startup.
    startup_capacity = (obs.ready + obs.starting / 2) * obs.capacity
    backlog_at_ready = max(0.0, obs.waiting + (arrival_rate - startup_capacity) * obs.cold_s)
    drain_s = max(DECIDE_EVERY, obs.cold_s)
    desired = math.ceil((arrival_rate + backlog_at_ready / drain_s) / obs.capacity)
    desired = max(MIN_WORKERS, min(MAX_WORKERS, desired))

    if desired >= current or obs.waiting:
        mem.pop("underloaded_since", None)
        return max(current, desired)

    underloaded_since = mem.setdefault("underloaded_since", obs.t)
    if obs.t - underloaded_since < max(2 * DECIDE_EVERY, obs.cold_s / 2):
        return current
    return desired


POLICIES = {"cpu": policy_cpu, "queue": policy_queue}
