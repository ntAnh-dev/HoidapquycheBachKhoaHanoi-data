from pypdf import PdfReader
import os
import re

file_path = "Quy định ngoại ngữ K70.pdf"

reader = PdfReader(file_path)

num_pages = len(reader.pages)

page_text = []
for i in range(num_pages):
  page = reader.pages[i]
  text = page.extract_text()
  if i > 0:
    page_text.append(re.sub(r'[^\S\n]+', ' ', text).strip())
  
full_content = "\n".join(page_text)

dieu_text = full_content.split('\nPhụ lục I')[0]
print(dieu_text)

dieu_chunks = dieu_text.split("Điều ")
print(dieu_chunks)
dieu_chunks = ['Điều ' + chunk for chunk in dieu_chunks if chunk.strip()]

print(len(dieu_chunks))