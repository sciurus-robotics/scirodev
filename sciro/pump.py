"""sciro.pump -- PUMP devices on the PeakHub, the PUMP counterpart of
``pybricks.pupdevices``: the generic :class:`PUMPDevice` plus one class per
device (currently the LP-FloorPro line sensor).

Stub for the frozen module of the same name. Every reading method returns the
value directly, or an awaitable under multitasking.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Iterable, Optional, Tuple, Union

if TYPE_CHECKING:
    from pybricks._common import MaybeAwaitable, MaybeAwaitableBool, MaybeAwaitableColor, MaybeAwaitableFloat

    from ._common import (
        MaybeAwaitableEuler,
        MaybeAwaitableInts,
        MaybeAwaitableIRCalib,
        MaybeAwaitableLine,
        MaybeAwaitablePD,
        MaybeAwaitablePixels,
        MaybeAwaitableRGB8,
        MaybeAwaitableCalibration,
        MaybeAwaitableStr,
        MaybeAwaitableBools,
        MaybeAwaitableRGBC,
    )

from .iodevices import PUMPDevice as PUMPDevice  # noqa: F401  (re-export)
from .iodevices import StreamInfo
from pybricks.parameters import Color

from pybricks.parameters import Port as _Port  # base type: sciro.parameters.Port is a subclass


class _Stream:
    dev: PUMPDevice
    id: int

    def subscribe(self, mode: int, rate: int = 0) -> MaybeAwaitable:
        """subscribe(mode, rate=0)  -- rate in Hz, 0 = every sample; see :meth:`PUMPDevice.subscribe`."""

    def state(self) -> Optional[bytes]:
        """state() -> bytes | None  -- the stream's current state prefix."""


class Line(_Stream):
    """IR array derived data (default: every sample, 400 Hz)."""

    def read(self) -> MaybeAwaitableLine:
        """read() -> Tuple

        Returns ``(cog_dark, cog_bright, brightness, darkness, mask, calibrating)``:
        center of gravity of the dark / bright pixels in sensor pitches from the
        middle sensor (-7 .. +7), overall brightness / darkness (0 .. 1), a
        15-bit bright-pixel mask (bit i = sensor i), and whether calibration is
        active.
        """

    def dark_centroid(self) -> MaybeAwaitableFloat:
        """dark_centroid() -> float  -- center of gravity of the dark pixels, in
        sensor pitches from the middle sensor (-7 .. +7)."""

    def bright_centroid(self) -> MaybeAwaitableFloat:
        """bright_centroid() -> float  -- center of gravity of the bright pixels (-7 .. +7)."""

    def brightness(self) -> MaybeAwaitableFloat:
        """brightness() -> float  -- overall brightness 0 .. 1."""

    def darkness(self) -> MaybeAwaitableFloat:
        """darkness() -> float  -- overall darkness 0 .. 1."""

    def line_sensors_binary(self) -> MaybeAwaitableBools:
        """line_sensors_binary() -> Tuple[bool, ...]  -- 15 flags, sensor 0 first,
        True where the sensor sees bright."""

    def calibrating(self) -> MaybeAwaitableBool:
        """calibrating() -> bool  -- True while the min-max calibration runs."""

    def calibrate(self, enable: bool = True) -> MaybeAwaitable:
        """calibrate(enable=True)  -- start/stop min-max calibration of the array."""


class PD(_Stream):
    """On-device P/PD line controller: ``u = Kp*e + Kd*de/dt`` from the dark (or
    bright) centroid at 400 Hz, with a first-order low-pass on the derivative.
    Off by default: :meth:`subscribe` to start it (PERIODIC, 100 Hz; rate 0 =
    every 2.5 ms sample)."""

    def read(self) -> MaybeAwaitablePD:
        """read() -> Tuple

        Returns ``(u, e, de, valid)``: the controller output in output units
        (for example turn rate in deg/s), the error in sensor pitches, the
        filtered error rate in pitches per second, and whether a line is seen.
        """

    def output(self) -> MaybeAwaitableFloat:
        """output() -> float  -- ``u`` in output units; 0.0 while no line is seen."""

    def gains(self) -> Tuple[float, float, int, int]:
        """gains() -> Tuple  -- ``(kp, kd, tf_ms, src)`` in effect on the device."""

    def set_gains(self, kp: float, kd: float = 0.0, tf_ms: int = 20, src: int = 0) -> MaybeAwaitable:
        """set_gains(kp, kd=0.0, tf_ms=20, src=0)

        Arguments:
            kp (float): Output units per pitch of error (0 .. 655.35).
            kd (float): Output units per pitch/s of error rate (0 .. 655.35).
            tf_ms (int): Derivative low-pass time constant in ms, 0 = unfiltered.
            src (int): 0 = dark centroid, 1 = bright centroid.

        Out-of-range values raise ``ValueError`` before anything is sent.
        Waits for the device to echo the new state; a gain change resets the
        derivative filter on the device.
        """


