"""Option A — Geometry checker (read-only) conforming to dms_lab.student_extensions.protocol."""
from __future__ import annotations

import math
from collections import defaultdict
from typing import Iterable

from dms_lab.report import Issue
from dms_lab.student_extensions.protocol import ExtensionContext

CLOSED_CLUSTERS = ("mattrai", "matphai", "moingoai", "moitrong")

# Horizontal corner pairs (left_id, right_id) in image coordinates ("theo anh")
CORNER_PAIRS = {
    "mattrai": (14, 18),
    "matphai": (22, 26),
    "moingoai": (30, 36),
    "moitrong": (42, 46),
}

# Vertical eyelid/lip pairs (upper_ids, lower_ids) in image coordinates (y increases downward)
VERTICAL_GROUPS = {
    "mattrai": ([15, 16, 17], [19, 20, 21]),
    "matphai": ([23, 24, 25], [27, 28, 29]),
    "moingoai": ([31, 32, 33, 34, 35], [37, 38, 39, 40, 41]),
    "moitrong": ([43, 44, 45], [47, 48, 49]),
}


def _to_float(val: object) -> float | None:
    try:
        if val is None or val == "":
            return None
        f = float(val)
        return f if math.isfinite(f) else None
    except (TypeError, ValueError):
        return None


