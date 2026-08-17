"""
Simple Nautilus extension to add "Send with LocalSend" menu item
"""
from subprocess import DEVNULL, STDOUT, Popen

import gi

gi.require_version("Gtk", "4.0")

from gi.repository import GObject, Gtk, Nautilus  # type: ignore  # noqa

alert = Gtk.AlertDialog(message="Error", detail="LocalSend not found. Please install LocalSend or check if it's in your PATH.")


class LocalSendExtension(GObject.GObject, Nautilus.MenuProvider):
    def get_file_items(self, files: list[Nautilus.FileInfo]) -> list[Nautilus.MenuItem]:
        """Called when files are selected"""
        paths = [path for file in files if (path := file.get_location().get_path()) is not None]
        # Show menu for one or more files
        if not paths:
            return []

        # Create menu item
        label = "Send with LocalSend" if len(paths) == 1 else f"Send {len(paths)} files with LocalSend"
        menu_item = Nautilus.MenuItem(name="LocalSend::send_files", label=label)

        # Connect the action
        menu_item.connect("activate", self._send_with_localsend, paths)
        return [menu_item]

    @staticmethod
    def _send_with_localsend(_, paths: list[str]) -> None:
        """Send files using LocalSend"""
        # Try different possible LocalSend executable names
        localsend_commands = [
            "localsend_app",  # Common name for LocalSend
            "localsend",      # Alternative name
            "LocalSend"       # Capitalized version
        ]
        ret = None
        for cmd in localsend_commands:
            try:
                ret = Popen([cmd, *paths], stdout=DEVNULL, stderr=STDOUT)
                break
            except FileNotFoundError:
                continue
            except Exception as e:
                print(f"Failed to send files with LocalSend: {e}")
        if ret is None:
            alert.show()