class IRRaw(_Stream):
    """15 raw 12-bit ADC readings. Off by default: use :meth:`oneshot` or subscribe."""

    def read(self) -> MaybeAwaitableInts:
        """read() -> Tuple[int, ...]  -- 15 values, 0 .. 4095, sensor 0 first."""

    def oneshot(self) -> MaybeAwaitableInts:
        """oneshot() -> Tuple[int, ...]  -- request one frame and return it."""


class IRCalib(_Stream):
    """Calibration table of the IR array. Off by default."""

    def read(self) -> MaybeAwaitableIRCalib:
        """read() -> Tuple

        Returns ``(min, max, min_visited_mask, max_visited_mask)`` with ``min`` and
        ``max`` tuples of 15 raw counts.
        """

    def oneshot(self) -> MaybeAwaitableIRCalib:
        """oneshot() -> Tuple  -- request the table once and return it."""


class Pixels(_Stream):
    """The sensor's own LED strip picture, rendered on the device at full scale:
    18 ``(r, g, b)`` triplets = IR channels 0..14, EXT1, EXT2, battery. Off by
    default. A PeakHub mirrors it on its 5x5 matrix with
    :meth:`sciro.hubs.LightMatrix.device`.
    """

    def read(self) -> MaybeAwaitablePixels:
        """read() -> Tuple[Tuple[int, int, int], ...]  -- 18 RGB triplets, 0 .. 255."""

    def oneshot(self) -> MaybeAwaitablePixels:
        """oneshot() -> Tuple  -- request one frame and return it."""


class ColorSensor(_Stream):
    """TCS3400 color sensor on an extension port of a PUMP device.

    ``ColorSensor(port, ext_port)`` opens it directly; :meth:`FloorPro.color_sensor`
    returns the same class. ``hsv()`` and ``color()`` follow
    ``pybricks.pupdevices.ColorSensor``.

    Every sample is tagged with the settings it was measured under, so a read
    after a settings change waits for the first sample taken with the new
    settings.
    """

    ext_port: int

    def __init__(self, port: Union[_Port, PUMPDevice], ext_port: int = 1):
        """ColorSensor(port, ext_port=ExtPort.EXT1)

        Arguments:
            port (Port): Hub port of the PUMP device carrying the sensor (or the
                opened ``PUMPDevice`` itself).
            ext_port (ExtPort): Extension port the sensor is plugged into.
                Raises ``OSError`` if there is no color sensor there.
        """

    def read(self) -> MaybeAwaitableRGBC:
        """read() -> Tuple[int, int, int, int, int]  -- raw (red, green, blue, clear, status) at device resolution."""

    def calibrated(self) -> MaybeAwaitableRGB8:
        """calibrated() -> Tuple[int, int, int]

        Red, green, blue 0 .. 255 as the device itself shows them: stretched
        over the calibrated range when a valid calibration applies, scaled to
        full scale otherwise.
        """

    def hsv(self) -> MaybeAwaitableColor:
        """hsv() -> Color

        Hue (0 .. 359), saturation (0 .. 100) and value (0 .. 100) of the
        surface, as a ``Color``: standard HSV of the calibrated color when a
        valid calibration applies, of the raw reading otherwise.
        """

    def calibration_status(self) -> MaybeAwaitableStr:
        """calibration_status() -> str

        ``"none"`` (nothing stored), ``"weak"`` (stored but not applicable:
        incomplete, or LED / gain / integration differ from the calibration
        profile), ``"ok"`` (applied), or ``"calibrating"``.
        """

    def calibrate(self, enable: bool = True) -> MaybeAwaitable:
        """calibrate(enable=True)

        Start or stop the range calibration on the device. While it runs, move
        the sensor over the darkest and brightest surfaces (or elements) it
        will see; stopping stores the table on the sensor, bound to the LED,
        gain and integration time in force. Changing those meanwhile aborts it.
        """

    def clear_calibration(self) -> MaybeAwaitable:
        """clear_calibration()  -- drop the stored calibration (back to full-scale color)."""

    def calibration(self) -> MaybeAwaitableCalibration:
        """calibration() -> Tuple

        The stored table: ``(min, max, (led, gain, atime), valid, applicable,
        visited_mask)`` with ``min``/``max`` tuples of four counts (red, green,
        blue, clear). Fetched from the device on demand.
        """

    def color(self) -> MaybeAwaitableColor:
        """color() -> Color

        The nearest of the detectable colors (default: red, yellow, green,
        blue, white, none), matched like ``pybricks.pupdevices.ColorSensor``.
        """

    def detectable_colors(self, colors: Optional[Iterable[Color]] = None) -> Optional[Tuple[Color, ...]]:
        """detectable_colors(colors)  -- set the colors color() chooses from; with no argument, get them."""

    def settings(self) -> Tuple[int, int, int]:
        """settings() -> Tuple[int, int, int]  -- (led_percent, gain_x, atime) in effect."""

    def set_light(self, percent: int) -> MaybeAwaitable:
        """set_light(percent)  -- illumination LED duty, 0 .. 100."""

    def set_gain(self, gain_x: int) -> MaybeAwaitable:
        """set_gain(gain_x)  -- analog gain: 1, 4, 16 or 64."""

    def set_integration(self, atime: int) -> MaybeAwaitable:
        """set_integration(atime)  -- TCS3400 ATIME register 0 .. 255: (256 - atime) * 2.78 ms."""


