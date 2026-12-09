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
from secScanner.enhance.euler.check.C01217_devtool import C01217_devtool  # Mock test setup.

class TestC01217_devtool(unittest.TestCase):

    @patch('secScanner.enhance.euler.check.C01217_devtool.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.check.C01217_devtool.InsertSection')
    @patch('secScanner.enhance.euler.check.C01217_devtool.Display')
    @patch('secScanner.enhance.euler.check.C01217_devtool.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_all_devtools_installed(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        # Mock test setup.
        mock_getstatusoutput.side_effect = [(0, 'installed')] * 13

        # Mock test setup.
        secScanner.enhance.euler.check.C01217_devtool.RESULT_FILE = "check_result.relt"

        # Mock test setup.
        C01217_devtool()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Check whether the development and compile tools are installed in your Linux System")
        devTools = ["gcc", "cpp", "mcpp", "flex", "cmake", "make", "rpm-build",
                    "binutils-extra", "elfutils-extra", "llvm", "rpcgen", "gcc-c++", "libtool"]
        warnMessage = [WRN_C01217_01, WRN_C01217_02, WRN_C01217_03, WRN_C01217_04,
                       WRN_C01217_05, WRN_C01217_06, WRN_C01217_07, WRN_C01217_08,
                       WRN_C01217_09, WRN_C01217_10, WRN_C01217_11, WRN_C01217_12,
                       WRN_C01217_13]
        sugMessage = [SUG_C01217_01, SUG_C01217_02, SUG_C01217_03, SUG_C01217_04,
                      SUG_C01217_05, SUG_C01217_06, SUG_C01217_07, SUG_C01217_08,
                      SUG_C01217_09, SUG_C01217_10, SUG_C01217_11, SUG_C01217_12,
                      SUG_C01217_13]
        self.assertEqual(mock_getstatusoutput.call_count, 13)
        for i in range(len(devTools)):
            tool = devTools[i]
            mock_getstatusoutput.assert_any_call('rpm -q %s' % tool)
            mock_logger.warning.assert_any_call("WRN_C01217_%02d: %s", (i + 1), warnMessage[i])
            mock_logger.warning.assert_any_call("SUG_C01217_%02d: %s", (i + 1), sugMessage[i])
            mock_Display.assert_any_call("- Check the %s software is installed..." % tool, "WARNING")
        mock_file.assert_called_with("check_result.relt", "a", encoding="utf-8")
        self.assertEqual(mock_file().write.call_count, 13)
        mock_file().write.assert_called_with("\nC01217\n")

    @patch('secScanner.enhance.euler.check.C01217_devtool.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.check.C01217_devtool.InsertSection')
    @patch('secScanner.enhance.euler.check.C01217_devtool.Display')
    @patch('secScanner.enhance.euler.check.C01217_devtool.logger')
    def test_no_devtools_installed(self, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        # Mock test setup.
        mock_getstatusoutput.side_effect = [(1, 'not installed')] * 13

        # Mock test setup.
        C01217_devtool()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Check whether the development and compile tools are installed in your Linux System")
        devTools = ["gcc", "cpp", "mcpp", "flex", "cmake", "make", "rpm-build",
                    "binutils-extra", "elfutils-extra", "llvm", "rpcgen", "gcc-c++", "libtool"]
        self.assertEqual(mock_getstatusoutput.call_count, 13)
        for tool in devTools:
            mock_Display.assert_any_call("- Check the %s software is uninstall..." % tool, "OK")
        mock_logger.warning.assert_not_called()

    @patch('secScanner.enhance.euler.check.C01217_devtool.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.check.C01217_devtool.InsertSection')
    @patch('secScanner.enhance.euler.check.C01217_devtool.Display')
    @patch('secScanner.enhance.euler.check.C01217_devtool.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_only_last_devtool_installed(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        """边界：仅最后一个工具已安装，应只告警一次并只写入一次结果文件"""
        # Mock test setup.
        mock_getstatusoutput.side_effect = [(1, 'not installed')] * 12 + [(0, 'libtool-2.4')]

        # Mock test setup.
        secScanner.enhance.euler.check.C01217_devtool.RESULT_FILE = "check_result.relt"

        # Mock test setup.
        C01217_devtool()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Check whether the development and compile tools are installed in your Linux System")
        self.assertEqual(mock_getstatusoutput.call_count, 13)
        mock_Display.assert_any_call("- Check the libtool software is installed...", "WARNING")
        mock_Display.assert_any_call("- Check the gcc software is uninstall...", "OK")
        mock_file.assert_called_with("check_result.relt", "a", encoding="utf-8")
        mock_file().write.assert_called_once_with("\nC01217\n")
        self.assertEqual(mock_logger.warning.call_count, 2)
        self.assertEqual(mock_logger.info.call_count, 12)

if __name__ == '__main__':
    unittest.main()
