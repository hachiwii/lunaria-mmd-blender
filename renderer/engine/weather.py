"""A moving solar day across the sections of the track."""

from maths3d import *


def col(day, dusk, night, w):
    return tuple(w @ np.array([list(bytes.fromhex(s)) for s in (day, dusk, night)]) / 255.0)


TEMPO = 131.0
BEAT = 60 / TEMPO
IMPACT = 0.046
DELAY = 1 / 6


def phase(t):
    return (t - IMPACT) / BEAT


def weather(t, daylight=None):
    b = phase(t)
    if daylight is None:
        sunset = smooth(b, 109, 147)
        night = smooth(b, 231, 275)
        sunrise = smooth(b, 414, 461)
        dusk = (1 - night) * sunset + night * smooth(b, 384, 417) * (1 - sunrise)
        dark = night * (1 - smooth(b, 384, 417))
        w = np.array([1 - dusk - dark, dusk, dark])
    else:
        w = tuple(daylight)
        dark = w[2]
        dusk = w[1]

    def paint(*s):
        return col(*s, w)

    energy = 0.14 + 0.86 * int(
        any(i <= b < j for i, j in ((17, 65), (124, 185), (232, 301), (317, 358), (371, 457)))
    )
    pulse = energy * np.exp(-5.2 * (b % 1.0))
    flare = energy * np.exp(-1.86 * ((b - 1) % 4))
    moonx = 0.244 - 0.076 * np.sin(t * 0.039 - 0.7)
    moony = 0.126 + 0.017 * np.cos(t * 0.061)
    return dict(
        clock=float(t),
        beat=b,
        dusk=dusk,
        night=dark,
        pulse=pulse,
        swell=flare,
        sun=tuple(unit(np.array([-0.53, 0.51, -0.69]))),
        moonAt=tuple(unit(np.array([moonx, moony, -1.0]))),
        skyHigh=paint("1257bb", "3a308a", "050e39"),
        skyMid=paint("449fea", "b27bd2", "193c80"),
        skyLow=paint("a3e4f7", "ffe2bd", "a688c2"),
        fog=paint("96ccea", "f6b79f", "556ba9"),
        cloudLight=paint("fffdf5", "ffdcac", "8eabec"),
        cloudShade=paint("5b79b3", "824c88", "2b2862"),
        keyTint=paint("fff5de", "ffbd77", "92beff"),
        skyFill=paint("8487bc", "735885", "373460"),
        lampTint=paint("fffad5", "ffcf74", "ffbb60"),
        rimGlow=paint("ffedbc", "ffa954", "5681f0"),
        water=paint("215a85", "3f3470", "151d48"),
        shimmer=paint("5efffe", "ffa672", "53d8ff"),
    )


def lighting(env, cam):
    w = [1 - env["night"] - env["dusk"], env["dusk"], env["night"]]

    def paint(*s):
        return np.array(col(*s, w))

    # A broad cinema fill follows the face as the outline light moves.
    s = cam.view[:3, :3] @ np.array(env["sun"])
    key = unit(s * 0.46 + [-0.42, 0.64, 0.95])
    rim = unit(s * 0.67 + [0.65, 0.37, -0.53])
    return dict(
        keyL=tuple(key),
        rimL=tuple(rim),
        silkTint=tuple(paint("fffaff", "fff2f2", "e3e5ff")),
        ambient=tuple(paint("0a1021", "1b0918", "0b1530") * np.array([0.34, 0.23, 0.19])),
        rimC=tuple(paint("fff196", "ff9183", "54faff")),
        rimPower=0.156 + 0.165 * env["dusk"] + 0.204 * env["night"] + 0.034 * env["pulse"],
        castC=tuple(paint("27351f", "154549", "432c20")),
        glowLower=env["shimmer"],
        lineTone=tuple(paint("22173b", "361533", "1e103a")),
    )
