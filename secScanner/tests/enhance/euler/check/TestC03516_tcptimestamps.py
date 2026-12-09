# -*- coding: utf-8 -*-

'''
   Copyright (c) 2023. China Mobile(SuZhou)Software Technology Co.,Ltd. All rights reserved.
   secScanner is licensed under Mulan PSL v2.
   You can use this software according to the terms and conditions of the Mulan PSL v2.
   You may obtain a copy of Mulan PSL v2 at:
            http://license.coscl.org.cn/MulanPSL2
   THIS SOFTWARE IS PROVIDED ON AN "AS IS" BASIS, WITHOUT WARRANTIES OF ANY KIND,
   EITHER EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO NON-INFRINGEMENT,
   MERCHANTABILITY OR FIT FOR A PARTICULAR PURPOSE.
   See the Mulan PSL v2 for more details.
'''


import unittest
from unittest.mock import patch, mock_open, MagicMock
import logging
from secScanner.lib.textInfo_euler import *
from secScanner.enhance.euler.check.C03516_tcptimestamps import C03516_tcptimestamps

class TestC03516_tcptimestamps(unittest.TestCase):

    @patch('secScanner.enhance.euler.check.C03516_tcptimestamps.RESULT_FILE', 'check_result.relt')
    @patch('secScanner.enhance.euler.check.C03516_tcptimestamps.subprocess.run')
    @patch('secScanner.enhance.euler.check.C03516_tcptimestamps.InsertSection')
    @patch('secScanner.enhance.euler.check.C03516_tcptimestamps.Display')
    @patch('secScanner.enhance.euler.check.C03516_tcptimestamps.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_tcptimestamps_enabled_warning(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_run):
        # Mock test setup.
        mock_run.return_value = MagicMock(stdout=b"net.ipv4.tcp_timestamps = 1\n")

        # Mock test setup.
        C03516_tcptimestamps()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Check whether the tcp_timestamps is disabled")
        mock_run.assert_called_once_with(['sysctl', 'net.ipv4.tcp_timestamps'], capture_output=True)
        mock_file.assert_called_once_with("check_result.relt", "a", encoding="utf-8")
        mock_file().write.assert_called_once_with("\nC03516\n")
        mock_logger.warning.assert_any_call("WRN_C03516: %s", WRN_C03516)
        mock_logger.warning.assert_any_call("SUG_C03516: %s", SUG_C03516)
        mock_Display.assert_called_once_with("- The tcp_timestamps is enabled...", "WARNING")

    @patch('secScanner.enhance.euler.check.C03516_tcptimestamps.subprocess.run')
    @patch('secScanner.enhance.euler.check.C03516_tcptimestamps.InsertSection')
    @patch('secScanner.enhance.euler.check.C03516_tcptimestamps.Display')
    @patch('secScanner.enhance.euler.check.C03516_tcptimestamps.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_tcptimestamps_disabled_ok(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_run):
        # Mock test setup.
        mock_run.return_value = MagicMock(stdout=b"net.ipv4.tcp_timestamps = 0\n")

        # Mock test setup.
        C03516_tcptimestamps()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Check whether the tcp_timestamps is disabled")
        mock_file.assert_not_called()
        mock_logger.info.assert_called_once_with("The tcp_timestamps is disabled")
        mock_Display.assert_called_once_with("- Check whether the tcp_timestamps is disabled...", "OK")

    @patch('secScanner.enhance.euler.check.C03516_tcptimestamps.subprocess.run')
    @patch('secScanner.enhance.euler.check.C03516_tcptimestamps.InsertSection')
    @patch('secScanner.enhance.euler.check.C03516_tcptimestamps.Display')
    @patch('secScanner.enhance.euler.check.C03516_tcptimestamps.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_tcptimestamps_output_with_whitespace_ok(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_run):
        """边界：sysctl 输出前后带空白，strip 后末位为 0 应判为合规"""
        # Mock test setup.
        mock_run.return_value = MagicMock(stdout=b"  net.ipv4.tcp_timestamps = 0  \n\t")

        # Mock test setup.
        C03516_tcptimestamps()

        # Mock test setup.
        mock_file.assert_not_called()
        mock_Display.assert_called_once_with("- Check whether the tcp_timestamps is disabled...", "OK")

if __name__ == '__main__':
    unittest.main()
