# Copyright (c) Streamlit Inc. (2018-2022) Snowflake Inc. (2022-2026)
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from __future__ import annotations

import unittest
from unittest.mock import MagicMock, patch

from parameterized import parameterized

from streamlit.cli_util import open_browser


class CliUtilTest(unittest.TestCase):
    @parameterized.expand(
        [("Linux", False, True), ("Windows", True, False), ("Darwin", False, True)]
    )
    def test_open_browser(self, os_type, webbrowser_expect, popen_expect):
        """Test web browser opening scenarios."""
        from streamlit import env_util

        env_util.IS_WINDOWS = os_type == "Windows"
        env_util.IS_DARWIN = os_type == "Darwin"
        env_util.IS_LINUX_OR_BSD = os_type == "Linux"

        with patch("streamlit.config.get_option", return_value=None):
            with patch(
                "streamlit.env_util.is_executable_in_path", return_value=True
            ):
                with patch("webbrowser.open") as webbrowser_open:
                    with patch("subprocess.Popen") as subprocess_popen:
                        open_browser("http://some-url")
                        assert webbrowser_expect == webbrowser_open.called
                        assert popen_expect == subprocess_popen.called

    def test_open_browser_linux_no_xdg(self):
        """Test opening the browser on Linux with no xdg installed."""
        from streamlit import env_util

        env_util.IS_LINUX_OR_BSD = True

        with patch("streamlit.config.get_option", return_value=None):
            with patch(
                "streamlit.env_util.is_executable_in_path", return_value=False
            ):
                with patch("webbrowser.open") as webbrowser_open:
                    with patch("subprocess.Popen") as subprocess_popen:
                        open_browser("http://some-url")
                        assert webbrowser_open.called
                        assert not subprocess_popen.called

    def test_open_browser_preferred_darwin(self):
        """Test that preferred browser uses 'open -a' on macOS."""
        from streamlit import env_util

        env_util.IS_WINDOWS = False
        env_util.IS_DARWIN = True
        env_util.IS_LINUX_OR_BSD = False

        with patch("streamlit.config.get_option", return_value="Firefox"):
            with patch("subprocess.Popen") as subprocess_popen:
                open_browser("http://some-url")
                subprocess_popen.assert_called_once()
                cmd_line = subprocess_popen.call_args[0][0]
                assert cmd_line == ["open", "-a", "Firefox", "http://some-url"]

    def test_open_browser_preferred_linux(self):
        """Test that preferred browser is used as command on Linux."""
        from streamlit import env_util

        env_util.IS_WINDOWS = False
        env_util.IS_DARWIN = False
        env_util.IS_LINUX_OR_BSD = True

        with patch("streamlit.config.get_option", return_value="firefox"):
            with patch("subprocess.Popen") as subprocess_popen:
                open_browser("http://some-url")
                subprocess_popen.assert_called_once()
                cmd_line = subprocess_popen.call_args[0][0]
                assert cmd_line == ["firefox", "http://some-url"]

    def test_open_browser_preferred_windows(self):
        """Test that preferred browser uses webbrowser.get() on Windows."""
        from streamlit import env_util

        env_util.IS_WINDOWS = True
        env_util.IS_DARWIN = False
        env_util.IS_LINUX_OR_BSD = False

        mock_browser = MagicMock()
        with patch("streamlit.config.get_option", return_value="firefox"):
            with patch("webbrowser.get", return_value=mock_browser) as wb_get:
                open_browser("http://some-url")
                wb_get.assert_called_once_with("firefox")
                mock_browser.open.assert_called_once_with("http://some-url")

    def test_open_browser_preferred_none_uses_default(self):
        """Test that None preferred browser falls back to OS default."""
        from streamlit import env_util

        env_util.IS_WINDOWS = False
        env_util.IS_DARWIN = True
        env_util.IS_LINUX_OR_BSD = False

        with patch("streamlit.config.get_option", return_value=None):
            with patch("subprocess.Popen") as subprocess_popen:
                open_browser("http://some-url")
                subprocess_popen.assert_called_once()
                cmd_line = subprocess_popen.call_args[0][0]
                assert cmd_line == ["open", "http://some-url"]
