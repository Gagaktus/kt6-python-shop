"""Register the shop database before starting the standard pgAdmin container."""

import json
import os
from pathlib import Path
from urllib.parse import unquote, urlsplit


def configure_database(url):
    database = urlsplit(url)
    host = database.hostname
    port = database.port or 5432
    user = unquote(database.username or "postgres")
    name = unquote(database.path.lstrip("/")) or "postgres"
    password = unquote(database.password or "")
    if not host or not password:
        raise ValueError("DATABASE_URL must contain a PostgreSQL host and password")

    server = {"Name": "KT6 shop (Railway)", "Group": "Servers", "Host": host,
              "Port": port, "Username": user, "MaintenanceDB": name,
              "SSLMode": "prefer", "PassFile": "/var/lib/pgadmin/.pgpass"}
    server_file = Path("/tmp/kt6-servers.json")
    server_file.write_text(json.dumps({"Servers": {"1": server}}), encoding="utf-8")
    pass_file = Path("/tmp/kt6.pgpass")
    fields = [host, str(port), name, user, password]
    escaped = [field.replace("\\", "\\\\").replace(":", "\\:") for field in fields]
    pass_file.write_text(":".join(escaped) + "\n", encoding="utf-8")
    os.environ["PGADMIN_SERVER_JSON_FILE"] = str(server_file)
    os.environ["PGPASS_FILE"] = str(pass_file)


if __name__ == "__main__":
    previous_mask = os.umask(0o077)
    configure_database(os.environ["DATABASE_URL"])
    os.umask(previous_mask)
    os.execv("/entrypoint.sh", ["/entrypoint.sh"])
