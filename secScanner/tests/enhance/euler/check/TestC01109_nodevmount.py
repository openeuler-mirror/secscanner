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
from secScanner.enhance.euler.check.C01109_nodevmount import C01109_nodevmount  # Mock test setup.

class TestC01109_nodevmount(unittest.TestCase):

    @patch('secScanner.enhance.euler.check.C01109_nodevmount.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.check.C01109_nodevmount.InsertSection')
    @patch('secScanner.enhance.euler.check.C01109_nodevmount.Display')
    @patch('secScanner.enhance.euler.check.C01109_nodevmount.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_partitions_without_nodev(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        # Mock test setup.
        mock_getstatusoutput.return_value = (0, '/data\n\n/srv\n')

        # Mock test setup.
        secScanner.enhance.euler.check.C01109_nodevmount.RESULT_FILE = "check_result.relt"

        # Mock test setup.
        C01109_nodevmount()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Check whether the partitions are mounted with nodev option")
        mock_file.assert_called_with("check_result.relt", "a", encoding="utf-8")
        mock_file().write.assert_called_once_with("\nC01109\n")
        mock_logger.warning.assert_any_call("WRN_C01109: %s", WRN_C01109)
        mock_logger.warning.assert_any_call("SUG_C01109: %s", SUG_C01109)
        mock_Display.assert_any_call("- The partition /data is not mounted with nodev option...", "WARNING")
        mock_Display.assert_any_call("- The partition /srv is not mounted with nodev option...", "WARNING")

    @patch('secScanner.enhance.euler.check.C01109_nodevmount.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.check.C01109_nodevmount.InsertSection')
    @patch('secScanner.enhance.euler.check.C01109_nodevmount.Display')
    @patch('secScanner.enhance.euler.check.C01109_nodevmount.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_all_partitions_in_default_mounts(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        # Mock test setup.
        mock_getstatusoutput.return_value = (0, '/\n/dev\n/boot\n/home\n/dev/pts')

        # Mock test setup.
        C01109_nodevmount()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Check whether the partitions are mounted with nodev option")
        mock_file.assert_not_called()
        mock_logger.info.assert_any_call("All the partitions which need nodev are mounted with nodev option, checking ok")
        mock_Display.assert_called_once_with("- Check whether the partitions are mounted with nodev option...", "OK")

    @patch('secScanner.enhance.euler.check.C01109_nodevmount.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.check.C01109_nodevmount.InsertSection')
    @patch('secScanner.enhance.euler.check.C01109_nodevmount.Display')
    @patch('secScanner.enhance.euler.check.C01109_nodevmount.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_trailing_slash_normalized(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        """边界：挂载点带结尾斜杠需归一化，'/' 本身不能变成空串"""
        # Mock test setup.
        mock_getstatusoutput.return_value = (0, '/\n/data/\n')

        # Mock test setup.
        secScanner.enhance.euler.check.C01109_nodevmount.RESULT_FILE = "check_result.relt"

        # Mock test setup.
        C01109_nodevmount()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Check whether the partitions are mounted with nodev option")
        mock_file.assert_called_with("check_result.relt", "a", encoding="utf-8")
        mock_Display.assert_called_once_with("- The partition /data is not mounted with nodev option...", "WARNING")

    @patch('secScanner.enhance.euler.check.C01109_nodevmount.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.check.C01109_nodevmount.InsertSection')
    @patch('secScanner.enhance.euler.check.C01109_nodevmount.Display')
    @patch('secScanner.enhance.euler.check.C01109_nodevmount.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_command_failure_treated_as_ok(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        """边界：mount 命令返回非零时不写入结果文件，按 OK 处理"""
        # Mock test setup.
        mock_getstatusoutput.return_value = (1, '/data')

        # Mock test setup.
        C01109_nodevmount()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Check whether the partitions are mounted with nodev option")
        mock_file.assert_not_called()
        mock_logger.info.assert_any_call("All the partitions which need nodev are mounted with nodev option, checking ok")
        mock_Display.assert_called_once_with("- Check whether the partitions are mounted with nodev option...", "OK")

    @patch('secScanner.enhance.euler.check.C01109_nodevmount.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.check.C01109_nodevmount.InsertSection')
    @patch('secScanner.enhance.euler.check.C01109_nodevmount.Display')
    @patch('secScanner.enhance.euler.check.C01109_nodevmount.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_empty_output(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        """边界：命令成功但输出为空白字符"""
        # Mock test setup.
        mock_getstatusoutput.return_value = (0, ' \n\t')

        # Mock test setup.
        C01109_nodevmount()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Check whether the partitions are mounted with nodev option")
        mock_file.assert_not_called()
        mock_Display.assert_called_once_with("- Check whether the partitions are mounted with nodev option...", "OK")

if __name__ == '__main__':
    unittest.main()
