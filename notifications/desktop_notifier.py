import logging
import shutil
import subprocess


logger = logging.getLogger(__name__)


class DesktopNotifier:
    def notify(self, title, message):
        if shutil.which("notify-send"):
            try:
                subprocess.run(
                    ["notify-send", title, message],
                    check=False,
                    timeout=5
                )
                return True
            except (OSError, subprocess.TimeoutExpired) as error:
                logger.warning("Desktop notification failed: %s", error)

        logger.info("Notification: %s - %s", title, message)
        return False
