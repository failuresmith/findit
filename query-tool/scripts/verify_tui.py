import asyncio
from query_tool.tui import QueryTUI

class MockToolManager:
    def execute_command(self, cmd):
        return 0, "file1.txt\nfile2.js\ndir1/"

async def verify_tui():
    # We can't easily run a full TUI in a non-interactive shell and get a screenshot without more tools,
    # but we can at least check if it initializes.
    app = QueryTUI("ls", None, MockToolManager())
    # We won't actually .run() it because it would hang the session.
    print("TUI App initialized successfully.")

if __name__ == "__main__":
    asyncio.run(verify_tui())
