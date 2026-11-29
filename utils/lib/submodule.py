#!/usr/bin/env python3
# -*- coding: utf-8 -*-
##
# @file submodule.py
# @brief Object-oriented Submodule Manager supporting discrete actions and json matrices.
#
# SPDX-FileCopyrightText: 2026 INFRA7 Serviços em TI
# SPDX-License-Identifier: GPL-2.0-or-later
##

import argparse
import json
import subprocess
import sys
import shutil
from pathlib import Path

from kuatiar import ConsoleReporter


class SubmoduleError(Exception):
    """Custom exception layer for submodule orchestration failures."""
    pass


class SubmoduleModel:
    """Data abstraction structure representing a single submodule footprint."""

    def __init__(self, name: str, path: str, repository: str, ref: str = "main", folder: str = "all"):
        base_dir = Path.cwd().resolve()
        target_path = (base_dir / path).resolve()

        if not str(target_path).startswith(str(base_dir) + "/"):
            raise SubmoduleError(f"Security error: Path '{path}' escapes workspace directory.")

        if not name or ".." in name or name.startswith("/"):
            raise SubmoduleError(f"Security error: Invalid submodule name '{name}'.")

        self.name = name
        self.path = Path(path)
        self.repository = repository
        self.ref = ref
        self.folder = folder


