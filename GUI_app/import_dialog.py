import ttkbootstrap as ttk
from tkinter import ttk as tk_ttk
from app import root, status_var
from CLI_app.book_get_store import Book

class ImportSelectionDialog:
    def __init__(self, parent, file_path):
        self.parent = parent
        self.file_path = file_path
        self.books = []
        self.selected_books_data = []

        self.dialog = ttk.Toplevel(parent)
        self.dialog.title("Select Books to Import")
        self.dialog.geometry("600x500")
        self.dialog.grab_set() # Make it modal

        self.setup_ui()
        self.load_books()

    def setup_ui(self):
        container = ttk.Frame(self.dialog, padding=20)
        container.pack(fill='both', expand=True)

        ttk.Label(container, text="Select books to import into your catalogue:", font=('Segoe UI', 12, 'bold')).pack(anchor='w', pady=(0, 10))

        # Toolbar
        toolbar = ttk.Frame(container)
        toolbar.pack(fill='x', pady=(0, 10))
        
        ttk.Button(toolbar, text="Select All", bootstyle="secondary-outline", command=self.select_all).pack(side='left', padx=(0, 5))
        ttk.Button(toolbar, text="Clear Selection", bootstyle="secondary-outline", command=self.clear_selection).pack(side='left')

        # Listbox for books
        list_container = ttk.Frame(container)
        list_container.pack(fill='both', expand=True)

        # Use a canvas and frame for a scrollable list of checkboxes
        self.canvas = tk_ttk.Canvas(list_container, highlightthickness=0, bg=self.dialog.cget('bg'))
        self.scrollbar = ttk.Scrollbar(list_container, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        
        # Adjust canvas width to match frame
        self.canvas.bind('<Configure>', self._on_canvas_configure)

        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side='left', fill='both', expand=True)
        self.scrollbar.pack(side='right', fill='y')

        # Footer
        footer = ttk.Frame(container)
        footer.pack(fill='x', pady=(10, 0))
        
        ttk.Button(footer, text="Import Selected", bootstyle="primary", command=self.perform_import).pack(side='right')
        ttk.Button(footer, text="Cancel", bootstyle="danger-outline", command=self.dialog.destroy).pack(side='left', padx= (0, 10))

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def load_books(self):
        self.selected_books_data = []
        try:
            self.books = Book.load_books_from_file(self.file_path)
        except Exception as e:
            ttk.Messagebox.showerror("Error", f"Failed to load books: {e}")
            self.dialog.destroy()
            return

        for book in self.books:
            frame = ttk.Frame(self.scrollable_frame, padding=5)
            frame.pack(fill='x', expand=True)

            var = tk_ttk.BooleanVar(value=True)
            cb = ttk.Checkbutton(frame, text=f"{book.title} by {', '.join(book.authors) if book.authors else 'Unknown'}", 
                                 variable=var)
            cb.pack(anchor='w')
            
            self.selected_books_data.append((var, book))

    def select_all(self):
        for var, _ in self.selected_books_data:
            var.set(True)

    def clear_selection(self):
        for var, _ in self.selected_books_data:
            var.set(False)

    def perform_import(self):
        to_import = [book for var, book in self.selected_books_data if var.get()]
        if not to_import:
            ttk.Messagebox.showwarning("Import", "No books selected for import.")
            return
        
        try:
            new_count = Book.merge_books(to_import)
            status_var.set(f"Imported {new_count} new books.")
            self.dialog.destroy()
        except Exception as e:
            ttk.Messagebox.showerror("Import Error", str(e))

    def show(self):
        self.dialog.mainloop()
