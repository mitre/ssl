"""HAProxy ends together with the server that has started it, when the server is told to stop and when its start fails.

A small program stands in for HAProxy. It notes its process id and goes on until it is told to end."""
import os
import signal
import subprocess
import sys
import time

import pytest

from app.objects.c_plugin import Plugin
from plugins.ssl import hook
from plugins.ssl.tests.core import CALDERA, PLUGIN, Core, copy_plugin

TOO_LONG = 60  # seconds, only for something that must never last so long
STAND_IN = '''#!{python}
import os, signal, sys, time
if {stubborn}:
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
with open({notes!r}, 'a') as notes:
    notes.write('%d\\n' % os.getpid())
time.sleep({lasts})
'''
# What the server does after it has turned the plugin on
ENDS = {
    'it is told to stop': 'os.kill(os.getpid(), signal.SIGTERM)',
    'a later step of the start fails': 'raise OSError("the port is in use")',
    'it gives up': 'sys.exit(1)',
    'it has nothing left to do': 'pass',
}
SERVER = '''
import asyncio, os, signal, sys, time
def stop(*args):
    raise KeyboardInterrupt
signal.signal(signal.SIGTERM, stop)
from plugins.ssl import hook
asyncio.run(hook.enable({{}}))
while not os.path.isfile({notes!r}):
    time.sleep(0.05)
{end}
'''


@pytest.fixture
def proxies(tmp_path, monkeypatch):
    """Puts the stand-in where the plugin finds HAProxy. -> A function that tells which of them have started."""
    notes = tmp_path / 'started'
    folder = tmp_path / 'programs'
    folder.mkdir()

    def write(stubborn=False):
        program = folder / 'haproxy'
        program.write_text(STAND_IN.format(python=sys.executable, stubborn=stubborn, notes=str(notes), lasts=2 * TOO_LONG))
        program.chmod(0o755)

    def started():
        return [int(line) for line in notes.read_text().splitlines()] if notes.is_file() else []

    write()
    started.write, started.notes, started.program = write, notes, folder / 'haproxy'
    monkeypatch.setenv('PATH', str(folder), prepend=os.pathsep)
    yield started
    for pid in filter(_runs, started()):
        os.kill(pid, signal.SIGKILL)


@pytest.fixture
def foreign_proxy(proxies):
    """A HAProxy that somebody else has started"""
    proxy = subprocess.Popen([proxies.program])
    _wait_for(lambda: proxies() == [proxy.pid])
    yield proxy
    proxy.kill()
    proxy.wait()


def _runs(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


def _wait_for(condition):
    end = time.monotonic() + TOO_LONG
    while not condition():
        assert time.monotonic() < end, 'this took too long'
        time.sleep(0.05)


@pytest.mark.parametrize('end', ENDS.values(), ids=ENDS)
def test_it_ends_with_the_server(proxies, end):
    program = SERVER.format(notes=str(proxies.notes), end=end)
    subprocess.run([sys.executable, '-c', program], cwd=CALDERA, timeout=TOO_LONG,
                   env=dict(os.environ, PYTHONPATH=str(CALDERA), PYTHONDONTWRITEBYTECODE='1'))
    assert len(proxies()) == 1
    assert not _runs(proxies()[0])


@pytest.mark.parametrize('stubborn', [False, True])
async def test_it_ends_when_the_plugin_stops_and_the_one_of_somebody_else_goes_on(
        aiohttp_client, monkeypatch, tmp_path, foreign_proxy, proxies, stubborn):
    proxies.write(stubborn=stubborn)
    if stubborn:
        monkeypatch.setattr(hook, 'STOP_TIMEOUT', 0.2)
    copy_plugin(tmp_path)
    core = await Core().start(aiohttp_client, monkeypatch, tmp_path)
    _wait_for(lambda: len(proxies()) == 2)
    plugin = Plugin(name=PLUGIN.name, enabled=True)
    await plugin.destroy(core.services)
    foreign, own = proxies()
    assert not _runs(own)
    assert foreign_proxy.poll() is None and foreign == foreign_proxy.pid
    await plugin.destroy(core.services)  # a second time does no harm


async def test_a_plugin_that_did_not_start_has_nothing_to_stop(monkeypatch):
    monkeypatch.setattr(hook, '_proxy', None)
    await hook.destroy({})
