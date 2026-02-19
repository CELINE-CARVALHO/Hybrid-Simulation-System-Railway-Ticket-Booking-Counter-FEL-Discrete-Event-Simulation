"""
Railway Ticket Counter Simulation — Proper FEL-based Discrete-Event Simulation.

WHY the old time-step approach caused bugs:
  1. clock advances by fixed dt regardless of when events actually happen —
     service completions and arrivals are rounded to the nearest dt boundary.
  2. Multiple events can collide inside one dt tick, processed in arbitrary order.
  3. Busy/idle state was polled each tick so could lag one tick behind reality.
  4. Passenger state changes were tied to animation frames, not to events.
  5. Train departure was detected by polling, so it could fire late.
  6. Service-start was implicit (no event), making it impossible to color passengers
     correctly at the exact moment they move to a counter.

Fix: heapq priority queue (FEL) processes ONE event at a time in exact time order.
Every state change (arrival, service-start, service-end, train departure) is an
explicit event; the clock jumps directly to each event time — no polling, no drift.
"""

import heapq
import random
import numpy as np
from collections import deque
from dataclasses import dataclass, field
from typing import Optional, List, Tuple


# ── Event type constants ──────────────────────────────────────────────────────
EV_ARRIVAL         = "ARRIVAL"
EV_SERVICE_START   = "SERVICE_START"
EV_SERVICE_END     = "SERVICE_END"
EV_TRAIN_DEPARTURE = "TRAIN_DEPARTURE"


@dataclass
class Event:
    """
    One entry in the Future Event List.
    Sortable by time, then by a sequence number to break ties deterministically.
    """
    time:        float
    seq:         int          # tie-breaker — insertion order
    event_type:  str
    passenger_id: Optional[int] = None
    server_id:   Optional[int] = None

    def __lt__(self, other: "Event") -> bool:
        return (self.time, self.seq) < (other.time, other.seq)


@dataclass
class Passenger:
    """One passenger moving through the station."""
    id:               int
    arrival_time:     float
    service_duration: float
    queue_position:   int          = 0
    service_start_time: Optional[float] = None
    departure_time:   Optional[float]   = None
    # State drives dot color: queuing=blue  serving=red  done=green  left=grey
    state:            str          = "queuing"
    wait_shown:       float        = 0.0   # wait time label shown above dot

    @property
    def wait_time(self) -> float:
        if self.service_start_time is not None:
            return self.service_start_time - self.arrival_time
        return 0.0


@dataclass
class Counter:
    """One ticket window."""
    id:                int
    busy:              bool              = False
    current_passenger: Optional[Passenger] = None
    service_end_time:  float            = 0.0
    total_served:      int              = 0
    flash:             bool             = False   # brief visual flash on SERVICE_START