class SubmoduleManager:
    """Core domain service handling multi-repository lifecycle synchronization."""

    def __init__(self, ui: ConsoleReporter):
        self.ui = ui

    @staticmethod
    def run_cmd(cmd: list[str], cwd=None) -> str:
        """Executes a command safely without invoking a shell."""
        result = subprocess.run(cmd, shell=False, cwd=cwd, text=True, capture_output=True)
        if result.returncode != 0:
            error_msg = result.stderr.strip() if result.stderr else f"Exit code {result.returncode}"
            raise SubmoduleError(f"Command failed: {' '.join(cmd)} -> {error_msg}")
        return result.stdout.strip()

    @staticmethod
    def is_valid_sha1(hex_str: str) -> bool:
        """Validates if a targeted reference conforms to a hexadecimal SHA-1 string."""
        clean_str = hex_str.strip()
        return len(clean_str) >= 7 and all(c in "0123456789abcdefABCDEF" for c in clean_str)

    def _get_configured_map(self) -> dict[str, str]:
        """Returns a dict mapping {submodule_name: path} from .gitmodules."""
        if not Path(".gitmodules").exists():
            return {}

        res = subprocess.run(
            ["git", "config", "--file", ".gitmodules", "--get-regexp", r"^submodule\..*\.path$"],
            shell=False, text=True, capture_output=True
        )
        if res.returncode != 0 or not res.stdout.strip():
            return {}

        configured = {}
        for line in res.stdout.strip().splitlines():
            parts = line.split(" ", 1)
            if len(parts) == 2:
                name = parts[0].removeprefix("submodule.").removesuffix(".path")
                configured[name] = parts[1]
        return configured

    def add(self, sub: SubmoduleModel):
        """Maps and provisions an independent cloned slice into the repository tree."""
        self.ui.item(f"Mapping submodule '[object]{sub.name}[/object]' into '[folder]{sub.path}[/folder]'...")
        git_dir = Path(".git") / "modules" / sub.name

        match (git_dir.exists(), sub.path.exists()):
            case (True, False):
                self.ui.item("Metadata found, but working tree missing. Re-linking...", nested=True)
                sub.path.mkdir(parents=True, exist_ok=True)
                rel_gitdir = Path(*([".."] * len(sub.path.parts))) / ".git" / "modules" / sub.name
                (sub.path / ".git").write_text(f"gitdir: {rel_gitdir}\n", encoding="utf-8")
            case (False, _):
                self.ui.item("Cloning remote metadata directly to git storage (no-checkout)...", nested=True)
                git_dir.parent.mkdir(parents=True, exist_ok=True)
                self.run_cmd([
                    "git", "clone", "--no-checkout",
                    "--separate-git-dir", str(git_dir),
                    sub.repository, str(sub.path)
                ])

        self.run_cmd(["git", "config", "--file", ".gitmodules", f"submodule.{sub.name}.path", str(sub.path)])
        self.run_cmd(["git", "config", "--file", ".gitmodules", f"submodule.{sub.name}.url", sub.repository])
        self.run_cmd(["git", "config", "--file", ".gitmodules", f"submodule.{sub.name}.ref", sub.ref])
        self.run_cmd(["git", "config", "--file", ".gitmodules", f"submodule.{sub.name}.folder", sub.folder])
        self.run_cmd(["git", "config", "--file", ".gitmodules", f"submodule.{sub.name}.ignore", "all"])
        self.run_cmd(["git", "config", f"submodule.{sub.name}.url", sub.repository])
        self.run_cmd(["git", "config", f"submodule.{sub.name}.ref", sub.ref])

        self.ui.item("Fetching remote references...", nested=True)
        self.run_cmd(["git", "fetch", "--tags", "origin"], cwd=sub.path)

        if self.is_valid_sha1(sub.ref):
            self.run_cmd(["git", "checkout", "--force", sub.ref], cwd=sub.path)
        else:
            check_branch = subprocess.run(
                ["git", "ls-remote", "--heads", "origin", sub.ref],
                shell=False, capture_output=True, text=True, cwd=sub.path
            )
            if check_branch.stdout.strip():
                self.run_cmd(["git", "checkout", "-B", sub.ref, f"origin/{sub.ref}"], cwd=sub.path)
            else:
                self.run_cmd(["git", "checkout", "--force", sub.ref], cwd=sub.path)

        match sub.folder.lower():
            case "all" | "":
                self.run_cmd(["git", "read-tree", "-mu", "HEAD"], cwd=sub.path)
            case _:
                self.run_cmd(["git", "read-tree", "-m", "-u", f"HEAD:{sub.folder}"], cwd=sub.path)

        self.run_cmd(["git", "add", ".gitmodules", str(sub.path)])
        self.ui.status("success", f"Submodule '[object]{sub.name}[/object]' configured successfully.", ilevel=2)

    def update(self, local_path: str):
        """Synchronizes and updates the target tracking node reference."""
        configured = self._get_configured_map()
        sub_name = next((k for k, v in configured.items() if v == str(local_path)), None)

        if not sub_name or not Path(local_path).exists():
            raise SubmoduleError(f"Submodule at path '{local_path}' is not initialized or invalid.")

        self.ui.item(f"Synchronizing submodule '[object]{sub_name}[/object]'...")
        target_ref = self.run_cmd(["git", "config", "--file", ".gitmodules", f"submodule.{sub_name}.ref"])
        self.run_cmd(["git", "fetch", "--tags", "origin"], cwd=local_path)

        if self.is_valid_sha1(target_ref):
            self.run_cmd(["git", "checkout", "--force", target_ref], cwd=local_path)
        else:
            check_branch = subprocess.run(
                ["git", "ls-remote", "--heads", "origin", target_ref],
                shell=False, capture_output=True, text=True, cwd=local_path
            )
            if check_branch.stdout.strip():
                self.run_cmd(["git", "checkout", "-B", target_ref, f"origin/{target_ref}"], cwd=local_path)
            else:
                self.run_cmd(["git", "checkout", "--force", target_ref], cwd=local_path)

        check_folder = subprocess.run(
            ["git", "config", "--file", ".gitmodules", f"submodule.{sub_name}.folder"],
            shell=False, capture_output=True, text=True
        )
        remote_folder = check_folder.stdout.strip() if check_folder.returncode == 0 else "all"

        match remote_folder.lower():
            case "all" | "":
                self.run_cmd(["git", "read-tree", "-mu", "HEAD"], cwd=local_path)
            case _:
                self.run_cmd(["git", "read-tree", "-m", "-u", f"HEAD:{remote_folder}"], cwd=local_path)

        self.ui.status("success", f"Synchronization completed for target '[object]{sub_name}[/object]'.", ilevel=2)

    def remove(self, name: str | None, local_path: str):
        """Expunges layout components and purges metadata containers completely."""
        sub_path = Path(local_path)
        configured = self._get_configured_map()
        sub_name = name or next((k for k, v in configured.items() if v == str(sub_path)), sub_path.name)

        self.ui.item(f"Removing submodule mapping: [object]{sub_name}[/object]")

        subprocess.run(["git", "rm", "--cached", "-f", str(sub_path)], shell=False, capture_output=True)
        subprocess.run(["git", "config", "--file", ".gitmodules", "--remove-section", f"submodule.{sub_name}"], shell=False, capture_output=True)
        subprocess.run(["git", "config", "--remove-section", f"submodule.{sub_name}"], shell=False, capture_output=True)

        if sub_path.exists() or subprocess.run(["git", "ls-files", "--error-unmatch", str(sub_path)], shell=False, capture_output=True).returncode == 0:
            subprocess.run(["git", "rm", "-rf", str(sub_path)], shell=False, capture_output=True)

        if sub_path.is_dir():
            shutil.rmtree(sub_path, ignore_errors=True)

        git_internal_dir = (Path(".git") / "modules" / sub_name).resolve()
        modules_root = (Path(".git") / "modules").resolve()
        if str(git_internal_dir).startswith(str(modules_root) + "/") and git_internal_dir.exists():
            shutil.rmtree(git_internal_dir, ignore_errors=True)

        if Path(".gitmodules").exists() and Path(".gitmodules").stat().st_size == 0:
            Path(".gitmodules").unlink()

        self.ui.status("success", f"Submodule '[object]{sub_name}[/object]' completely expunged.", ilevel=2)

    def list_configured(self):
        """Extracts and prints all tracked submodules directly from the .gitmodules state."""
        configured = self._get_configured_map()
        if not configured:
            self.ui.status("notice", "No configured submodules found in .gitmodules.")
            return []

        self.ui.item("Looking for configured GIT submodules...")
        result = []
        for name, val in configured.items():
            result.append({"name": name, "path": val})
            self.ui.status("info", f"Node [object]{name}[/object] mapped at [folder]{val}[/folder].", ilevel=2)
        return result

    def prune_obsolete_against_manifest(self, manifest_submodules: list[dict]):
        """Compares current tree against the json list and prunes anything missing from it."""
        manifest_names = {item.get("name") for item in manifest_submodules if "name" in item}
        for active_name, path_to_remove in self._get_configured_map().items():
            if active_name not in manifest_names:
                self.remove(active_name, path_to_remove)

    def sync_config(self, config_file_path: str, action: str, prune: bool = False):
        """Processes the submodules layout matrix executing strictly requested explicit actions."""
        config_path = Path(config_file_path)
        if not config_path.exists():
            raise SubmoduleError(f"Target manifest definition descriptor missing: {config_file_path}")

        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        manifest_submodules = data.get("submodules", [])
        current_configured = self._get_configured_map()

        match action.lower().strip():
            case "add":
                for item in manifest_submodules:
                    name = item.get("name")
                    if name not in current_configured:
                        sub_model = SubmoduleModel(
                            name, item.get("path"), item.get("repository"),
                            item.get("ref", "main"), item.get("folder", "all")
                        )
                        self.add(sub_model)

            case "update":
                if prune:
                    self.prune_obsolete_against_manifest(manifest_submodules)
                for item in manifest_submodules:
                    name = item.get("name")
                    if name in current_configured:
                        sub_model = SubmoduleModel(
                            name, item.get("path"), item.get("repository"),
                            item.get("ref", "main"), item.get("folder", "all")
                        )
                        self.run_cmd(["git", "config", "--file", ".gitmodules", f"submodule.{name}.ref", sub_model.ref])
                        self.run_cmd(["git", "config", "--file", ".gitmodules", f"submodule.{name}.folder", sub_model.folder])
                        self.update(str(sub_model.path))

            case "remove":
                for item in manifest_submodules:
                    name = item.get("name")
                    if name in current_configured:
                        self.remove(name, current_configured[name])

            case _:
                raise SubmoduleError(f"Unsupported manual configuration routine action: '{action}'")


