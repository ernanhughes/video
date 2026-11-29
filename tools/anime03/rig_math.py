"""Pure-stdlib 3D math for ANIME-03 retargeting (no bpy, no numpy: testable).

Vectors are [x, y, z] lists. Quaternions are [w, x, y, z] (Blender order).
"""

from __future__ import annotations

import math


def vadd(a, b):
    return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]


def vsub(a, b):
    return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]


def vscale(a, s):
    return [a[0] * s, a[1] * s, a[2] * s]


def vdot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def vcross(a, b):
    return [a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0]]


def vnorm(a):
    return math.sqrt(vdot(a, a))


def vnormalize(a):
    n = vnorm(a)
    if n < 1e-12:
        raise ValueError("zero-length vector")
    return vscale(a, 1.0 / n)


def qmult(p, q):
    """Hamilton product p * q (apply q first, then p)."""
    pw, px, py, pz = p
    qw, qx, qy, qz = q
    return [pw * qw - px * qx - py * qy - pz * qz,
            pw * qx + px * qw + py * qz - pz * qy,
            pw * qy - px * qz + py * qw + pz * qx,
            pw * qz + px * qy - py * qx + pz * qw]


def qconj(q):
    return [q[0], -q[1], -q[2], -q[3]]


def qnorm(q):
    return math.sqrt(sum(c * c for c in q))


def qnormalize(q):
    n = qnorm(q)
    if n < 1e-12:
        raise ValueError("zero quaternion")
    return [c / n for c in q]


def rotation_difference(a, b):
    """Minimal unit quaternion taking unit vector a to unit vector b."""
    na = vnormalize(a)
    nb = vnormalize(b)
    d = vdot(na, nb)
    if d >= 1.0 - 1e-12:
        return [1.0, 0.0, 0.0, 0.0]
    if d <= -1.0 + 1e-12:
        # Antiparallel: pick any orthogonal axis.
        axis = vcross(na, [1.0, 0.0, 0.0])
        if vnorm(axis) < 1e-6:
            axis = vcross(na, [0.0, 1.0, 0.0])
        axis = vnormalize(axis)
        return [0.0, axis[0], axis[1], axis[2]]
    axis = vcross(na, nb)
    return qnormalize([1.0 + d, axis[0], axis[1], axis[2]])


def qapply(q, v):
    """Rotate vector v by unit quaternion q."""
    q = qnormalize(q)
    p = qmult(q, qmult([0.0, v[0], v[1], v[2]], qconj(q)))
    return p[1:]


def mat3_to_quat(m):
    """3x3 rotation matrix (row-major 9-list) -> unit quaternion [w,x,y,z]."""
    t = m[0] + m[4] + m[8]
    if t > 0:
        s = 0.5 / math.sqrt(t + 1.0)
        return [0.25 / s, (m[7] - m[5]) * s, (m[2] - m[6]) * s,
                (m[3] - m[1]) * s]
    if m[0] > m[4] and m[0] > m[8]:
        s = 2.0 * math.sqrt(1.0 + m[0] - m[4] - m[8])
        return [(m[7] - m[5]) / s, 0.25 * s, (m[1] + m[3]) / s,
                (m[2] + m[6]) / s]
    if m[4] > m[8]:
        s = 2.0 * math.sqrt(1.0 + m[4] - m[0] - m[8])
        return [(m[2] - m[6]) / s, (m[1] + m[3]) / s, 0.25 * s,
                (m[5] + m[7]) / s]
    s = 2.0 * math.sqrt(1.0 + m[8] - m[0] - m[4])
    return [(m[3] - m[1]) / s, (m[2] + m[6]) / s, (m[5] + m[7]) / s,
            0.25 * s]


def slerp(p, q, t):
    """Spherical linear interpolation between unit quaternions."""
    p, q = qnormalize(p), qnormalize(q)
    d = sum(a * b for a, b in zip(p, q))
    if d < 0.0:
        q = [-c for c in q]
        d = -d
    if d > 1.0 - 1e-9:
        return qnormalize([a + (b - a) * t for a, b in zip(p, q)])
    theta = math.acos(max(-1.0, min(1.0, d)))
    s = math.sin(theta)
    a = math.sin((1.0 - t) * theta) / s
    b = math.sin(t * theta) / s
    return [a * x + b * y for x, y in zip(p, q)]


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def bone_quat(rest_head, rest_tail, target_dir):
    """Pose-quaternion (Blender [w,x,y,z]) aiming a bone at target_dir.

    Blender bones point along local +Y. Final direction is
    R_rest @ q @ Y, so q = R_rest^-1 @ q_total @ R_rest with
    q_total taking rest dir r to target d.
    """
    r = vnormalize(vsub(rest_tail, rest_head))
    d = vnormalize(target_dir)
    r_rest = rotation_difference([0.0, 1.0, 0.0], r)
    q_total = rotation_difference(r, d)
    return qnormalize(qmult(qconj(r_rest), qmult(q_total, r_rest)))


def ema_smooth(vecs, alpha):
    """Exponential moving average over a vector sequence (renormalized)."""
    out = []
    acc = None
    for v in vecs:
        if acc is None:
            acc = list(v)
        else:
            acc = [alpha * v[i] + (1.0 - alpha) * acc[i] for i in range(3)]
        try:
            out.append(vnormalize(acc))
        except ValueError:
            out.append(list(v))
    return out


def angle_between(a, b):
    d = max(-1.0, min(1.0, vdot(vnormalize(a), vnormalize(b))))
    return math.degrees(math.acos(d))
