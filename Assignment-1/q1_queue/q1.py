"""Q1: event-driven simulation of a single-server FIFO queue (bank teller)."""
import heapq, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
os.makedirs(OUT, exist_ok=True)

IAT = [0, 3, 2, 5, 1, 4, 6, 2]   # IAT of customer 1 is "-" (arrives at t = 0)
SVC = [4, 5, 3, 2, 6, 3, 4, 3]
DEP, ARR = 0, 1                  # on a time tie, the departure is processed first


def simulate(iat, svc):
    n = len(svc)
    fel = [(0.0, ARR, 0)]        # future event list: (time, type, customer)
    q, srv, last_dep = [], None, 0.0
    arr, st, en, idle = (np.zeros(n) for _ in range(4))
    log = [(0.0, "init", -1, 0)]  # (clock, event, customer, Q after event)

    def begin(c, clk):
        nonlocal srv, last_dep
        st[c], en[c], idle[c], srv = clk, clk + svc[c], clk - last_dep, c
        heapq.heappush(fel, (en[c], DEP, c))

    while fel:
        clk, kind, c = heapq.heappop(fel)
        if kind == ARR:
            arr[c] = clk
            if c + 1 < n:
                heapq.heappush(fel, (clk + iat[c + 1], ARR, c + 1))
            if srv is None:
                begin(c, clk)
            else:
                q.append(c)
        else:
            srv, last_dep = None, clk
            if q:
                begin(q.pop(0), clk)
        log.append((clk, "ARR" if kind == ARR else "DEP", c, len(q)))
    return arr, st, en, idle, log


def time_avg(log, T):
    t, Q = np.array([e[0] for e in log]), np.array([e[3] for e in log])
    return np.sum(Q[:-1] * np.diff(t)) / T, t, Q


arr, st, en, idle, log = simulate(IAT, SVC)
wq, ts = st - arr, en - arr
T = en.max()
busy = np.sum(SVC)

print("Q1  Single-server FIFO queue - event-driven simulation\n")
print("Event trace (future event list processed in time order):")
print(f"{'clock':>6} {'event':>6} {'cust':>5} {'Q(t)':>5}")
for clk, ev, c, q in log:
    print(f"{clk:6.1f} {ev:>6} {c + 1 if c >= 0 else '-':>5} {q:5d}")

print("\nHand-simulation table:")
print(f"{'Cust':>4} {'IAT':>4} {'Arr':>5} {'Svc':>4} {'Start':>6} {'End':>5} {'Wq':>4} {'TiS':>4} {'Idle':>5}")
for i in range(len(SVC)):
    print(f"{i+1:4d} {('-' if i == 0 else IAT[i]):>4} {arr[i]:5.0f} {SVC[i]:4d} {st[i]:6.0f} "
          f"{en[i]:5.0f} {wq[i]:4.0f} {ts[i]:4.0f} {idle[i]:5.0f}")
print(f"{'Sum':>4} {'':>4} {'':>5} {busy:4d} {'':>6} {'':>5} {wq.sum():4.0f} {ts.sum():4.0f} {idle.sum():5.0f}")

lq, t, Q = time_avg(log, T)
naive = np.mean([e[3] for e in log[1:]])
print("\nPerformance measures:")
print(f"  Average waiting time in queue   = {wq.sum():.0f}/8 = {wq.mean():.3f} min")
print(f"  P(customer waits)               = {np.sum(wq > 0)}/8 = {np.mean(wq > 0):.3f}")
print(f"  Average time in system          = {ts.sum():.0f}/8 = {ts.mean():.3f} min")
print(f"  Server utilisation rho          = {busy}/{T:.0f} = {busy / T:.3f}")
print(f"  Total server idle time          = {idle.sum():.0f} min")
print(f"  Time-average number in system L = {ts.sum():.0f}/{T:.0f} = {ts.sum() / T:.3f}")
mi = np.mean(IAT[1:])
print(f"  Offered load = mean svc / mean IAT = {np.mean(SVC):.2f}/{mi:.2f} = {np.mean(SVC) / mi:.2f}")
print("\nMean queue length:")
print(f"  Time-weighted  Lq = (1/T) * integral Q(t) dt = {np.sum(Q[:-1] * np.diff(t)):.0f}/{T:.0f} = {lq:.4f}")
print(f"  Naive event average (mean of Q over {len(log) - 1} events) = {naive:.4f}")
print(f"  Little's law check: lambda*Wq = (8/{T:.0f})*{wq.mean():.3f} = {8 / T * wq.mean():.4f}")

COL = ["C0", "C1", "C2", "C3", "C4", "C5", "C6", "C9"]
keep = np.append(np.diff(t) > 0, True)          # collapse simultaneous events for plotting
tp, Qp = t[keep], Q[keep]
fig, ax = plt.subplots(2, 1, figsize=(10, 7), sharex=True, gridspec_kw={"height_ratios": [1, 1.6]})
ax[0].step(tp, Qp, where="post", color="C0", lw=2, label="Q(t)")
ax[0].fill_between(tp, Qp, step="post", alpha=0.25, color="C0")
ax[0].axhline(lq, color="C3", ls="--", label=f"time-weighted Lq = {lq:.3f}")
ax[0].axhline(naive, color="C2", ls=":", label=f"naive event average = {naive:.3f}")
ax[0].set_ylabel("customers in queue")
ax[0].set_yticks([0, 1, 2])
ax[0].legend(loc="upper left")
ax[0].set_title("Q(t): number waiting in queue (area = 21 customer-min)")
for i in range(len(SVC)):
    y = len(SVC) - i
    ax[1].barh(y, st[i] - arr[i], left=arr[i], color="0.8", edgecolor="0.5")
    ax[1].barh(y, SVC[i], left=st[i], color=COL[i], edgecolor="k")
    ax[1].text(st[i] + SVC[i] / 2, y, f"C{i+1}", ha="center", va="center", color="w", fontsize=9)
    ax[1].barh(0, SVC[i], left=st[i], color=COL[i], edgecolor="k")
ax[1].set_yticks(range(len(SVC) + 1), ["Server"] + [f"Cust {i}" for i in range(len(SVC), 0, -1)])
ax[1].set_xlabel("time (min)")
ax[1].set_title("Gantt timeline: grey = waiting in queue, colour = in service (server row never idle)")
ax[1].set_xticks(range(0, 31, 2))
fig.tight_layout()
fig.savefig(os.path.join(OUT, "q1_queue_timeline.png"), dpi=120)
print("\nSaved outputs/q1_queue_timeline.png")
