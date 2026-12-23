"""Background task for the feature windows."""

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
