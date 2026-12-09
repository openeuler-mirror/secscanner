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
from unittest.mock import patch, Mock
import logging
from secScanner.enhance.euler.set.S03514_syncookie import S03514_syncookie

class TestS03514_syncookie(unittest.TestCase):

    @patch('secScanner.enhance.euler.set.S03514_syncookie._persist_sysctl')
    @patch('secScanner.enhance.euler.set.S03514_syncookie.subprocess.run')
    @patch('secScanner.enhance.euler.set.S03514_syncookie.InsertSection')
    @patch('secScanner.enhance.euler.set.S03514_syncookie.Display')
    @patch('secScanner.enhance.euler.set.S03514_syncookie.logger')
    @patch('secScanner.enhance.euler.set.S03514_syncookie.seconf.get')
    def test_config_disabled_skipping(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_run, mock_persist):
        """配置为 no，应跳过设置"""
        mock_seconf_get.return_value = 'no'

        S03514_syncookie()

        mock_seconf_get.assert_called_once_with('euler', 'set_syncookie')
        mock_InsertSection.assert_called_once_with("Set the TCP SYN cookie protection enabled...")
        mock_run.assert_not_called()
        mock_persist.assert_not_called()
        mock_Display.assert_called_once_with("- Skip set net.ipv4.tcp_syncookies due to config file...", "SKIPPING")

    @patch('secScanner.enhance.euler.set.S03514_syncookie._persist_sysctl')
    @patch('secScanner.enhance.euler.set.S03514_syncookie.subprocess.run')
    @patch('secScanner.enhance.euler.set.S03514_syncookie.InsertSection')
    @patch('secScanner.enhance.euler.set.S03514_syncookie.Display')
    @patch('secScanner.enhance.euler.set.S03514_syncookie.logger')
    @patch('secScanner.enhance.euler.set.S03514_syncookie.seconf.get')
    def test_already_enabled_skipping(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_run, mock_persist):
        """边界：当前值已为 1，无需重复设置"""
        mock_seconf_get.return_value = 'yes'
        mock_run.return_value = Mock(stdout=b"net.ipv4.tcp_syncookies = 1")

        S03514_syncookie()

        mock_seconf_get.assert_called_once_with('euler', 'set_syncookie')
        mock_InsertSection.assert_called_once_with("Set the TCP SYN cookie protection enabled...")
        self.assertEqual(mock_run.call_count, 1)
        mock_run.assert_called_once_with(['sysctl', 'net.ipv4.tcp_syncookies'], capture_output=True)
        mock_persist.assert_not_called()
        mock_Display.assert_called_once_with("- net.ipv4.tcp_syncookies has already been set to 1...", "SKIPPING")

    @patch('secScanner.enhance.euler.set.S03514_syncookie._persist_sysctl')
    @patch('secScanner.enhance.euler.set.S03514_syncookie.subprocess.run')
    @patch('secScanner.enhance.euler.set.S03514_syncookie.InsertSection')
    @patch('secScanner.enhance.euler.set.S03514_syncookie.Display')
    @patch('secScanner.enhance.euler.set.S03514_syncookie.logger')
    @patch('secScanner.enhance.euler.set.S03514_syncookie.seconf.get')
    def test_set_success_finished(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_run, mock_persist):
        """设置成功，应刷新路由缓存、持久化配置并输出 FINISHED"""
        mock_seconf_get.return_value = 'yes'
        mock_run.side_effect = [Mock(stdout=b"net.ipv4.tcp_syncookies = 0"),
                               Mock(returncode=0),
                               Mock(returncode=0)]

        S03514_syncookie()

        mock_InsertSection.assert_called_once_with("Set the TCP SYN cookie protection enabled...")
        self.assertEqual(mock_run.call_count, 3)
        mock_run.assert_any_call(["sysctl", "-w", "net.ipv4.tcp_syncookies=1"], capture_output=True)
        mock_run.assert_any_call(["sysctl", "-w", "net.ipv4.route.flush=1"], capture_output=True)
        mock_persist.assert_called_once_with([("net.ipv4.tcp_syncookies", "net.ipv4.tcp_syncookies=1")])
        mock_logger.info.assert_any_call("Set %s finish", "net.ipv4.tcp_syncookies")
        mock_Display.assert_called_once_with("- Set net.ipv4.tcp_syncookies=1...", "FINISHED")

    @patch('secScanner.enhance.euler.set.S03514_syncookie._persist_sysctl')
    @patch('secScanner.enhance.euler.set.S03514_syncookie.subprocess.run')
    @patch('secScanner.enhance.euler.set.S03514_syncookie.InsertSection')
    @patch('secScanner.enhance.euler.set.S03514_syncookie.Display')
    @patch('secScanner.enhance.euler.set.S03514_syncookie.logger')
    @patch('secScanner.enhance.euler.set.S03514_syncookie.seconf.get')
    def test_set_failed(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_run, mock_persist):
        """sysctl -w 返回非 0，应输出 FAILED 且不持久化"""
        mock_seconf_get.return_value = 'yes'
        mock_run.side_effect = [Mock(stdout=b"net.ipv4.tcp_syncookies = 0"),
                               Mock(returncode=1)]

        S03514_syncookie()

        mock_InsertSection.assert_called_once_with("Set the TCP SYN cookie protection enabled...")
        self.assertEqual(mock_run.call_count, 2)
        mock_persist.assert_not_called()
        mock_logger.warning.assert_called_once_with("Set %s failed", "net.ipv4.tcp_syncookies")
        mock_Display.assert_called_once_with("- Set net.ipv4.tcp_syncookies=1...", "FAILED")

if __name__ == '__main__':
    unittest.main()
