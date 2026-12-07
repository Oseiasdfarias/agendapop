from __future__ import annotations

import argparse
import shutil
import sys
from datetime import datetime, timezone


def _print_upcoming() -> int:
    from . import paths
    from .config import Config
    from .sync import SyncService
    from .timeutil import local_tz

    svc = SyncService(Config.load(), paths.cache_dir() / "events.json")
    events = svc.sync(datetime.now(timezone.utc))
    if svc.last_error:
        print(f"falha ao sincronizar ({svc.last_error}); mostrando o cache", file=sys.stderr)
    for e in events:
        when = e.start.astimezone(local_tz()).strftime("%d/%m %H:%M")
        print(f"{when}  {e.title}  [{e.calendar}]" + (f"  {e.meeting_url}" if e.meeting_url else ""))
    if not events:
        print("nenhum evento nos próximos 7 dias")
    return 1 if svc.last_error and not events else 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="agendapop", description="Avisos da Google Agenda com botão para entrar na reunião.")
    p.add_argument("--debug", action="store_true", help="log detalhado")
    p.add_argument("command", nargs="?", default="run",
                   choices=["run", "settings", "sync", "install-autostart", "uninstall-autostart"])
    args = p.parse_args(argv)

    from .app import setup_logging

    setup_logging(args.debug)
    if args.command == "sync":
        return _print_upcoming()
    if args.command in ("install-autostart", "uninstall-autostart"):
        from . import autostart

        if args.command == "install-autostart":
            exe = shutil.which("agendapop") or f"{sys.executable} -m agendapop"
            autostart.install(exe)
            print("autostart instalado; o agendapop vai iniciar no próximo login")
        else:
            autostart.uninstall()
            print("autostart removido")
        return 0
    from .app import run

    return run(open_settings=args.command == "settings")


if __name__ == "__main__":
    raise SystemExit(main())
