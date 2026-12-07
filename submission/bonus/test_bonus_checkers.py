"""Pytest suite for Option A (Geometry) and Option B (Temporal) bonus checkers."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dms_lab.config import load_config
from dms_lab.student_extensions.protocol import Extension, ExtensionContext
from submission.bonus.geom_checker import EXTENSION as GEOM_EXT
from submission.bonus.temporal_checker import EXTENSION as TEMP_EXT


@pytest.fixture(scope="module")
def cfg():
    return load_config(ROOT / "config" / "lab.yaml")


def _make_face(clip_id: str, frame: int, face_uid: str, scale: float = 200.0) -> dict:
    return {
        "clip_id": clip_id,
        "source_frame": str(frame),
        "face_uid": face_uid,
        "x1": "100",
        "y1": "100",
        "x2": str(100.0 + scale),
        "y2": str(100.0 + scale),
    }


def _lm_rows(clip_id: str, frame: int, face_uid: str, skel: str, pts: dict[int, tuple[float, float]]) -> list[dict]:
    return [
        {
            "clip_id": clip_id,
            "source_frame": str(frame),
            "face_uid": face_uid,
            "role": "driver",
            "group_id": "1",
            "skeleton": skel,
            "point_id": str(pid),
            "x": f"{xy[0]:.3f}",
            "y": f"{xy[1]:.3f}",
            "visibility": "visible",
            "visibility_reason": "none",
        }
        for pid, xy in pts.items()
    ]


def _valid_eye_left(cx: float = 150.0, cy: float = 160.0, w: float = 40.0, h: float = 14.0) -> dict[int, tuple[float, float]]:
    # 14 outer(left), 15-17 upper, 18 inner(right), 19-21 lower (19 near 18, 21 near 14)
    return {
        14: (cx - w / 2, cy),
        15: (cx - w / 4, cy - h * 0.7),
        16: (cx, cy - h),
        17: (cx + w / 4, cy - h * 0.7),
        18: (cx + w / 2, cy),
        19: (cx + w / 4, cy + h * 0.7),
        20: (cx, cy + h),
        21: (cx - w / 4, cy + h * 0.7),
    }


def _valid_lips(cx: float = 200.0, cy: float = 240.0, scale: float = 1.0) -> tuple[dict[int, tuple[float, float]], dict[int, tuple[float, float]]]:
    outer = {
        30: (cx - 40 * scale, cy),
        31: (cx - 25 * scale, cy - 12 * scale),
        32: (cx - 10 * scale, cy - 15 * scale),
        33: (cx, cy - 12 * scale),
        34: (cx + 10 * scale, cy - 15 * scale),
        35: (cx + 25 * scale, cy - 12 * scale),
        36: (cx + 40 * scale, cy),
        37: (cx + 25 * scale, cy + 14 * scale),
        38: (cx + 10 * scale, cy + 18 * scale),
        39: (cx, cy + 20 * scale),
        40: (cx - 10 * scale, cy + 18 * scale),
        41: (cx - 25 * scale, cy + 14 * scale),
    }
    inner = {
        42: (cx - 30 * scale, cy),
        43: (cx - 15 * scale, cy - 6 * scale),
        44: (cx, cy - 6 * scale),
        45: (cx + 15 * scale, cy - 6 * scale),
        46: (cx + 30 * scale, cy),
        47: (cx + 15 * scale, cy + 8 * scale),
        48: (cx, cy + 9 * scale),
        49: (cx - 15 * scale, cy + 8 * scale),
    }
    return outer, inner


def _state_row(
    clip_id: str,
    frame: int,
    *,
    eye: str = "open",
    mouth: str = "closed",
    gaze: str = "road",
    head: str = "front",
    eyes_closed_event: str = "false",
    yawn_event: str = "false",
    phone_event: str = "false",
) -> dict:
    return {
        "clip_id": clip_id,
        "driver_id": "drv-g01",
        "task_frame": str(frame),
        "source_frame": str(frame),
        "eye_left": eye,
        "eye_right": eye,
        "eye": eye,
        "mouth": mouth,
        "head": head,
        "gaze": gaze,
        "eyes_closed_event": eyes_closed_event,
        "yawn_event": yawn_event,
        "phone_event": phone_event,
    }


def test_protocol_compliance():
    for ext in (GEOM_EXT, TEMP_EXT):
        assert isinstance(ext, Extension)
        assert ext.name
        assert ext.rule_ids
        assert all(r.startswith("X_") for r in ext.rule_ids)


def test_geom_valid_and_closed_edges(cfg):
    # Frame 0: valid open eye + open lips
    outer, inner = _valid_lips()
    lms = _lm_rows("g01-c1", 0, "g01-c1-drv", "mattrai", _valid_eye_left())
    lms += _lm_rows("g01-c1", 0, "g01-c1-drv", "moingoai", outer)
    lms += _lm_rows("g01-c1", 0, "g01-c1-drv", "moitrong", inner)
    faces = [_make_face("g01-c1", 0, "g01-c1-drv", scale=200.0)]

    # Frame 1: closed eye (touching/collinear upper & lower lids) + closed lips (touching boundary)
    closed_eye = {
        14: (130.0, 160.0),
        15: (140.0, 160.0),
        16: (150.0, 160.0),
        17: (160.0, 160.0),
        18: (170.0, 160.0),
        19: (160.0, 160.0),
        20: (150.0, 160.0),
        21: (140.0, 160.0),
    }
    closed_outer = {
        30: (160.0, 240.0), 31: (175.0, 236.0), 32: (190.0, 236.0), 33: (200.0, 236.0),
        34: (210.0, 236.0), 35: (225.0, 236.0), 36: (240.0, 240.0),
        37: (225.0, 244.0), 38: (210.0, 244.0), 39: (200.0, 244.0), 40: (190.0, 244.0), 41: (175.0, 244.0),
    }
    closed_inner = {
        42: (170.0, 240.0), 43: (185.0, 240.0), 44: (200.0, 240.0), 45: (215.0, 240.0),
        46: (230.0, 240.0), 47: (215.0, 240.0), 48: (200.0, 240.0), 49: (185.0, 240.0),
    }
    lms += _lm_rows("g01-c1", 1, "g01-c1-drv", "mattrai", closed_eye)
    lms += _lm_rows("g01-c1", 1, "g01-c1-drv", "moingoai", closed_outer)
    lms += _lm_rows("g01-c1", 1, "g01-c1-drv", "moitrong", closed_inner)
    faces.append(_make_face("g01-c1", 1, "g01-c1-drv", scale=200.0))

    ctx = ExtensionContext(Path("."), cfg, [], lms, faces, [])
    issues = GEOM_EXT.run(ctx)
    assert issues == []


def test_geom_seeded_errors_and_scale_normalization(cfg):
    # Frame 0: proper crossing + swapped IDs (swap 15 and 21 in mattrai)
    bad_eye = _valid_eye_left()
    bad_eye[15], bad_eye[21] = bad_eye[21], bad_eye[15]
    # Frame 1: swapped corners (14 and 18)
    swap_corners = _valid_eye_left()
    swap_corners[14], swap_corners[18] = swap_corners[18], swap_corners[14]
    # Frame 2: inner lip outside outer lip (scaled small face: scale=20px, offset=2px > 0.015*20=0.3px)
    outer_small, inner_small = _valid_lips(cx=110.0, cy=110.0, scale=0.1)
    inner_small[44] = (110.0, 102.0)  # clearly above outer upper lip (108.8)

    lms = _lm_rows("g01-c1", 0, "g01-c1-drv", "mattrai", bad_eye)
    lms += _lm_rows("g01-c1", 1, "g01-c1-drv", "mattrai", swap_corners)
    lms += _lm_rows("g01-c1", 2, "g01-c1-drv", "moingoai", outer_small)
    lms += _lm_rows("g01-c1", 2, "g01-c1-drv", "moitrong", inner_small)
    faces = [
        _make_face("g01-c1", 0, "g01-c1-drv", scale=200.0),
        _make_face("g01-c1", 1, "g01-c1-drv", scale=200.0),
        _make_face("g01-c1", 2, "g01-c1-drv", scale=20.0),
    ]

    ctx = ExtensionContext(Path("."), cfg, [], lms, faces, [])
    issues = GEOM_EXT.run(ctx)
    rules = {i.rule_id for i in issues}
    assert "X_GEOM_CROSSING" in rules
    assert "X_GEOM_SWAP" in rules
    assert "X_GEOM_LIP_OUTSIDE" in rules


def test_temporal_valid_boundary_16f_and_30f(cfg):
    states = []
    for f in range(60):
        is_ec = 5 <= f < 21  # exactly 16 frames
        is_yawn = 25 <= f < 55  # exactly 30 frames
        states.append(
            _state_row(
                "g01-c1",
                f,
                eye="closed" if is_ec else "open",
                eyes_closed_event="true" if is_ec else "false",
                mouth="yawn" if is_yawn else "closed",
                yawn_event="true" if is_yawn else "false",
            )
        )
    ctx = ExtensionContext(Path("."), cfg, states, [], [], [])
    assert TEMP_EXT.run(ctx) == []


def test_temporal_seeded_errors(cfg):
    states = []
    for f in range(60):
        states.append(_state_row("g01-c2", f))

    # 1. Flicker: 1-frame jump in eye at frame 4
    states[4]["eye"] = "closed"

    # 2. Boundary anomaly: 15-frame eyes_closed (10..24) with false flag
    for f in range(10, 25):
        states[f]["eye"] = "closed"

    # 3. Unknown gap: 4 frames of unknown in gaze (28..31)
    for f in range(28, 32):
        states[f]["gaze"] = "unknown"

    # 4. Broken event: yawn 35..44, brief other_open 45..46, yawn 47..56
    for f in range(35, 45):
        states[f]["mouth"] = "yawn"
    for f in range(45, 47):
        states[f]["mouth"] = "other_open"
    for f in range(47, 57):
        states[f]["mouth"] = "yawn"

    ctx = ExtensionContext(Path("."), cfg, states, [], [], [])
    issues = TEMP_EXT.run(ctx)
    rules = {i.rule_id for i in issues}
    assert "X_TEMP_FLICKER" in rules
    assert "X_TEMP_BOUNDARY_ANOMALY" in rules
    assert "X_TEMP_UNKNOWN_GAP" in rules
    assert "X_TEMP_BROKEN_EVENT" in rules


def test_synthetic_precision_recall_benchmark(cfg):
    # Geometry synthetic benchmark: 3 valid/edge cases + 3 seeded-error cases
    outer_ok, inner_ok = _valid_lips()
    bad_eye = _valid_eye_left()
    bad_eye[15], bad_eye[21] = bad_eye[21], bad_eye[15]
    outer_bad, inner_bad = _valid_lips()
    inner_bad[44] = (200.0, 210.0)

    geom_cases = [
        ("valid_open", _lm_rows("c1", 0, "f1", "mattrai", _valid_eye_left()), [_make_face("c1", 0, "f1")], False),
        ("edge_closed_eye", _lm_rows("c1", 1, "f1", "mattrai", {14: (130, 160), 15: (140, 160), 16: (150, 160), 17: (160, 160), 18: (170, 160), 19: (160, 160), 20: (150, 160), 21: (140, 160)}), [_make_face("c1", 1, "f1")], False),
        ("valid_lips", _lm_rows("c1", 2, "f1", "moingoai", outer_ok) + _lm_rows("c1", 2, "f1", "moitrong", inner_ok), [_make_face("c1", 2, "f1")], False),
        ("err_crossing", _lm_rows("c1", 3, "f1", "mattrai", bad_eye), [_make_face("c1", 3, "f1")], True),
        ("err_swap", _lm_rows("c1", 4, "f1", "mattrai", {**_valid_eye_left(), 14: (170, 160), 18: (130, 160)}), [_make_face("c1", 4, "f1")], True),
        ("err_lip_out", _lm_rows("c1", 5, "f1", "moingoai", outer_bad) + _lm_rows("c1", 5, "f1", "moitrong", inner_bad), [_make_face("c1", 5, "f1")], True),
    ]

    tp = fp = fn = 0
    for _, lms, faces, expected_flag in geom_cases:
        flagged = len(GEOM_EXT.run(ExtensionContext(Path("."), cfg, [], lms, faces, []))) > 0
        if flagged and expected_flag:
            tp += 1
        elif flagged and not expected_flag:
            fp += 1
        elif not flagged and expected_flag:
            fn += 1

    geom_prec = tp / (tp + fp)
    geom_rec = tp / (tp + fn)
    assert geom_prec == 1.0
    assert geom_rec == 1.0

    # Temporal synthetic benchmark: 2 valid/edge cases + 3 seeded-error cases
    valid_16 = [_state_row("t1", f, eye="closed" if 2 <= f < 18 else "open", eyes_closed_event="true" if 2 <= f < 18 else "false") for f in range(25)]
    valid_30 = [_state_row("t2", f, mouth="yawn" if 2 <= f < 32 else "closed", yawn_event="true" if 2 <= f < 32 else "false") for f in range(36)]
    err_flicker = [_state_row("t3", f, eye="closed" if f == 5 else "open") for f in range(12)]
    err_15f = [_state_row("t4", f, eye="closed" if 2 <= f < 17 else "open") for f in range(22)]
    err_unk = [_state_row("t5", f, gaze="unknown" if 4 <= f < 8 else "road") for f in range(12)]

    temp_cases = [
        (valid_16, False),
        (valid_30, False),
        (err_flicker, True),
        (err_15f, True),
        (err_unk, True),
    ]

    tp = fp = fn = 0
    for rows, expected_flag in temp_cases:
        flagged = len(TEMP_EXT.run(ExtensionContext(Path("."), cfg, rows, [], [], []))) > 0
        if flagged and expected_flag:
            tp += 1
        elif flagged and not expected_flag:
            fp += 1
        elif not flagged and expected_flag:
            fn += 1

    temp_prec = tp / (tp + fp)
    temp_rec = tp / (tp + fn)
    assert temp_prec == 1.0
    assert temp_rec == 1.0
