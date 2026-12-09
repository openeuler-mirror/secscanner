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
import secScanner.enhance.euler.set.S02211_firstloginpassword as S02211_module
from secScanner.enhance.euler.set.S02211_firstloginpassword import S02211_firstloginpassword  # Mock test setup.

PASSWD_CONTENT = (
    "root:x:0:0:root:/root:/bin/bash\n"
    "user1:x:1001:1001::/home/user1:/bin/bash\n"
)
SHADOW_BAD = (
    "root:$6$roothash:19000:0:90:7:::\n"
    "user1:$6$hash1:19000:0:90:7:::\n"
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


class TestS02211_firstloginpassword(unittest.TestCase):

    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.os.path.exists')
    @patch('builtins.open')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.InsertSection')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.Display')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.logger')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.seconf.get')
    def test_config_disabled_skipping(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection,
                                      mock_open, mock_exists, mock_getstatusoutput):
        # Mock test setup.
        mock_seconf_get.return_value = 'no'

        # Mock test setup.
        S02211_firstloginpassword()

        # Mock test setup.
        mock_seconf_get.assert_called_once_with('euler', 'set_firstloginpassword')
        mock_InsertSection.assert_called_once_with(
            "set accounts to be forced to change the password at first login...")
        mock_Display.assert_called_once_with(
            "- Skip set accounts to change the password at first login...", "SKIPPING")
        mock_open.assert_not_called()
        mock_getstatusoutput.assert_not_called()

    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.os.path.exists')
    @patch('builtins.open')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.InsertSection')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.Display')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.logger')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.seconf.get')
    def test_expire_password_success_finished(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection,
                                              mock_open, mock_exists, mock_getstatusoutput):
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_open.side_effect = open_router({
            '/etc/passwd': make_file(PASSWD_CONTENT),
            '/etc/shadow': make_file(SHADOW_BAD),
        })
        mock_exists.return_value = True
        mock_getstatusoutput.return_value = (0, '')

        # Mock test setup.
        S02211_firstloginpassword()

        # Mock test setup.
        mock_seconf_get.assert_called_once_with('euler', 'set_firstloginpassword')
        mock_InsertSection.assert_called_once_with(
            "set accounts to be forced to change the password at first login...")
        mock_getstatusoutput.assert_called_once_with('passwd -e user1')
        mock_logger.info.assert_any_call("expire the password of user1 successfully")
        mock_Display.assert_called_once_with(
            "- Set accounts to change the password at first login...", "FINISHED")

    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.os.path.exists')
    @patch('builtins.open')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.InsertSection')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.Display')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.logger')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.seconf.get')
    def test_expire_password_failed(self, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection,
                                    mock_open, mock_exists, mock_getstatusoutput):
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_open.side_effect = open_router({
            '/etc/passwd': make_file(PASSWD_CONTENT),
            '/etc/shadow': make_file(SHADOW_BAD),
        })
        mock_exists.return_value = True
        mock_getstatusoutput.return_value = (1, 'passwd: failed')

        # Mock test setup.
        S02211_firstloginpassword()

        # Mock test setup.
        mock_getstatusoutput.assert_called_once_with('passwd -e user1')
        mock_logger.warning.assert_any_call("expire the password of user1 failed: passwd: failed")
        mock_logger.warning.assert_any_call("set accounts to change the password at first login failed")
        mock_Display.assert_called_once_with(
            "- Set accounts to change the password at first login...", "FAILED")

    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.os.path.exists')
    @patch('builtins.open')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.InsertSection')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.Display')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.logger')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.seconf.get')
    def test_all_users_already_expired_skipping(self, mock_seconf_get, mock_logger, mock_Display,
                                                mock_InsertSection, mock_open, mock_exists,
                                                mock_getstatusoutput):
        """边界：普通用户密码均已过期时无需执行 passwd -e，应视为 SKIPPING"""
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_open.side_effect = open_router({
            '/etc/passwd': make_file(PASSWD_CONTENT),
            '/etc/shadow': make_file(
                "root:$6$roothash:19000:0:90:7:::\n"
                "user1:$6$hash1:0:0:90:7:::\n"
            ),
        })
        mock_exists.return_value = True

        # Mock test setup.
        S02211_firstloginpassword()

        # Mock test setup.
        mock_getstatusoutput.assert_not_called()
        mock_logger.info.assert_called_once_with(
            "all normal users are already forced to change the password at first login")
        mock_Display.assert_called_once_with(
            "- Already set accounts to change the password at first login...", "SKIPPING")

    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.os.path.exists')
    @patch('builtins.open')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.InsertSection')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.Display')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.logger')
    @patch('secScanner.enhance.euler.set.S02211_firstloginpassword.seconf.get')
    def test_passwd_or_shadow_missing_failed(self, mock_seconf_get, mock_logger, mock_Display,
                                             mock_InsertSection, mock_open, mock_exists,
                                             mock_getstatusoutput):
        """边界：/etc/passwd 或 /etc/shadow 缺失时应为 FAILED"""
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_exists.side_effect = lambda path: path == '/etc/passwd'

        # Mock test setup.
        S02211_firstloginpassword()

        # Mock test setup.
        mock_getstatusoutput.assert_not_called()
        mock_logger.warning.assert_called_once_with("file /etc/passwd or /etc/shadow does not exist")
        mock_Display.assert_called_once_with(
            "- File /etc/passwd or /etc/shadow does not exist...", "FAILED")


if __name__ == '__main__':
    unittest.main()
