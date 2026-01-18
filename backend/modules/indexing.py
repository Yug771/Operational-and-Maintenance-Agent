def find_existing_file_id(filename: str, client):
    """
    Check if a file with the same filename already exists in the organization.
    """
    existing_files = client.files.list_files(
        organization_id="b5bfaf27-b765-4138-be93-b0ab6b7648ff"
    )
    for f in existing_files:
        if f.name == filename:
            return f.id
    return None