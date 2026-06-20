import os
import sys

from core.agent import CoreAgent
from utils.paths import find_project_root


BANNER = """
╔══════════════════════════════════════╗
║   LAOS – Local Agent Operating System ║
║   Type 'help' for commands            ║
╚══════════════════════════════════════╝
"""


def main() -> None:
    root = find_project_root()
    os.chdir(root)
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))

    print(BANNER)
    agent = CoreAgent()

    try:
        while True:
            try:
                cmd = input(">> ").strip()
            except EOFError:
                break
            if not agent.handle(cmd):
                break
    except KeyboardInterrupt:
        print("\nInterrupted.")
    finally:
        agent.shutdown()
        print("Goodbye.")


if __name__ == "__main__":
    main()
