"""Option B — Temporal checker (read-only) conforming to dms_lab.student_extensions.protocol."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from dms_lab.report import Issue
from dms_lab.student_extensions.protocol import ExtensionContext

STATE_FIELDS = ("eye", "eye_left", "eye_right", "mouth", "head", "gaze")

# Event rules at 30 fps (inclusive thresholds)
EVENT_SPECS = (
    ("eyes_closed", "eye", "closed", "eyes_closed_event", 16),
    ("yawn", "mouth", "yawn", "yawn_event", 30),
    ("phone", "gaze", "phone", "phone_event", 30),
)


@dataclass
class _Run:
    value: str
    start_idx: int
    end_idx: int
    start_frame: int
    end_frame: int

    @property
    def length(self) -> int:
        return self.end_idx - self.start_idx + 1


def _build_runs(rows: list[dict], field: str) -> list[_Run]:
    if not rows:
        return []
    runs: list[_Run] = []
    cur_val = str(rows[0].get(field, "unknown"))
    s_idx = 0
    s_frame = int(rows[0]["source_frame"])
    for idx in range(1, len(rows)):
        val = str(rows[idx].get(field, "unknown"))
        frame = int(rows[idx]["source_frame"])
        prev_frame = int(rows[idx - 1]["source_frame"])
        if val != cur_val or frame != prev_frame + 1:
            runs.append(_Run(cur_val, s_idx, idx - 1, s_frame, prev_frame))
            cur_val = val
            s_idx = idx
            s_frame = frame
    runs.append(_Run(cur_val, s_idx, len(rows) - 1, s_frame, int(rows[-1]["source_frame"])))
    return runs


class TemporalChecker:
    name = "temporal_checker"
    rule_ids = (
        "X_TEMP_FLICKER",
        "X_TEMP_BROKEN_EVENT",
        "X_TEMP_BOUNDARY_ANOMALY",
        "X_TEMP_UNKNOWN_GAP",
    )

    def run(self, ctx: ExtensionContext) -> list[Issue]:
        issues: list[Issue] = []

        by_clip: dict[str, list[dict]] = defaultdict(list)
        for row in ctx.states:
            by_clip[str(row.get("clip_id", ""))].append(row)

        for clip_id, rows in sorted(by_clip.items()):
            rows.sort(key=lambda r: int(r["source_frame"]))
            driver_id = str(rows[0].get("driver_id", "")) if rows else ""

            # 1. Flicker (1-2 frame A -> B -> A jumps) & Unknown gaps (>= 3f unknown)
            for field in STATE_FIELDS:
                runs = _build_runs(rows, field)
                for i, run in enumerate(runs):
                    if (
                        run.length <= 2
                        and 0 < i < len(runs) - 1
                        and runs[i - 1].value == runs[i + 1].value
                        and runs[i - 1].length >= 2
                        and runs[i + 1].length >= 2
                        and run.end_frame - runs[i - 1].end_frame == run.length
                        and runs[i + 1].start_frame - run.end_frame == 1
                    ):
                        issues.append(
                            Issue(
                                rule_id="X_TEMP_FLICKER",
                                severity="review",
                                clip_id=clip_id,
                                source_frame_start=run.start_frame,
                                source_frame_end=run.end_frame,
                                face_uid=driver_id,
                                field=field,
                                observed=f"{runs[i - 1].value}->{run.value}({run.length}f)->{runs[i + 1].value}",
                                expected="stable state (min 3f or merged)",
                            )
                        )

                    if run.value == "unknown" and run.length >= 3:
                        issues.append(
                            Issue(
                                rule_id="X_TEMP_UNKNOWN_GAP",
                                severity="review",
                                clip_id=clip_id,
                                source_frame_start=run.start_frame,
                                source_frame_end=run.end_frame,
                                face_uid=driver_id,
                                field=field,
                                observed=f"unknown gap ({run.length}f)",
                                expected="resolved state or documented review_reason",
                            )
                        )

            # 2. Broken / unmerged events (short 1-3f interruption between identical event evidence runs)
            #    and 3. Boundary anomalies (15 vs 16f for eyes_closed, 29 vs 30f for yawn/phone, or flag mismatch)
            for ev_name, state_field, target_val, flag_field, min_frames in EVENT_SPECS:
                runs = _build_runs(rows, state_field)
                for i, run in enumerate(runs):
                    if run.value == target_val:
                        # Check boundary near threshold (min_frames - 1)
                        if run.length == min_frames - 1:
                            issues.append(
                                Issue(
                                    rule_id="X_TEMP_BOUNDARY_ANOMALY",
                                    severity="review",
                                    clip_id=clip_id,
                                    source_frame_start=run.start_frame,
                                    source_frame_end=run.end_frame,
                                    face_uid=driver_id,
                                    field=state_field,
                                    observed=f"{ev_name} run={run.length}f (1f below {min_frames}f)",
                                    expected=f"verify {min_frames}f threshold boundary",
                                )
                            )

                        # Check mismatch between run length and event flag attribute
                        flags = {str(rows[idx].get(flag_field, "unknown")) for idx in range(run.start_idx, run.end_idx + 1)}
                        if run.length >= min_frames and "true" not in flags:
                            issues.append(
                                Issue(
                                    rule_id="X_TEMP_BOUNDARY_ANOMALY",
                                    severity="error",
                                    clip_id=clip_id,
                                    source_frame_start=run.start_frame,
                                    source_frame_end=run.end_frame,
                                    face_uid=driver_id,
                                    field=flag_field,
                                    observed=f"len={run.length}f >= {min_frames}f but {flag_field}={sorted(flags)}",
                                    expected=f"{flag_field}=true",
                                )
                            )
                        elif run.length < min_frames and "true" in flags:
                            issues.append(
                                Issue(
                                    rule_id="X_TEMP_BOUNDARY_ANOMALY",
                                    severity="error",
                                    clip_id=clip_id,
                                    source_frame_start=run.start_frame,
                                    source_frame_end=run.end_frame,
                                    face_uid=driver_id,
                                    field=flag_field,
                                    observed=f"len={run.length}f < {min_frames}f but {flag_field}=true",
                                    expected=f"{flag_field}=false",
                                )
                            )

                    # Broken event: target_val -> short gap (1..3f) -> target_val
                    if (
                        run.value != target_val
                        and 1 <= run.length <= 3
                        and 0 < i < len(runs) - 1
                        and runs[i - 1].value == target_val
                        and runs[i + 1].value == target_val
                    ):
                        issues.append(
                            Issue(
                                rule_id="X_TEMP_BROKEN_EVENT",
                                severity="review",
                                clip_id=clip_id,
                                source_frame_start=runs[i - 1].start_frame,
                                source_frame_end=runs[i + 1].end_frame,
                                face_uid=driver_id,
                                field=state_field,
                                observed=f"{ev_name} split by {run.value}({run.length}f) at {run.start_frame}-{run.end_frame}",
                                expected=f"review if single {ev_name} event",
                            )
                        )

        return issues


EXTENSION = TemporalChecker()
