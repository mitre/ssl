import shutil
from unittest.mock import Mock

import pytest

from plugins.ssl import hook
from plugins.ssl.tests.core import Core, copy_plugin

PROXY = 'haproxy'
OWN_SETTINGS, SETTINGS = f'plugins/ssl/conf/{PROXY}.conf', f'plugins/ssl/templates/{PROXY}.conf'


@pytest.fixture
def started(monkeypatch):
    """The programs that the plugin starts. None of them runs."""
    monkeypatch.setattr(hook, 'Popen', Mock())
    return hook.Popen


@pytest.mark.parametrize('own', [False, True])
async def test_the_proxy_starts_with_the_settings_of_the_user_if_there_are_any(aiohttp_client, monkeypatch, tmp_path, started, own):
    copy_plugin(tmp_path)
    if own:
        shutil.copy(tmp_path / SETTINGS, tmp_path / OWN_SETTINGS)
    await Core().start(aiohttp_client, monkeypatch, tmp_path)
    started.assert_called_once_with([PROXY, '-q', '-f', OWN_SETTINGS if own else SETTINGS])
    assert (tmp_path / started.call_args[0][0][-1]).is_file()
