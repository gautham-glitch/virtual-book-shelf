import requests

isbn = "9780451524935"
url = f"https://www.googleapis.com/books/v1/volumes?q=isbn:{isbn}"
headers = {"User-Agent": "BookCatalogueWebsite/1.0 (gautitheexplorer@gmail.com)"}
res = requests.get(url, timeout=4, headers=headers)
print(res.status_code)
data = res.json()
import json
print(json.dumps(data, indent=2))
