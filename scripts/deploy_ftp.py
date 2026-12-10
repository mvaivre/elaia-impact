from contextlib import suppress
from ftplib import FTP, all_errors, error_perm
from os import environ
from pathlib import Path
from time import sleep
from urllib.error import URLError
from urllib.parse import quote
from urllib.request import urlopen
from uuid import uuid4


SITE_URL = "https://elaia-impact.org/"


def enter_directory(ftp, directory):
    for name in directory.parts:
        try:
            ftp.cwd(name)
        except error_perm as error:
            if not str(error).startswith("550"):
                raise
            ftp.mkd(name)
            ftp.cwd(name)


def upload(ftp, path):
    temporary = f".upload-{uuid4().hex}"
    try:
        with path.open("rb") as source:
            ftp.storbinary(f"STOR {temporary}", source)
        ftp.rename(temporary, path.name)
    except all_errors:
        with suppress(*all_errors):
            ftp.delete(temporary)
        raise


def verify(files):
    cache_key = uuid4().hex
    for path in files:
        url_path = "" if path == Path("index.html") else quote(path.as_posix())
        expected = path.read_bytes()
        for attempt in range(5):
            if attempt:
                sleep(2)
            try:
                with urlopen(f"{SITE_URL}{url_path}?deploy={cache_key}", timeout=10) as response:
                    if response.read() == expected:
                        print(f"Vérifié en HTTPS : {path}", flush=True)
                        break
            except (URLError, TimeoutError):
                continue
        else:
            raise SystemExit(f"Le fichier publié n’a pas été retrouvé en HTTPS : {path}")


def main():
    required = ("FTP_HOST", "FTP_USERNAME", "FTP_PASSWORD")
    missing = [name for name in required if not environ.get(name)]
    if missing:
        raise SystemExit(f"Configuration GitHub manquante : {', '.join(missing)}")

    asset_directory = Path("assets")
    if asset_directory.is_symlink():
        raise SystemExit("Le dossier assets doit être un dossier du dépôt.")
    assets = sorted(path for path in asset_directory.rglob("*") if path.is_file())
    pages = sorted(path for path in Path(".").glob("*.html") if path.name != "index.html")
    files = [*assets, Path("styles.css"), *pages, Path("index.html")]
    if not assets or any(not path.is_file() or path.is_symlink() for path in files):
        raise SystemExit("Les fichiers du site à publier sont manquants ou invalides.")

    try:
        with FTP(timeout=25) as ftp:
            ftp.connect(environ["FTP_HOST"], 21)
            ftp.login(environ["FTP_USERNAME"], environ["FTP_PASSWORD"])
            ftp.cwd(environ.get("FTP_DIRECTORY") or ".")
            root = ftp.pwd()
            for path in files:
                ftp.cwd(root)
                enter_directory(ftp, path.parent)
                upload(ftp, path)
                print(f"Transféré : {path}", flush=True)
    except all_errors as error:
        code = str(error)[:3]
        detail = f" (code FTP {code})" if code.isdecimal() else ""
        raise SystemExit(f"Le transfert FTP a échoué{detail}.") from None

    verify(files)


if __name__ == "__main__":
    main()
