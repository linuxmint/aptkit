import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from aptkit import enums
from aptkit.gtk3widgets import AptProgressDialog
from aptkit.simpleclient import SimpleAPTClient


class FakeTransaction:
    def __init__(self, exit_state):
        self.exit = exit_state
        self.connections = []

    def connect(self, signal, callback):
        self.connections.append((signal, callback))


class FinishedRaceTests(unittest.TestCase):
    def test_completed_transaction_is_not_shown_after_run_returns(self):
        dialog = SimpleNamespace(
            _transaction=SimpleNamespace(exit=enums.EXIT_SUCCESS),
            show_all=Mock(),
        )

        AptProgressDialog._show_if_unfinished(dialog)

        dialog.show_all.assert_not_called()

    def test_unfinished_transaction_is_shown_after_run_returns(self):
        dialog = SimpleNamespace(
            _transaction=SimpleNamespace(exit=enums.EXIT_UNFINISHED),
            show_all=Mock(),
        )

        AptProgressDialog._show_if_unfinished(dialog)

        dialog.show_all.assert_called_once_with()

    def test_finished_callback_is_delivered_if_transaction_already_ended(self):
        client = SimpleAPTClient()
        client.set_finished_callback(Mock())
        transaction = FakeTransaction(enums.EXIT_SUCCESS)

        client._on_transaction_started(transaction)

        client.finished_callback.assert_called_once_with(
            transaction, enums.EXIT_SUCCESS
        )
        self.assertIn(
            "progress-changed",
            [signal for signal, _ in transaction.connections],
        )
        self.assertNotIn(
            "finished",
            [signal for signal, _ in transaction.connections],
        )

    def test_unfinished_transaction_keeps_finished_signal_handler(self):
        client = SimpleAPTClient()
        transaction = FakeTransaction(enums.EXIT_UNFINISHED)

        client._on_transaction_started(transaction)

        self.assertIn(
            "finished",
            [signal for signal, _ in transaction.connections],
        )


if __name__ == "__main__":
    unittest.main()