class RailwaySimulation:
    """
    Proper FEL-based DES for a railway booking counter.

    Public API
    ----------
    step_event()          — process exactly ONE event from the FEL
    get_snapshot()        — current state dict for the UI
    fel_table()           — list of upcoming FEL entries for display
    event_log             — list of human-readable log strings
    """

    def __init__(self, crowd_level: int = 3, num_counters: int = 2):
        self.crowd_level  = crowd_level
        self.num_counters = max(1, min(5, num_counters))
        self.reset()

    # ── Derived parameters ────────────────────────────────────────────────────
    @property
    def arrival_rate(self) -> float:
        return 0.3 + 0.15 * self.crowd_level

    @property
    def service_min(self) -> float:
        return max(2.0, 6.0 - 0.6 * self.crowd_level)

    @property
    def service_max(self) -> float:
        return max(5.0, 14.0 - 0.8 * self.crowd_level)

    # ── Initialisation ────────────────────────────────────────────────────────
    def reset(self):
        self.clock:          float   = 0.0
        self._seq:           int     = 0          # FEL tie-breaker counter
        self._fel:           list    = []          # heapq of Event objects
        self.queue:          deque   = deque()
        self.counters:       List[Counter] = [Counter(id=i) for i in range(self.num_counters)]
        self._passengers:    dict    = {}          # id → Passenger
        self._pid:           int     = 0

        # Stats
        self.total_arrivals:          int   = 0
        self.total_served:            int   = 0
        self.total_left_on_departure: int   = 0
        self.wait_times:              list  = []

        # Train
        self.train_interval:      float = 20.0
        self.train_count:         int   = 0
        self.last_train_departure:float = 0.0

        # Log
        self.event_log:  List[str] = []
        self.last_event: Optional[Event] = None    # highlighted in FEL table

        # Seed FEL
        self._schedule_arrival()
        self._schedule_train_departure(self.train_interval)

    # ── FEL helpers ───────────────────────────────────────────────────────────
    def _push(self, time: float, etype: str,
              pid: Optional[int] = None, sid: Optional[int] = None) -> Event:
        ev = Event(time=time, seq=self._seq, event_type=etype,
                   passenger_id=pid, server_id=sid)
        self._seq += 1
        heapq.heappush(self._fel, ev)
        return ev

    def _schedule_arrival(self):
        iat  = random.expovariate(self.arrival_rate)
        self._push(self.clock + iat, EV_ARRIVAL)

    def _schedule_service_end(self, server: Counter):
        dur  = random.uniform(self.service_min, self.service_max)
        server.current_passenger.service_duration = dur
        server.service_end_time = self.clock + dur
        self._push(server.service_end_time, EV_SERVICE_END,
                   pid=server.current_passenger.id, sid=server.id)

    def _schedule_train_departure(self, at: float):
        self._push(at, EV_TRAIN_DEPARTURE)

    # ── Core: process ONE event ───────────────────────────────────────────────
    def step_event(self) -> Optional[Event]:
        """
        Pop the earliest event from the FEL, advance the clock to its time,
        and execute it.  Returns the processed Event (or None if FEL is empty).
        """
        if not self._fel:
            return None

        ev = heapq.heappop(self._fel)
        self.clock     = ev.time
        self.last_event = ev

        if   ev.event_type == EV_ARRIVAL:
            self._handle_arrival(ev)
        elif ev.event_type == EV_SERVICE_START:
            self._handle_service_start(ev)
        elif ev.event_type == EV_SERVICE_END:
            self._handle_service_end(ev)
        elif ev.event_type == EV_TRAIN_DEPARTURE:
            self._handle_train_departure(ev)

        # Refresh queue-position labels
        for i, p in enumerate(self.queue):
            p.queue_position = i
            p.wait_shown = self.clock - p.arrival_time

        # Clear flash flags after one cycle
        for c in self.counters:
            c.flash = False

        return ev

    # ── Event handlers ────────────────────────────────────────────────────────
    def _handle_arrival(self, ev: Event):
        p = Passenger(
            id=self._pid,
            arrival_time=self.clock,
            service_duration=0.0,   # set when service starts
            state="queuing",        # → blue dot
        )
        self._passengers[self._pid] = p
        self._pid           += 1
        self.total_arrivals += 1

        # Try to go directly to a free server; otherwise queue
        free = self._find_free_server()
        if free is not None:
            self.queue.append(p)
            # Immediately schedule SERVICE_START (time = now)
            self._push(self.clock, EV_SERVICE_START,
                       pid=p.id, sid=free.id)
        else:
            self.queue.append(p)

        self._log(f"Passenger {p.id} ARRIVED  (queue size now {len(self.queue)})")
        self._schedule_arrival()   # schedule next arrival

    def _handle_service_start(self, ev: Event):
        server  = self.counters[ev.server_id]
        # Find the passenger — may already be at front of queue
        # We match by passenger_id in case multiple SERVICE_STARTs are pending
        target = self._passengers.get(ev.passenger_id)
        if target is None or target.state != "queuing":
            return

        # Remove from queue
        try:
            self.queue.remove(target)
        except ValueError:
            return   # already removed (e.g. left on train departure)

        target.state              = "serving"     # → red dot
        target.service_start_time = self.clock
        self.wait_times.append(target.wait_time)

        server.busy              = True
        server.current_passenger = target
        server.flash             = True           # brief visual flash

        self._schedule_service_end(server)
        self._log(
            f"Passenger {target.id} SERVICE START at Window {server.id + 1}"
            f"  (waited {target.wait_time:.1f}s)"
        )

    def _handle_service_end(self, ev: Event):
        server  = self.counters[ev.server_id]
        if not server.busy:
            return
        p = server.current_passenger
        if p is None or p.id != ev.passenger_id:
            return

        p.state          = "done"         # → green dot
        p.departure_time = self.clock
        server.busy              = False
        server.current_passenger = None
        server.total_served     += 1
        self.total_served       += 1

        self._log(
            f"Passenger {p.id} SERVICE END   at Window {server.id + 1}"
            f"  (served {p.service_duration:.1f}s)"
        )

        # If someone is waiting, start serving them immediately
        next_p = self._next_queued_passenger()
        if next_p is not None:
            self._push(self.clock, EV_SERVICE_START,
                       pid=next_p.id, sid=server.id)

    def _handle_train_departure(self, ev: Event):
        self.train_count          += 1
        self.last_train_departure  = self.clock
        leave_count = min(
            len(self.queue),
            random.randint(1, max(1, len(self.queue) // 3 + 1))
        )
        left_ids = []
        for _ in range(leave_count):
            if self.queue:
                p           = self.queue.popleft()
                p.state     = "left"
                p.departure_time = self.clock
                self.total_left_on_departure += 1
                left_ids.append(p.id)

        msg = (
            f"🔔 TRAIN DEPARTURE #{self.train_count}"
            f"  ({leave_count} passenger(s) left queue: {left_ids})"
        )
        self._log(msg)
        # Schedule next train
        self._schedule_train_departure(self.clock + self.train_interval)

    # ── Internal helpers ──────────────────────────────────────────────────────
    def _find_free_server(self) -> Optional[Counter]:
        """Return first idle server, or None."""
        for c in self.counters:
            if not c.busy:
                return c
        return None

    def _next_queued_passenger(self) -> Optional[Passenger]:
        """Return the first queuing passenger without removing them."""
        for p in self.queue:
            if p.state == "queuing":
                return p
        return None

    def _log(self, msg: str):
        self.event_log.append(f"t={self.clock:7.2f} : {msg}")
        if len(self.event_log) > 200:
            self.event_log = self.event_log[-200:]

    # ── Public properties ─────────────────────────────────────────────────────
    @property
    def queue_length(self) -> int:
        return sum(1 for p in self.queue if p.state == "queuing")

    @property
    def avg_wait_time(self) -> float:
        return float(np.mean(self.wait_times)) if self.wait_times else 0.0

    @property
    def max_wait_time(self) -> float:
        return float(np.max(self.wait_times)) if self.wait_times else 0.0

    @property
    def next_train_in(self) -> float:
        for ev in self._fel:
            if ev.event_type == EV_TRAIN_DEPARTURE:
                return max(0.0, ev.time - self.clock)
        return self.train_interval

    # ── Snapshot for UI ───────────────────────────────────────────────────────
    def get_snapshot(self) -> dict:
        return {
            "clock":           self.clock,
            "queue_length":    self.queue_length,
            "queue_passengers": [p for p in self.queue if p.state == "queuing"],
            "counters": [
                {
                    "id":            c.id,
                    "busy":          c.busy,
                    "flash":         c.flash,
                    "passenger_id":  c.current_passenger.id if c.current_passenger else None,
                    "time_remaining": max(0.0, c.service_end_time - self.clock) if c.busy else 0.0,
                    "total_served":  c.total_served,
                }
                for c in self.counters
            ],
            "serving_passengers": [
                c.current_passenger for c in self.counters
                if c.busy and c.current_passenger is not None
            ],
            "done_passengers": [
                p for p in self._passengers.values() if p.state == "done"
            ][-5:],    # show last 5 completed
            "total_arrivals":  self.total_arrivals,
            "total_served":    self.total_served,
            "total_left":      self.total_left_on_departure,
            "avg_wait":        self.avg_wait_time,
            "max_wait":        self.max_wait_time,
            "train_count":     self.train_count,
            "next_train_in":   self.next_train_in,
            "train_interval":  self.train_interval,
            "last_event":      self.last_event,
        }

    def fel_table(self) -> List[dict]:
        """Return sorted FEL entries for display (up to 15)."""
        rows = []
        for ev in sorted(self._fel)[:15]:
            rows.append({
                "Event Time": f"{ev.time:.2f}",
                "Event Type": ev.event_type,
                "Passenger":  str(ev.passenger_id) if ev.passenger_id is not None else "—",
                "Window":     str(ev.server_id + 1) if ev.server_id is not None else "—",
            })
        return rows