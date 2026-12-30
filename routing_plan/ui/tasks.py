"""Background tasks for the feature windows."""

from threading import Event

from qgis.PyQt.QtCore import pyqtSignal
from qgis.core import QgsTask


class FunctionTask(QgsTask):
    """Runs one function off the main thread and keeps its result or error."""

    def __init__(self, description, work):
        super().__init__(description, QgsTask.Flag.CanCancel)
        self._work = work
        self.result = None
        self.error = None

    def run(self):
        try:
            self.result = self._work()
        except Exception as e:
            self.error = e
            return False
        return not self.isCanceled()


class QueueTask(FunctionTask):
    """Runs ``work(wait, on_progress)``, which sends many requests.

    ``stop()`` ends the work early and keeps the answers so far. ``cancel()``
    is for QGIS itself, for example when it closes: nobody waits for the result.
    """

    # Number of answers, and seconds until the next request.
    advanced = pyqtSignal(int, int)

    def __init__(self, description, work):
        super().__init__(description, lambda: work(self._wait, self.advanced.emit))
        self._stopped = Event()

    def _wait(self, seconds):
        """Wait, and return False when the work must stop."""
        return not self._stopped.wait(seconds)

    def stop(self):
        self._stopped.set()

    def cancel(self):
        self.stop()
        super().cancel()
