
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile
from shutil import copyfileobj
import sqlite3
import tempfile
import os


# ============================================================
# DATABASE BOOTSTRAP CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATABASE_DIR = PROJECT_ROOT / "database"
DATABASE_PATH = DATABASE_DIR / "ecommerce.db"

DATABASE_ARCHIVE_URL = (
    "https://github.com/anujadevelops/"
    "ecommerce-sales-analysis/releases/download/"
    "v1.0.0/ecommerce-db.zip"
)


# ============================================================
# DATABASE VALIDATION
# ============================================================

def is_database_valid(database_path: Path) -> bool:
    """Check SQLite integrity and required database tables."""

    if not database_path.is_file() or database_path.stat().st_size == 0:
        return False

    connection = None

    try:
        connection = sqlite3.connect(
            str(database_path),
            timeout=30
        )

        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        if integrity != "ok":
            return False

        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }

        required_tables = {"sales", "products"}

        if not required_tables.issubset(tables):
            return False

        for table in required_tables:
            count = connection.execute(
                f'SELECT COUNT(*) FROM "{table}"'
            ).fetchone()[0]

            if count <= 0:
                return False

        return True

    except sqlite3.DatabaseError:
        return False

    finally:
        if connection is not None:
            connection.close()


# ============================================================
# DOWNLOAD AND INSTALL DATABASE
# ============================================================

def ensure_database_available() -> None:
    """Ensure a valid SQLite database exists before app queries."""

    DATABASE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # Reuse an already valid local or deployed database.
    if is_database_valid(DATABASE_PATH):
        print("Existing SQLite database is valid.")
        return

    print("Database missing or invalid. Downloading archive...")

    archive_temp = None
    database_temp = None

    try:

        # ----------------------------------------------------
        # DOWNLOAD ARCHIVE
        # ----------------------------------------------------

        request = Request(
            DATABASE_ARCHIVE_URL,
            headers={
                "User-Agent": "Ecommerce-Sales-Analytics"
            }
        )

        with tempfile.NamedTemporaryFile(
            suffix=".zip",
            dir=DATABASE_DIR,
            delete=False
        ) as archive_file:

            archive_temp = Path(archive_file.name)

            with urlopen(request, timeout=300) as response:
                copyfileobj(response, archive_file)

        print("Database archive downloaded.")

        # ----------------------------------------------------
        # VERIFY ZIP AND EXTRACT DATABASE
        # ----------------------------------------------------

        with ZipFile(archive_temp, "r") as archive:

            if archive.testzip() is not None:
                raise RuntimeError(
                    "Downloaded ZIP archive failed integrity verification."
                )

            database_members = [
                name
                for name in archive.namelist()
                if Path(name).name == "ecommerce.db"
            ]

            if len(database_members) != 1:
                raise RuntimeError(
                    "Expected exactly one ecommerce.db file in the archive."
                )

            with tempfile.NamedTemporaryFile(
                suffix=".db",
                dir=DATABASE_DIR,
                delete=False
            ) as database_file:

                database_temp = Path(database_file.name)

                with archive.open(database_members[0]) as source:
                    copyfileobj(source, database_file)

        # ----------------------------------------------------
        # VALIDATE EXTRACTED DATABASE
        # ----------------------------------------------------

        if not is_database_valid(database_temp):
            raise RuntimeError(
                "Extracted database failed SQLite validation."
            )

        # ----------------------------------------------------
        # INSTALL VERIFIED DATABASE
        # ----------------------------------------------------

        os.replace(
            database_temp,
            DATABASE_PATH
        )

        database_temp = None

        print("SQLite database installed successfully.")

    except Exception as error:

        raise RuntimeError(
            "Unable to prepare the SQLite database. "
            "Check the GitHub Release URL and database archive."
        ) from error

    finally:

        if archive_temp is not None:
            archive_temp.unlink(missing_ok=True)

        if database_temp is not None:
            database_temp.unlink(missing_ok=True)
