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
import secScanner
from secScanner.lib.textInfo_euler import *
from secScanner.enhance.euler.check.C02203_pwordretry import C02203_pwordretry

RESULT = "check_result.relt"
SYSTEM_AUTH = '/etc/pam.d/system-auth'
PASSWORD_AUTH = '/etc/pam.d/password-auth'


def _make_open(files, written, opened):
    def _open(path, mode="r", *args, **kwargs):
        opened.append((path, mode, kwargs.get("encoding")))
        handle = MagicMock()
        handle.__enter__.return_value = handle
        handle.__exit__.return_value = False
        if "r" in mode:
            handle.readlines.return_value = list(files.get(path, []))
        else:
            handle.write.side_effect = lambda data: written.append((path, data))
        return handle
    return _open


def _make_exists(files):
    return lambda path: path in files


class TestC02203_pwordretry(unittest.TestCase):

    @patch('secScanner.enhance.euler.check.C02203_pwordretry.os.path.exists')
    @patch('secScanner.enhance.euler.check.C02203_pwordretry.logger')
    @patch('secScanner.enhance.euler.check.C02203_pwordretry.Display')
    @patch('secScanner.enhance.euler.check.C02203_pwordretry.InsertSection')
    def test_pam_unix_not_configured_warning(self, mock_InsertSection, mock_Display, mock_logger, mock_exists):
        # Mock test setup.
        files = {
            SYSTEM_AUTH: ['auth        required      pam_env.so\n',
                          'password    sufficient    pam_pwquality.so retry=3\n'],
            PASSWORD_AUTH: ['auth        required      pam_env.so\n'],
        }
        mock_exists.side_effect = _make_exists(files)
        written, opened = [], []
        secScanner.enhance.euler.check.C02203_pwordretry.RESULT_FILE = RESULT

        # Mock test setup.
        with patch('builtins.open', side_effect=_make_open(files, written, opened)):
            C02203_pwordretry()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("check verifying the old password when users change their own password")
        self.assertIn((RESULT, "a", "utf-8"), opened)
        self.assertEqual(written, [(RESULT, "\nC02203\n")])
        mock_logger.warning.assert_any_call("WRN_C02203: %s", WRN_C02203)
        mock_logger.warning.assert_any_call("SUG_C02203: %s", SUG_C02203)
        mock_Display.assert_called_once_with("- No pam_unix set in the PAM password stack...", "WARNING")

    @patch('secScanner.enhance.euler.check.C02203_pwordretry.os.path.exists')
    @patch('secScanner.enhance.euler.check.C02203_pwordretry.logger')
    @patch('secScanner.enhance.euler.check.C02203_pwordretry.Display')
    @patch('secScanner.enhance.euler.check.C02203_pwordretry.InsertSection')
    def test_pam_unix_configured_ok(self, mock_InsertSection, mock_Display, mock_logger, mock_exists):
        # Mock test setup.
        files = {
            SYSTEM_AUTH: ['password    sufficient    pam_unix.so sha512 shadow nullok try_first_pass use_authtok\n'],
            PASSWORD_AUTH: ['password    sufficient    pam_unix.so sha512 shadow nullok try_first_pass use_authtok\n'],
        }
        mock_exists.side_effect = _make_exists(files)
        written, opened = [], []

        # Mock test setup.
        with patch('builtins.open', side_effect=_make_open(files, written, opened)):
            C02203_pwordretry()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("check verifying the old password when users change their own password")
        self.assertEqual(written, [])
        mock_logger.info.assert_called_once_with("pam_unix is enabled in the PAM password stack, checking ok")
        mock_Display.assert_called_once_with(
            "- Has pam_unix set in the PAM password stack, the old password will be verified...", "OK")

    @patch('secScanner.enhance.euler.check.C02203_pwordretry.os.path.exists')
    @patch('secScanner.enhance.euler.check.C02203_pwordretry.logger')
    @patch('secScanner.enhance.euler.check.C02203_pwordretry.Display')
    @patch('secScanner.enhance.euler.check.C02203_pwordretry.InsertSection')
    def test_system_auth_missing_skipping(self, mock_InsertSection, mock_Display, mock_logger, mock_exists):
        """边界：/etc/pam.d/system-auth 不存在时应写结果并跳过检查"""
        # Mock test setup.
        files = {}
        mock_exists.side_effect = _make_exists(files)
        written, opened = [], []
        secScanner.enhance.euler.check.C02203_pwordretry.RESULT_FILE = RESULT

        # Mock test setup.
        with patch('builtins.open', side_effect=_make_open(files, written, opened)):
            C02203_pwordretry()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("check verifying the old password when users change their own password")
        self.assertIn((RESULT, "a", "utf-8"), opened)
        self.assertEqual(written, [(RESULT, "\nC02203\n")])
        mock_logger.warning.assert_any_call("WRN_C02203: /etc/pam.d/system-auth %s", WRN_no_file)
        mock_logger.warning.assert_any_call("SUG_C02203: /etc/pam.d/system-auth %s", SUG_no_file)
        mock_Display.assert_called_once_with("- Config file /etc/pam.d/system-auth not found...", "SKIPPING")

    @patch('secScanner.enhance.euler.check.C02203_pwordretry.os.path.exists')
    @patch('secScanner.enhance.euler.check.C02203_pwordretry.logger')
    @patch('secScanner.enhance.euler.check.C02203_pwordretry.Display')
    @patch('secScanner.enhance.euler.check.C02203_pwordretry.InsertSection')
    def test_password_auth_missing_ok(self, mock_InsertSection, mock_Display, mock_logger, mock_exists):
        """边界：password-auth 不存在时沿用默认判定，system-auth 合规即 OK"""
        # Mock test setup.
        files = {
            SYSTEM_AUTH: ['password    sufficient    pam_unix.so sha512 shadow nullok\n'],
        }
        mock_exists.side_effect = _make_exists(files)
        written, opened = [], []

        # Mock test setup.
        with patch('builtins.open', side_effect=_make_open(files, written, opened)):
            C02203_pwordretry()

        # Mock test setup.
        self.assertEqual(written, [])
        self.assertNotIn(PASSWORD_AUTH, [item[0] for item in opened])
        mock_Display.assert_called_once_with(
            "- Has pam_unix set in the PAM password stack, the old password will be verified...", "OK")

if __name__ == '__main__':
    unittest.main()
