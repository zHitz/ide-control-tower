#!/usr/bin/env python3
import os
import sys
import argparse
import shutil
import subprocess
from pathlib import Path

def setup_workspace(project_root: Path, agent_name: str, temp_root: Path):
    """
    Sets up the workspace for a single agent using the Symlink Workspace Overlay strategy.

    Args:
        project_root (Path): The real project root directory.
        agent_name (str): The name of the agent.
        temp_root (Path): The root directory for temporary workspaces.

    Returns:
        Path: The path to the created symlink (the workspace root for the agent).
    """
    # 1. Create the agent-specific temp directory: TEMP/WP_<AGENT>
    agent_workspace_dir = temp_root / f"WP_{agent_name}"

    try:
        agent_workspace_dir.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        print(f"Error creating directory {agent_workspace_dir}: {e}", file=sys.stderr)
        return None

    # 2. Define the symlink path: TEMP/WP_<AGENT>/WORK
    symlink_path = agent_workspace_dir / "WORK"

    # 3. Create the symlink pointing to project_root
    try:
        if symlink_path.exists() or symlink_path.is_symlink():
            # If it exists (even as a broken symlink), remove it to ensure it points to the correct location
            if symlink_path.is_dir() and not symlink_path.is_symlink():
                print(f"Warning: {symlink_path} exists and is a real directory. Skipping to avoid data loss.", file=sys.stderr)
                return None
            symlink_path.unlink()

        # os.symlink(target, link_name) -> link_name points to target
        # On Windows, this requires Developer Mode or Admin privileges usually.
        os.symlink(project_root.resolve(), symlink_path)

    except OSError as e:
        print(f"Error creating symlink {symlink_path} -> {project_root}: {e}", file=sys.stderr)
        return None

    return symlink_path

def main():
    parser = argparse.ArgumentParser(description="AntiGravity IDE Workspace Setup & Launcher")
    parser.add_argument("--project", "-p", required=True, type=Path, help="Path to the shared project root (Source of Truth)")
    parser.add_argument("--agents", "-a", nargs="+", required=True, help="List of agent names")
    parser.add_argument("--temp", "-t", type=Path, default=Path("/tmp/antigravity_workspaces"), help="Path to the temporary workspace root")
    parser.add_argument("--launch", action="store_true", help="Attempt to actually execute the antigravity command (if available)")

    args = parser.parse_args()

    project_root = args.project.resolve()
    if not project_root.exists():
        print(f"Error: Project root '{project_root}' does not exist.", file=sys.stderr)
        sys.exit(1)

    print(f"Initializing workspaces for project: {project_root}")
    print(f"Temp root: {args.temp}")

    for agent in args.agents:
        workspace_path = setup_workspace(project_root, agent, args.temp)

        if workspace_path:
            # Quote the path for display purposes to handle spaces
            cmd_display = f'antigravity "{workspace_path}"'
            print(f"\n[Agent: {agent}] Setup complete.")
            print(f"Command: {cmd_display}")

            if args.launch:
                if shutil.which("antigravity"):
                    print(f"Launching {cmd_display}...")
                    try:
                        # Use Popen to launch without blocking and avoid shell interpretation issues
                        subprocess.Popen(["antigravity", str(workspace_path)])
                    except OSError as e:
                        print(f"Error launching antigravity: {e}", file=sys.stderr)
                else:
                    print("Warning: 'antigravity' command not found in PATH. Skipping launch.")
        else:
            print(f"\n[Agent: {agent}] Setup failed.")

if __name__ == "__main__":
    main()
