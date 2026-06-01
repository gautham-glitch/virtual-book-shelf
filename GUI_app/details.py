import webbrowser
from app import show
import ttkbootstrap as ttk
import book_manage

def details(container, book):
    nav_bar = ttk.Frame(container)
    nav_bar.pack(fill='x', pady=(0, 15))
    
    def go_back():
        from home import home
        show(home)
        
    ttk.Button(nav_bar, text='← Back to Library', command=go_back).pack(side='left')
    ttk.Button(
        nav_bar, 
        text='Delete Book', 
        bootstyle='danger', #type: ignore
        command=lambda: book_manage.delete_current_book(book, on_delete_success)
    ).pack(anchor='w', side = "right")

    book_details = book.details
    authors = ', '.join(book.authors) if book.authors else 'Unknown author'
    genres = ', '.join(book_details.genres) if book_details.genres else 'No genres saved'
    cover_url = book_details.cover_url or book.cover_url

    top = ttk.Frame(container)
    top.pack(fill='x')

    cover_box = ttk.Frame(top, width=240, height=340)
    cover_box.pack(side='left', anchor='n', padx=(0, 24))
    cover_box.pack_propagate(False)

    cover_label = ttk.Label(cover_box, text='Cover image\nnot available', anchor='center', justify='center')
    cover_label.pack(expand=True)
    book_manage.load_cover(cover_url, cover_label)

    summary = ttk.Frame(top)
    summary.pack(side='left', fill='both', expand=True, anchor='n')

    ttk.Label(summary, text=book.title, font=('Segoe UI', 22, 'bold'), wraplength=540).pack(anchor='w')
    if book.subtitle:
        ttk.Label(summary, text=book.subtitle, font=('Segoe UI', 12), wraplength=540).pack(anchor='w')
    ttk.Label(summary, text=f'by {authors}', font=('Segoe UI', 11)).pack(anchor='w', pady=(4, 12))

    facts = [
        ('ISBN-13', book.isbn_13 or 'unknown'),
        ('ISBN-10', book.isbn_10 or 'unknown'),
        ('Published', book_details.publish_date or book_details.publish_year or 'unknown'),
        ('Publisher', book_details.publisher or 'unknown'),
        ('Pages', book_details.page_count or 'unknown'),
        ('Genres', genres),
    ]

    for label, value in facts:
        ttk.Label(summary, text=f'{label}: {value}', wraplength=540).pack(anchor='w')

    ttk.Label(container, text='Description', font=('Segoe UI', 13, 'bold')).pack(anchor='w', pady=(18, 4))
    ttk.Label(
        container,
        text=book.description or 'No description saved.',
        wraplength=760,
        justify='left',
    ).pack(anchor='w')

    link_row = ttk.Frame(container)
    link_row.pack(anchor='w', pady=(18, 0))

    links = book_manage.build_links(book)
    for label, url in links.items():
        ttk.Button(link_row, text=label, command=lambda u=url: webbrowser.open(u)).pack(side='left', padx=(0, 8))

    if cover_url:
        ttk.Button(container, text='Open cover image', command=lambda: webbrowser.open(cover_url)).pack(anchor='w', pady=(8, 0))

    def on_delete_success():
        from home import home
        show(home)

    
