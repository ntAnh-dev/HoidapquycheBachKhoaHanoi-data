from pypdf import PdfReader
import os
import re

base = ["b", "c", "d", "đ", "g", "h", "k", "l", "m", "n", "p", "q", "r", "s", "t", "v", "x"]
vietnamese_consonants = base + [c.upper() for c in base]

def fix_spacing_after_consonant(text: str) -> str:
  ready_to_merge = False
  for c in vietnamese_consonants:
    if c == ' ': ready_to_merge = True
    else:
      if ready_to_merge:
        pattern = rf"{c}\s+(?=[A-Za-zÀ-ỹ])"
        text = re.sub(pattern, c, text)
      ready_to_merge = False
  return text

def clean_vietnamese_text(text: str) -> str:
    text = re.sub(r'\s+([,.!?;:])', r'\1', text)
    text = text.replace(" .", ".").replace(" ,", ",")
    text = text.encode("utf-8", "ignore").decode("utf-8")
    text = fix_spacing_after_consonant(text)

    return text.strip()

def simple_list_patterns(text): # Patterns no.1
  data = []
  sections = re.split(r"\n\s*(?=\d+\.\s)", text)
  if not re.match(r"^\d+\.", sections[0]):
    sections = sections[1:]
  for sec in sections:
    lines = sec.strip().split("\n", 1)
    if len(lines) < 2: continue
    title_line = lines[0].strip()
    content = lines[1].strip()
    m = re.match(r"(\d+)\.\s*(.+)", title_line)

    if m:
      sec_id, sec_title = m.groups()
      subs = re.split(r"(?=\n[A-Z]\.\s)", content)
      sub_list = []
      for sub in subs:
        m2 = re.match(r"([A-D])\.\s*(.+?)(?=\n[A-D]\.|$)", sub, re.S)
        print(m2, sub)
        if m2:
          sub_id, sub_content = m2.groups()
          sub_list.append({"sub_id": sub_id, "content": sub_content.strip()})
      if sub_list: print(sub_list)
      data.append({"section_id": sec_id, "section_title": sec_title, "subsections": sub_list or None})
  return data

folder_path = "Data/PDF"

def find_correct_answer(answers: list):
  got_answers = [answer.split('.')[0].strip() for answer in answers if len(answer) > 0]
  pattern_01 = [answer for answer in got_answers if answer.split(' ')[0] == '@®']
  if len(pattern_01) == 1:
    return pattern_01[0].strip()
  
  pattern_02 = [answer for answer in got_answers if answer.split(' ')[0] == '@']
  if len(pattern_02) == 1:
    return pattern_02[0].strip()
  
  pattern_03 = [answer for answer in got_answers if len(answer.split(' ')[0]) > 1]
  if len(pattern_03) == 1:
    return pattern_03[0].strip()

  pattern_04 = [answer for answer in got_answers if answer.split(' ')[0] != 'C']
  if len(pattern_04) == 1:
    return pattern_04[0].strip()

  pattern_05 = [answer for answer in got_answers if answer.split(' ')[0] == '®']
  if len(pattern_05) == 1:
    return pattern_05[0].strip()

  pattern_06 = [answer for answer in got_answers if len(answer.split(' ')[0]) > 2]
  if len(pattern_06) == 1:
    return pattern_06[0].strip()

  pattern_07 = [answer for answer in got_answers if answer.split(' ')[0] == ')']
  if len(pattern_07) == 1:
    return pattern_07[0].strip()
  
  pattern_08 = [answer for answer in got_answers if answer.split(' ')[0][0:2] != 'CC']
  if len(pattern_08) == 1:
    return pattern_08[0].strip()

  return None

