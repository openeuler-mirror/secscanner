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
from secScanner.enhance.euler.set.S01206_gpgcheck import S01206_gpgcheck  # Mock test setup.

class TestS01206_gpgcheck(unittest.TestCase):

    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.set_repo_gpgcheck')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.shutil.copy2')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.add_bak_file')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.os.path.exists')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.os.listdir')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.os.path.isdir')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.InsertSection')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.Display')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.logger')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.seconf.get')
    @patch('builtins.open', new_callable=mock_open)
    def test_config_disabled_skipping(self, mock_file, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_isdir, mock_listdir, mock_exists, mock_add_bak_file, mock_copy2, mock_set_repo_gpgcheck):
        # Mock test setup.
        mock_seconf_get.return_value = 'no'

        # Mock test setup.
        S01206_gpgcheck()

        # Mock test setup.
        mock_seconf_get.assert_called_once_with('euler', 'set_gpgcheck')
        mock_InsertSection.assert_called_once_with("Set gpgcheck=1 for the yum repository configuration...")
        mock_Display.assert_called_once_with("- Skip set gpgcheck=1 for the yum repository configuration...", "SKIPPING")
        mock_set_repo_gpgcheck.assert_not_called()
        mock_file.assert_not_called()

    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.shutil.copy2')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.add_bak_file')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.os.path.exists')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.os.listdir')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.os.path.isdir')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.InsertSection')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.Display')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.logger')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.seconf.get')
    @patch('builtins.open', new_callable=mock_open, read_data="[base]\ngpgcheck=1\n")
    def test_already_set_skipping(self, mock_file, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_isdir, mock_listdir, mock_exists, mock_add_bak_file, mock_copy2):
        """边界：repo 文件已设置 gpgcheck=1，无需修改应跳过"""
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_isdir.return_value = True
        mock_listdir.return_value = ['a.repo']

        # Mock test setup.
        S01206_gpgcheck()

        # Mock test setup.
        repo_file = os.path.join('/etc/yum.repos.d', 'a.repo')
        mock_file.assert_any_call(repo_file, 'r', encoding="utf-8")
        mock_add_bak_file.assert_not_called()
        mock_copy2.assert_not_called()
        mock_logger.info.assert_any_call("All repo files are already set with gpgcheck=1, no need to fix")
        mock_Display.assert_called_once_with("- All repo files are already set with gpgcheck=1...", "SKIPPING")

    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.shutil.copy2')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.add_bak_file')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.os.path.exists')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.os.listdir')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.os.path.isdir')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.InsertSection')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.Display')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.logger')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.seconf.get')
    @patch('builtins.open', new_callable=mock_open, read_data="[base]\nname=base\n")
    def test_set_gpgcheck_finished(self, mock_file, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_isdir, mock_listdir, mock_exists, mock_add_bak_file, mock_copy2):
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_isdir.return_value = True
        mock_listdir.return_value = ['a.repo']
        mock_exists.return_value = True

        # Mock test setup.
        S01206_gpgcheck()

        # Mock test setup.
        repo_file = os.path.join('/etc/yum.repos.d', 'a.repo')
        mock_file.assert_any_call(repo_file, 'r', encoding="utf-8")
        mock_file.assert_any_call(repo_file, 'w', encoding="utf-8")
        mock_file().writelines.assert_called_once_with(['[base]\n', 'name=base\n', 'gpgcheck=1\n'])
        mock_add_bak_file.assert_called_once_with(repo_file + '_bak')
        mock_copy2.assert_not_called()
        mock_Display.assert_called_once_with("- Set gpgcheck=1 for the yum repository configuration...", "FINISHED")

    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.set_repo_gpgcheck')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.shutil.copy2')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.add_bak_file')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.os.path.exists')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.os.listdir')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.os.path.isdir')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.InsertSection')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.Display')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.logger')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.seconf.get')
    @patch('builtins.open', new_callable=mock_open)
    def test_set_gpgcheck_failed(self, mock_file, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_isdir, mock_listdir, mock_exists, mock_add_bak_file, mock_copy2, mock_set_repo_gpgcheck):
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_isdir.return_value = True
        mock_listdir.return_value = ['a.repo']
        mock_set_repo_gpgcheck.side_effect = Exception('write denied')

        # Mock test setup.
        S01206_gpgcheck()

        # Mock test setup.
        repo_file = os.path.join('/etc/yum.repos.d', 'a.repo')
        mock_logger.error.assert_called_once_with("Error setting gpgcheck=1 for %s: write denied" % repo_file)
        mock_logger.warning.assert_called_once_with("Failed to set gpgcheck=1 for the repo files: %s" % [repo_file])
        mock_Display.assert_called_once_with("- Set gpgcheck=1 for the yum repository configuration...", "FAILED")

    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.set_repo_gpgcheck')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.shutil.copy2')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.add_bak_file')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.os.path.exists')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.os.listdir')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.os.path.isdir')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.InsertSection')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.Display')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.logger')
    @patch('secScanner.enhance.euler.set.S01206_gpgcheck.seconf.get')
    @patch('builtins.open', new_callable=mock_open)
    def test_repos_dir_missing_skipping(self, mock_file, mock_seconf_get, mock_logger, mock_Display, mock_InsertSection, mock_isdir, mock_listdir, mock_exists, mock_add_bak_file, mock_copy2, mock_set_repo_gpgcheck):
        """边界：/etc/yum.repos.d 不存在，应跳过且不处理任何 repo 文件"""
        # Mock test setup.
        mock_seconf_get.return_value = 'yes'
        mock_isdir.return_value = False

        # Mock test setup.
        S01206_gpgcheck()

        # Mock test setup.
        mock_logger.warning.assert_called_once_with("/etc/yum.repos.d does not exist")
        mock_Display.assert_called_once_with("- Config file: /etc/yum.repos.d not found...", "SKIPPING")
        mock_set_repo_gpgcheck.assert_not_called()
        mock_file.assert_not_called()

if __name__ == '__main__':
    unittest.main()
