import argparse
import sys
from pathlib import Path
from textwrap import shorten
from urllib.parse import quote_plus
import json

sys.path.insert(0, str(Path(__file__).resolve().parents[0]))
from book_get_store import Book


# Change these labels or URLs if you want different destinations later.
LINKS = {
    "read": "https://openlibrary.org/isbn/{isbn}",
    "wikipedia": "https://en.wikipedia.org/wiki/Special:Search?search={query}",
    "spotify_audiobook": "https://open.spotify.com/search/{query}/audiobooks",
    "librivox_audiobook": "https://librivox.org/search?q={query}&search_form=advanced",
}

DESCRIPTION_LIMIT = 280


def book_query(book: Book) -> str:
    author = book.authors[0] if book.authors else ""
    return quote_plus(f"{book.title} {author}".strip())


def book_links(book: Book) -> dict:
    isbn = book.isbn_13 or book.isbn_10 or book.id
    query = book_query(book)

    return {
        "Read it": LINKS["read"].format(isbn=isbn, query=query),
        "Wikipedia": LINKS["wikipedia"].format(isbn=isbn, query=query),
        "Spotify audiobook": LINKS["spotify_audiobook"].format(isbn=isbn, query=query),
        "LibriVox audiobook": LINKS["librivox_audiobook"].format(isbn=isbn, query=query),
    }


def print_book(book: Book) -> None:
    details = book.details
    authors = ", ".join(book.authors) if book.authors else "Unknown author"
    genres = ", ".join(details.genres) if details.genres else "No genres saved"
    cover_url = details.cover_url or book.cover_url
    description = shorten(book.description or "No description saved.", width=DESCRIPTION_LIMIT)

    print()
    print(f"{book.title}")
    if book.subtitle:
        print(f"{book.subtitle}")
    print(f"by {authors}")
    print()
    print(f"ISBN-13: {book.isbn_13 or 'unknown'}")
    print(f"ISBN-10: {book.isbn_10 or 'unknown'}")
    print(f"Published: {details.publish_date or details.publish_year or 'unknown'}")
    print(f"Publisher: {details.publisher or 'unknown'}")
    print(f"Pages: {details.page_count or 'unknown'}")
    print(f"Genres: {genres}")
    print(f"Cover image: {cover_url or 'unknown'}")
    print()
    print(description)
    print()
    print("Links")
    for label, url in book_links(book).items():
        print(f"- {label}: {url}")
    print()


def add_book(isbn: str) -> None:
    book = Book.fetch_and_save(isbn)
    print_book(book)
    print(f"Saved in {Book.STORAGE_PATH}")


def show_book(isbn_or_id: str) -> None:
    book = Book.get_by_isbn(isbn_or_id) or Book.get(isbn_or_id)
    if not book:
        print(f"No saved book found for {isbn_or_id}. Try: python cli.py add {isbn_or_id}")
        return

    print_book(book)


def search_books(search_words: list[str]) -> None:
    books = Book.list_books()
    matches = [book for book in books if book.matches(search_words)]

    if not matches:
        print(f"No saved books matched: {' '.join(search_words)}")
        return

    print()
    print(f"Search results ({len(matches)})")
    for index, book in enumerate(matches, start=1):
        authors = ", ".join(book.authors) if book.authors else "Unknown author"
        print(f"{index}. {book.title} by {authors} [{book.id}]")
    print()
    print("Use show with a book id to see links and details.")


def list_books() -> None:
    books = Book.list_books()
    if not books:
        print("No books saved yet. Try: python cli.py add ISBN")
        return

    print()
    print(f"Saved books ({len(books)})")
    for index, book in enumerate(books, start=1):
        authors = ", ".join(book.authors) if book.authors else "Unknown author"
        print(f"{index}. {book.title} by {authors} [{book.id}]")
    print()
    print(f"Catalogue file: {Book.STORAGE_PATH}")


def delete_book(book_id: str) -> None:
    if Book.delete(book_id):
        print(f"Deleted {book_id}.")
    else:
        print(f"No saved book found with id {book_id}.")


def export_catalog(path_str: str) -> None:
    path = Path(path_str)
    try:
        Book.export_catalogue(path)
        print(f"Catalogue exported successfully to {path}")
    except Exception as e:
        print(f"Error exporting catalogue: {e}")


def import_catalog(path_str: str) -> None:
    path = Path(path_str)
    try:
        books = Book.load_books_from_file(path)
        new_count = Book.merge_books(books)
        print(f"Imported {new_count} new books from {path}")
    except Exception as e:
        print(f"Error importing catalogue: {e}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="A small, readable CLI for your book catalogue."
    )
    subparsers = parser.add_subparsers(dest="command")

    add_parser = subparsers.add_parser("add", help="Fetch a book by ISBN and save it.")
    add_parser.add_argument("isbn", help="ISBN-10 or ISBN-13.")

    show_parser = subparsers.add_parser("show", help="Show one saved book.")
    show_parser.add_argument("isbn_or_id", help="Saved id, ISBN-10, or ISBN-13.")

    subparsers.add_parser("list", help="List every saved book.")

    search_parser = subparsers.add_parser("search", help="Search saved books.")
    search_parser.add_argument("words", nargs="+", help="Words to search for.")

    delete_parser = subparsers.add_parser("delete", help="Delete a saved book by id.")
    delete_parser.add_argument("book_id", help="The saved book id.")

    export_parser = subparsers.add_parser("export", help="Export the book catalogue.")
    export_parser.add_argument("path", nargs="?", default="book_store_export.json", help="Path to the export file.")

    import_parser = subparsers.add_parser("import", help="Import books from a JSON file.")
    import_parser.add_argument("path", help="Path to the import file.")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "add":
        add_book(args.isbn)
    elif args.command == "show":
        show_book(args.isbn_or_id)
    elif args.command == "list":
        list_books()
    elif args.command == "search":
        search_books(args.words)
    elif args.command == "delete":
        delete_book(args.book_id)
    elif args.command == "export":
        export_catalog(args.path)
    elif args.command == "import":
        import_catalog(args.path)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
