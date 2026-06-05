import pytest

from task_manager_agent.tools import (
    calculate_duration,
    calculate_productivity_rate,
    estimate_completion_time,
)


def test_calculate_duration_for_same_day_times():
    result = calculate_duration("09:00", "17:00")

    assert "8 hours" in result
    assert "480 minutes" in result


def test_calculate_duration_handles_overnight_sessions():
    result = calculate_duration("22:30", "01:00")

    assert "2 hours 30 minutes" in result
    assert "150 minutes" in result


def test_estimate_completion_time_with_start_time():
    result = estimate_completion_time(3, 45, start_time="09:00")

    assert "2 hours 15 minutes" in result
    assert "expected finish time is 11:15" in result


def test_estimate_completion_time_rejects_invalid_task_count():
    with pytest.raises(ValueError):
        estimate_completion_time(0, 45)


def test_calculate_productivity_rate():
    result = calculate_productivity_rate(8, "09:00", "17:00")

    assert "1.00 tasks/hour" in result
    assert "60 minutes per task" in result