class Gyro(_Stream):
    """Gyro (BNO086) on an extension port of a PUMP device: roll, pitch, yaw in degrees.

    ``Gyro(port, ext_port)`` opens it directly; :meth:`FloorPro.gyro` returns the
    same class (``IMU`` is an alias). The heading offset lives on the hub:
    :meth:`reset_heading` makes the current yaw read as the given angle.
    """

    ext_port: int

    def __init__(self, port: Union[_Port, PUMPDevice], ext_port: int = 2):
        """Gyro(port, ext_port=ExtPort.EXT2)

        Arguments:
            port (Port): Hub port of the PUMP device carrying the gyro (or the
                opened ``PUMPDevice`` itself).
            ext_port (ExtPort): Extension port the gyro is plugged into. Raises
                ``OSError`` if there is no gyro there.
        """

    def read(self) -> MaybeAwaitableEuler:
        """read() -> Tuple  -- (roll, pitch, yaw, status), degrees; yaw includes the offset."""

    def heading(self) -> MaybeAwaitableFloat:
        """heading() -> float  -- yaw in degrees (-180 .. 180], with the offset applied."""

    def reset_heading(self, angle: float = 0) -> MaybeAwaitable:
        """reset_heading(angle=0)  -- make the current heading read as ``angle``."""


IMU = Gyro
"""Alias of :class:`Gyro`."""


class FloorPro:
    """LP-FloorPro connected to a PeakHub port, speaking PUMP."""

    dev: PUMPDevice
    """The underlying generic device."""
    serial: str
    """The device's 8-character short ID."""
    line: Line
    pd: PD
    """The on-device line controller stream; ``None`` with firmware that lacks it."""
    ir_raw: IRRaw
    ir_calib: IRCalib
    pixels: Pixels
    """The strip picture stream; ``None`` with firmware that lacks it."""

    def __init__(self, port: _Port):
        """FloorPro(port)

        Arguments:
            port (Port): Port the sensor is connected to. Raises ``OSError`` if
                no device is there or it is not a FloorPro.
        """

    def color_sensor(self, ext_port: int = 1) -> ColorSensor:
        """color_sensor(ext_port=1) -> ColorSensor

        The TCS3400 on extension port 1 or 2; raises ``OSError`` if none.
        """

    def gyro(self, ext_port: int = 2) -> Gyro:
        """gyro(ext_port=2) -> Gyro  -- the gyro on extension port 1 or 2; raises ``OSError`` if none."""

    def imu(self, ext_port: int = 2) -> Gyro:
        """imu(ext_port=2) -> Gyro  -- alias of :meth:`gyro`."""

    # Line conveniences at device level (the names of the LUMP driver class):

    def all_sensor_data(self) -> MaybeAwaitableLine:
        """all_sensor_data() -> Tuple  -- the same as ``line.read()``."""

    def dark_centroid(self) -> MaybeAwaitableFloat:
        """dark_centroid() -> float  -- see :meth:`Line.dark_centroid`."""

    def bright_centroid(self) -> MaybeAwaitableFloat:
        """bright_centroid() -> float  -- see :meth:`Line.bright_centroid`."""

    def brightness(self) -> MaybeAwaitableFloat:
        """brightness() -> float  -- overall brightness 0 .. 1."""

    def darkness(self) -> MaybeAwaitableFloat:
        """darkness() -> float  -- overall darkness 0 .. 1."""

    def line_sensors_binary(self) -> MaybeAwaitableBools:
        """line_sensors_binary() -> Tuple[bool, ...]  -- 15 flags, True = bright."""

    def line_sensors_analog(self) -> MaybeAwaitableInts:
        """line_sensors_analog() -> Tuple[int, ...]  -- 15 raw ADC counts
        (0 .. 4095), sensor 0 first; one ``ir_raw`` frame on demand."""

    def streams(self) -> Tuple[StreamInfo, ...]:
        """streams() -> Tuple  -- the enumerated streams ``(id, url, ext_port, state_len)``."""

    def _display_source(self) -> Tuple[PUMPDevice, int, Tuple[Optional[int], ...]]:
        """(device, stream id, matrix map) consumed by ``hub.display.device()``."""