def extract_questions_from_text(pages: list):
  questions = []
  question = ''
  answer = []
  with open("Data/PDF/QA/log.txt", "a", encoding="utf-8") as f:
    questions = []
    question = ''
    start = -1
    lines = []
    has_answer = 0
    for i, page in enumerate(pages):
      # print(f"====Processing page {i+1}/{len(pages)}====")
      # f.write(f"====Processing page {i+1}/{len(pages)}====\n")
      if i == 0: # First page has different format
        lines += [line.strip() for line in page.splitlines() if line.strip()][6:]
      else:
        lines += [line.strip() for line in page.splitlines() if line.strip()]
      
    for j, line in enumerate(lines):
      # Start line
      if line[0] == '—' or line.split(' ')[0][-1] == '.' or (start == -1 and '*' in line):
        ## Process for answer
        if len(questions) > 0:
          answers = []
          for k in range(questions[-1]['endIndex'] + 1, j):
            answer_part = lines[k].strip()
            if len(answer_part) > 0:
              if answer_part[0] >= 'a' and answer_part[0] <= 'z' and len(answers) > 0:
                answers[-1] += answer_part
              else: 
                answers.append(answer_part)
          
          got_answers = [answer.split('.')[0].strip() for answer in answers if len(answer) > 0]
          correct_answer = find_correct_answer(got_answers)
          if correct_answer:
            questions[-1]['correctAnswer'] = correct_answer.strip()
            has_answer += 1
          else:
            print(got_answers)
          questions[-1]['answer'] = got_answers
        ## End
        start = j
        question = line
      elif start > -1:
        question += ' ' + line

      # End line
      if '*' in question:
        questions.append({ "question": question.strip(), "startIndex": start, "endIndex" : j })
        question = ''
        start = -1

    print(has_answer)

  return questions

# for filename in os.listdir(folder_path):
#   if filename.endswith(".pdf") and filename.startswith("KI"):
#     print(f"Processing file: {filename}")
#     file_path = os.path.join(folder_path, filename)
#     reader = PdfReader(file_path)
#     # text_content = ""
#     # pages = []
#     # for page in reader.pages:
#     #   text_content += page.extract_text() + "\n"
#     #   pages.append(page.extract_text())
    
#     # extract_questions_from_text(pages)
#     fields = reader.get_form_text_fields()

#     for name, value in fields.items():
#         print(f"{name}: {value}")
#     break

###

# file_path = "Quy định về công tác tổ chức đội tuyển tham dự các kỳ thi Olympic môn học và kỳ thi về đổi mới, sáng tạo và khởi nghiệp.pdf"

# reader = PdfReader(file_path)

# num_pages = len(reader.pages)

# full_text = ''
# metadata = ''
# for i in range(num_pages):
#   page = reader.pages[i]
#   text = page.extract_text()
#   if i == 0: metadata += text
#   else: full_text += text + '\n'

# clean_metadata = "\n".join([line.strip() for line in metadata.splitlines() if len(line.strip()) > 1])
# clean_text = "\n".join([line.strip() for line in full_text.splitlines() if len(line.strip()) > 1])

# ####
# chuong_chunks = re.split(r'(?=^Chương\s+[A-Z0-9IVXLCDM]+)', clean_text, flags=re.MULTILINE)
# chuong_chunks = [chunk.strip() for chunk in chuong_chunks if chunk.strip()]

# def extract_title(dieu):
#   dieu_chunks = re.split(r'(?=^Điều\s+\d+\.)', chuong, flags=re.MULTILINE)
#   dieu_chunks = [chunk.strip() for chunk in dieu_chunks if chunk.strip()]
#   return ' '.join(dieu_chunks[0].splitlines()).strip()

# def extract_dieu(chuong):
#   dieu_chunks = re.split(r'(?=^Điều\s+\d+\.)', chuong, flags=re.MULTILINE)
#   dieu_chunks = [chunk.strip() for chunk in dieu_chunks if chunk.strip()]
#   return dieu_chunks[1:]

# extracted_data = []
# for chuong in chuong_chunks[1:]:
#   extracted_data.append({
#     "title": extract_title(chuong),
#     "subsections": extract_dieu(chuong)
#   })

