from textual.app import App, ComposeResult
from textual.widgets import Input, Static, Label, ListItem, ListView
from textual.containers import Vertical, Horizontal, ScrollableContainer
from textual.binding import Binding
from textual import on
import subprocess
import os

class ResultItem(ListItem):
    def __init__(self, text: str):
        super().__init__()
        self.text = text

    def compose(self) -> ComposeResult:
        yield Label(self.text)

class QueryTUI(App):
    CSS = """
    Screen {
        background: $surface;
    }

    #command_container {
        height: auto;
        border: tall $primary;
        margin: 1;
        padding: 1;
    }

    #command_container.yolo {
        border: tall $error;
    }

    #results_container {
        border: tall $secondary;
        margin: 1;
        padding: 1;
    }

    .label {
        width: 100%;
        text-align: center;
        background: $accent;
        color: $text;
    }
    """

    BINDINGS = [
        Binding("ctrl+y", "toggle_yolo", "Toggle YOLO Mode"),
        Binding("tab", "switch_focus", "Switch Focus"),
    ]

    def __init__(self, initial_command: str, engine, tool_manager, yolo_mode: bool = False):
        super().__init__()
        self.current_command = initial_command
        self.engine = engine
        self.tool_manager = tool_manager
        self.yolo_mode = yolo_mode

    def compose(self) -> ComposeResult:
        with Vertical():
            yield Label("COMMAND (Press ENTER to Execute)", classes="label")
            with Vertical(id="command_container", classes="yolo" if self.yolo_mode else ""):
                yield Input(value=self.current_command, id="command_input")

            yield Label("RESULTS", classes="label")
            with ScrollableContainer(id="results_container"):
                yield ListView(id="results_list")

    async def on_mount(self) -> None:
        self.query_one("#command_input").focus()
        if self.yolo_mode:
            await self.execute_command()
        else:
            results_list = self.query_one("#results_list")
            results_list.append(ResultItem("Press ENTER in the command box to execute."))

    def action_toggle_yolo(self) -> None:
        self.yolo_mode = not self.yolo_mode
        container = self.query_one("#command_container")
        if self.yolo_mode:
            container.add_class("yolo")
            self.notify("YOLO Mode ACTIVATED", severity="error")
        else:
            container.remove_class("yolo")
            self.notify("YOLO Mode Deactivated")

    def action_switch_focus(self) -> None:
        if self.focused == self.query_one("#command_input"):
            self.query_one("#results_list").focus()
        else:
            self.query_one("#command_input").focus()

    @on(Input.Submitted, "#command_input")
    async def on_command_submitted(self, event: Input.Submitted) -> None:
        self.current_command = event.value
        await self.execute_command()

    @on(ListView.Selected, "#results_list")
    def on_result_selected(self, event: ListView.Selected) -> None:
        if hasattr(event.item, "text"):
            path = event.item.text.strip()
            if os.path.exists(path):
                # Try to open with default app
                try:
                    if os.name == 'posix':
                        subprocess.run(['xdg-open', path], check=False)
                    elif os.name == 'nt':
                        os.startfile(path)
                    else:
                        # Fallback for macOS and others
                        subprocess.run(['open', path], check=False)
                except Exception as e:
                    self.notify(f"Could not open: {e}")

    async def execute_command(self) -> None:
        results_list = self.query_one("#results_list")
        results_list.clear()

        returncode, output = self.tool_manager.execute_command(self.current_command)

        for line in output.splitlines():
            if line.strip():
                results_list.append(ResultItem(line))

        if not output.strip():
            results_list.append(ResultItem("No results or error occurred."))