def _orient(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _proper_intersect(
    a: tuple[float, float],
    b: tuple[float, float],
    c: tuple[float, float],
    d: tuple[float, float],
    face_scale: float,
) -> bool:
    """Return True iff segments AB and CD properly cross in their interiors (never collinear/touching)."""
    # Bounding box quick reject
    if (
        max(a[0], b[0]) <= min(c[0], d[0])
        or max(c[0], d[0]) <= min(a[0], b[0])
        or max(a[1], b[1]) <= min(c[1], d[1])
        or max(c[1], d[1]) <= min(a[1], b[1])
    ):
        return False

    area_eps = 1e-6 * face_scale * face_scale
    o1 = _orient(a, b, c)
    o2 = _orient(a, b, d)
    o3 = _orient(c, d, a)
    o4 = _orient(c, d, b)

    if abs(o1) <= area_eps or abs(o2) <= area_eps or abs(o3) <= area_eps or abs(o4) <= area_eps:
        return False
    return (o1 * o2 < 0.0) and (o3 * o4 < 0.0)


def _point_to_segment_dist(
    p: tuple[float, float], a: tuple[float, float], b: tuple[float, float]
) -> float:
    vx, vy = b[0] - a[0], b[1] - a[1]
    wx, wy = p[0] - a[0], p[1] - a[1]
    c1 = vx * wx + vy * wy
    if c1 <= 0.0:
        return math.hypot(p[0] - a[0], p[1] - a[1])
    c2 = vx * vx + vy * vy
    if c2 <= c1:
        return math.hypot(p[0] - b[0], p[1] - b[1])
    t = c1 / c2
    proj_x = a[0] + t * vx
    proj_y = a[1] + t * vy
    return math.hypot(p[0] - proj_x, p[1] - proj_y)


def _point_in_polygon(p: tuple[float, float], poly: list[tuple[float, float]]) -> bool:
    """Standard ray-casting algorithm."""
    x, y = p
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            x_intersect = (x2 - x1) * (y - y1) / (y2 - y1) + x1
            if x < x_intersect:
                inside = not inside
    return inside


def _min_dist_to_polygon_edges(
    p: tuple[float, float], poly: list[tuple[float, float]]
) -> float:
    n = len(poly)
    return min(_point_to_segment_dist(p, poly[i], poly[(i + 1) % n]) for i in range(n))


def _compute_face_scale(
    pts_map: dict[int, tuple[float, float]],
    face_row: dict | None,
) -> float:
    if face_row:
        x1 = _to_float(face_row.get("x1"))
        y1 = _to_float(face_row.get("y1"))
        x2 = _to_float(face_row.get("x2"))
        y2 = _to_float(face_row.get("y2"))
        if None not in (x1, y1, x2, y2):
            scale = max(abs(x2 - x1), abs(y2 - y1))
            if scale > 1e-6:
                return scale
    if not pts_map:
        return 0.0
    xs = [p[0] for p in pts_map.values()]
    ys = [p[1] for p in pts_map.values()]
    return max(max(xs) - min(xs), max(ys) - min(ys))


class GeometryChecker:
    name = "geometry_checker"
    rule_ids = ("X_GEOM_CROSSING", "X_GEOM_SWAP", "X_GEOM_LIP_OUTSIDE")

    def run(self, ctx: ExtensionContext) -> list[Issue]:
        issues: list[Issue] = []

        # Index face boxes by (clip_id, source_frame, face_uid)
        face_index: dict[tuple[str, str, str], dict] = {}
        for fr in ctx.faces:
            key = (str(fr.get("clip_id", "")), str(fr.get("source_frame", "")), str(fr.get("face_uid", "")))
            face_index[key] = fr

        # Group landmarks by (clip_id, source_frame, face_uid)
        grouped: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
        for lm in ctx.landmarks:
            key = (str(lm.get("clip_id", "")), str(lm.get("source_frame", "")), str(lm.get("face_uid", "")))
            grouped[key].append(lm)

        skeletons = ctx.cfg.skeletons

        for (clip_id, src_frame, face_uid), rows in sorted(grouped.items()):
            pts_by_id: dict[int, tuple[float, float]] = {}
            pts_by_skel: dict[str, dict[int, tuple[float, float]]] = defaultdict(dict)

            for r in rows:
                if str(r.get("visibility", "")).lower() == "outside":
                    continue
                x = _to_float(r.get("x"))
                y = _to_float(r.get("y"))
                if x is None or y is None:
                    continue
                try:
                    pid = int(r["point_id"])
                except (KeyError, TypeError, ValueError):
                    continue
                skel = str(r.get("skeleton", ""))
                pts_by_id[pid] = (x, y)
                pts_by_skel[skel][pid] = (x, y)

            face_scale = _compute_face_scale(pts_by_id, face_index.get((clip_id, src_frame, face_uid)))
            if face_scale <= 1e-6:
                continue

            # 1. Closed cluster edge crossings & swapped IDs
            for cluster in CLOSED_CLUSTERS:
                if cluster not in skeletons:
                    continue
                skel_obj = skeletons[cluster]
                ordered_ids: Iterable[int] = skel_obj.ids if hasattr(skel_obj, "ids") else skel_obj["ids"]
                c_pts = pts_by_skel.get(cluster, {})
                poly_ids = [pid for pid in ordered_ids if pid in c_pts]
                n = len(poly_ids)

                if n >= 4:
                    poly = [c_pts[pid] for pid in poly_ids]
                    crossing_found = False
                    for i in range(n):
                        i_next = (i + 1) % n
                        for j in range(i + 2, n):
                            j_next = (j + 1) % n
                            if i == j_next:
                                continue  # adjacent wrap-around edge
                            if _proper_intersect(poly[i], poly[i_next], poly[j], poly[j_next], face_scale):
                                issues.append(
                                    Issue(
                                        rule_id="X_GEOM_CROSSING",
                                        severity="error",
                                        clip_id=clip_id,
                                        source_frame_start=src_frame,
                                        source_frame_end=src_frame,
                                        face_uid=face_uid,
                                        field=cluster,
                                        observed=f"edge({poly_ids[i]}-{poly_ids[i_next]}) x edge({poly_ids[j]}-{poly_ids[j_next]})",
                                        expected="non-intersecting closed cluster",
                                    )
                                )
                                crossing_found = True
                                break
                        if crossing_found:
                            break

                # Check horizontal corner swap (e.g. left corner to the right of right corner)
                l_id, r_id = CORNER_PAIRS[cluster]
                swap_tol = 0.02 * face_scale
                if l_id in c_pts and r_id in c_pts:
                    if c_pts[l_id][0] > c_pts[r_id][0] + swap_tol:
                        issues.append(
                            Issue(
                                rule_id="X_GEOM_SWAP",
                                severity="error",
                                clip_id=clip_id,
                                source_frame_start=src_frame,
                                source_frame_end=src_frame,
                                face_uid=face_uid,
                                field=cluster,
                                observed=f"p{l_id}.x={c_pts[l_id][0]:.1f} > p{r_id}.x={c_pts[r_id][0]:.1f}",
                                expected=f"p{l_id}.x <= p{r_id}.x",
                            )
                        )

                # Check vertical upper/lower eyelid or lip swap (normalized, ignores closed eye/lip)
                up_ids, lo_ids = VERTICAL_GROUPS[cluster]
                up_ys = [c_pts[pid][1] for pid in up_ids if pid in c_pts]
                lo_ys = [c_pts[pid][1] for pid in lo_ids if pid in c_pts]
                if up_ys and lo_ys:
                    mean_up = sum(up_ys) / len(up_ys)
                    mean_lo = sum(lo_ys) / len(lo_ys)
                    if mean_up > mean_lo + swap_tol:
                        issues.append(
                            Issue(
                                rule_id="X_GEOM_SWAP",
                                severity="error",
                                clip_id=clip_id,
                                source_frame_start=src_frame,
                                source_frame_end=src_frame,
                                face_uid=face_uid,
                                field=cluster,
                                observed=f"upper_y={mean_up:.1f} > lower_y={mean_lo:.1f}",
                                expected="upper_y <= lower_y",
                            )
                        )

            # 2. Inner lip (moitrong) outside outer lip (moingoai)
            if "moingoai" in skeletons and "moitrong" in skeletons:
                outer_skel = skeletons["moingoai"]
                outer_skel_ids = outer_skel.ids if hasattr(outer_skel, "ids") else outer_skel["ids"]
                outer_ids = [pid for pid in outer_skel_ids if pid in pts_by_skel.get("moingoai", {})]
                inner_pts = pts_by_skel.get("moitrong", {})
                if len(outer_ids) >= 4 and inner_pts:
                    outer_poly = [pts_by_skel["moingoai"][pid] for pid in outer_ids]
                    lip_tol = 0.015 * face_scale
                    for pid in sorted(inner_pts):
                        pt = inner_pts[pid]
                        if not _point_in_polygon(pt, outer_poly):
                            dist = _min_dist_to_polygon_edges(pt, outer_poly)
                            if dist > lip_tol:
                                issues.append(
                                    Issue(
                                        rule_id="X_GEOM_LIP_OUTSIDE",
                                        severity="error",
                                        clip_id=clip_id,
                                        source_frame_start=src_frame,
                                        source_frame_end=src_frame,
                                        face_uid=face_uid,
                                        point_id=pid,
                                        field="moitrong",
                                        observed=f"dist_outside={dist:.2f} (tol={lip_tol:.2f})",
                                        expected="inside or on moingoai boundary",
                                    )
                                )

        return issues


EXTENSION = GeometryChecker()
