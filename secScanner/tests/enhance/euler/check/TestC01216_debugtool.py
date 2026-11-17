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
from secScanner.enhance.euler.check.C01216_debugtool import C01216_debugtool  # Mock test setup.

class TestC01216_debugtool(unittest.TestCase):

    @patch('secScanner.enhance.euler.check.C01216_debugtool.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.check.C01216_debugtool.InsertSection')
    @patch('secScanner.enhance.euler.check.C01216_debugtool.Display')
    @patch('secScanner.enhance.euler.check.C01216_debugtool.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_all_debugtools_installed(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        # Mock test setup.
        mock_getstatusoutput.side_effect = [(0, 'strace-4.24')] * 6

        # Mock test setup.
        secScanner.enhance.euler.check.C01216_debugtool.RESULT_FILE = "check_result.relt"

        # Mock test setup.
        C01216_debugtool()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Check whether the debug tools are installed in your Linux System")
        debugTools = ["strace", "gdb", "perf", "binutils-extra", "appict", "kmem_analyzer_tools"]
        warnMessage = [WRN_C01216_01, WRN_C01216_02, WRN_C01216_03, WRN_C01216_04,
                       WRN_C01216_05, WRN_C01216_06]
        sugMessage = [SUG_C01216_01, SUG_C01216_02, SUG_C01216_03, SUG_C01216_04,
                      SUG_C01216_05, SUG_C01216_06]
        self.assertEqual(mock_getstatusoutput.call_count, 6)
        for i in range(len(debugTools)):
            tool = debugTools[i]
            mock_getstatusoutput.assert_any_call('rpm -q %s' % tool)
            mock_logger.warning.assert_any_call("WRN_C01216_%02d: %s", (i + 1), warnMessage[i])
            mock_logger.warning.assert_any_call("SUG_C01216_%02d: %s", (i + 1), sugMessage[i])
            mock_Display.assert_any_call("- Check the %s software is installed..." % tool, "WARNING")
        mock_file.assert_called_with("check_result.relt", "a", encoding="utf-8")
        self.assertEqual(mock_file().write.call_count, 6)
        mock_file().write.assert_called_with("\nC01216\n")

    @patch('secScanner.enhance.euler.check.C01216_debugtool.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.check.C01216_debugtool.InsertSection')
    @patch('secScanner.enhance.euler.check.C01216_debugtool.Display')
    @patch('secScanner.enhance.euler.check.C01216_debugtool.logger')
    def test_no_debugtools_installed(self, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        # Mock test setup.
        mock_getstatusoutput.side_effect = [(1, 'package %s is not installed')] * 6

        # Mock test setup.
        C01216_debugtool()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Check whether the debug tools are installed in your Linux System")
        debugTools = ["strace", "gdb", "perf", "binutils-extra", "appict", "kmem_analyzer_tools"]
        self.assertEqual(mock_getstatusoutput.call_count, 6)
        for tool in debugTools:
            mock_Display.assert_any_call("- Check the %s software is uninstall..." % tool, "OK")
        mock_logger.warning.assert_not_called()

    @patch('secScanner.enhance.euler.check.C01216_debugtool.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.check.C01216_debugtool.InsertSection')
    @patch('secScanner.enhance.euler.check.C01216_debugtool.Display')
    @patch('secScanner.enhance.euler.check.C01216_debugtool.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_only_first_debugtool_installed(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        """边界：仅第一个工具已安装，其余未安装，应只告警一次并只写入一次结果文件"""
        # Mock test setup.
        mock_getstatusoutput.side_effect = [(0, 'strace-4.24')] + [(1, 'not installed')] * 5

        # Mock test setup.
        secScanner.enhance.euler.check.C01216_debugtool.RESULT_FILE = "check_result.relt"

        # Mock test setup.
        C01216_debugtool()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Check whether the debug tools are installed in your Linux System")
        self.assertEqual(mock_getstatusoutput.call_count, 6)
        mock_Display.assert_any_call("- Check the strace software is installed...", "WARNING")
        mock_Display.assert_any_call("- Check the gdb software is uninstall...", "OK")
        mock_file.assert_called_with("check_result.relt", "a", encoding="utf-8")
        mock_file().write.assert_called_once_with("\nC01216\n")
        self.assertEqual(mock_logger.warning.call_count, 2)
        self.assertEqual(mock_logger.info.call_count, 5)

if __name__ == '__main__':
    unittest.main()
