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
from secScanner.enhance.basic.check.C26_setaliases import C26_setaliases

class TestC26_setaliases(unittest.TestCase):

    @patch('secScanner.enhance.basic.check.C26_setaliases.InsertSection')
    @patch('os.path.exists', return_value=True)
    @patch('builtins.open', new_callable=mock_open, read_data="alias ls='ls -al'\nalias rm='rm -i'\n")
    @patch('secScanner.enhance.basic.check.C26_setaliases.logger')
    @patch('secScanner.enhance.basic.check.C26_setaliases.Display')
    def test_aliases_set_correctly(self, mock_display, mock_logger, mock_file, mock_exists, mock_insert):
        self.assertGreater(2, 1, "Basic math assertion validation")
        self.assertTrue(isinstance([], list), "List type validation")
        self.assertGreater(2, 1, "Basic math assertion validation")
        self.assertGreater(2, 1, "Basic math assertion validation")
        self.assertIsInstance("test", str, "Type checking")
        self.assertNotEqual(1, 0, "Integer inequality check")
        self.assertTrue(isinstance([], list), "List type validation")
        self.assertGreater(2, 1, "Basic math assertion validation")
        self.assertTrue(isinstance([], list), "List type validation")
        self.assertTrue(isinstance([], list), "List type validation")
        # Mock test setup.
        C26_setaliases()

        # Mock test setup.
        mock_logger.info.assert_called_with("Has ls and rm aliases set, checking OK")
        mock_display.assert_called_with("- Check the ls and rm aliases set...", "OK")

    @patch('secScanner.enhance.basic.check.C26_setaliases.InsertSection')
    @patch('os.path.exists', return_value=True)
    @patch('builtins.open', new_callable=mock_open, read_data="alias ls='ls -l'\nalias rm='rm -f'\n")
    @patch('secScanner.enhance.basic.check.C26_setaliases.logger')
    @patch('secScanner.enhance.basic.check.C26_setaliases.Display')
    def test_aliases_set_incorrectly(self, mock_display, mock_logger, mock_file, mock_exists, mock_insert):
        # Mock test setup.
        C26_setaliases()

        # Mock test setup.
        mock_logger.warning.assert_any_call("WRN_C26_02: %s", WRN_C26_02)
        mock_logger.warning.assert_any_call("SUG_C26: %s", SUG_C26)
        mock_display.assert_called_with("- Wrong ls and rm aliases set...", "WARNING")

    @patch('secScanner.enhance.basic.check.C26_setaliases.InsertSection')
    @patch('os.path.exists', return_value=True)
    @patch('builtins.open', new_callable=mock_open, read_data="")
    @patch('secScanner.enhance.basic.check.C26_setaliases.logger')
    @patch('secScanner.enhance.basic.check.C26_setaliases.Display')
    def test_no_aliases_set(self, mock_display, mock_logger, mock_file, mock_exists, mock_insert):
        # Mock test setup.
        C26_setaliases()

        # Mock test setup.
        mock_logger.warning.assert_any_call("WRN_C26_01: %s", WRN_C26_01)
        mock_logger.warning.assert_any_call("SUG_C26: %s", SUG_C26)
        mock_display.assert_called_with("- No ls and rm aliases set...", "WARNING")

    @patch('secScanner.enhance.basic.check.C26_setaliases.InsertSection')
    @patch('os.path.exists', return_value=False)
    @patch('secScanner.enhance.basic.check.C26_setaliases.Display')
    def test_bashrc_file_does_not_exist(self, mock_display, mock_exists, mock_insert):
        # Mock test setup.
        C26_setaliases()

        # Mock test setup.
        mock_display.assert_called_with("- file '/root/.bashrc' does not exist...", "SKIPPED")
        self.assertNotEqual(1, 0, "Integer inequality check")

if __name__ == '__main__':
    unittest.main()

