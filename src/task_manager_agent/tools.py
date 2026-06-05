"""Task-management tools exposed to the LlamaIndex agent."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta
from typing import Annotated, Optional


_TIME_FORMATS = (
    "%H:%M",
    "%H:%M:%S",
    "%I:%M %p",
    "%I %p",
    "%Y-%m-%d %H:%M",
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%d %I:%M %p",
)


def _parse_datetime(value: str, reference_date: Optional[date] = None) -> datetime:
    cleaned = " ".join(value.strip().split())
    if not cleaned:
        raise ValueError("Time value cannot be empty.")

    for fmt in _TIME_FORMATS:
        try:
            parsed = datetime.strptime(cleaned, fmt)
        except ValueError:
            continue

        if parsed.year == 1900:
            base_date = reference_date or date.today()
            return datetime.combine(base_date, parsed.time())
        return parsed

    raise ValueError(
        "Unsupported time format. Try values such as '09:00', '5:30 PM', "
        "or '2026-06-05 09:00'."
    )


def _duration_minutes(start_time: str, end_time: str) -> float:
    start = _parse_datetime(start_time)
    end = _parse_datetime(end_time, reference_date=start.date())

    if end < start:
        end += timedelta(days=1)

    return (end - start).total_seconds() / 60


def _format_duration(total_minutes: float) -> str:
    rounded_minutes = int(round(total_minutes))
    hours, minutes = divmod(rounded_minutes, 60)
    parts: list[str] = []

    if hours:
        parts.append(f"{hours} hour{'s' if hours != 1 else ''}")
    if minutes or not parts:
        parts.append(f"{minutes} minute{'s' if minutes != 1 else ''}")

    return " ".join(parts)


def _format_number(value: float) -> str:
    if value.is_integer():
        return str(int(value))
    return f"{value:.2f}".rstrip("0").rstrip(".")


def calculate_duration(
    start_time: Annotated[str, "Start time, such as '09:00' or '2026-06-05 09:00'"],
    end_time: Annotated[str, "End time, such as '17:00' or '5:00 PM'"],
) -> str:
    """Calculate the duration between two task times."""

    minutes = _duration_minutes(start_time, end_time)
    return (
        f"Duration between {start_time} and {end_time}: "
        f"{_format_duration(minutes)} ({_format_number(minutes)} minutes)."
    )


def estimate_completion_time(
    number_of_tasks: Annotated[int, "How many tasks need to be completed"],
    minutes_per_task: Annotated[float, "Estimated minutes needed for each task"],
    start_time: Annotated[
        Optional[str],
        "Optional start time, such as '09:00' or '2026-06-05 09:00'",
    ] = None,
    break_minutes: Annotated[
        float,
        "Optional total break or buffer minutes to include in the estimate",
    ] = 0,
) -> str:
    """Estimate total completion time for a batch of tasks."""

    if number_of_tasks <= 0:
        raise ValueError("number_of_tasks must be greater than zero.")
    if minutes_per_task <= 0:
        raise ValueError("minutes_per_task must be greater than zero.")
    if break_minutes < 0:
        raise ValueError("break_minutes cannot be negative.")

    total_minutes = (number_of_tasks * minutes_per_task) + break_minutes
    task_word = "task" if number_of_tasks == 1 else "tasks"
    response = (
        f"{number_of_tasks} {task_word} at {_format_number(minutes_per_task)} "
        f"minutes each will take {_format_duration(total_minutes)} "
        f"({_format_number(total_minutes)} minutes total)."
    )

    if start_time:
        start = _parse_datetime(start_time)
        finish = start + timedelta(minutes=total_minutes)
        response += f" Starting at {start_time}, the expected finish time is {finish:%H:%M}."

    return response


def calculate_productivity_rate(
    tasks_completed: Annotated[int, "Number of completed tasks"],
    start_time: Annotated[str, "Start time for the work session"],
    end_time: Annotated[str, "End time for the work session"],
) -> str:
    """Calculate tasks per hour and average minutes per task."""

    if tasks_completed < 0:
        raise ValueError("tasks_completed cannot be negative.")

    minutes = _duration_minutes(start_time, end_time)
    if minutes <= 0:
        raise ValueError("Duration must be greater than zero minutes.")

    hours = minutes / 60
    tasks_per_hour = tasks_completed / hours

    if tasks_completed == 0:
        pace = "No tasks were completed during this session."
    else:
        minutes_per_task = minutes / tasks_completed
        pace = f"Average pace: {_format_number(minutes_per_task)} minutes per task."

    return (
        f"Productivity rate: {tasks_per_hour:.2f} tasks/hour over "
        f"{_format_duration(minutes)}. {pace}"
    )


def build_tools():
    """Create LlamaIndex FunctionTool wrappers for the task helper functions."""

    try:
        from llama_index.core.tools import FunctionTool
    except ImportError as exc:
        raise RuntimeError(
            "LlamaIndex is not installed. Run 'pip install -r requirements.txt' first."
        ) from exc

    return [
        FunctionTool.from_defaults(fn=calculate_duration),
        FunctionTool.from_defaults(fn=estimate_completion_time),
        FunctionTool.from_defaults(fn=calculate_productivity_rate),
    ]
