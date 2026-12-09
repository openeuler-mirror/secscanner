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
from unittest.mock import patch, MagicMock
from secScanner.enhance.euler.set.S02203_pwordretry import S02203_pwordretry

SYSTEM_AUTH = '/etc/pam.d/system-auth'
PASSWORD_AUTH = '/etc/pam.d/password-auth'
PAM_LINE = 'password    sufficient    pam_unix.so sha512 shadow nullok try_first_pass use_authtok\n'


def _make_open(files, written, opened, persist=True):
    def _open(path, mode="r", *args, **kwargs):
        opened.append((path, mode))
        handle = MagicMock()
        handle.__enter__.return_value = handle
        handle.__exit__.return_value = False
        if "r" in mode:
            handle.readlines.return_value = list(files.get(path, []))
        else:
            def _writelines(lines):
                written.append((path, list(lines)))
                if persist:
                    files[path] = list(lines)
            handle.writelines.side_effect = _writelines
        return handle
    return _open


def _make_exists(files):
    return lambda path: path in files


class TestS02203_pwordretry(unittest.TestCase):

    @patch('secScanner.enhance.euler.set.S02203_pwordretry.shutil.copy2')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.add_bak_file')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.os.path.exists')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.InsertSection')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.Display')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.logger')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.seconf.get')
    def test_config_disabled_skipping(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection,
                                      mock_exists, mock_add_bak_file, mock_copy2):
        # Mock test setup.
        mock_seconf_get.return_value = 'no'
        written, opened = [], []

        # Mock test setup.
        with patch('builtins.open', side_effect=_make_open({}, written, opened)):
            S02203_pwordretry()

        # Mock test setup.
        mock_seconf_get.assert_called_once_with('euler', 'set_pwordretry')
        mock_InsertSection.assert_called_once_with("set verifying the old password when users change their own password...")
        mock_Display.assert_called_once_with(
            "- Skip set verifying the old password when users change their own password...", "SKIPPING")
        self.assertEqual(written, [])
        self.assertEqual(opened, [])
        mock_add_bak_file.assert_not_called()
        mock_copy2.assert_not_called()
        mock_exists.assert_not_called()

    @patch('secScanner.enhance.euler.set.S02203_pwordretry.shutil.copy2')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.add_bak_file')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.os.path.exists')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.InsertSection')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.Display')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.logger')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.seconf.get')
    def test_set_pam_unix_finished(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection,
                                   mock_exists, mock_add_bak_file, mock_copy2):
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        files = {
            SYSTEM_AUTH: ['auth        required      pam_env.so\n'],
            PASSWORD_AUTH: ['password    sufficient    pam_unix.so sha512 shadow nullok\n'],
        }
        mock_exists.side_effect = _make_exists(files)
        written, opened = [], []

        # Mock test setup.
        with patch('builtins.open', side_effect=_make_open(files, written, opened)):
            S02203_pwordretry()

        # Mock test setup.
        mock_seconf_get.assert_called_once_with('euler', 'set_pwordretry')
        mock_InsertSection.assert_called_once_with("set verifying the old password when users change their own password...")
        mock_copy2.assert_any_call(SYSTEM_AUTH, SYSTEM_AUTH + '_bak')
        mock_copy2.assert_any_call(PASSWORD_AUTH, PASSWORD_AUTH + '_bak')
        mock_add_bak_file.assert_any_call(SYSTEM_AUTH + '_bak')
        mock_add_bak_file.assert_any_call(PASSWORD_AUTH + '_bak')
        self.assertEqual(written, [(SYSTEM_AUTH, ['auth        required      pam_env.so\n', PAM_LINE])])
        mock_logger.info.assert_called_once_with("set pam_unix.so in the PAM password stack successfully")
        mock_Display.assert_called_once_with("- Set pam_unix.so in the PAM password stack...", "FINISHED")

    @patch('secScanner.enhance.euler.set.S02203_pwordretry.shutil.copy2')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.add_bak_file')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.os.path.exists')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.InsertSection')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.Display')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.logger')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.seconf.get')
    def test_set_pam_unix_failed(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection,
                                 mock_exists, mock_add_bak_file, mock_copy2):
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        files = {
            SYSTEM_AUTH: ['auth        required      pam_env.so\n'],
        }
        mock_exists.side_effect = _make_exists(files)
        written, opened = [], []

        # Mock test setup.
        with patch('builtins.open', side_effect=_make_open(files, written, opened, persist=False)):
            S02203_pwordretry()

        # Mock test setup.
        mock_add_bak_file.assert_called_once_with(SYSTEM_AUTH + '_bak')
        self.assertEqual(len(written), 1)
        self.assertEqual(written[0][0], SYSTEM_AUTH)
        mock_logger.warning.assert_called_once_with("set pam_unix.so in the PAM password stack failed")
        mock_Display.assert_called_once_with("- Set pam_unix.so in the PAM password stack...", "FAILED")

    @patch('secScanner.enhance.euler.set.S02203_pwordretry.shutil.copy2')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.add_bak_file')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.os.path.exists')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.InsertSection')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.Display')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.logger')
    @patch('secScanner.enhance.euler.set.S02203_pwordretry.seconf.get')
    def test_already_set_skipping(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection,
                                  mock_exists, mock_add_bak_file, mock_copy2):
        """边界：两个 PAM 文件均已启用 pam_unix.so 时不应重复写入"""
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        files = {
            SYSTEM_AUTH: ['password    sufficient    pam_unix.so sha512 shadow nullok\n'],
            PASSWORD_AUTH: ['password    sufficient    pam_unix.so sha512 shadow nullok\n'],
        }
        mock_exists.side_effect = _make_exists(files)
        written, opened = [], []

        # Mock test setup.
        with patch('builtins.open', side_effect=_make_open(files, written, opened)):
            S02203_pwordretry()

        # Mock test setup.
        self.assertEqual(written, [])
        mock_add_bak_file.assert_not_called()
        mock_copy2.assert_not_called()
        mock_logger.info.assert_called_once_with("pam_unix.so is already enabled in the PAM password stack")
        mock_Display.assert_called_once_with("- Already set pam_unix.so in the PAM password stack...", "SKIPPING")

if __name__ == '__main__':
    unittest.main()
