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
from unittest.mock import patch
import logging
from secScanner.enhance.euler.set.S01216_debugtool import S01216_debugtool  # Mock test setup.

class TestS01216_debugtool(unittest.TestCase):

    @patch('secScanner.enhance.euler.set.S01216_debugtool.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S01216_debugtool.InsertSection')
    @patch('secScanner.enhance.euler.set.S01216_debugtool.Display')
    @patch('secScanner.enhance.euler.set.S01216_debugtool.logger')
    @patch('secScanner.enhance.euler.set.S01216_debugtool.seconf.get')
    def test_config_disabled_skipping(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        # Mock test setup.
        mock_seconf_get.return_value = 'no'

        # Mock test setup.
        S01216_debugtool()

        # Mock test setup.
        mock_seconf_get.assert_called_once_with('euler', 'set_debugtool')
        mock_InsertSection.assert_called_once_with("Remove the debug tools in your Linux System...")
        mock_Display.assert_called_once_with("- Skip set remove the debug tools...", "SKIPPING")
        mock_getstatusoutput.assert_not_called()

    @patch('secScanner.enhance.euler.set.S01216_debugtool.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S01216_debugtool.InsertSection')
    @patch('secScanner.enhance.euler.set.S01216_debugtool.Display')
    @patch('secScanner.enhance.euler.set.S01216_debugtool.logger')
    @patch('secScanner.enhance.euler.set.S01216_debugtool.seconf.get')
    def test_remove_all_success_finished(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_getstatusoutput.side_effect = [(0, 'installed')] * 6 + [(0, '')] * 6

        # Mock test setup.
        S01216_debugtool()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Remove the debug tools in your Linux System...")
        self.assertEqual(mock_getstatusoutput.call_count, 12)
        for tool in ["strace", "gdb", "perf", "binutils-extra", "appict", "kmem_analyzer_tools"]:
            mock_getstatusoutput.assert_any_call('rpm -q %s' % tool)
            mock_getstatusoutput.assert_any_call('rpm -e %s' % tool)
        mock_Display.assert_called_once_with("- Set remove the debug tools...", "FINISHED")
        mock_logger.warning.assert_not_called()

    @patch('secScanner.enhance.euler.set.S01216_debugtool.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S01216_debugtool.InsertSection')
    @patch('secScanner.enhance.euler.set.S01216_debugtool.Display')
    @patch('secScanner.enhance.euler.set.S01216_debugtool.logger')
    @patch('secScanner.enhance.euler.set.S01216_debugtool.seconf.get')
    def test_no_tools_installed_skipping(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        """边界：未安装任何待移除工具，不应执行 rpm -e，应视为 SKIPPING"""
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_getstatusoutput.side_effect = [(1, 'not installed')] * 6

        # Mock test setup.
        S01216_debugtool()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Remove the debug tools in your Linux System...")
        self.assertEqual(mock_getstatusoutput.call_count, 6)
        mock_logger.info.assert_called_once_with("No package for the debug tools")
        mock_Display.assert_called_once_with("- No package for the debug tools...", "SKIPPING")

    @patch('secScanner.enhance.euler.set.S01216_debugtool.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S01216_debugtool.InsertSection')
    @patch('secScanner.enhance.euler.set.S01216_debugtool.Display')
    @patch('secScanner.enhance.euler.set.S01216_debugtool.logger')
    @patch('secScanner.enhance.euler.set.S01216_debugtool.seconf.get')
    def test_remove_failed(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_getstatusoutput.side_effect = [(0, 'strace-4.24')] + [(1, 'not installed')] * 5 + [(1, 'rpm: failed')]

        # Mock test setup.
        S01216_debugtool()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Remove the debug tools in your Linux System...")
        self.assertEqual(mock_getstatusoutput.call_count, 7)
        mock_logger.warning.assert_any_call("Failed to remove the strace")
        mock_logger.warning.assert_any_call("Set remove the debug tools failed: ['strace']")
        mock_Display.assert_called_once_with("- Set remove the debug tools...", "FAILED")

    @patch('secScanner.enhance.euler.set.S01216_debugtool.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S01216_debugtool.InsertSection')
    @patch('secScanner.enhance.euler.set.S01216_debugtool.Display')
    @patch('secScanner.enhance.euler.set.S01216_debugtool.logger')
    @patch('secScanner.enhance.euler.set.S01216_debugtool.seconf.get')
    def test_remove_partial_failed(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        """边界：两个工具已安装，第一个删除成功、第二个删除失败，应视为 FAILED"""
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_getstatusoutput.side_effect = [(0, 'strace-4.24'), (0, 'gdb-8.2')] + [(1, 'not installed')] * 4 + [(0, ''), (1, 'rpm: failed')]

        # Mock test setup.
        S01216_debugtool()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Remove the debug tools in your Linux System...")
        self.assertEqual(mock_getstatusoutput.call_count, 8)
        mock_logger.info.assert_any_call("Set remove the strace, checking ok")
        mock_logger.warning.assert_any_call("Failed to remove the gdb")
        mock_Display.assert_called_once_with("- Set remove the debug tools...", "FAILED")

if __name__ == '__main__':
    unittest.main()
