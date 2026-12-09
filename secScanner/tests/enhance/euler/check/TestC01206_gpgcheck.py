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
import os
import secScanner
from secScanner.lib.textInfo_euler import *
from secScanner.enhance.euler.check.C01206_gpgcheck import C01206_gpgcheck  # Mock test setup.

class TestC01206_gpgcheck(unittest.TestCase):

    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.os.listdir')
    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.os.path.isdir')
    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.InsertSection')
    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.Display')
    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.logger')
    @patch('builtins.open', new_callable=mock_open, read_data="[base]\nname=base\n")
    def test_gpgcheck_missing_warning(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput, mock_isdir, mock_listdir):
        # Mock test setup.
        mock_isdir.return_value = True
        mock_listdir.return_value = ['a.repo']
        mock_getstatusoutput.return_value = (0, 'gpg-pubkey-1234')

        # Mock test setup.
        secScanner.enhance.euler.check.C01206_gpgcheck.RESULT_FILE = "check_result.relt"

        # Mock test setup.
        C01206_gpgcheck()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Check whether the yum repository configuration enables GPG check")
        mock_getstatusoutput.assert_called_once_with('rpm -qa gpg-pubkey*')
        repo_file = os.path.join('/etc/yum.repos.d', 'a.repo')
        mock_file.assert_any_call(repo_file, 'r', encoding="utf-8")
        mock_file.assert_any_call("check_result.relt", "a", encoding="utf-8")
        mock_file().write.assert_called_once_with("\nC01206\n")
        mock_logger.warning.assert_any_call("WRN_C01206: %s", WRN_C01206)
        mock_logger.warning.assert_any_call("SUG_C01206: %s", SUG_C01206)
        mock_Display.assert_any_call("- Check the gpgcheck=1 is not set in %s..." % [repo_file], "WARNING")

    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.os.listdir')
    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.os.path.isdir')
    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.InsertSection')
    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.Display')
    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.logger')
    @patch('builtins.open', new_callable=mock_open, read_data="[base]\ngpgcheck=1\ngpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY\n")
    def test_all_repo_files_gpgcheck_ok(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput, mock_isdir, mock_listdir):
        # Mock test setup.
        mock_isdir.return_value = True
        mock_listdir.return_value = ['a.repo']
        mock_getstatusoutput.return_value = (0, '')

        # Mock test setup.
        C01206_gpgcheck()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Check whether the yum repository configuration enables GPG check")
        mock_logger.info.assert_any_call("All repo configuration files are set with gpgcheck=1, checking ok")
        mock_Display.assert_any_call("- Check all the repo configuration files are set with gpgcheck=1...", "OK")
        mock_file().write.assert_not_called()

    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.os.listdir')
    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.os.path.isdir')
    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.InsertSection')
    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.Display')
    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_no_repo_file_skipping(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput, mock_isdir, mock_listdir):
        """边界：目录存在但没有 .repo 文件，应跳过且不读写任何文件"""
        # Mock test setup.
        mock_isdir.return_value = True
        mock_listdir.return_value = ['readme.txt']

        # Mock test setup.
        C01206_gpgcheck()

        # Mock test setup.
        mock_InsertSection.assert_called_once_with("Check whether the yum repository configuration enables GPG check")
        mock_logger.info.assert_called_once_with("No repo configuration file found in /etc/yum.repos.d")
        mock_Display.assert_called_once_with("- No repo configuration file found in /etc/yum.repos.d...", "SKIPPING")
        mock_getstatusoutput.assert_not_called()
        mock_file.assert_not_called()

    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.os.listdir')
    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.os.path.isdir')
    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.subprocess.getstatusoutput')
    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.InsertSection')
    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.Display')
    @patch('secScanner.enhance.euler.check.C01206_gpgcheck.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_repos_dir_missing_warning(self, mock_file, mock_logger, mock_Display, mock_InsertSection, mock_getstatusoutput, mock_isdir, mock_listdir):
        """边界：/etc/yum.repos.d 不存在，应记录告警并写入结果文件"""
        # Mock test setup.
        mock_isdir.return_value = False

        # Mock test setup.
        secScanner.enhance.euler.check.C01206_gpgcheck.RESULT_FILE = "check_result.relt"

        # Mock test setup.
        C01206_gpgcheck()

        # Mock test setup.
        mock_file.assert_any_call("check_result.relt", "a", encoding="utf-8")
        mock_file().write.assert_called_once_with("\nC01206\n")
        mock_logger.warning.assert_any_call("WRN_C01206: /etc/yum.repos.d %s" % WRN_no_file)
        mock_logger.warning.assert_any_call("SUG_C01206: /etc/yum.repos.d %s" % SUG_no_file)
        mock_Display.assert_any_call("- Config file: /etc/yum.repos.d not found...", "SKIPPING")

if __name__ == '__main__':
    unittest.main()
