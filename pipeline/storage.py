"""Saves and reads files. The rest of the pipeline does not care where they live.

STORAGE_MODE=local (default) -> the "lake" folder on your computer
STORAGE_MODE=azure           -> Azure Data Lake Storage Gen2
"""
import os
from pathlib import Path

MODE = os.environ.get("STORAGE_MODE", "local")
LOCAL_LAKE = Path(__file__).parent.parent / "lake"
CONTAINER = "ecommerce"


def get_azure_container():
    # Imported here so that local mode works without the Azure packages
    from azure.identity import DefaultAzureCredential
    from azure.storage.filedatalake import DataLakeServiceClient

    account = os.environ["AZURE_STORAGE_ACCOUNT"]
    service = DataLakeServiceClient(
        account_url=f"https://{account}.dfs.core.windows.net",
        credential=DefaultAzureCredential(),  # uses your "az login"
    )
    return service.get_file_system_client(CONTAINER)


def save_text(path, text):
    if MODE == "azure":
        file = get_azure_container().get_file_client(path)
        file.upload_data(text.encode("utf-8"), overwrite=True)
    else:
        file = LOCAL_LAKE / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8", newline="")


def read_text(path):
    """Return the file's text, or None if the file does not exist."""
    if MODE == "azure":
        from azure.core.exceptions import ResourceNotFoundError
        try:
            data = get_azure_container().get_file_client(path).download_file().readall()
        except ResourceNotFoundError:
            return None
        return data.decode("utf-8-sig")

    file = LOCAL_LAKE / path
    if not file.exists():
        return None
    return file.read_bytes().decode("utf-8-sig")


def list_files(folder):
    """Return the paths of all files in a folder, sorted by name."""
    if MODE == "azure":
        from azure.core.exceptions import ResourceNotFoundError
        try:
            items = list(get_azure_container().get_paths(folder))
        except ResourceNotFoundError:
            return []
        return sorted(item.name for item in items if not item.is_directory)

    files = (LOCAL_LAKE / folder).glob("*")
    return sorted(f"{folder}/{f.name}" for f in files if f.is_file())