class _FOCLimits(_Stream):
    """``FOCMotor.control``: motion limits, like Pybricks' ``Control.limits()``, and the loop gains."""

    def angle_pid(self, kp: Optional[float] = None, ki: Optional[float] = None, kd: Optional[float] = None) -> Union[Tuple[float, float, float], MaybeAwaitable]:
        """angle_pid(kp=None, ki=None, kd=None)

        Angle loop (rad -> rad/s): P in 1/s, I in 1/s², D. Without arguments:
        the gains in force; with arguments: set them for this program (the
        device defaults return when it ends). Resets the loop's integrator.
        """

    pid = angle_pid

    def velocity_pid(self, kp: Optional[float] = None, ki: Optional[float] = None, kd: Optional[float] = None) -> Union[Tuple[float, float, float], MaybeAwaitable]:
        """velocity_pid(kp=None, ki=None, kd=None)

        Velocity loop (rad/s -> q current in A): P in A per rad/s, I in A per
        rad, D in A per rad/s². Same rules as :meth:`angle_pid`.
        """

    def feedforward(self, inertia: Optional[float] = None, friction: Optional[float] = None) -> Union[Tuple[int, int], MaybeAwaitable]:
        """feedforward(inertia=None, friction=None)

        Feed-forward of the ``run()`` ramp. ``inertia``: total reflected
        inertia per wheel in g·cm² (robot mass share × wheel radius², plus
        wheel and rotor); while the ramp moves the drive adds q current =
        inertia × acceleration / Kt. ``friction``: current in mA along the
        ramped speed, faded in near 0. Without arguments: ``(inertia,
        friction)`` in force. 0 / 0 = off, also after every new connection;
        set it after connecting, like the gains. Needs FOC-Drive firmware with
        the feedforward stream (``OSError`` otherwise).
        """

    def limits(
        self, speed: Optional[float] = None, acceleration: Optional[float] = None, current: Optional[float] = None
    ) -> Union[Tuple[int, int, int], MaybeAwaitable]:
        """limits(speed=None, acceleration=None, current=None)

        Without arguments: ``(speed deg/s, acceleration deg/s², current mA)`` in
        force. With arguments: set the given ones. The maxima depend on the
        device's motor profile; out of range raises ``ValueError``.
        """


class FOCBus(_Stream):
    """FOC-Drive supply readings and the overvoltage cut-off."""

    def read(self) -> MaybeAwaitable:
        """read() -> Tuple  -- (pwr_mV, pump_3v3_mV, bus_voltage_max_mV, flags, ic_status, status1, status2)."""

    def voltage(self) -> MaybeAwaitableFloat:
        """voltage() -> int  -- motor supply (M1/PWR) in mV."""

    def set_max_voltage(self, millivolts: int) -> MaybeAwaitable:
        """set_max_voltage(millivolts)  -- above this the driver stays off (6000..18800)."""


