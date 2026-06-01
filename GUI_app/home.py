import tkinter as tk
from app import show, root, search_var, isbn_var, status_var
from CLI_app.book_get_store import Book
try:
    import ttkbootstrap as ttk
except ImportError:
    from tkinter import ttk

import book_manage

def home(container):
    header = ttk.Frame(container)
    header.pack(fill='x', pady=(0, 14))
    ttk.Label(header, text='Book Catalogue', font=('Segoe UI', 24, 'bold')).pack(anchor='w')
    ttk.Label(
        header,
        text='Save books, search your shelf, and jump straight to reading or details.',
        font=('Segoe UI', 10),
    ).pack(anchor='w')

    controls = ttk.Frame(container)
    controls.pack(fill='x', pady=(0, 12))

    ttk.Label(controls, text='ISBN').pack(side='left')
    isbn_entry = ttk.Entry(controls, textvariable=isbn_var, width=24)
    isbn_entry.pack(side='left', padx=(6, 8))
    
    def on_add_success(book):
        from details import details
        show(details, book=book)

    isbn_entry.bind('<Return>', lambda _: book_manage.add_book(on_add_success))
    ttk.Button(controls, text='Add book', command=lambda: book_manage.add_book(on_add_success)).pack(side='left', padx=(0, 16))

    ttk.Label(controls, text='Search').pack(side='left')
    search_entry = ttk.Entry(controls, textvariable=search_var, width=34)
    search_entry.pack(side='left', padx=(6, 8))
    
    def refresh():
        book_manage.refresh_books_list(list_frame, add_book_card)

    search_entry.bind('<KeyRelease>', lambda _: refresh())
    ttk.Button(controls, text='Clear', command=lambda: (search_var.set(''), refresh())).pack(side='left')

    list_holder = ttk.Frame(container)
    list_holder.pack(fill='both', expand=True)

    canvas = tk.Canvas(list_holder, highlightthickness=0, bg=root.cget('bg'))
    scrollbar = ttk.Scrollbar(list_holder, orient='vertical', command=canvas.yview)
    list_frame = ttk.Frame(canvas)

    list_frame.bind('<Configure>', lambda _: canvas.configure(scrollregion=canvas.bbox('all')))
    canvas.create_window((0, 0), window=list_frame, anchor='nw')
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side='left', fill='both', expand=True)
    scrollbar.pack(side='right', fill='y')

    footer = ttk.Frame(container)
    footer.pack(fill='x', pady=(10, 0))
    
    # Initialize status if not already set
    if not status_var.get():
        status_var.set(f'Catalogue file: {Book.STORAGE_PATH}')
    
    ttk.Label(footer, textvariable=status_var).pack(anchor='w')

    # Action buttons
    actions = ttk.Frame(footer)
    actions.pack(side='right')

    ttk.Button(actions, text='Import', bootstyle='info-outline', command=book_manage.import_catalogue_dialog).pack(side='left', padx=(0, 5)) #type: ignore
    ttk.Button(actions, text='Export', bootstyle='info-outline', command=book_manage.export_catalogue_dialog).pack(side='left', padx=(0, 5)) #type: ignore
    ttk.Button(footer, text='Refresh', command=refresh).pack(side='right', padx=(5, 0))

    refresh()


def add_book_card(parent, book):
    authors = ', '.join(book.authors) if book.authors else 'Unknown author'
    details_meta = book.details.publish_year or book.details.publish_date or 'unknown year'

    card = ttk.Frame(parent, padding=15, borderwidth=1, relief='solid')
    card.pack(fill='x', pady=8, padx=10)

    ttk.Label(card, text=book.title, font=('Segoe UI', 14, 'bold'), wraplength=500).pack(anchor='w')
    ttk.Label(card, text=f'by {authors}', wraplength=500).pack(anchor='w', pady=(2, 0))
    ttk.Label(card, text=f'{details_meta} | {book.id}', font=('Segoe UI', 9, 'italic')).pack(anchor='w', pady=(2, 8))
    
    def go_to_details():
        from details import details
        show(details, book=book)

    ttk.Button(card, text='View Details', bootstyle='primary-outline', command=go_to_details).pack(anchor='w') #type: ignore
