"""Stubs for ``sciro.robotics`` (PeakHub firmware) -- control helpers.
EXPERIMENTAL: the API may still change between releases.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Optional, Tuple, Union, overload

from pybricks.parameters import Stop

if TYPE_CHECKING:
    from pybricks._common import MaybeAwaitable, Motor
    from pybricks.parameters import Number

    from sciro.pump import FOCMotor
else:
    # Upstream defines these only for type checkers; runtime importers of the
    # stubs (the docs build) need values. Annotations are strings here
    # (from __future__ import annotations), so placeholders suffice.
    Number = Union[int, float]
    MaybeAwaitable = None

from pybricks import _common
from pybricks.robotics import DriveBase as _DriveBase
from pybricks.tools import StopWatch

from sciro.tools import Logger, RingBuffer


class Control(_common.Control):
    """A drivebase / motor controller, with its built-in logger exposed."""

    log: Logger


class DriveBase(_DriveBase):
    """``pybricks.robotics.DriveBase`` (the same class on the hub). The stub
    adds the ``log`` on ``heading_control`` / ``distance_control`` and the
    PeakHub extensions of :meth:`straight`. On two ``FOCMotor`` s the call
    returns a :class:`FOCBase` instead."""

    # On the hub DriveBase is a function that picks the class by motor type.
    @overload
    def __new__(cls, left_motor: FOCMotor, right_motor: FOCMotor, wheel_diameter: Number,  # type: ignore[misc]
                axle_track: Number, mass: Optional[Number] = None, friction=None) -> FOCBase: ...

    @overload
    def __new__(cls, left_motor: Motor, right_motor: Motor, wheel_diameter: Number,
                axle_track: Number) -> DriveBase: ...

    def __new__(cls, *args, **kwargs):  # type: ignore[misc]
        return super().__new__(cls)

    heading_control: Control  # type: ignore[assignment]
    """The robot turn angle and turn rate are controlled by a PID controller;
    this attribute changes its settings and, on the PeakHub, exposes its
    :class:`Logger` as ``log``. Same methods as a motor's ``control``, but the
    settings apply to every degree of rotation of the whole drive base (viewed
    from the top) instead of degrees turned by one motor."""
    distance_control: Control  # type: ignore[assignment]
    """The traveled distance and drive speed are controlled by a PID
    controller; this attribute changes its settings and, on the PeakHub,
    exposes its :class:`Logger` as ``log``. Same methods as a motor's
    ``control``, but the settings apply to every millimeter driven by the drive
    base instead of degrees turned by one motor."""

    def straight(  # type: ignore[override]
        self,
        distance: Number,
        then: Stop = Stop.HOLD,
        wait: bool = True,
        speed: Optional[Number] = None,
        heading: Optional[Number] = None,
        exit_speed: Number = 0,
    ) -> MaybeAwaitable:
        """straight(distance, then=Stop.HOLD, wait=True, speed=None, heading=None, exit_speed=0)

        Drives straight for ``distance`` mm, as in Pybricks, with three
        PeakHub extensions (keyword use recommended):

        ``speed``: drive speed in mm/s for this move only; ``None`` uses the
        ``straight_speed`` setting.

        ``heading``: absolute heading in degrees to hold during the move
        instead of the heading at its start (the gyro heading with
        ``use_gyro(True)``, else the wheel-based one since the last
        ``reset()``). Any value is accepted: the nearest whole-turn
        equivalent of the current heading is targeted, so ``heading=90``
        while the internal heading reads 450 corrects by 0 degrees, never by
        a full turn. ``None`` keeps the Pybricks behavior.

        ``exit_speed``: speed in mm/s the robot has when it reaches the
        target; it keeps driving at that speed until the next command, so the
        next ``straight()`` (or ``drive()``) blends in without a stop. Implies
        ``then=Stop.NONE``; any other explicit ``then`` raises ``ValueError``.
        Clamped to the move's drive speed. ``0`` (default) stops or holds as
        ``then`` says. ``then=Stop.NONE`` without ``exit_speed`` keeps the
        upstream meaning: continue at the drive speed.
        """

    def turn(  # type: ignore[override]
        self,
        angle: Number,
        then: Stop = Stop.HOLD,
        wait: bool = True,
        absolute: bool = False,
        turn_rate: Optional[Number] = None,
    ) -> MaybeAwaitable:
        """turn(angle, then=Stop.HOLD, wait=True, absolute=False, turn_rate=None)

        Turns in place, as in Pybricks, with one PeakHub extension:

        ``turn_rate``: turn rate in deg/s for this move only; ``None`` uses the
        ``turn_rate`` setting, which is left untouched either way.

        ``absolute=True`` turns *to* the given heading rather than *by* it,
        taking the nearest whole-turn equivalent, so the correction is always
        within +/-180 degrees (the same rule as ``straight(heading=)``).
        """

    def curve(
        self,
        radius: Number,
        angle: Number,
        then: Stop = Stop.HOLD,
        wait: bool = True,
        speed: Optional[Number] = None,
        exit_speed: Number = 0,
    ) -> MaybeAwaitable:
        """curve(radius, angle, then=Stop.HOLD, wait=True, speed=None, exit_speed=0)

        Drives an arc of ``angle`` degrees along a circle of ``radius`` mm.
        Upstream dropped this method in favor of :meth:`arc`, but the firmware
        still has it, so it is declared here to keep it usable without a type
        error. ``arc()`` takes the same extensions and is preferred in new code.

        ``speed``: drive speed in mm/s along the arc for this move only. The
        matching turn rate is derived from it, so the linear speed is what
        governs the duration; ``None`` uses the ``straight_speed`` and
        ``turn_rate`` settings.

        ``exit_speed``: speed in mm/s the robot has when it reaches the end of
        the arc. The *turn rate is brought to zero* at that point, so the robot
        leaves on the tangent and keeps driving straight at ``exit_speed``
        until the next command. This makes a curve-to-straight handover smooth;
        without it a continuing move keeps rotating at the arc's turn rate and
        the next command has to cancel that rotation. The price is that the
        last fraction of the path is slightly flatter than a true arc. Implies
        ``then=Stop.NONE``; any other explicit ``then`` raises ``ValueError``.
        """

    def arc(  # type: ignore[override]
        self,
        radius: Number,
        angle: Optional[Number] = None,
        distance: Optional[Number] = None,
        then: Stop = Stop.HOLD,
        wait: bool = True,
        speed: Optional[Number] = None,
        exit_speed: Number = 0,
    ) -> MaybeAwaitable:
        """arc(radius, angle=None, distance=None, then=Stop.HOLD, wait=True, speed=None, exit_speed=0)

        Drives an arc, as in Pybricks, with the same two PeakHub extensions as
        :meth:`curve`: ``speed`` in mm/s for this move only (the turn rate is
        derived from it), and ``exit_speed``, which ends the arc at that speed
        with the turn rate at zero so the robot exits on the tangent and keeps
        driving straight. ``exit_speed`` implies ``then=Stop.NONE``.
        """

    def heading_target(self, angle: Optional[Number] = None) -> Optional[float]:
        """heading_target(angle) / heading_target() -> float

        Steers a running :meth:`straight` (PeakHub): replaces the heading
        setpoint without touching the distance trajectory (position, speed,
        exit speed and end condition stay). Absolute heading in degrees,
        float, same frame and nearest-whole-turn rule as ``straight(heading=)``.
        The heading controller branches off its current reference on a new
        trajectory, so small steps (the usual < 1 degree per 10 ms) are smooth
        and large ones are limited by the ``turn_rate`` / ``turn_acceleration``
        settings. Without an argument returns the current heading target.

        Typical use, a line follower as a setpoint generator::

            db.straight(dist, speed=v, exit_speed=e, heading=course, wait=False)
            while not db.done():
                data = await floor.all_sensor_data()
                db.heading_target(course + K * data[0])
                await wait(10)

        Raises ``OSError`` when no ``straight()`` is running (``drive()``,
        ``turn()``, ``curve()``, ``arc()`` and an idle drivebase are not
        steerable).
        """


class Settle:
    """How precisely the robot must have arrived before a move that ends in a
    stop counts as done (``settle`` of straight/turn/arc/curve, default in
    :meth:`FOCBase.settings`).

    NONE: done when the reference stops; the drives hold, and the next move
    (which starts from the planned position) corrects what remains.
    NORMAL: within 2 mm / 0.6 deg, at most 0.5 s (default).
    PRECISE: within 1 mm / 0.3 deg, at most 1.5 s; for grabbing or placing.
    """
    NONE: int = 1
    NORMAL: int = 2
    PRECISE: int = 3


class FOCBase:
    """Drive base on two FOC-Drives (``sciro.pump.FOCMotor``), what
    ``DriveBase(left, right, wheel_diameter, axle_track)`` returns when both
    motors are FOCMotors (on LEGO motors it returns the Pybricks DriveBase).
    Planned and controlled on the hub every 5 ms; design in PeakHub's
    DriveBase-FOC.md, API in DriveBase-FOC-API.md. EXPERIMENTAL.

    Same calls as the extended Pybricks DriveBase, plus ``queue=True`` to chain
    segments without stopping (curvature transitions at the joints, exact end
    poses), :meth:`wait`, :meth:`steer` (heading correction from a program
    loop; the gyro holds the heading when it stops), :meth:`pose`,
    :meth:`log`, :meth:`end_segment`, :meth:`feedforward`. Units mm, deg,
    clockwise positive.
    """

    def __init__(self, left_motor, right_motor, wheel_diameter: Number, axle_track: Number,
                 mass: Optional[Number] = None, friction=None) -> None: ...

    def straight(self, distance: Number, then: Optional[Stop] = None, wait: bool = True,
                 speed: Optional[Number] = None, heading: Optional[Number] = None,
                 exit_speed: Number = 0, queue: bool = False,
                 settle: Optional[int] = None) -> Union[MaybeAwaitable, int]:
        """Drive ``distance`` mm (with wait=False or queue=True: returns the
        segment id for :meth:`done`); ``heading`` absolute heading to hold;
        ``exit_speed`` keeps that speed afterwards (implies Stop.NONE);
        ``queue`` appends behind the running segments (returns at once);
        ``settle`` (:class:`Settle`) how precisely it must end."""

    def turn(self, angle: Number, then: Optional[Stop] = None, wait: bool = True, absolute: bool = False,
             turn_rate: Optional[Number] = None, queue: bool = False,
             settle: Optional[int] = None) -> MaybeAwaitable:
        """Turn in place by (or with ``absolute`` to) ``angle`` deg."""

    def arc(self, radius: Number, angle: Optional[Number] = None, distance: Optional[Number] = None,
            then: Optional[Stop] = None, wait: bool = True, speed: Optional[Number] = None,
            exit_speed: Number = 0, queue: bool = False, settle: Optional[int] = None) -> MaybeAwaitable:
        """Circle to the right for a positive radius; angle or arc length."""

    def curve(self, radius: Number, angle: Number, then: Optional[Stop] = None, wait: bool = True,
              speed: Optional[Number] = None, exit_speed: Number = 0, queue: bool = False,
              settle: Optional[int] = None) -> MaybeAwaitable: ...

    def drive(self, speed: Number, turn_rate: Number) -> None:
        """Open-ended driving; with turn_rate 0 the gyro holds the heading."""

    def stop(self) -> None:
        """Brake to standstill at the acceleration setting, then coast."""

    def brake(self) -> None: ...

    def hold(self) -> None: ...

    def end_segment(self) -> None:
        """End the running segment now (an event in the program)."""

    def wait(self) -> MaybeAwaitable:
        """Until every segment is done and the robot has settled."""

    def done(self, segment: Optional[int] = None) -> bool:
        """Without argument: everything finished and settled (a cruise never
        is). With a segment id (what straight()/turn()/arc() return when not
        waiting): that segment has ended."""

    def stalled(self) -> bool: ...

    def steer(self, rate: Number) -> None:
        """Turn-rate correction (deg/s, clockwise) from a program loop."""

    def heading_target(self, angle: Optional[Number] = None) -> float: ...

    def use_gyro(self, use_gyro: bool) -> None: ...

    def fault(self) -> Optional[Tuple[str, str, int]]:
        """Why the drive base stopped by itself (after an OSError from a call):
        (reason, 'left' or 'right', detail), or None."""
        ...

    def track(self, on: Optional[bool] = None) -> bool:
        """Stage 2: the drives follow position setpoints (on by default; off by
        itself when a drive cannot take them). Returns whether they do."""
        ...

    def distance(self) -> float: ...

    def angle(self) -> float: ...

    def state(self) -> Tuple[float, float, float, float]: ...

    def pose(self) -> Tuple[float, float, float]:
        """(x, y, angle): x forward, y to the right of where reset() was."""

    def slip(self) -> float: ...

    def reset(self, distance: Number = 0, angle: Number = 0) -> None: ...

    def settings(self, straight_speed: Optional[Number] = None, straight_acceleration: Optional[Number] = None,
                 turn_rate: Optional[Number] = None, turn_acceleration: Optional[Number] = None,
                 lateral_acceleration: Optional[Number] = None, wheel_speed: Optional[Number] = None,
                 wheel_acceleration: Optional[Number] = None,
                 steer_timeout: Optional[Number] = None,
                 settle: Optional[int] = None) -> Optional[Tuple[float, float, float, float]]: ...

    def gains(self, kp_distance: Optional[float] = None, ki_distance: Optional[float] = None,
              kp_heading: Optional[float] = None, ki_heading: Optional[float] = None,
              lead: Optional[float] = None) -> Optional[Tuple[float, ...]]: ...

    def feedforward(self, mass: Optional[Number] = None, friction=None, inertia: Optional[Number] = None) -> None:
        """FOC-Drive feed-forward: inertia per wheel (g*cm^2, or from the
        robot mass in g) and friction current in mA (one value or (left, right))."""

    def log(self, seconds: float = 10, rate: int = 200) -> RingBuffer:
        """Log every control period into a RingBuffer (publish() it afterwards)."""

    def close(self) -> None: ...


class PIDController:
    """Discrete PID controller: ``output = kp*e + ki*integral(e) + kd*de/dt``.

    ``ki = kd = 0`` gives a plain P or PD controller. ``integral_limit`` clamps
    the I term (anti-windup), ``output_limit`` the total output; ``None`` means
    unlimited. A gap between updates longer than ``reset_after`` milliseconds
    restarts the controller (a new movement); ``None`` never. ``stopwatch``
    is the time source (default: an own ``StopWatch``); ``log`` a
    :class:`RingBuffer` with :attr:`LOG_FIELDS` (see :meth:`make_log`).
    """

    LOG_FIELDS: Tuple[Tuple[str, str], ...]
    """``t_ms, dt, error, p, i, d, output`` -- the row layout of the log."""

    kp: float
    ki: float
    kd: float
    integral_limit: Optional[float]
    output_limit: Optional[float]
    reset_after: Optional[int]
    stopwatch: StopWatch
    log: Optional[RingBuffer]
    name: str
    output: float
    """The last output."""
    integral: float

    def __init__(
        self,
        kp: float,
        ki: float = 0.0,
        kd: float = 0.0,
        integral_limit: Optional[float] = None,
        output_limit: Optional[float] = None,
        reset_after: Optional[int] = 100,
        stopwatch: Optional[StopWatch] = None,
        log: Optional[RingBuffer] = None,
        name: str = "PID",
    ) -> None: ...

    def make_log(self, seconds: float, rate: int = 100) -> RingBuffer:
        """Attach and return a RingBuffer for ``seconds`` of updates at ``rate`` Hz."""

    def reset(self) -> None:
        """Forget the integral, the last error and the last update time."""

    def update(self, error: float, derivative: Optional[float] = None, p_limit: Optional[float] = None) -> float:
        """One controller step; returns the output.

        ``error`` is setpoint minus measurement. ``derivative`` is d(error)/dt
        when measured (e.g. minus the gyro rate for a heading error); ``None``
        differentiates the error numerically. ``p_limit`` clamps the P term for
        this step only, e.g. a braking profile that leaves the D term free to
        damp.
        """
