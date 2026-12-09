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
from secScanner.enhance.euler.set.S01217_devtool import S01217_devtool  # Mock test setup.

class TestS01217_devtool(unittest.TestCase):

    @patch('secScanner.enhance.euler.set.S01217_devtool.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S01217_devtool.InsertSection')
    @patch('secScanner.enhance.euler.set.S01217_devtool.Display')
    @patch('secScanner.enhance.euler.set.S01217_devtool.logger')
    @patch('secScanner.enhance.euler.set.S01217_devtool.seconf.get')
    def test_config_disabled_skipping(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        # Mock test setup.
        mock_seconf_get.return_value = 'no'

        # Mock test setup.
        S01217_devtool()

        # Mock test setup.
        mock_seconf_get.assert_called_once_with('euler', 'set_devtool')
        mock_InsertSection.assert_called_once_with("Remove the development and compile tools in your Linux System...")
        mock_Display.assert_called_once_with("- Skip set remove the development and compile tools...", "SKIPPING")
        mock_getstatusoutput.assert_not_called()

    @patch('secScanner.enhance.euler.set.S01217_devtool.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S01217_devtool.InsertSection')
    @patch('secScanner.enhance.euler.set.S01217_devtool.Display')
    @patch('secScanner.enhance.euler.set.S01217_devtool.logger')
    @patch('secScanner.enhance.euler.set.S01217_devtool.seconf.get')
    def test_remove_all_success_finished(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_getstatusoutput.side_effect = [(0, 'installed')] * 13 + [(0, '')] * 13

        # Mock test setup.
        S01217_devtool()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Remove the development and compile tools in your Linux System...")
        self.assertEqual(mock_getstatusoutput.call_count, 26)
        devTools = ["gcc", "cpp", "mcpp", "flex", "cmake", "make", "rpm-build",
                    "binutils-extra", "elfutils-extra", "llvm", "rpcgen", "gcc-c++", "libtool"]
        for tool in devTools:
            mock_getstatusoutput.assert_any_call('rpm -q %s' % tool)
            mock_getstatusoutput.assert_any_call('rpm -e %s' % tool)
        mock_Display.assert_called_once_with("- Set remove the development and compile tools...", "FINISHED")
        mock_logger.warning.assert_not_called()

    @patch('secScanner.enhance.euler.set.S01217_devtool.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S01217_devtool.InsertSection')
    @patch('secScanner.enhance.euler.set.S01217_devtool.Display')
    @patch('secScanner.enhance.euler.set.S01217_devtool.logger')
    @patch('secScanner.enhance.euler.set.S01217_devtool.seconf.get')
    def test_no_tools_installed_skipping(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        """边界：未安装任何待移除工具，不应执行 rpm -e，应视为 SKIPPING"""
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_getstatusoutput.side_effect = [(1, 'not installed')] * 13

        # Mock test setup.
        S01217_devtool()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Remove the development and compile tools in your Linux System...")
        self.assertEqual(mock_getstatusoutput.call_count, 13)
        mock_logger.info.assert_called_once_with("No package for the development and compile tools")
        mock_Display.assert_called_once_with("- No package for the development and compile tools...", "SKIPPING")

    @patch('secScanner.enhance.euler.set.S01217_devtool.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S01217_devtool.InsertSection')
    @patch('secScanner.enhance.euler.set.S01217_devtool.Display')
    @patch('secScanner.enhance.euler.set.S01217_devtool.logger')
    @patch('secScanner.enhance.euler.set.S01217_devtool.seconf.get')
    def test_remove_failed(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_getstatusoutput.side_effect = [(0, 'gcc-9.3')] + [(1, 'not installed')] * 12 + [(1, 'rpm: failed')]

        # Mock test setup.
        S01217_devtool()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Remove the development and compile tools in your Linux System...")
        self.assertEqual(mock_getstatusoutput.call_count, 14)
        mock_logger.warning.assert_any_call("Failed to remove the gcc")
        mock_logger.warning.assert_any_call("Set remove the development and compile tools failed: ['gcc']")
        mock_Display.assert_called_once_with("- Set remove the development and compile tools...", "FAILED")

    @patch('secScanner.enhance.euler.set.S01217_devtool.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S01217_devtool.InsertSection')
    @patch('secScanner.enhance.euler.set.S01217_devtool.Display')
    @patch('secScanner.enhance.euler.set.S01217_devtool.logger')
    @patch('secScanner.enhance.euler.set.S01217_devtool.seconf.get')
    def test_remove_raised_exception_failed(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        """边界：rpm -e 抛出异常应被捕获并计入失败，结果为 FAILED"""
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_getstatusoutput.side_effect = [(0, 'gcc-9.3')] + [(1, 'not installed')] * 12 + [Exception('rpm error')]

        # Mock test setup.
        S01217_devtool()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Remove the development and compile tools in your Linux System...")
        mock_logger.warning.assert_any_call("Failed to remove the gcc")
        mock_Display.assert_called_once_with("- Set remove the development and compile tools...", "FAILED")

if __name__ == '__main__':
    unittest.main()
