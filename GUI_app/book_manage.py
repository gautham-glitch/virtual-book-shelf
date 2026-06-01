import threading
from urllib.parse import quote_plus
from io import BytesIO
import requests
import ttkbootstrap.dialogs as ttk
from tkinter import filedialog
try:
    from PIL import Image, ImageTk
except ImportError:
    Image = None
    ImageTk = None

from app import root, search_var, isbn_var, status_var, cover_image_ref
from CLI_app.book_get_store import Book
from CLI_app.CLI import LINKS

def delete_current_book(book, on_success):
    if ttk.Messagebox.yesno("Delete Book", f"Are you sure you want to delete '{book.title}'?"):
        if Book.delete(book.id):
            on_success()

def add_book(on_success):
    isbn = isbn_var.get().strip()
    if not isbn:
        status_var.set('Type an ISBN first.')
        return
    status_var.set(f'Looking up {isbn}...')
    root.after(10, lambda: threading.Thread(target=_add_book_worker, args=(isbn, on_success), daemon=True).start())

def _add_book_worker(isbn, on_success):
    try:
        book = Book.fetch_and_save(isbn)
        root.after(0, lambda: _finish_add(book, on_success))
    except Exception as e:
        root.after(0, lambda: status_var.set(f'Could not add book: {e}'))

def _finish_add(book, on_success):
    isbn_var.set('')
    status_var.set(f'Saved {book.title}.')
    on_success(book)

def build_links(book):
    query = quote_plus(book.title)
    return {
        'Read': LINKS['read'].format(isbn=book.isbn_13 or book.isbn_10 or ''),
        'Wikipedia': LINKS['wikipedia'].format(query=query),
        'Spotify': LINKS['spotify_audiobook'].format(query=query),
        'LibriVox': LINKS['librivox_audiobook'].format(query=query),
    }

def load_cover(url, label):
    if not url or not Image or not ImageTk:
        return
    threading.Thread(target=_load_cover_worker, args=(url, label), daemon=True).start()

def _load_cover_worker(url, label):
    try:
        headers = {"User-Agent": "BookCatalogueWebsite/1.0 (gautitheexplorer@gmail.com)"}
        res = requests.get(url, timeout=5, headers=headers)
        res.raise_for_status()
        img = Image.open(BytesIO(res.content))  #type: ignore

        max_width = 240
        max_height = 340

        img.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)  #type: ignore
        photo = ImageTk.PhotoImage(img) #type: ignore
        root.after(0, lambda: _update_cover_ui(label, photo))

    except Exception as e:
        print(f"ERROR loading cover page ({url}): {e}")
        pass

def _update_cover_ui(label, photo):
    import app
    app.cover_image_ref = photo
    label.config(image=photo, text='')

def refresh_books_list(list_frame, add_card_func):
    books_cache = Book.list_books()
    query = search_var.get().strip().lower().split()

    for child in list_frame.winfo_children():
        child.destroy()

    visible_books = [book for book in books_cache if book.matches(query)]

    if not visible_books:
        from app import ttk
        ttk.Label(list_frame, text='No books found.', padding=12).pack(anchor='w')
        return

    for book in visible_books:
        add_card_func(list_frame, book)

def export_catalogue_dialog():
    file_path = filedialog.asksaveasfilename(
        defaultextension=".json",
        filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
        initialfile="book_catalogue_export.json"
    )
    if file_path:
        try:
            from pathlib import Path
            Book.export_catalogue(Path(file_path))
            status_var.set(f"Exported to {Path(file_path).name}")
        except Exception as e:
            ttk.Messagebox.show_error("Export Error", str(e))
def import_catalogue_dialog():
    file_path = filedialog.askopenfilename(
        filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
    )
    if file_path:
        from import_dialog import ImportSelectionDialog
        dialog = ImportSelectionDialog(root, file_path)
        dialog.show()
