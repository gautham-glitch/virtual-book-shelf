# Book Catalogue

A simple book catalogue project with both a CLI and a GUI interface. It fetches book details from Google Books and Open Library APIs.

## Project Structure

- `CLI_app/`: Contains the CLI application logic.
  - `CLI.py`: The entry point for the CLI.
  - `book_get_store.py`: Core logic for fetching and saving books.
- `GUI_app/`: Contains the GUI application (built with `ttkbootstrap`).
  - `GUI.py`: The entry point for the GUI.
  - `app.py`, `home.py`, `details.py`, `book_manage.py`: GUI components and logic.
- `books_store.json`: The JSON file where book data is stored.

## Setup

1.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

## Usage

### CLI Application

To add a book:
```bash
python CLI_app/CLI.py add 9780451524935
```

To list books:
```bash
python CLI_app/CLI.py list
```

To search for a book:
```bash
python CLI_app/CLI.py search "1984"
```

To show details of a saved book:
```bash
python CLI_app/CLI.py show 9780451524935
```

### GUI Application

To launch the GUI:
```bash
python GUI_app/GUI.py
```

## Dependencies

- `requests`: For API calls and image downloading.
- `ttkbootstrap`: For the modern-looking GUI theme.
- `Pillow`: For handling cover images.