def main():
    ui = ConsoleReporter()
    parser = argparse.ArgumentParser(description="Object-oriented structural Git submodule manager.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_add = subparsers.add_parser("add")
    p_add.add_argument("-R", "--repository", required=True, help="Remote repository URL")
    p_add.add_argument("-f", "--folder", default="all", help="Remote folder path to slice")
    p_add.add_argument("-r", "--ref", default="main", help="Target git branch, tag or commit SHA-1")
    p_add.add_argument("-n", "--name", help="Submodule semantic signature name")
    p_add.add_argument("path", help="Local tracking layout directory path")

    p_update = subparsers.add_parser("update")
    p_update.add_argument("path", help="Local tracking directory path to synchronize")

    p_remove = subparsers.add_parser("remove")
    p_remove.add_argument("-n", "--name", help="Submodule semantic signature name")
    p_remove.add_argument("path", help="Local tracking layout directory path")

    subparsers.add_parser("list")

    p_config = subparsers.add_parser("config")
    p_config.add_argument("-c", "--config", required=True, dest="cfgfile", help="Path to targeted submodules JSON file")
    p_config.add_argument("--prune", action="store_true", help="Remove configured submodules absent from manifest")
    p_config.add_argument("action", choices=["add", "update", "remove"], help="Explicit positional target action")

    args = parser.parse_args()
    mgr = SubmoduleManager(ui)

    try:
        match args.command:
            case "add":
                model = SubmoduleModel(args.name if args.name else Path(args.path).name, args.path, args.repository, args.ref, args.folder)
                mgr.add(model)
            case "update":
                mgr.update(args.path)
            case "remove":
                mgr.remove(args.name, args.path)
            case "list":
                mgr.list_configured()
            case "config":
                mgr.sync_config(args.cfgfile, args.action, prune=args.prune)
    except SubmoduleError as err:
        ui.status("error", str(err))
        sys.exit(1)


if __name__ == "__main__":
    main()

