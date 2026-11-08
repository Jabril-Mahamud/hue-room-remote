import asyncio
import importlib.util
import os
import unittest
from unittest import mock

import HueBLE

MODULE_PATH = os.path.join(os.path.dirname(__file__), "..", "hue_ble_daemon.py")


def load_daemon():
    spec = importlib.util.spec_from_file_location("hue_ble_daemon_under_test", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


daemon = load_daemon()


class ReconnectTests(unittest.TestCase):
    def test_disables_huebles_background_reconnect(self):
        # A non-zero value brings back the orphaned reconnect tasks that fought
        # the live connection for the bulb.
        self.assertEqual(HueBLE.DEFAULT_MAX_RECONNECT_ATTEMPTS, 0)

    def test_reconnects_same_instance(self):
        bulb = daemon.Bulb("AA:BB:CC:DD:EE:FF")
        light = mock.Mock(connected=False, connect=mock.AsyncMock())
        bulb.light = light
        with mock.patch.object(bulb, "_connect_once") as connect_once:
            asyncio.run(bulb._ensure_connected())
        light.connect.assert_awaited_once()
        connect_once.assert_not_called()
        self.assertIs(bulb.light, light)

    def test_rebuilds_when_reconnect_fails(self):
        bulb = daemon.Bulb("AA:BB:CC:DD:EE:FF")
        light = mock.Mock(
            connected=False,
            connect=mock.AsyncMock(side_effect=HueBLE.ConnectionError("gone")),
            disconnect=mock.AsyncMock(),
        )
        bulb.light = light
        with mock.patch.object(bulb, "_connect_once", mock.AsyncMock()) as connect_once:
            asyncio.run(bulb._ensure_connected())
        light.disconnect.assert_awaited_once()
        connect_once.assert_awaited_once()


if __name__ == "__main__":
    unittest.main()
