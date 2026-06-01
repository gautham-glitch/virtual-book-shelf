from pathlib import Path
import sys
from typing import Any, Callable
import ttkbootstrap as ttk



PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLI_ROOT = PROJECT_ROOT / 'CLI_app'

for path in (PROJECT_ROOT, CLI_ROOT):
    path_text = str(path)
    if path_text not in sys.path:
        sys.path.insert(0, path_text)

root = ttk.Window(themename='superhero') #type: ignore


root.title('Book Catalogue')
root.geometry('1100x720')
root.minsize(900, 580)

# Global variables for app state
search_var = ttk.StringVar() 
isbn_var = ttk.StringVar() 
status_var = ttk.StringVar()
list_frame = None
current_page_frame = None
cover_image_ref = None



def show(page_func: Callable[..., Any], **kwargs: Any) -> None:
    global current_page_frame
    for widget in root.winfo_children():
        widget.destroy()
    
    current_page_frame = ttk.Frame(root, padding=18)
    current_page_frame.pack(fill='both', expand=True)
    
    page_func(current_page_frame, **kwargs)


