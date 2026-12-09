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
from secScanner.enhance.euler.set.S03403_atcronconfig import S03403_atcronconfig  # Mock test setup.

CRON_PATHS = ["/etc/crontab", "/etc/cron.hourly", "/etc/cron.daily",
              "/etc/cron.weekly", "/etc/cron.monthly", "/etc/cron.d"]
DENY_PATHS = ("/etc/cron.deny", "/etc/at.deny")
ALLOW_PATHS = ("/etc/cron.allow", "/etc/at.allow")

class TestS03403_atcronconfig(unittest.TestCase):

    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.os.remove')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.os.chmod')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.os.chown', create=True)
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.os.stat')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.os.path.exists')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.subprocess.run')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.InsertSection')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.Display')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.logger')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.seconf.get')
    @patch('builtins.open', new_callable=mock_open)
    def test_config_disabled_skipping(self, mock_file, mock_seconf_get, mock_logger, mock_Display,
                                      mock_InsertSection, mock_run, mock_getstatusoutput, mock_exists,
                                      mock_stat, mock_chown, mock_chmod, mock_remove):
        # Mock test setup.
        mock_seconf_get.return_value = 'no'

        # Mock test setup.
        S03403_atcronconfig()

        # Mock test setup.
        mock_seconf_get.assert_called_once_with('euler', 'set_atcronconfig')
        mock_InsertSection.assert_called_once_with("Set the at and cron config right...")
        mock_run.assert_not_called()
        mock_getstatusoutput.assert_not_called()
        mock_file.assert_not_called()
        mock_Display.assert_called_once_with("- Skip set the at and cron config due to config file...", "SKIPPING")

    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.os.remove')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.os.chmod')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.os.chown', create=True)
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.os.stat')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.os.path.exists')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.subprocess.run')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.InsertSection')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.Display')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.logger')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.seconf.get')
    @patch('builtins.open', new_callable=mock_open)
    def test_set_atcronconfig_finished(self, mock_file, mock_seconf_get, mock_logger, mock_Display,
                                       mock_InsertSection, mock_run, mock_getstatusoutput, mock_exists,
                                       mock_stat, mock_chown, mock_chmod, mock_remove):
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_run.return_value = Mock(stdout=b'disabled')
        mock_getstatusoutput.return_value = (0, '')
        mock_exists.side_effect = lambda path: path in CRON_PATHS or path in DENY_PATHS
        mock_stat.return_value = SimpleNamespace(st_uid=0, st_gid=0, st_mode=0o777)

        # Mock test setup.
        S03403_atcronconfig()

        # Mock test setup.
        mock_getstatusoutput.assert_called_once_with('systemctl --now enable crond')
        mock_chown.assert_any_call("/etc/crontab", 0, 0)
        mock_chmod.assert_any_call("/etc/crontab", 0o700)
        mock_remove.assert_any_call("/etc/cron.deny")
        mock_remove.assert_any_call("/etc/at.deny")
        mock_file.assert_any_call("/etc/cron.allow", "w")
        mock_file.assert_any_call("/etc/at.allow", "w")
        mock_chmod.assert_any_call("/etc/cron.allow", 0o600)
        mock_logger.info.assert_any_call("Set at and cron config finish")
        mock_Display.assert_any_call("- Enable the cron daemon...", "FINISHED")
        mock_Display.assert_any_call("- Set the at and cron config...", "FINISHED")

    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.os.remove')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.os.chmod')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.os.chown', create=True)
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.os.stat')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.os.path.exists')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.subprocess.run')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.InsertSection')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.Display')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.logger')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.seconf.get')
    @patch('builtins.open', new_callable=mock_open)
    def test_enable_cron_daemon_failed(self, mock_file, mock_seconf_get, mock_logger, mock_Display,
                                       mock_InsertSection, mock_run, mock_getstatusoutput, mock_exists,
                                       mock_stat, mock_chown, mock_chmod, mock_remove):
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_run.return_value = Mock(stdout=b'disabled')
        mock_getstatusoutput.return_value = (1, 'Failed to enable unit')
        mock_exists.side_effect = lambda path: path in CRON_PATHS or path in ALLOW_PATHS
        mock_stat.return_value = SimpleNamespace(st_uid=0, st_gid=0, st_mode=0o700)

        # Mock test setup.
        S03403_atcronconfig()

        # Mock test setup.
        mock_getstatusoutput.assert_called_once_with('systemctl --now enable crond')
        mock_logger.warning.assert_called_once_with("Enable the cron daemon failed")
        mock_Display.assert_any_call("- Enable the cron daemon...", "FAILED")
        mock_Display.assert_any_call("- Set the at and cron config...", "FINISHED")

    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.os.remove')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.os.chmod')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.os.chown', create=True)
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.os.stat')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.os.path.exists')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.subprocess.run')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.InsertSection')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.Display')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.logger')
    @patch('secScanner.enhance.euler.set.S03403_atcronconfig.seconf.get')
    @patch('builtins.open', new_callable=mock_open)
    def test_cron_daemon_already_enabled_boundary(self, mock_file, mock_seconf_get, mock_logger, mock_Display,
                                                  mock_InsertSection, mock_run, mock_getstatusoutput, mock_exists,
                                                  mock_stat, mock_chown, mock_chmod, mock_remove):
        """边界：crond 已启用，应跳过启用步骤，但其余配置仍需设置并以 FINISHED 结束"""
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_run.return_value = Mock(stdout=b'enabled')
        mock_exists.side_effect = lambda path: path in CRON_PATHS or path in ALLOW_PATHS
        mock_stat.return_value = SimpleNamespace(st_uid=0, st_gid=0, st_mode=0o700)

        # Mock test setup.
        S03403_atcronconfig()

        # Mock test setup.
        mock_getstatusoutput.assert_not_called()
        mock_remove.assert_not_called()
        mock_logger.info.assert_any_call("The cron daemon already enabled")
        mock_Display.assert_any_call("- The cron daemon has already been enabled...", "SKIPPING")
        mock_Display.assert_any_call("- Set the at and cron config...", "FINISHED")

if __name__ == '__main__':
    unittest.main()
