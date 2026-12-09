import unittest
from unittest.mock import MagicMock

from src.utils.undo_manager import UndoableCommand, UndoManager


class FakeCommand(UndoableCommand):
    """テスト用コマンド。execute が失敗する状態を切り替えられる。"""

    def __init__(self) -> None:
        self.fail_on_execute = False
        self.execute_count = 0

    def execute(self) -> None:
        self.execute_count += 1
        if self.fail_on_execute:
            raise RuntimeError("execute failed")

    def undo(self) -> None:
        pass


class TestUndoManagerRedo(unittest.TestCase):
    def setUp(self) -> None:
        self.dispatcher = MagicMock()
        self.manager = UndoManager(self.dispatcher)

    def _push_to_redo_stack(self, command: FakeCommand) -> None:
        self.manager.execute_command(command)
        self.manager.undo()
        # setup で発生した dispatch を消し、redo() 単独の dispatch だけを検証する。
        self.dispatcher.reset_mock()

    def test_redo_restores_command_when_execute_raises(self) -> None:
        command = FakeCommand()
        self._push_to_redo_stack(command)
        command.fail_on_execute = True

        with self.assertRaises(RuntimeError) as ctx:
            self.manager.redo()

        self.assertEqual(str(ctx.exception), "execute failed")
        self.assertEqual(command.execute_count, 2)
        self.assertEqual(self.manager.redo_stack, [command])
        self.assertEqual(self.manager.undo_stack, [])
        self.dispatcher.dispatch.assert_not_called()

    def test_redo_moves_command_to_undo_stack_on_success(self) -> None:
        command = FakeCommand()
        self._push_to_redo_stack(command)

        self.manager.redo()

        self.assertEqual(command.execute_count, 2)
        self.assertEqual(self.manager.undo_stack, [command])
        self.assertEqual(self.manager.redo_stack, [])
        self.dispatcher.dispatch.assert_called_once_with(
            "UNDO_REDO_STACK_CHANGED", {"can_undo": True, "can_redo": False}
        )


if __name__ == "__main__":
    unittest.main()
