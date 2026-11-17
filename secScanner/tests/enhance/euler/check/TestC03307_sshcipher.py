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
from secScanner.enhance.euler.check.C03307_sshcipher import C03307_sshcipher  # Mock test setup.

CONFIG_FILE = "/etc/ssh/sshd_config"
SECTION = "Check set of Ciphers in sshd config file"

class TestC03307_sshcipher(unittest.TestCase):

    @patch('secScanner.enhance.euler.check.C03307_sshcipher.os.path.exists')
    @patch('secScanner.enhance.euler.check.C03307_sshcipher.InsertSection')
    @patch('secScanner.enhance.euler.check.C03307_sshcipher.Display')
    @patch('secScanner.enhance.euler.check.C03307_sshcipher.logger')
    @patch('builtins.open', new_callable=mock_open, read_data="Ciphers arcfour,blowfish-cbc\n")
    def test_weak_ciphers_warning(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_exists):
        # Mock test setup.
        mock_exists.return_value = True

        # Mock test setup.
        secScanner.enhance.euler.check.C03307_sshcipher.RESULT_FILE = "check_result.relt"

        # Mock test setup.
        C03307_sshcipher()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with(SECTION)
        mock_file.assert_any_call("check_result.relt", "a", encoding="utf-8")
        mock_file().write.assert_called_once_with("\nC03307\n")
        mock_logger.warning.assert_any_call("WRN_C03307: %s", WRN_C03307)
        mock_logger.warning.assert_any_call("SUG_C03307: %s", SUG_C03307)
        mock_Display.assert_called_once_with("- Wrong set of Ciphers in sshd config file...", "WARNING")

    @patch('secScanner.enhance.euler.check.C03307_sshcipher.os.path.exists')
    @patch('secScanner.enhance.euler.check.C03307_sshcipher.InsertSection')
    @patch('secScanner.enhance.euler.check.C03307_sshcipher.Display')
    @patch('secScanner.enhance.euler.check.C03307_sshcipher.logger')
    @patch('builtins.open', new_callable=mock_open, read_data="Ciphers aes128-ctr,aes256-ctr,aes256-gcm@openssh.com\n")
    def test_safe_ciphers_ok(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_exists):
        # Mock test setup.
        mock_exists.return_value = True

        # Mock test setup.
        C03307_sshcipher()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with(SECTION)
        mock_file.assert_called_once_with(CONFIG_FILE, "r")
        mock_file().write.assert_not_called()
        mock_logger.info.assert_called_once_with(SECTION)
        mock_Display.assert_called_once_with("- Check set of Ciphers in sshd config file", "OK")

    @patch('secScanner.enhance.euler.check.C03307_sshcipher.os.path.exists')
    @patch('secScanner.enhance.euler.check.C03307_sshcipher.InsertSection')
    @patch('secScanner.enhance.euler.check.C03307_sshcipher.Display')
    @patch('secScanner.enhance.euler.check.C03307_sshcipher.logger')
    @patch('builtins.open', new_callable=mock_open, read_data="Ciphers\n")
    def test_ciphers_without_value_warning(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_exists):
        """边界：Ciphers 行缺少算法列表，应判为不合规"""
        # Mock test setup.
        mock_exists.return_value = True

        # Mock test setup.
        secScanner.enhance.euler.check.C03307_sshcipher.RESULT_FILE = "check_result.relt"

        # Mock test setup.
        C03307_sshcipher()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with(SECTION)
        mock_file.assert_any_call("check_result.relt", "a", encoding="utf-8")
        mock_file().write.assert_called_once_with("\nC03307\n")
        mock_Display.assert_called_once_with("- Wrong set of Ciphers in sshd config file...", "WARNING")

    @patch('secScanner.enhance.euler.check.C03307_sshcipher.os.path.exists')
    @patch('secScanner.enhance.euler.check.C03307_sshcipher.InsertSection')
    @patch('secScanner.enhance.euler.check.C03307_sshcipher.Display')
    @patch('secScanner.enhance.euler.check.C03307_sshcipher.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_config_file_not_found_skipping(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_exists):
        # Mock test setup.
        mock_exists.return_value = False

        # Mock test setup.
        secScanner.enhance.euler.check.C03307_sshcipher.RESULT_FILE = "check_result.relt"

        # Mock test setup.
        C03307_sshcipher()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with(SECTION)
        mock_file.assert_called_once_with("check_result.relt", "a", encoding="utf-8")
        mock_file().write.assert_called_once_with("\nC03307\n")
        mock_logger.warning.assert_any_call(f"WRN_C03307: {CONFIG_FILE} {WRN_no_file}")
        mock_logger.warning.assert_any_call(f"SUG_C03307: {CONFIG_FILE} {SUG_no_file}")
        mock_Display.assert_called_once_with(f"- Config file: {CONFIG_FILE} not found...", "SKIPPING")

if __name__ == '__main__':
    unittest.main()