# import json

# saved_data = {
#   "name": "Quy định về công tác tổ chức đội tuyển tham dự các kỳ thi Olympic môn học và kỳ thi về đổi mới, sáng tạo và khởi nghiệp",
#   "abstract": "Quy định về công tác tổ chức đội tuyển tham dự các kỳ thi Olympic môn học và kỳ thi về đổi mới, sáng tạo và khởi nghiệp",
#   "sections": extracted_data
# }

# with open("04.json", "w", encoding="utf-8") as f:
#   json.dump(saved_data, f, ensure_ascii=False, indent=4)

####
# dieu_chunks = re.split(r'(?=^Điều\s+\d+\.)', clean_text, flags=re.MULTILINE)
# dieu_chunks = [chunk.strip() for chunk in dieu_chunks if chunk.strip()]

# print(dieu_chunks[1])
# print('---')

# def split_by_subindex(chunk):
#   parts = re.split(r'(?=\n\d+\.\s)', chunk)
#   return [p.strip() for p in parts if p.strip()]

# extracted_data = []
# split_result = []
# max_char = int(0)
# for dieu in dieu_chunks[1:]:
#   title = dieu.splitlines()[0]
#   sub_parts = split_by_subindex("\n".join(dieu.splitlines()[1:]))
#   print(title)
#   print('---')
#   print(sub_parts)
#   for sub in sub_parts:
#     if len(sub) > max_char: max_char = len(sub)
#   if len(dieu) > max_char: max_char = len(dieu)
#   print('---')
#   extracted_data.append({
#     "title": title,
#     "subsections": sub_parts
#   })

# print(max_char)
# saved_data = {
#   "name": "Quy định xét cấp học bổng khuyến khích học tập tại Đại học Bách khoa Hà Nội",
#   "abstract": "Quy định xét cấp học bổng khuyến khích học tập tại Đại học Bách khoa Hà Nội",
#   "sections": extracted_data
# }

# import json

# with open("01.json", "w", encoding="utf-8") as f:
#   json.dump(saved_data, f, ensure_ascii=False, indent=4)

############ 

from pdf2image import convert_from_path
import pytesseract

custom_oem_psm_config = r'--oem 3 --psm 6'

pages = convert_from_path("Quy định công nhận tín chỉ và chuyển đổi kết quả học phần tương đương.pdf")
full_text = ''
for i, page in enumerate(pages):
  text = pytesseract.image_to_string(page, lang="vie", config=custom_oem_psm_config)
  if i > 0:
    full_text += '\n' + text

cleaned_text = "\n".join([line.strip() for line in full_text.splitlines() if len(line.strip()) > 1])
dieu_text = cleaned_text.split('ST HIỆU TRƯỞNG')[0].replace('Điền', 'Điều')
dieu_chunks = re.split(r'(?=^Điều\s+\d)', dieu_text, flags=re.MULTILINE)
dieu_chunks = [chunk.strip() for chunk in dieu_chunks if chunk.strip()]
sections = []
for dieu in dieu_chunks[1:]:
  title = dieu.splitlines()[0]
  content = '\n'.join(dieu.splitlines()[1:])
  sections.append({
    "title": title,
    "content": content
  })

saved_data = {
  "name": "Quy định công nhận tín chỉ và chuyển đổi kết quả học phần tương đương",
  "abstract": "Quy định công nhận tín chỉ và chuyển đổi kết quả học phần tương đương",
  "sections": sections
}
print('---')
import json
with open("07.json", "w", encoding="utf-8") as f:
  json.dump(saved_data, f, ensure_ascii=False, indent=4)

# extracted_data = extract_questions_from_text(texts[:-1])

# import json

# # Ghi vào file JSON
# with open("Data/PDF/QA/question_anser.json", "w", encoding="utf-8") as f:
#     json.dump(extracted_data, f, ensure_ascii=False, indent=4)


# print("Get:", len(extracted_data), "/150 questions")
