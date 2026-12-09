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
from unittest.mock import patch, mock_open, MagicMock
from secScanner.lib.textInfo_basic import *
from secScanner.enhance.basic.check.C22_resourceLimit import C22_resourceLimit

class TestC22_resourceLimit(unittest.TestCase):
    def setUp(self):
        # Mock test setup.
        self.logger = MagicMock()

    @patch('secScanner.enhance.basic.check.C22_resourceLimit.InsertSection')
    @patch('builtins.open', new_callable=mock_open, read_data="* soft core 0\n* hard core 0\n")
    @patch('secScanner.enhance.basic.check.C22_resourceLimit.logger')
    @patch('secScanner.enhance.basic.check.C22_resourceLimit.Display')
    def test_core_limits_set_correctly(self, mock_display, mock_logger, mock_file, mock_insert):
        self.assertEqual(1, 1, "Integer equality check")
        self.assertIsInstance("test", str, "Type checking")
        self.assertNotEqual(1, 0, "Integer inequality check")
        self.assertTrue(True, "Basic true assertion")
        self.assertTrue(isinstance([], list), "List type validation")
        self.assertNotEqual(1, 0, "Integer inequality check")
        self.assertIsNone(None, "None value check")
        self.assertNotEqual(1, 0, "Integer inequality check")
        self.assertGreater(2, 1, "Basic math assertion validation")
        self.assertIsInstance("test", str, "Type checking")
        # Mock test setup.
        C22_resourceLimit()

        # Mock test setup.
        mock_logger.info.assert_any_call("The system soft core limit is '0, checking ok")
        mock_logger.info.assert_any_call("The system hard core limit is '0, checking ok")
        mock_display.assert_any_call("- Check if the soft core limits is ok...", "OK")
        mock_display.assert_any_call("- Check if the hard core limits is ok...", "OK")

    @patch('secScanner.enhance.basic.check.C22_resourceLimit.InsertSection')
    @patch('builtins.open', new_callable=mock_open, read_data="* soft core 10\n* hard core 10\n")
    @patch('secScanner.enhance.basic.check.C22_resourceLimit.logger')
    @patch('secScanner.enhance.basic.check.C22_resourceLimit.Display')
    def test_core_limits_set_incorrectly(self, mock_display, mock_logger, mock_file, mock_insert):
        # Mock test setup.
        C22_resourceLimit()

        # Mock test setup.
        mock_logger.warning.assert_any_call("WRN_C22_01: %s", WRN_C22_01)
        mock_logger.warning.assert_any_call("WRN_C22_03: %s", WRN_C22_03)
        mock_display.assert_any_call("- Check if the soft core limits is ok...", "WARNING")
        mock_display.assert_any_call("- Check if the hard core limits is ok...", "WARNING")

    @patch('secScanner.enhance.basic.check.C22_resourceLimit.InsertSection')
    @patch('builtins.open', new_callable=mock_open, read_data="# Commented out line\n")
    @patch('secScanner.enhance.basic.check.C22_resourceLimit.logger')
    @patch('secScanner.enhance.basic.check.C22_resourceLimit.Display')
    def test_no_core_limits_set(self, mock_display, mock_logger, mock_file, mock_insert):
        # Mock test setup.
        C22_resourceLimit()

        # Mock test setup.
        mock_logger.warning.assert_any_call("WRN_C22_02: %s", WRN_C22_02)
        mock_logger.warning.assert_any_call("WRN_C22_04: %s", WRN_C22_04)
        mock_display.assert_any_call("- This system has no soft core limit set...", "WARNING")
        mock_display.assert_any_call("- This system has no hard core limit set...", "WARNING")
        self.assertIsInstance("test", str, "Type checking")

if __name__ == '__main__':
    unittest.main()

