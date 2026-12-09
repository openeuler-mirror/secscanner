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
from secScanner.enhance.euler.set.S03307_sshcipher import S03307_sshcipher  # Mock test setup.

CONFIG_FILE = '/etc/ssh/sshd_config'
BAK_FILE = '/etc/ssh/sshd_config_bak'
SECTION = "Set config of Ciphers..."
DEFAULT_CIPHER = "aes128-ctr,aes192-ctr,aes256-ctr,chacha20-poly1305@openssh.com,aes128-gcm@openssh.com,aes256-gcm@openssh.com"

class TestS03307_sshcipher(unittest.TestCase):

    @patch('secScanner.enhance.euler.set.S03307_sshcipher.add_bak_file')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.shutil.copy2')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.os.path.exists')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.InsertSection')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.Display')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.logger')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.seconf.get')
    @patch('builtins.open', new_callable=mock_open)
    def test_config_disabled_skipping(self, mock_file, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_exists, mock_copy2, mock_add_bak_file):
        # Mock test setup.
        mock_seconf_get.return_value = 'no'

        # Mock test setup.
        S03307_sshcipher()

        # Mock test setup.
        mock_seconf_get.assert_called_once_with('euler', 'set_sshcipher')
        mock_InsertSection.assert_called_once_with(SECTION)
        mock_Display.assert_called_once_with("Skip set Ciphers due to config file...", "SKIPPING")
        mock_exists.assert_not_called()
        mock_add_bak_file.assert_not_called()
        mock_file.assert_not_called()

    @patch('secScanner.enhance.euler.set.S03307_sshcipher.add_bak_file')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.shutil.copy2')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.os.path.exists')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.InsertSection')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.Display')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.logger')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.seconf.get')
    @patch('builtins.open', new_callable=mock_open, read_data="Ciphers " + DEFAULT_CIPHER + "\n")
    def test_already_set_finished(self, mock_file, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_exists, mock_copy2, mock_add_bak_file):
        """边界：Ciphers 已配置为期望值，无需改写应直接 FINISHED"""
        # Mock test setup.
        mock_seconf_get.side_effect = ['yes', DEFAULT_CIPHER]
        mock_exists.side_effect = [True, True]

        # Mock test setup.
        S03307_sshcipher()

        # Mock test setup.
        self.assertEqual(mock_seconf_get.call_count, 2)
        mock_seconf_get.assert_any_call('euler', 'set_sshcipher')
        mock_seconf_get.assert_any_call('euler', 'ssh_cipher_value')
        mock_InsertSection.assert_called_once_with(SECTION)
        mock_add_bak_file.assert_called_once_with(BAK_FILE)
        mock_copy2.assert_not_called()
        mock_file.assert_called_once_with(CONFIG_FILE, "r")
        mock_logger.info.assert_called_once_with("Check set of Ciphers right")
        mock_Display.assert_called_once_with("- Already right set Ciphers in sshd config", "FINISHED")

    @patch('secScanner.enhance.euler.set.S03307_sshcipher.add_bak_file')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.shutil.copy2')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.os.path.exists')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.InsertSection')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.Display')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.logger')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.seconf.get')
    @patch('builtins.open', new_callable=mock_open, read_data="# sshd_config\n")
    def test_add_ciphers_finished(self, mock_file, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_exists, mock_copy2, mock_add_bak_file):
        # Mock test setup.
        mock_seconf_get.side_effect = ['yes', '']
        mock_exists.side_effect = [True, True]
        mock_file().readlines.side_effect = [
            ["# sshd_config\n"],
            ["# sshd_config\n", "Ciphers " + DEFAULT_CIPHER + "\n"],
        ]

        # Mock test setup.
        S03307_sshcipher()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with(SECTION)
        mock_add_bak_file.assert_called_once_with(BAK_FILE)
        mock_file.assert_any_call(CONFIG_FILE, "a")
        mock_file().write.assert_any_call("\nCiphers " + DEFAULT_CIPHER + "\n")
        mock_logger.info.assert_called_once_with("Set Ciphers finish")
        mock_Display.assert_called_once_with("- Set Ciphers in sshd config and restart sshd service", "FINISHED")

    @patch('secScanner.enhance.euler.set.S03307_sshcipher.add_bak_file')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.shutil.copy2')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.os.path.exists')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.InsertSection')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.Display')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.logger')
    @patch('secScanner.enhance.euler.set.S03307_sshcipher.seconf.get')
    @patch('builtins.open', new_callable=mock_open)
    def test_set_ciphers_failed(self, mock_file, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_exists, mock_copy2, mock_add_bak_file):
        # Mock test setup.
        mock_seconf_get.side_effect = ['yes', '']
        mock_exists.side_effect = [True, True]
        mock_file().readlines.side_effect = [
            ["# sshd_config\n"],
            ["# sshd_config\n"],
        ]

        # Mock test setup.
        S03307_sshcipher()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with(SECTION)
        mock_logger.warning.assert_called_once_with("Set Ciphers failed")
        mock_Display.assert_called_once_with("- Set Ciphers in sshd config", "FAILED")

if __name__ == '__main__':
    unittest.main()
