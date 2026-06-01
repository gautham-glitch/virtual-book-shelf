from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
import re
from typing import Any, Dict, List, Optional
import requests


@dataclass
class BookDetails:
    publisher: Optional[str] = None
    publish_year: Optional[int] = None
    publish_date: Optional[str] = None
    language: Optional[str] = None
    genres: List[str] = field(default_factory=list)
    page_count: Optional[int] = None
    binding_type: Optional[str] = None 
    cover_url: Optional[str] = None
    has_epub: bool = False
    has_pdf: bool = False

    def __getitem__(self, key):
        if hasattr(self, key):
            return getattr(self, key)
        raise KeyError(f"{key} does not exist in book details")
    
    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Book:
    STORAGE_PATH = Path(__file__).resolve().parents[1] / "books_store.json"

    id: str
    isbn_13: Optional[str]
    isbn_10: Optional[str]
    slug: str
    title: str
    subtitle: Optional[str] = None
    authors: List[str] = field(default_factory=list)
    description: Optional[str] = None
    cover_url: Optional[str] = None

    details: BookDetails = field(default_factory=BookDetails)

    @classmethod
    def from_isbn(cls, isbn: str) -> "Book":
        """Fetches, extracts, and places book parameters into clean dataclasses."""
        clean_isbn = re.sub(r"[^0-9Xx]", "", str(isbn)).upper()
        if not clean_isbn:
            raise ValueError("Please provide a valid ISBN string.")

        with ThreadPoolExecutor(max_workers=2) as executor:
            google_future = executor.submit(cls._get_google, clean_isbn)
            ol_future = executor.submit(cls._get_ol, clean_isbn)

            g_item = google_future.result()
            ol_item = ol_future.result()

        if not g_item and not ol_item:
            raise ValueError(f"No book matches found for ISBN: {clean_isbn}")

        g_info = g_item.get("volumeInfo", {}) if g_item else {}
        access_info = g_item.get("accessInfo", {}) if g_item else {}

        g_isbns = {
            id_obj["type"]: id_obj["identifier"]
            for id_obj in g_info.get("industryIdentifiers", [])
            if id_obj.get("type") and id_obj.get("identifier")
        }
        ol_identifiers = ol_item.get("identifiers", {}) if ol_item else {}

        isbn_13 = (
            g_isbns.get("ISBN_13")
            or cls._first(ol_identifiers.get("isbn_13"))
            or (clean_isbn if len(clean_isbn) == 13 else None)
        )
        isbn_10 = (
            g_isbns.get("ISBN_10")
            or cls._first(ol_identifiers.get("isbn_10"))
            or (clean_isbn if len(clean_isbn) == 10 else None)
        )
        book_id = isbn_13 or isbn_10

        title = g_info.get("title") or (
            ol_item.get("title", "Unknown Title") if ol_item else "Unknown Title"
        )
        subtitle = g_info.get("subtitle") or (
            ol_item.get("subtitle") if ol_item else None
        )

        g_authors = g_info.get("authors", [])
        ol_authors = (
            [auth["name"] for auth in ol_item.get("authors", []) if auth.get("name")]
            if ol_item
            else []
        )
        authors = cls._unique(g_authors + ol_authors)

        description = g_info.get("description") or (
            cls._notes_text(ol_item.get("notes")) if ol_item else None
        )
        cover_url = g_info.get("imageLinks", {}).get("thumbnail") or (
            ol_item.get("cover", {}).get("large") if ol_item else None
        )

        clean_title = "".join(
            char.lower() if char.isalnum() else "-" for char in title
        )
        slug = "-".join(filter(None, clean_title.split("-")))


        pub_date = g_info.get("publishedDate", "") or (
            ol_item.get("publish_date", "") if ol_item else ""
        )
        pub_year = (
            int(pub_date[:4]) if pub_date and pub_date[:4].isdigit() else None
        )

        g_genres = g_info.get("categories", [])
        ol_genres = (
            [subj["name"] for subj in ol_item.get("subjects", []) if subj.get("name")]
            if ol_item
            else []
        )
        genres = cls._unique(g_genres + ol_genres)[:5]

        details_obj = BookDetails(
            publisher=g_info.get("publisher")
            or cls._first_named_value(ol_item.get("publishers") if ol_item else None),
            publish_year=pub_year,
            publish_date=pub_date,
            language=g_info.get("language")
            or cls._first_language(ol_item.get("languages") if ol_item else None),
            genres=genres,
            page_count=g_info.get("pageCount")
            or (ol_item.get("number_of_pages") if ol_item else None),
            binding_type=ol_item.get("physical_format") if ol_item else None,
            cover_url=cover_url,
            has_epub=access_info.get("epub", {}).get("isAvailable", False)
            or ("ebooks" in (ol_item or {})),
            has_pdf=access_info.get("pdf", {}).get("isAvailable", False),
        )

        if not book_id:
            raise ValueError(f"No ISBN identifier found for ISBN: {clean_isbn}")


        return cls(
            id=book_id, #type: ignore
            isbn_13=isbn_13,
            isbn_10=isbn_10,
            slug=slug,
            title=title,
            subtitle=subtitle,
            authors=authors,
            description=description,
            cover_url=cover_url,
            details=details_obj,
        )

    @staticmethod
    def _get_google(isbn):
        try:
            url = f"https://www.googleapis.com/books/v1/volumes?q=isbn:{isbn}"
            headers = {"User-Agent": "BookCatalogueWebsite/1.0 (gautitheexplorer@gmail.com)"}
            res = requests.get(url, timeout=4, headers=headers)
            res.raise_for_status()
            data = res.json()
            return data["items"][0] if data.get("items") else None
        except requests.RequestException:
            return None
        except (KeyError, ValueError, TypeError):
            return None

    @staticmethod
    def _get_ol(isbn):
        try:
            url = f"https://openlibrary.org/api/books?bibkeys=ISBN:{isbn}&jscmd=data&format=json"
            headers = {"User-Agent": "BookCatalogueWebsite/1.0 (gautitheexplorer@gmail.com)"}
            res = requests.get(url, timeout=4, headers=headers)
            res.raise_for_status()
            data = res.json()
            return data.get(f"ISBN:{isbn}")
        except requests.RequestException:
            return None
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _first(value: Any) -> Any:
        if isinstance(value, list):
            return value[0] if value else None
        return value

    @staticmethod
    def _first_named_value(items: Any) -> Optional[str]:
        first = Book._first(items)
        if isinstance(first, dict):
            return first.get("name")
        return first if isinstance(first, str) else None

    @staticmethod
    def _first_language(languages: Any) -> Optional[str]:
        first = Book._first(languages)
        if isinstance(first, dict):
            language_key = first.get("key")
            return language_key.split("/")[-1] if language_key else None
        return first if isinstance(first, str) else None

    @staticmethod
    def _notes_text(notes: Any) -> Optional[str]:
        if isinstance(notes, dict):
            value = notes.get("value")
            return value if isinstance(value, str) else None
        return notes if isinstance(notes, str) else None

    @staticmethod
    def _unique(values: List[str]) -> List[str]:
        seen = set()
        unique_values = []
        for value in values:
            if value and value not in seen:
                seen.add(value)
                unique_values.append(value)
        return unique_values

    def to_dict(self) -> dict:
        return asdict(self)

    @property
    def searchable_text(self) -> str:
        fields = [
            self.id,
            self.isbn_13,
            self.isbn_10,
            self.title,
            self.subtitle,
            self.description,
            self.cover_url,
            self.details.cover_url,
            self.details.publisher,
            self.details.publish_date,
            str(self.details.publish_year) if self.details.publish_year else None,
            str(self.details.page_count) if self.details.page_count else None,
            self.details.binding_type,
            self.details.language,
            " ".join(self.authors),
            " ".join(self.details.genres),
        ]
        return " ".join(value for value in fields if value).lower()

    def matches(self, search_words: List[str]) -> bool:
        if not search_words:
            return True
        text = self.searchable_text
        return all(word.lower() in text for word in search_words)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Book":
        details = data.get("details") or {}
        return cls(
            id=data["id"],
            isbn_13=data.get("isbn_13"),
            isbn_10=data.get("isbn_10"),
            slug=data["slug"],
            title=data["title"],
            subtitle=data.get("subtitle"),
            authors=data.get("authors", []),
            description=data.get("description"),
            cover_url=data.get("cover_url"),
            details=BookDetails(**details),
        )


    def save(self, path: Optional[str | Path] = None) -> "Book":
        books = self._read_storage(path)
        books[self.id] = self.to_dict()
        self._write_storage(books, path)
        return self

    @classmethod
    def export_catalogue(cls, path: Path) -> None:
        """Exports the entire catalogue to a JSON file."""
        books = cls._read_storage()
        with path.open("w", encoding="utf-8") as file:
            json.dump(books, file, indent=2, ensure_ascii=False)
            file.write("\n")

    @classmethod
    def load_books_from_file(cls, path: Path) -> List["Book"]:
        """Loads books from a JSON file."""
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
        
        if not isinstance(data, dict):
            raise ValueError(f"Invalid catalogue format in {path}")
            
        return [cls.from_dict(book_data) for book_data in data.values()]

    @classmethod
    def merge_books(cls, books: List["Book"]) -> int:
        """Merges a list of books into the current catalogue, returning the count of newly added books."""
        current_books = cls._read_storage()
        new_count = 0
        for book in books:
            if book.id not in current_books:
                current_books[book.id] = book.to_dict()
                new_count += 1
        cls._write_storage(current_books)
        return new_count

    @classmethod
    def get(cls, book_id: str, path: Optional[str | Path] = None) -> Optional["Book"]:
        book_data = cls._read_storage(path).get(book_id)
        return cls.from_dict(book_data) if book_data else None

    @classmethod
    def get_by_isbn(
        cls, isbn: str, path: Optional[str | Path] = None
    ) -> Optional["Book"]:
        clean_isbn = re.sub(r"[^0-9Xx]", "", str(isbn)).upper()
        for book_data in cls._read_storage(path).values():
            if clean_isbn in {book_data.get("isbn_13"), book_data.get("isbn_10")}:
                return cls.from_dict(book_data)
        return None

    @classmethod
    def list_books(cls, path: Optional[str | Path] = None) -> List["Book"]:
        return [
            cls.from_dict(book_data)
            for book_data in cls._read_storage(path).values()
        ]

    @classmethod
    def delete(cls, book_id: str, path: Optional[str | Path] = None) -> bool:
        books = cls._read_storage(path)
        if book_id not in books:
            return False
        del books[book_id]
        cls._write_storage(books, path)
        return True

    @classmethod
    def fetch_and_save(cls, isbn: str, path: Optional[str | Path] = None) -> "Book":
        stored_book = cls.get_by_isbn(isbn, path)
        if stored_book:
            return stored_book

        book = cls.from_isbn(isbn)
        return book.save(path)

    @classmethod
    def _storage_path(cls, path: Optional[str | Path] = None) -> Path:
        return Path(path) if path else cls.STORAGE_PATH

    @classmethod
    def _read_storage(cls, path: Optional[str | Path] = None) -> Dict[str, Dict[str, Any]]:
        storage_path = cls._storage_path(path)
        if not storage_path.exists():
            return {}

        with storage_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError(f"Book storage must contain a JSON object: {storage_path}")

        return data

    @classmethod
    def _write_storage(
        cls, books: Dict[str, Dict[str, Any]], path: Optional[str | Path] = None
    ) -> None:
        storage_path = cls._storage_path(path)
        storage_path.parent.mkdir(parents=True, exist_ok=True)
        with storage_path.open("w", encoding="utf-8") as file:
            json.dump(books, file, indent=2, ensure_ascii=False)
            file.write("\n")


if __name__ == "__main__":
    isbn = "9780451524935" #1984
    book = Book.fetch_and_save(isbn)
    all_books = Book.list_books()

    print(f"Saved {book.title} to {Book.STORAGE_PATH}")
    print(f"Catalogue contains {len(all_books)} book(s).")
