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
import secScanner
from secScanner.lib.textInfo_euler import *
from secScanner.enhance.euler.check.C01108_romount import C01108_romount  # Mock test setup.

class TestC01108_romount(unittest.TestCase):

    @patch('secScanner.enhance.euler.check.C01108_romount.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.check.C01108_romount.seconf')
    @patch('secScanner.enhance.euler.check.C01108_romount.InsertSection')
    @patch('secScanner.enhance.euler.check.C01108_romount.Display')
    @patch('secScanner.enhance.euler.check.C01108_romount.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_partition_not_mounted_ro(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_seconf, mock_getstatusoutput):
        # Mock test setup.
        mock_seconf.options.return_value = ['romount_points']
        mock_seconf.get.return_value = '/data'
        mock_getstatusoutput.return_value = (1, '')

        # Mock test setup.
        secScanner.enhance.euler.check.C01108_romount.RESULT_FILE = "check_result.relt"

        # Mock test setup.
        C01108_romount()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Check whether the partitions are mounted with ro option")
        mock_getstatusoutput.assert_called_once_with('mount | grep "/data" | grep "\\<ro\\>"')
        mock_file.assert_called_with("check_result.relt", "a", encoding="utf-8")
        mock_file().write.assert_called_once_with("\nC01108\n")
        mock_logger.warning.assert_any_call("The partition %s is not mounted with ro option", '/data')
        mock_logger.warning.assert_any_call("WRN_C01108: %s", WRN_C01108)
        mock_logger.warning.assert_any_call("SUG_C01108: %s", SUG_C01108)
        mock_Display.assert_any_call("- Check whether /data is mounted with ro option...", "WARNING")

    @patch('secScanner.enhance.euler.check.C01108_romount.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.check.C01108_romount.seconf')
    @patch('secScanner.enhance.euler.check.C01108_romount.InsertSection')
    @patch('secScanner.enhance.euler.check.C01108_romount.Display')
    @patch('secScanner.enhance.euler.check.C01108_romount.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_partition_mounted_ro(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_seconf, mock_getstatusoutput):
        # Mock test setup.
        mock_seconf.options.return_value = ['romount_points']
        mock_seconf.get.return_value = '/data'
        mock_getstatusoutput.return_value = (0, '/dev/sdb1 on /data type ext4 (ro)')

        # Mock test setup.
        C01108_romount()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Check whether the partitions are mounted with ro option")
        mock_file.assert_not_called()
        mock_logger.info.assert_any_call("The partition %s is mounted with ro option, checking ok", '/data')
        mock_Display.assert_any_call("- Check whether /data is mounted with ro option...", "OK")

    @patch('secScanner.enhance.euler.check.C01108_romount.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.check.C01108_romount.seconf')
    @patch('secScanner.enhance.euler.check.C01108_romount.InsertSection')
    @patch('secScanner.enhance.euler.check.C01108_romount.Display')
    @patch('secScanner.enhance.euler.check.C01108_romount.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_no_romount_point_configured(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_seconf, mock_getstatusoutput):
        """边界：配置文件中未设置 romount_points，应跳过检查且不写结果文件"""
        # Mock test setup.
        mock_seconf.options.return_value = ['other_key']

        # Mock test setup.
        C01108_romount()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Check whether the partitions are mounted with ro option")
        mock_getstatusoutput.assert_not_called()
        mock_seconf.get.assert_not_called()
        mock_file.assert_not_called()
        mock_logger.info.assert_any_call("No romount point configured in the config file")
        mock_Display.assert_any_call("- No romount point configured in the config file...", "SKIPPING")

    @patch('secScanner.enhance.euler.check.C01108_romount.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.check.C01108_romount.seconf')
    @patch('secScanner.enhance.euler.check.C01108_romount.InsertSection')
    @patch('secScanner.enhance.euler.check.C01108_romount.Display')
    @patch('secScanner.enhance.euler.check.C01108_romount.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_multiple_partitions_mixed_result(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_seconf, mock_getstatusoutput):
        """边界：多个挂载点部分合规，应只写一次结果文件并对不合规项告警"""
        # Mock test setup.
        mock_seconf.options.return_value = ['romount_points']
        mock_seconf.get.return_value = '/data /backup'

        def fake_getstatusoutput(cmd):
            if '/backup' in cmd:
                return (1, '')
            return (0, '/dev/sdb1 on /data type ext4 (ro)')

        mock_getstatusoutput.side_effect = fake_getstatusoutput

        # Mock test setup.
        secScanner.enhance.euler.check.C01108_romount.RESULT_FILE = "check_result.relt"

        # Mock test setup.
        C01108_romount()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Check whether the partitions are mounted with ro option")
        mock_file.assert_called_with("check_result.relt", "a", encoding="utf-8")
        mock_file().write.assert_called_once_with("\nC01108\n")
        mock_Display.assert_any_call("- Check whether /data is mounted with ro option...", "OK")
        mock_Display.assert_any_call("- Check whether /backup is mounted with ro option...", "WARNING")
        mock_logger.warning.assert_any_call("The partition %s is not mounted with ro option", '/backup')

if __name__ == '__main__':
    unittest.main()
