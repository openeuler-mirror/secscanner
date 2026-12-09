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
from secScanner.enhance.euler.set.S01109_nodevmount import S01109_nodevmount  # Mock test setup.

class TestS01109_nodevmount(unittest.TestCase):

    @patch('secScanner.enhance.euler.set.S01109_nodevmount.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S01109_nodevmount.InsertSection')
    @patch('secScanner.enhance.euler.set.S01109_nodevmount.Display')
    @patch('secScanner.enhance.euler.set.S01109_nodevmount.logger')
    @patch('secScanner.enhance.euler.set.S01109_nodevmount.seconf.get')
    def test_config_disabled_skipping(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        # Mock test setup.
        mock_seconf_get.return_value = 'no'

        # Mock test setup.
        S01109_nodevmount()

        # Mock test setup.
        mock_seconf_get.assert_called_once_with('euler', 'set_nodevmount')
        mock_InsertSection.assert_called_once_with("Remount the partitions with nodev option...")
        mock_getstatusoutput.assert_not_called()
        mock_Display.assert_called_once_with("- Skip remount the partitions with nodev option...", "SKIPPING")

    @patch('secScanner.enhance.euler.set.S01109_nodevmount.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S01109_nodevmount.InsertSection')
    @patch('secScanner.enhance.euler.set.S01109_nodevmount.Display')
    @patch('secScanner.enhance.euler.set.S01109_nodevmount.logger')
    @patch('secScanner.enhance.euler.set.S01109_nodevmount.seconf.get')
    def test_remount_all_success_finished(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_getstatusoutput.side_effect = [(0, '/data\n/srv'), (0, ''), (0, '')]

        # Mock test setup.
        S01109_nodevmount()

        # Mock test setup.
        mock_seconf_get.assert_called_once_with('euler', 'set_nodevmount')
        mock_InsertSection.assert_called_once_with("Remount the partitions with nodev option...")
        self.assertEqual(mock_getstatusoutput.call_count, 3)
        mock_getstatusoutput.assert_any_call('mount -o remount,nodev "/data"')
        mock_getstatusoutput.assert_any_call('mount -o remount,nodev "/srv"')
        mock_logger.info.assert_any_call("Remount the partition %s with nodev option finished", '/data')
        mock_Display.assert_called_once_with("- Remount the partitions with nodev option...", "FINISHED")

    @patch('secScanner.enhance.euler.set.S01109_nodevmount.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S01109_nodevmount.InsertSection')
    @patch('secScanner.enhance.euler.set.S01109_nodevmount.Display')
    @patch('secScanner.enhance.euler.set.S01109_nodevmount.logger')
    @patch('secScanner.enhance.euler.set.S01109_nodevmount.seconf.get')
    def test_remount_failed(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_getstatusoutput.side_effect = [(0, '/data'), (1, 'remount: failed')]

        # Mock test setup.
        S01109_nodevmount()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Remount the partitions with nodev option...")
        mock_logger.warning.assert_any_call("Remount the partition %s with nodev option failed: %s", '/data', 'remount: failed')
        mock_logger.warning.assert_any_call("Remount the partitions with nodev option failed")
        mock_Display.assert_called_once_with("- Remount the partitions with nodev option...", "FAILED")

    @patch('secScanner.enhance.euler.set.S01109_nodevmount.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S01109_nodevmount.InsertSection')
    @patch('secScanner.enhance.euler.set.S01109_nodevmount.Display')
    @patch('secScanner.enhance.euler.set.S01109_nodevmount.logger')
    @patch('secScanner.enhance.euler.set.S01109_nodevmount.seconf.get')
    def test_remount_partial_failed(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        """边界：第一个挂载点重挂成功、第二个失败，整体应为 FAILED"""
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_getstatusoutput.side_effect = [(0, '/data\n/srv'), (0, ''), (1, '')]

        # Mock test setup.
        S01109_nodevmount()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Remount the partitions with nodev option...")
        self.assertEqual(mock_getstatusoutput.call_count, 3)
        mock_Display.assert_called_once_with("- Remount the partitions with nodev option...", "FAILED")

    @patch('secScanner.enhance.euler.set.S01109_nodevmount.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S01109_nodevmount.InsertSection')
    @patch('secScanner.enhance.euler.set.S01109_nodevmount.Display')
    @patch('secScanner.enhance.euler.set.S01109_nodevmount.logger')
    @patch('secScanner.enhance.euler.set.S01109_nodevmount.seconf.get')
    def test_all_default_mounts_skipping(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput):
        """边界：仅默认挂载点未带 nodev，无需重挂，应跳过"""
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_getstatusoutput.return_value = (0, '/\n/dev/\n/boot\n/home')

        # Mock test setup.
        S01109_nodevmount()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Remount the partitions with nodev option...")
        mock_getstatusoutput.assert_called_once()
        mock_logger.info.assert_any_call("All the partitions are already mounted with nodev option")
        mock_Display.assert_called_once_with("- All the partitions are already mounted with nodev option...", "SKIPPING")

if __name__ == '__main__':
    unittest.main()
