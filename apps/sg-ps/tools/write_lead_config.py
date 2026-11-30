"""Write the optional waitlist config into an extracted site during deployment."""

import os
import sys
from pathlib import Path


webhook = os.environ.get("SGPS_LEAD_WEBHOOK")
if webhook:
    escaped = webhook.replace("\\", "\\\\").replace("'", "\\'")
    for directory in sys.argv[1:]:
        path = Path(directory) / "sgps-config.php"
        path.write_text(f"<?php return ['lead_webhook' => '{escaped}'];\n", encoding="utf-8")