class FOCMotor(_Stream):
    """FOC-Drive BLDC driver on a PeakHub port, used like ``pybricks.pupdevices.Motor``.

    Angles in degrees, speeds in deg/s, currents in mA. ``reset_angle()`` is a
    hub-side offset. Commands the device cannot carry out raise ``ValueError``.
    """

    dev: PUMPDevice
    serial: str
    control: _FOCLimits
    bus: FOCBus
    encoder: _Stream

    def __init__(self, port: _Port, positive_direction=None, kt: Optional[float] = None):
        """FOCMotor(port, positive_direction=Direction.CLOCKWISE, kt=None)

        Arguments:
            port (Port): Hub port the FOC-Drive is connected to.
            positive_direction (Direction): Direction for positive angles and speeds.
            kt (float): Motor torque constant in Nm/A; enables :meth:`load`.
        """

    def angle(self) -> MaybeAwaitableFloat:
        """angle() -> float  -- rotation angle in degrees."""

    def speed(self) -> MaybeAwaitableFloat:
        """speed() -> float  -- angular velocity in deg/s."""

    def current(self) -> MaybeAwaitableFloat:
        """current() -> int  -- q-axis current in mA."""

    def load(self) -> MaybeAwaitableFloat:
        """load() -> float  -- torque in mNm from the current and ``kt``."""

    def done(self) -> MaybeAwaitableBool:
        """done() -> bool  -- the command in force has reached its goal."""

    def stalled(self) -> MaybeAwaitableBool:
        """stalled() -> bool"""

    def sample(self) -> MaybeAwaitable:
        """sample() -> Tuple  -- (time_us, angle, speed, current mA, voltage mV, speed_setpoint, angle_setpoint), one coherent loop sample; time_us modulo 2^30."""

    def sample_time_us(self) -> MaybeAwaitableFloat:
        """sample_time_us() -> int  -- device time of the latest sample, microseconds modulo 2^30; see :meth:`elapsed_us`."""

    @staticmethod
    def elapsed_us(t1: int, t0: int) -> int:
        """elapsed_us(t1, t0) -> int  -- microseconds from t0 to t1 across the wrap; ``(t1 - t0) & 0x3FFFFFFF`` (``1 << 30`` is a long int on the hub)."""

    def setpoints(self) -> MaybeAwaitable:
        """setpoints() -> Tuple  -- (speed_setpoint deg/s, angle_setpoint deg) in force."""

    def set_rate(self, hz: int) -> MaybeAwaitable:
        """set_rate(hz)  -- motor stream frame rate for this program, 1..255 Hz; 0 or above 255 = every sample (500 Hz). The device default (200 Hz) returns when the program ends."""

    def aligned(self) -> MaybeAwaitableBool:
        """aligned() -> bool  -- the device has a valid encoder alignment."""

    def error(self) -> MaybeAwaitableBool:
        """error() -> bool  -- the device disabled the motor or alignment failed."""

    def align(self, wait: bool = True) -> MaybeAwaitable:
        """align(wait=True)  -- measure and store the encoder alignment (the motor moves a few seconds)."""

    def wait_done(self) -> MaybeAwaitable:
        """wait_done()  -- wait until the command in force is done; ``OSError`` on a device error."""

    def read(self) -> MaybeAwaitable:
        """read() -> Tuple  -- (angle, speed, current mA, voltage mV, flags, cmd, drv_status, done_flags)."""

    def reset_angle(self, angle: float = 0) -> MaybeAwaitable:
        """reset_angle(angle=0)  -- make the current angle read as ``angle``."""

    def stop(self) -> MaybeAwaitable:
        """stop()  -- coast."""

    def brake(self) -> MaybeAwaitable:
        """brake()"""

    def hold(self) -> MaybeAwaitable:
        """hold()  -- hold the current angle."""

    def dc(self, duty: float) -> MaybeAwaitable:
        """dc(duty)  -- duty cycle in percent, -100..100."""

    def run_current(self, milliamps: float) -> MaybeAwaitable:
        """run_current(milliamps)  -- torque control: hold this q current."""

    def run(self, speed: float) -> MaybeAwaitable:
        """run(speed)  -- run at ``speed`` deg/s."""

    def track_target(self, target_angle: float) -> MaybeAwaitable:
        """track_target(target_angle)  -- move toward the angle, no waiting."""

    def run_target(self, speed: float, target_angle: float, then=None, wait: bool = True) -> MaybeAwaitable:
        """run_target(speed, target_angle, then=Stop.HOLD, wait=True)"""

    def run_angle(self, speed: float, rotation_angle: float, then=None, wait: bool = True) -> MaybeAwaitable:
        """run_angle(speed, rotation_angle, then=Stop.HOLD, wait=True)"""
