from typing import Optional
import unittest
from unittest.mock import MagicMock

from src.utils.undo_manager import UndoableCommand, UndoManager


class _SimpleCommand(UndoableCommand):
    """テスト用の具象コマンド。undo_error を指定すると undo() で例外を送出する。"""

    def __init__(self, undo_error: Optional[Exception] = None) -> None:
        self.undo_error = undo_error
        self.executed = 0
        self.undone = 0

    def execute(self) -> None:
        self.executed += 1

    def undo(self) -> None:
        if self.undo_error is not None:
            raise self.undo_error
        self.undone += 1


class TestUndoManagerUndo(unittest.TestCase):
    def setUp(self) -> None:
        self.dispatcher = MagicMock()
        self.manager = UndoManager(self.dispatcher)

    def test_undo_failure_keeps_command_and_reraises(self) -> None:
        error = RuntimeError("undo failed")
        command = _SimpleCommand(undo_error=error)
        self.manager.execute_command(command)
        self.assertEqual(self.manager.redo_stack, [])

        with self.assertRaises(RuntimeError) as ctx:
            self.manager.undo()

        self.assertIs(ctx.exception, error)
        self.assertEqual(self.manager.undo_stack, [command])
        self.assertEqual(self.manager.redo_stack, [])

    def test_successful_undo_moves_command_to_redo_stack(self) -> None:
        command = _SimpleCommand()
        self.manager.execute_command(command)

        self.manager.undo()

        self.assertEqual(self.manager.undo_stack, [])
        self.assertEqual(self.manager.redo_stack, [command])
        self.assertEqual(command.undone, 1)


if __name__ == "__main__":
    unittest.main()
