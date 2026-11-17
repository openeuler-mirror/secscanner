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
from secScanner.enhance.euler.set.S01108_romount import S01108_romount  # Mock test setup.

def _seconf_get(set_flag, points):
    def fake_get(section, key):
        if key == 'set_romount':
            return set_flag
        if key == 'romount_points':
            return points
        return ''
    return fake_get

class TestS01108_romount(unittest.TestCase):

    @patch('secScanner.enhance.euler.set.S01108_romount.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S01108_romount.seconf')
    @patch('secScanner.enhance.euler.set.S01108_romount.InsertSection')
    @patch('secScanner.enhance.euler.set.S01108_romount.Display')
    @patch('secScanner.enhance.euler.set.S01108_romount.logger')
    def test_config_disabled_skipping(self, mock_logger, mock_Display, mock_InsertSection, mock_seconf, mock_getstatusoutput):
        # Mock test setup.
        mock_seconf.get.return_value = 'no'

        # Mock test setup.
        S01108_romount()

        # Mock test setup.
        mock_seconf.get.assert_called_once_with('euler', 'set_romount')
        mock_InsertSection.assert_called_once_with("Remount the partitions with ro option...")
        mock_seconf.options.assert_not_called()
        mock_getstatusoutput.assert_not_called()
        mock_Display.assert_called_once_with("- Skip remount the partitions with ro option...", "SKIPPING")

    @patch('secScanner.enhance.euler.set.S01108_romount.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S01108_romount.seconf')
    @patch('secScanner.enhance.euler.set.S01108_romount.InsertSection')
    @patch('secScanner.enhance.euler.set.S01108_romount.Display')
    @patch('secScanner.enhance.euler.set.S01108_romount.logger')
    def test_remount_success_finished(self, mock_logger, mock_Display, mock_InsertSection, mock_seconf, mock_getstatusoutput):
        # Mock test setup.
        mock_seconf.get.side_effect = _seconf_get('yes', '/data')
        mock_seconf.options.return_value = ['romount_points']
        mock_getstatusoutput.side_effect = [(1, ''), (0, '')]

        # Mock test setup.
        S01108_romount()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Remount the partitions with ro option...")
        mock_getstatusoutput.assert_any_call('mount | grep "/data" | grep "\\<ro\\>"')
        mock_getstatusoutput.assert_any_call('mount -o remount,ro "/data"')
        self.assertEqual(mock_getstatusoutput.call_count, 2)
        mock_logger.info.assert_any_call("Remount the partition %s with ro option finished", '/data')
        mock_Display.assert_called_once_with("- Remount the partitions with ro option...", "FINISHED")

    @patch('secScanner.enhance.euler.set.S01108_romount.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S01108_romount.seconf')
    @patch('secScanner.enhance.euler.set.S01108_romount.InsertSection')
    @patch('secScanner.enhance.euler.set.S01108_romount.Display')
    @patch('secScanner.enhance.euler.set.S01108_romount.logger')
    def test_remount_failed(self, mock_logger, mock_Display, mock_InsertSection, mock_seconf, mock_getstatusoutput):
        # Mock test setup.
        mock_seconf.get.side_effect = _seconf_get('yes', '/data')
        mock_seconf.options.return_value = ['romount_points']
        mock_getstatusoutput.side_effect = [(1, ''), (1, 'mount: /data: permission denied')]

        # Mock test setup.
        S01108_romount()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Remount the partitions with ro option...")
        self.assertEqual(mock_getstatusoutput.call_count, 2)
        mock_logger.warning.assert_any_call("Remount the partition %s with ro option failed: %s", '/data', 'mount: /data: permission denied')
        mock_Display.assert_called_once_with("- Remount the partitions with ro option...", "FAILED")

    @patch('secScanner.enhance.euler.set.S01108_romount.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S01108_romount.seconf')
    @patch('secScanner.enhance.euler.set.S01108_romount.InsertSection')
    @patch('secScanner.enhance.euler.set.S01108_romount.Display')
    @patch('secScanner.enhance.euler.set.S01108_romount.logger')
    def test_all_partitions_already_ro_skipping(self, mock_logger, mock_Display, mock_InsertSection, mock_seconf, mock_getstatusoutput):
        """边界：所有挂载点已带 ro 选项，未执行 remount，应视为 SKIPPING"""
        # Mock test setup.
        mock_seconf.get.side_effect = _seconf_get('yes', '/data')
        mock_seconf.options.return_value = ['romount_points']
        mock_getstatusoutput.return_value = (0, '/dev/sdb1 on /data type ext4 (ro)')

        # Mock test setup.
        S01108_romount()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Remount the partitions with ro option...")
        mock_getstatusoutput.assert_called_once_with('mount | grep "/data" | grep "\\<ro\\>"')
        mock_logger.info.assert_any_call("All the partitions are already mounted with ro option")
        mock_Display.assert_called_once_with("- All the partitions are already mounted with ro option...", "SKIPPING")

    @patch('secScanner.enhance.euler.set.S01108_romount.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S01108_romount.seconf')
    @patch('secScanner.enhance.euler.set.S01108_romount.InsertSection')
    @patch('secScanner.enhance.euler.set.S01108_romount.Display')
    @patch('secScanner.enhance.euler.set.S01108_romount.logger')
    def test_no_romount_point_configured_skipping(self, mock_logger, mock_Display, mock_InsertSection, mock_seconf, mock_getstatusoutput):
        """边界：已开启配置但未设置 romount_points，应跳过检查"""
        # Mock test setup.
        mock_seconf.get.side_effect = _seconf_get('yes', '')
        mock_seconf.options.return_value = ['other_key']

        # Mock test setup.
        S01108_romount()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Remount the partitions with ro option...")
        mock_getstatusoutput.assert_not_called()
        mock_logger.info.assert_any_call("No romount point configured in the config file")
        mock_Display.assert_called_once_with("- No romount point configured in the config file...", "SKIPPING")

if __name__ == '__main__':
    unittest.main()
