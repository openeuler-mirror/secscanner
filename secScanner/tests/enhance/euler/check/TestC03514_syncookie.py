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
from unittest.mock import patch, mock_open, Mock
import logging
import secScanner
from secScanner.lib.textInfo_euler import *
from secScanner.enhance.euler.check.C03514_syncookie import C03514_syncookie

class TestC03514_syncookie(unittest.TestCase):

    @patch('secScanner.enhance.euler.check.C03514_syncookie.subprocess.run')
    @patch('secScanner.enhance.euler.check.C03514_syncookie.InsertSection')
    @patch('secScanner.enhance.euler.check.C03514_syncookie.Display')
    @patch('secScanner.enhance.euler.check.C03514_syncookie.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_syncookie_disabled_warning(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_run):
        """不合规：tcp_syncookies 为 0，应告警并写入 RESULT_FILE"""
        mock_run.return_value = Mock(stdout=b"net.ipv4.tcp_syncookies = 0")

        secScanner.enhance.euler.check.C03514_syncookie.RESULT_FILE = "check_result.relt"

        C03514_syncookie()

        mock_InsertSection.assert_called_once_with("Check whether the TCP SYN cookie protection is enabled")
        mock_run.assert_called_once_with(['sysctl', 'net.ipv4.tcp_syncookies'], capture_output=True)
        mock_file.assert_called_once_with("check_result.relt", "a", encoding="utf-8")
        mock_file().write.assert_called_once_with("\nC03514\n")
        mock_logger.warning.assert_any_call("WRN_C03514: %s", WRN_C03514)
        mock_logger.warning.assert_any_call("SUG_C03514: %s", SUG_C03514)
        mock_Display.assert_called_once_with("- The TCP SYN cookie protection is disabled...", "WARNING")

    @patch('secScanner.enhance.euler.check.C03514_syncookie.subprocess.run')
    @patch('secScanner.enhance.euler.check.C03514_syncookie.InsertSection')
    @patch('secScanner.enhance.euler.check.C03514_syncookie.Display')
    @patch('secScanner.enhance.euler.check.C03514_syncookie.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_syncookie_enabled_ok(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_run):
        """合规：tcp_syncookies 为 1，不写 RESULT_FILE"""
        mock_run.return_value = Mock(stdout=b"net.ipv4.tcp_syncookies = 1")

        C03514_syncookie()

        mock_InsertSection.assert_called_once_with("Check whether the TCP SYN cookie protection is enabled")
        mock_file.assert_not_called()
        mock_logger.info.assert_called_once_with("The TCP SYN cookie protection is enabled")
        mock_Display.assert_called_once_with("- Check whether the TCP SYN cookie protection is enabled...", "OK")

    @patch('secScanner.enhance.euler.check.C03514_syncookie.subprocess.run')
    @patch('secScanner.enhance.euler.check.C03514_syncookie.InsertSection')
    @patch('secScanner.enhance.euler.check.C03514_syncookie.Display')
    @patch('secScanner.enhance.euler.check.C03514_syncookie.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_syncookie_trailing_whitespace_and_non_zero(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_run):
        """边界：输出带尾随空白且值为 2（末位非 1），应告警并写入 RESULT_FILE"""
        mock_run.return_value = Mock(stdout=b"net.ipv4.tcp_syncookies = 2\n")

        secScanner.enhance.euler.check.C03514_syncookie.RESULT_FILE = "check_result.relt"

        C03514_syncookie()

        mock_file.assert_called_once_with("check_result.relt", "a", encoding="utf-8")
        mock_file().write.assert_called_once_with("\nC03514\n")
        mock_Display.assert_called_once_with("- The TCP SYN cookie protection is disabled...", "WARNING")

if __name__ == '__main__':
    unittest.main()
