from project import database
from project.models import Image

def get_images():
    # Create a cursor to interact with the database
    cursor = database.connection.cursor(dictionary=True)  # ✅ important: returns rows as dicts

    # Execute SQL query to fetch all image records
    cursor.execute('SELECT * FROM images')

    # Fetch all results
    rows = cursor.fetchall()
    print("Fetched results:\n",
        "\n".join([ "\t" + str(row) for row in rows ])
    )

    # Convert each row into an Image dataclass instance
    images = [
        Image(
        id=row['id'],
        title=row['title'],
        description=row['description'],
        resolution=row['resolution'],
        format=row['format'],
        file_name=f"{row['id']}.{row['format']}",
        uploaded_at=row['uploaded_at'],
        price=row['price'],
        event_id=row['event_id'],
        uploader_id=row['uploader_id'],
        url=row['url']
        )
        for row in rows
    ]

    print("After transforming:\n",
        "\n".join([ "\t" + str(image) for image in images ])
    )

    # Close cursor to avoid leaks
    cursor.close()
    return images
