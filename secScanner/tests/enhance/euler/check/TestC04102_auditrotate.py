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
from unittest.mock import patch, mock_open
import logging
import secScanner
from secScanner.lib.textInfo_euler import *
from secScanner.enhance.euler.check.C04102_auditrotate import C04102_auditrotate  # Mock test setup.

CONFIG_FILE = "/etc/audit/auditd.conf"
SECTION = "Check the audit log rotate config in /etc/audit/auditd.conf"

class TestC04102_auditrotate(unittest.TestCase):

    @patch('secScanner.enhance.euler.check.C04102_auditrotate.os.path.exists')
    @patch('secScanner.enhance.euler.check.C04102_auditrotate.InsertSection')
    @patch('secScanner.enhance.euler.check.C04102_auditrotate.Display')
    @patch('secScanner.enhance.euler.check.C04102_auditrotate.logger')
    @patch('builtins.open', new_callable=mock_open, read_data="max_log_file_action = ROTATE_NOW\nnum_logs = 1\n")
    def test_unsafe_rotate_config_warning(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_exists):
        """不合规：max_log_file_action 与 num_logs 均不安全，应两次 WARNING 并各写一次 RESULT_FILE"""
        # Mock test setup.
        mock_exists.return_value = True

        # Mock test setup.
        secScanner.enhance.euler.check.C04102_auditrotate.RESULT_FILE = "check_result.relt"

        # Mock test setup.
        C04102_auditrotate()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with(SECTION)
        mock_file.assert_any_call("check_result.relt", "a", encoding="utf-8")
        self.assertEqual(mock_file().write.call_count, 2)
        mock_file().write.assert_any_call("\nC04102\n")
        mock_logger.warning.assert_any_call("WRN_C04102_01: %s", WRN_C04102_01)
        mock_logger.warning.assert_any_call("SUG_C04102_01: %s", SUG_C04102_01)
        mock_logger.warning.assert_any_call("WRN_C04102_02: %s", WRN_C04102_02)
        mock_logger.warning.assert_any_call("SUG_C04102_02: %s", SUG_C04102_02)
        mock_Display.assert_any_call("- The max_log_file_action of audit log rotate is not safe...", "WARNING")
        mock_Display.assert_any_call("- The num_logs of audit log rotate is not safe...", "WARNING")

    @patch('secScanner.enhance.euler.check.C04102_auditrotate.os.path.exists')
    @patch('secScanner.enhance.euler.check.C04102_auditrotate.InsertSection')
    @patch('secScanner.enhance.euler.check.C04102_auditrotate.Display')
    @patch('secScanner.enhance.euler.check.C04102_auditrotate.logger')
    @patch('builtins.open', new_callable=mock_open, read_data="max_log_file_action = keep_logs\nnum_logs = 99\n")
    def test_safe_rotate_config_ok(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_exists):
        """合规：max_log_file_action 为 keep_logs（大小写不敏感）且 num_logs 合法，应 OK 且不写 RESULT_FILE"""
        # Mock test setup.
        mock_exists.return_value = True

        # Mock test setup.
        C04102_auditrotate()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with(SECTION)
        mock_file.assert_called_once_with(CONFIG_FILE, "r")
        mock_file().write.assert_not_called()
        mock_logger.info.assert_any_call("The max_log_file_action of audit log rotate is safe, checking OK")
        mock_logger.info.assert_any_call("The num_logs of audit log rotate is safe, checking OK")
        mock_Display.assert_any_call("- Check the max_log_file_action of audit log rotate...", "OK")
        mock_Display.assert_any_call("- Check the num_logs of audit log rotate...", "OK")

    @patch('secScanner.enhance.euler.check.C04102_auditrotate.os.path.exists')
    @patch('secScanner.enhance.euler.check.C04102_auditrotate.InsertSection')
    @patch('secScanner.enhance.euler.check.C04102_auditrotate.Display')
    @patch('secScanner.enhance.euler.check.C04102_auditrotate.logger')
    @patch('builtins.open', new_callable=mock_open,
           read_data="# auditd.conf\n\nmax_log_file_action = rotate\nnum_logs = 2\n")
    def test_num_logs_lower_bound_ok(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_exists):
        """边界：注释与空行被忽略，num_logs 取下界 2 应判为合规"""
        # Mock test setup.
        mock_exists.return_value = True

        # Mock test setup.
        C04102_auditrotate()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with(SECTION)
        mock_file.assert_called_once_with(CONFIG_FILE, "r")
        mock_file().write.assert_not_called()
        mock_Display.assert_any_call("- Check the max_log_file_action of audit log rotate...", "OK")
        mock_Display.assert_any_call("- Check the num_logs of audit log rotate...", "OK")

    @patch('secScanner.enhance.euler.check.C04102_auditrotate.os.path.exists')
    @patch('secScanner.enhance.euler.check.C04102_auditrotate.InsertSection')
    @patch('secScanner.enhance.euler.check.C04102_auditrotate.Display')
    @patch('secScanner.enhance.euler.check.C04102_auditrotate.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_config_file_not_found_skipping(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_exists):
        # Mock test setup.
        mock_exists.return_value = False

        # Mock test setup.
        secScanner.enhance.euler.check.C04102_auditrotate.RESULT_FILE = "check_result.relt"

        # Mock test setup.
        C04102_auditrotate()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with(SECTION)
        mock_file.assert_called_once_with("check_result.relt", "a", encoding="utf-8")
        mock_file().write.assert_called_once_with("\nC04102\n")
        mock_logger.warning.assert_any_call("WRN_C04102: %s %s", CONFIG_FILE, WRN_no_file)
        mock_logger.warning.assert_any_call("SUG_C04102: %s %s", CONFIG_FILE, SUG_no_file)
        mock_Display.assert_called_once_with(f"- {CONFIG_FILE} does not exist...", "SKIPPING")

if __name__ == '__main__':
    unittest.main()
