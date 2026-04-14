"""
Interactive demo — great for Loom recording.
Presents a menu of pre-defined IT tasks to run.

Usage:
    python agent/demo.py
"""

import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from it_agent import run_agent

DEMO_TASKS = [
    ("Reset password for john@company.com",
     "reset password for john@company.com"),

    ("Create new user sarah@company.com (Viewer, Basic)",
     "create a new user with name Sarah Johnson, email sarah@company.com, role Viewer, and Basic license"),

    ("Check if mike@company.com exists — if not, create & assign Enterprise license",
     "check if mike@company.com exists in the system. If the user does not exist, create them with name Mike Taylor and role Developer. Then assign an Enterprise license to mike@company.com"),

    ("Disable bob@company.com",
     "disable the account for bob@company.com"),

    ("Assign Pro license to john@company.com",
     "assign a Pro license to john@company.com"),

    ("Custom task (type your own)", None),
]


def print_menu():
    print("\n" + "="*60)
    print("  🖥️  IT SUPPORT AGENT — DEMO RUNNER")
    print("="*60)
    for i, (label, _) in enumerate(DEMO_TASKS, 1):
        print(f"  [{i}] {label}")
    print("="*60)


async def main():
    print_menu()

    choice = input("\nSelect a task (1-6): ").strip()
    try:
        idx = int(choice) - 1
        if idx < 0 or idx >= len(DEMO_TASKS):
            raise ValueError()
    except ValueError:
        print("Invalid selection.")
        return

    label, task = DEMO_TASKS[idx]

    if task is None:
        task = input("Enter your custom IT task: ").strip()
        if not task:
            print("No task entered.")
            return

    print(f"\n▶ Running: {label}")
    await run_agent(task)


if __name__ == "__main__":
    asyncio.run(main())
