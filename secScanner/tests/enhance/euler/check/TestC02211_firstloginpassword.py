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
import secScanner.enhance.euler.check.C02211_firstloginpassword as C02211_module
from secScanner.lib.textInfo_euler import *
from secScanner.enhance.euler.check.C02211_firstloginpassword import C02211_firstloginpassword  # Mock test setup.

PASSWD_CONTENT = (
    "root:x:0:0:root:/root:/bin/bash\n"
    "user1:x:1001:1001::/home/user1:/bin/bash\n"
)


def make_file(content=''):
    handle = MagicMock()
    handle.read.return_value = content
    handle.readlines.return_value = content.splitlines(True)
    handle.__iter__.return_value = iter(content.splitlines(True))
    handle.__enter__.return_value = handle
    file_mock = MagicMock()
    file_mock.__enter__.return_value = handle
    file_mock.__exit__.return_value = False
    return file_mock


def open_router(files):
    def _open(path, *args, **kwargs):
        if path not in files:
            raise AssertionError("unexpected open call: %s" % path)
        return files[path]
    return _open


class TestC02211_firstloginpassword(unittest.TestCase):

    def setUp(self):
        C02211_module.RESULT_FILE = 'check_result.relt'

    @patch('secScanner.enhance.euler.check.C02211_firstloginpassword.os.path.exists')
    @patch('builtins.open')
    @patch('secScanner.enhance.euler.check.C02211_firstloginpassword.InsertSection')
    @patch('secScanner.enhance.euler.check.C02211_firstloginpassword.Display')
    @patch('secScanner.enhance.euler.check.C02211_firstloginpassword.logger')
    def test_user_password_not_expired_warning(self, mock_logger, mock_Display, mock_InsertSection,
                                               mock_open, mock_exists):
        # Mock test setup.
        passwd = make_file(PASSWD_CONTENT)
        shadow = make_file(
            "root:$6$roothash:19000:0:90:7:::\n"
            "user1:$6$hash1:19000:0:90:7:::\n"
        )
        result = make_file('')
        mock_open.side_effect = open_router({
            '/etc/passwd': passwd,
            '/etc/shadow': shadow,
            'check_result.relt': result,
        })
        mock_exists.return_value = True

        # Mock test setup.
        C02211_firstloginpassword()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with(
            "check that accounts are forced to change the password at first login")
        mock_open.assert_any_call('check_result.relt', 'a', encoding='utf-8')
        result.__enter__.return_value.write.assert_called_once_with('\nC02211\n')
        mock_logger.warning.assert_any_call('WRN_C02211_01: %s', WRN_C02211_01)
        mock_logger.warning.assert_any_call('SUG_C02211_01: %s', SUG_C02211_01)
        mock_Display.assert_called_once_with(
            "- Password of users user1 is not set to expired...", "WARNING")

    @patch('secScanner.enhance.euler.check.C02211_firstloginpassword.os.path.exists')
    @patch('builtins.open')
    @patch('secScanner.enhance.euler.check.C02211_firstloginpassword.InsertSection')
    @patch('secScanner.enhance.euler.check.C02211_firstloginpassword.Display')
    @patch('secScanner.enhance.euler.check.C02211_firstloginpassword.logger')
    def test_all_users_expired_ok(self, mock_logger, mock_Display, mock_InsertSection, mock_open, mock_exists):
        # Mock test setup.
        passwd = make_file(PASSWD_CONTENT)
        shadow = make_file(
            "root:$6$roothash:19000:0:90:7:::\n"
            "user1:$6$hash1:0:0:90:7:::\n"
        )
        mock_open.side_effect = open_router({
            '/etc/passwd': passwd,
            '/etc/shadow': shadow,
        })
        mock_exists.return_value = True

        # Mock test setup.
        C02211_firstloginpassword()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with(
            "check that accounts are forced to change the password at first login")
        mock_logger.info.assert_called_once_with(
            "all normal users are forced to change the password at first login, checking ok")
        mock_Display.assert_called_once_with(
            "- All normal users are forced to change the password at first login...", "OK")

    @patch('secScanner.enhance.euler.check.C02211_firstloginpassword.os.path.exists')
    @patch('builtins.open')
    @patch('secScanner.enhance.euler.check.C02211_firstloginpassword.InsertSection')
    @patch('secScanner.enhance.euler.check.C02211_firstloginpassword.Display')
    @patch('secScanner.enhance.euler.check.C02211_firstloginpassword.logger')
    def test_locked_and_empty_password_skipped_ok(self, mock_logger, mock_Display, mock_InsertSection,
                                                  mock_open, mock_exists):
        """边界：锁定、星号与空密码用户不参与判定，即使 lastchg 非 0 也应为 OK"""
        # Mock test setup.
        passwd = make_file(
            "root:x:0:0:root:/root:/bin/bash\n"
            "user1:x:1001:1001::/home/user1:/bin/bash\n"
            "user2:x:1002:1002::/home/user2:/bin/bash\n"
            "user3:x:1003:1003::/home/user3:/bin/bash\n"
        )
        shadow = make_file(
            "user1:!:19000:0:90:7:::\n"
            "user2:*:19000:0:90:7:::\n"
            "user3::19000:0:90:7:::\n"
        )
        mock_open.side_effect = open_router({
            '/etc/passwd': passwd,
            '/etc/shadow': shadow,
        })
        mock_exists.return_value = True

        # Mock test setup.
        C02211_firstloginpassword()

        # Mock test setup.
        mock_Display.assert_called_once_with(
            "- All normal users are forced to change the password at first login...", "OK")

    @patch('secScanner.enhance.euler.check.C02211_firstloginpassword.os.path.exists')
    @patch('builtins.open')
    @patch('secScanner.enhance.euler.check.C02211_firstloginpassword.InsertSection')
    @patch('secScanner.enhance.euler.check.C02211_firstloginpassword.Display')
    @patch('secScanner.enhance.euler.check.C02211_firstloginpassword.logger')
    def test_passwd_or_shadow_missing_skipping(self, mock_logger, mock_Display, mock_InsertSection,
                                               mock_open, mock_exists):
        """边界：/etc/passwd 或 /etc/shadow 缺失时应跳过并写入结果文件"""
        # Mock test setup.
        passwd = make_file(PASSWD_CONTENT)
        result = make_file('')
        mock_open.side_effect = open_router({
            '/etc/passwd': passwd,
            'check_result.relt': result,
        })
        mock_exists.side_effect = lambda path: path == '/etc/passwd'

        # Mock test setup.
        C02211_firstloginpassword()

        # Mock test setup.
        mock_open.assert_any_call('check_result.relt', 'a', encoding='utf-8')
        result.__enter__.return_value.write.assert_called_once_with('\nC02211\n')
        mock_logger.warning.assert_any_call("WRN_C02211: /etc/passwd or /etc/shadow %s", WRN_no_file)
        mock_logger.warning.assert_any_call("SUG_C02211: /etc/passwd or /etc/shadow %s", SUG_no_file)
        mock_Display.assert_called_once_with(
            "- Config file: /etc/passwd or /etc/shadow not found...", "SKIPPING")


if __name__ == '__main__':
    unittest.main()
