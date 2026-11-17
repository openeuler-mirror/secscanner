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
from types import SimpleNamespace
import secScanner
from secScanner.lib.textInfo_euler import *
from secScanner.enhance.euler.check.C03403_atcronconfig import C03403_atcronconfig  # Mock test setup.

CRON_PATHS = ["/etc/crontab", "/etc/cron.hourly", "/etc/cron.daily",
              "/etc/cron.weekly", "/etc/cron.monthly", "/etc/cron.d"]
DENY_PATHS = ("/etc/cron.deny", "/etc/at.deny")
ALLOW_PATHS = ("/etc/cron.allow", "/etc/at.allow")

class TestC03403_atcronconfig(unittest.TestCase):

    @patch('secScanner.enhance.euler.check.C03403_atcronconfig.os.stat')
    @patch('secScanner.enhance.euler.check.C03403_atcronconfig.os.path.exists')
    @patch('secScanner.enhance.euler.check.C03403_atcronconfig.subprocess.run')
    @patch('secScanner.enhance.euler.check.C03403_atcronconfig.InsertSection')
    @patch('secScanner.enhance.euler.check.C03403_atcronconfig.Display')
    @patch('secScanner.enhance.euler.check.C03403_atcronconfig.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_all_items_not_compliant_warning(self, mock_file, mock_logger, mock_Display,
                                             mock_InsertSection, mock_run, mock_exists, mock_stat):
        # Mock test setup.
        mock_run.return_value = Mock(stdout=b'disabled')
        mock_exists.side_effect = lambda path: path in CRON_PATHS or path in DENY_PATHS
        mock_stat.return_value = SimpleNamespace(st_uid=0, st_gid=0, st_mode=0o755)

        # Mock test setup.
        secScanner.enhance.euler.check.C03403_atcronconfig.RESULT_FILE = "check_result.relt"

        # Mock test setup.
        C03403_atcronconfig()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Check whether the at and cron config is right")
        mock_file.assert_called_with("check_result.relt", "a", encoding="utf-8")
        self.assertEqual(mock_file().write.call_count, 4)
        mock_logger.warning.assert_any_call("WRN_C03403_0%d: %s", 1, WRN_C03403_01)
        mock_logger.warning.assert_any_call("SUG_C03403_0%d: %s", 1, SUG_C03403_01)
        mock_logger.warning.assert_any_call("WRN_C03403_0%d: %s", 2, WRN_C03403_02)
        mock_logger.warning.assert_any_call("WRN_C03403_0%d: %s", 3, WRN_C03403_03)
        mock_logger.warning.assert_any_call("WRN_C03403_0%d: %s", 4, WRN_C03403_04)
        mock_Display.assert_any_call("- The cron daemon is not enabled...", "WARNING")
        mock_Display.assert_any_call("- Found unsafe owner or permission of crontab and cron dirs...", "WARNING")
        mock_Display.assert_any_call("- Found cron deny files...", "WARNING")
        mock_Display.assert_any_call("- The cron allow files do not exist or permission is not right...", "WARNING")

    @patch('secScanner.enhance.euler.check.C03403_atcronconfig.os.stat')
    @patch('secScanner.enhance.euler.check.C03403_atcronconfig.os.path.exists')
    @patch('secScanner.enhance.euler.check.C03403_atcronconfig.subprocess.run')
    @patch('secScanner.enhance.euler.check.C03403_atcronconfig.InsertSection')
    @patch('secScanner.enhance.euler.check.C03403_atcronconfig.Display')
    @patch('secScanner.enhance.euler.check.C03403_atcronconfig.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_all_items_compliant_ok(self, mock_file, mock_logger, mock_Display,
                                    mock_InsertSection, mock_run, mock_exists, mock_stat):
        # Mock test setup.
        mock_run.return_value = Mock(stdout=b'enabled')
        mock_exists.side_effect = lambda path: path in CRON_PATHS or path in ALLOW_PATHS

        def stat_side_effect(path):
            if path in ALLOW_PATHS:
                return SimpleNamespace(st_uid=0, st_gid=0, st_mode=0o600)
            return SimpleNamespace(st_uid=0, st_gid=0, st_mode=0o700)

        mock_stat.side_effect = stat_side_effect

        # Mock test setup.
        C03403_atcronconfig()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Check whether the at and cron config is right")
        mock_file.assert_not_called()
        mock_logger.info.assert_any_call("The cron daemon is enabled")
        mock_logger.info.assert_any_call("Owner and permission of crontab and cron dirs are right")
        mock_logger.info.assert_any_call("Cron deny files do not exist")
        mock_logger.info.assert_any_call("Cron allow files exist and permission are right")
        mock_Display.assert_any_call("- Check whether the cron daemon is enabled...", "OK")
        mock_Display.assert_any_call("- Check the owner and permission of crontab and cron dirs...", "OK")
        mock_Display.assert_any_call("- Check whether the cron deny files exist...", "OK")
        mock_Display.assert_any_call("- Check the cron allow files...", "OK")

    @patch('secScanner.enhance.euler.check.C03403_atcronconfig.os.stat')
    @patch('secScanner.enhance.euler.check.C03403_atcronconfig.os.path.exists')
    @patch('secScanner.enhance.euler.check.C03403_atcronconfig.subprocess.run')
    @patch('secScanner.enhance.euler.check.C03403_atcronconfig.InsertSection')
    @patch('secScanner.enhance.euler.check.C03403_atcronconfig.Display')
    @patch('secScanner.enhance.euler.check.C03403_atcronconfig.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_only_cron_daemon_disabled_boundary(self, mock_file, mock_logger, mock_Display,
                                                mock_InsertSection, mock_run, mock_exists, mock_stat):
        """边界：仅 cron 守护进程未启用，其余项均合规，只应记录一次告警"""
        # Mock test setup.
        mock_run.return_value = Mock(stdout=b'disabled')
        mock_exists.side_effect = lambda path: path in CRON_PATHS or path in ALLOW_PATHS

        def stat_side_effect(path):
            if path in ALLOW_PATHS:
                return SimpleNamespace(st_uid=0, st_gid=0, st_mode=0o600)
            return SimpleNamespace(st_uid=0, st_gid=0, st_mode=0o700)

        mock_stat.side_effect = stat_side_effect

        # Mock test setup.
        secScanner.enhance.euler.check.C03403_atcronconfig.RESULT_FILE = "check_result.relt"

        # Mock test setup.
        C03403_atcronconfig()

        # Mock test setup.
        mock_file().write.assert_called_once_with("\nC03403\n")
        mock_logger.warning.assert_any_call("WRN_C03403_0%d: %s", 1, WRN_C03403_01)
        mock_logger.warning.assert_any_call("SUG_C03403_0%d: %s", 1, SUG_C03403_01)
        self.assertEqual(mock_logger.warning.call_count, 2)
        mock_Display.assert_any_call("- The cron daemon is not enabled...", "WARNING")
        mock_Display.assert_any_call("- Check the owner and permission of crontab and cron dirs...", "OK")
        mock_Display.assert_any_call("- Check whether the cron deny files exist...", "OK")
        mock_Display.assert_any_call("- Check the cron allow files...", "OK")

if __name__ == '__main__':
    unittest.main()
