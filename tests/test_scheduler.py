from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from agendapop.models import Event
from agendapop.scheduler import Scheduler

UTC = timezone.utc
T0 = datetime(2026, 12, 8, 17, 0, tzinfo=UTC)


def ev(**kw):
    base = dict(uid="e1", calendar="c", title="Daily", start=T0, end=T0 + timedelta(minutes=30), all_day=False)
    base.update(kw)
    return Event(**base)


@pytest.fixture
def sched(tmp_path):
    return Scheduler(tmp_path / "state.json", [10, 1, 0])


def m(n):
    return timedelta(minutes=n)


def test_nothing_before_first_offset(sched):
    assert sched.due([ev()], T0 - m(11)) == []


def test_first_offset(sched):
    (r,) = sched.due([ev()], T0 - m(10))
    assert r.offset_min == 10


def test_marked_not_repeated(sched):
    (r,) = sched.due([ev()], T0 - m(10))
    sched.mark_shown(r)
    assert sched.due([ev()], T0 - m(9)) == []


def test_next_offset(sched):
    sched.mark_shown(sched.due([ev()], T0 - m(10))[0])
    (r,) = sched.due([ev()], T0 - m(1))
    assert r.offset_min == 1


def test_resume_from_suspend_collapses(sched):
    assert sched.due([ev()], T0 - m(30)) == []
    rs = sched.due([ev()], T0 + m(2))
    assert len(rs) == 1 and rs[0].offset_min == 0


def test_ended_event_ignored(sched):
    assert sched.due([ev()], T0 + m(30)) == []


def test_declined_ignored(sched):
    assert sched.due([ev(declined=True)], T0) == []


def test_persisted_across_instances(tmp_path):
    s1 = Scheduler(tmp_path / "state.json", [10, 1, 0])
    s1.mark_shown(s1.due([ev()], T0 - m(10))[0])
    s2 = Scheduler(tmp_path / "state.json", [10, 1, 0])
    assert s2.due([ev()], T0 - m(5)) == []


def test_rescheduled_event_fires_again(sched):
    sched.mark_shown(sched.due([ev()], T0 - m(10))[0])
    moved = ev(start=T0 + m(60), end=T0 + m(90))
    (r,) = sched.due([moved], T0 + m(50))
    assert r.event.start == T0 + m(60)


def test_snooze(sched):
    r = sched.due([ev()], T0 - m(1))[0]
    sched.mark_shown(r)
    sched.snooze(r.event, 5, T0 - m(1))
    assert sched.due([ev()], T0 + m(3)) == []
    (r2,) = sched.due([ev()], T0 + m(4))
    assert r2.event.key == ev().key


def test_snooze_ignored_after_end(sched):
    sched.snooze(ev(), 5, T0 + m(28))
    assert sched.due([ev()], T0 + m(33)) == []


def test_all_day_ignored_by_default(sched):
    assert sched.due([ev(all_day=True, end=T0 + timedelta(days=1))], T0 + m(60)) == []


def test_all_day_optional_once(tmp_path):
    from agendapop.timeutil import local_tz
    s = Scheduler(tmp_path / "s.json", [10, 1, 0], notify_all_day=True)
    day = datetime(2026, 12, 8, tzinfo=local_tz())
    e = ev(all_day=True, start=day.astimezone(UTC), end=(day + timedelta(days=1)).astimezone(UTC))
    assert s.due([e], (day + timedelta(hours=8)).astimezone(UTC)) == []
    (r,) = s.due([e], (day + timedelta(hours=9)).astimezone(UTC))
    s.mark_shown(r)
    assert s.due([e], (day + timedelta(hours=12)).astimezone(UTC)) == []


def test_prune_removes_old(tmp_path):
    p = tmp_path / "state.json"
    s = Scheduler(p, [10, 1, 0])
    s.mark_shown(s.due([ev()], T0)[0])
    s.prune(T0 + timedelta(days=3))
    assert ev().key not in p.read_text()


def test_corrupt_state_file_starts_fresh(tmp_path):
    p = tmp_path / "state.json"
    p.write_text("{lixo")
    s = Scheduler(p, [10, 1, 0])
    assert len(s.due([ev()], T0)) == 1


def test_offsets_update(sched):
    sched.offsets_min = [5]
    assert sched.due([ev()], T0 - m(6)) == []
    assert sched.due([ev()], T0 - m(5))[0].offset_min == 5


def test_joined_event_gets_no_more_reminders(sched):
    r = sched.due([ev()], T0 - m(10))[0]
    sched.mark_shown(r)
    sched.mark_done(r.event)
    assert sched.due([ev()], T0 - m(1)) == []
    assert sched.due([ev()], T0) == []


def test_zero_length_event_still_gets_start_reminder(sched):
    e = ev(end=T0)
    sched.mark_shown(sched.due([e], T0 - m(1))[0])
    (r,) = sched.due([e], T0)
    assert r.offset_min == 0
