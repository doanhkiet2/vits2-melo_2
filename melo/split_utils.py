# import re
# import string
# from typing import List, Tuple, Union


# def split_sentences_vi(
#     raw_text: str,
#     max_sentences: int = 1,
#     max_words=30,
# ) -> List[str]:
#     """
#     Chunk the input text into smaller pieces, each containing
#     at most `max_sentences` sentences.

#     :param raw_text: The input text.
#     :param max_sentences: The maximum number of sentences in each chunk.
#     :return: A list of chunks.
#     """
#     raw_text = raw_text.replace("\n", ". ")
#     sentences = re.split(
#         r"(?<!\d\.)(?<!\w\.\w.)(?<![A-Z][a-z]\.)(?<=\.|\?|!)\s", raw_text
#     )
#     chunks = []
#     current_chunk = []
#     for sentence in sentences:
#         sentence = sentence.strip(string.punctuation + string.whitespace)
#         sentence += "."
#         split_sentence = []

#         # Split the sentence into smaller parts if it is too long
#         if len(sentence) > 1:
#             parts = re.split(r"[,:;]", sentence)
#             parts = [part.strip() for part in parts]
#             part = ""

#             for p in parts:
#                 merged_part = part + " " + p
#                 if len(merged_part.split()) > max_words:
#                     if len(part):
#                         split_sentence.append(
#                             part.strip(string.punctuation + string.whitespace)
#                         )
#                         part = p
#                     else:
#                         split_sentence.append(
#                             p.strip(string.punctuation + string.whitespace)
#                         )
#                         part = ""
#                 else:
#                     part += ", " + p

#             if len(part):
#                 split_sentence.append(
#                     part.strip(string.punctuation + string.whitespace)
#                 )

#         # If the sentence is less than the max_sentences, add it to the current_chunk
#         for sen in split_sentence:
#             if len(current_chunk) < max_sentences:
#                 current_chunk.append(sen)
#             else:
#                 chunks.append(" ".join(current_chunk))
#                 current_chunk = [sen]

#     # Add the last chunk
#     if len(current_chunk) > 0:
#         chunks.append(" ".join(current_chunk))
#     return chunks


# def split_sentence(text, min_len=10, language_str="EN"):
#     if language_str in ["EN", "FR", "ES", "SP"]:
#         sentences = split_sentences_latin(text, min_len=min_len)
#     elif language_str == "VI":
#         sentences = split_sentences_vi(text)
#     else:
#         sentences = split_sentences_zh(text, min_len=min_len)
#     return sentences


# def split_sentences_latin(text, min_len=10):
#     text = re.sub("[。！？；]", ".", text)
#     text = re.sub("[，]", ",", text)
#     text = re.sub("[“”]", '"', text)
#     text = re.sub("[‘’]", "'", text)
#     text = re.sub(r"[\<\>\(\)\[\]\"\«\»]+", "", text)
#     return [item.strip() for item in txtsplit(text, 256, 512) if item.strip()]


# def split_sentences_zh(text, min_len=10):
#     text = re.sub("[。！？；]", ".", text)
#     text = re.sub("[，]", ",", text)
#     # 将文本中的换行符、空格和制表符替换为空格
#     text = re.sub("[\n\t ]+", " ", text)
#     # 在标点符号后添加一个空格
#     text = re.sub("([,.!?;])", r"\1 $#!", text)
#     # 分隔句子并去除前后空格
#     # sentences = [s.strip() for s in re.split('(。|！|？|；)', text)]
#     sentences = [s.strip() for s in text.split("$#!")]
#     if len(sentences[-1]) == 0:
#         del sentences[-1]

#     new_sentences = []
#     new_sent = []
#     count_len = 0
#     for ind, sent in enumerate(sentences):
#         new_sent.append(sent)
#         count_len += len(sent)
#         if count_len > min_len or ind == len(sentences) - 1:
#             count_len = 0
#             new_sentences.append(" ".join(new_sent))
#             new_sent = []
#     return merge_short_sentences_zh(new_sentences)


# def merge_short_sentences_en(sens):
#     """Avoid short sentences by merging them with the following sentence.

#     Args:
#         List[str]: list of input sentences.

#     Returns:
#         List[str]: list of output sentences.
#     """
#     sens_out = []
#     for s in sens:
#         # If the previous sentense is too short, merge them with
#         # the current sentence.
#         if len(sens_out) > 0 and len(sens_out[-1].split(" ")) <= 2:
#             sens_out[-1] = sens_out[-1] + " " + s
#         else:
#             sens_out.append(s)
#     try:
#         if len(sens_out[-1].split(" ")) <= 2:
#             sens_out[-2] = sens_out[-2] + " " + sens_out[-1]
#             sens_out.pop(-1)
#     except:
#         pass
#     return sens_out


# def merge_short_sentences_zh(sens):
#     # return sens
#     """Avoid short sentences by merging them with the following sentence.

#     Args:
#         List[str]: list of input sentences.

#     Returns:
#         List[str]: list of output sentences.
#     """
#     sens_out = []
#     for s in sens:
#         # If the previous sentense is too short, merge them with
#         # the current sentence.
#         if len(sens_out) > 0 and len(sens_out[-1]) <= 2:
#             sens_out[-1] = sens_out[-1] + " " + s
#         else:
#             sens_out.append(s)
#     try:
#         if len(sens_out[-1]) <= 2:
#             sens_out[-2] = sens_out[-2] + " " + sens_out[-1]
#             sens_out.pop(-1)
#     except:
#         pass
#     return sens_out


# def txtsplit(text, desired_length=100, max_length=200):
#     """Split text it into chunks of a desired length trying to keep sentences intact."""
#     text = re.sub(r"\n\n+", "\n", text)
#     text = re.sub(r"\s+", " ", text)
#     text = re.sub(r'[""]', '"', text)
#     text = re.sub(r"([,.?!])", r"\1 ", text)
#     text = re.sub(r"\s+", " ", text)

#     rv = []
#     in_quote = False
#     current = ""
#     split_pos = []
#     pos = -1
#     end_pos = len(text) - 1

#     def seek(delta):
#         nonlocal pos, in_quote, current
#         is_neg = delta < 0
#         for _ in range(abs(delta)):
#             if is_neg:
#                 pos -= 1
#                 current = current[:-1]
#             else:
#                 pos += 1
#                 current += text[pos]
#             if text[pos] == '"':
#                 in_quote = not in_quote
#         return text[pos]

#     def peek(delta):
#         p = pos + delta
#         return text[p] if p < end_pos and p >= 0 else ""

#     def commit():
#         nonlocal rv, current, split_pos
#         rv.append(current)
#         current = ""
#         split_pos = []

#     while pos < end_pos:
#         c = seek(1)
#         if len(current) >= max_length:
#             if len(split_pos) > 0 and len(current) > (desired_length / 2):
#                 d = pos - split_pos[-1]
#                 seek(-d)
#             else:
#                 while c not in "!?.\n " and pos > 0 and len(current) > desired_length:
#                     c = seek(-1)
#             commit()
#         elif not in_quote and (c in "!?\n" or (c in ".," and peek(1) in "\n ")):
#             while (
#                 pos < len(text) - 1 and len(current) < max_length and peek(1) in "!?."
#             ):
#                 c = seek(1)
#             split_pos.append(pos)
#             if len(current) >= desired_length:
#                 commit()
#         elif in_quote and peek(1) == '"' and peek(2) in "\n ":
#             seek(2)
#             split_pos.append(pos)
#     rv.append(current)
#     rv = [s.strip() for s in rv]
#     rv = [s for s in rv if len(s) > 0 and not re.match(r"^[\s\.,;:!?]*$", s)]
#     return rv


# if __name__ == "__main__":
#     zh_text = "好的，我来给你讲一个故事吧。从前有一个小姑娘，她叫做小红。小红非常喜欢在森林里玩耍，她经常会和她的小伙伴们一起去探险。有一天，小红和她的小伙伴们走到了森林深处，突然遇到了一只凶猛的野兽。小红的小伙伴们都吓得不敢动弹，但是小红并没有被吓倒，她勇敢地走向野兽，用她的智慧和勇气成功地制服了野兽，保护了她的小伙伴们。从那以后，小红变得更加勇敢和自信，成为了她小伙伴们心中的英雄。"
#     en_text = "I didn’t know what to do. I said please kill her because it would be better than being kidnapped,” Ben, whose surname CNN is not using for security concerns, said on Wednesday. “It’s a nightmare. I said ‘please kill her, don’t take her there.’"
#     sp_text = "¡Claro! ¿En qué tema te gustaría que te hable en español? Puedo proporcionarte información o conversar contigo sobre una amplia variedad de temas, desde cultura y comida hasta viajes y tecnología. ¿Tienes alguna preferencia en particular?"
#     fr_text = "Bien sûr ! En quelle matière voudriez-vous que je vous parle en français ? Je peux vous fournir des informations ou discuter avec vous sur une grande variété de sujets, que ce soit la culture, la nourriture, les voyages ou la technologie. Avez-vous une préférence particulière ?"

#     print(split_sentence(zh_text, language_str="ZH"))
#     print(split_sentence(en_text, language_str="EN"))
#     print(split_sentence(sp_text, language_str="SP"))
#     print(split_sentence(fr_text, language_str="FR"))



# split_utils.py

import re
from typing import List, Dict, Any

# =========================
# VI CONFIG
# =========================

PAUSE_BY_BREAK_TYPE = {
    "comma": 0.10,
    "soft": 0.15,
    "period": 0.35,
    "question": 0.40,
    "exclaim": 0.40,
    "newline": 0.70,
    "hard": 0.12,
    "end": 0.00,
}

def merge_lonely_quotes_vi(chunks):
    """
    Gộp các chunk chỉ có dấu quote vào chunk trước.
    Ví dụ:
    ['Thời cơ đã tới, đi thôi.', '"']
    -> ['Thời cơ đã tới, đi thôi."']
    """
    out = []

    for c in chunks:
        c = c.strip()
        if not c:
            continue

        # chunk chỉ gồm quote / ngoặc đóng
        if re.fullmatch(r'["“”\'’)\]\}]+', c):
            if out:
                out[-1] = out[-1].rstrip() + c
            else:
                out.append(c)
        else:
            out.append(c)

    return out

def count_words(text: str) -> int:
    return len(text.strip().split())


def normalize_space_keep_newline(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def split_long_by_words(text: str, hard_max_words: int) -> List[str]:
    words = text.split()
    if len(words) <= hard_max_words:
        return [text.strip()]

    out = []
    for i in range(0, len(words), hard_max_words):
        part = " ".join(words[i : i + hard_max_words]).strip()
        if part:
            out.append(part)
    return out


def split_sentences_vi_with_meta(
    raw_text: str,
    max_words: int = 28,
    hard_max_words: int = 36,
    min_soft_words: int = 4,
) -> List[Dict[str, Any]]:
    """
    Split tiếng Việt cho TTS, có metadata pause.

    Trả về:
    [
        {
            "text": "...",
            "break_type": "comma|period|newline|hard|end",
            "pause_after": 0.35
        }
    ]

    Logic:
    - \\n là điểm nghỉ riêng, pause dài hơn dấu chấm.
    - . ? ! là câu chính, cho phép chunk ngắn dưới 3 từ.
    - Dấu phẩy là điểm cắt mềm, nếu chunk trước < min_soft_words thì không tách.
    - Nếu quá dài mà không có dấu phẩy thì cắt cứng theo hard_max_words.
    """

    text = normalize_space_keep_newline(raw_text)
    if not text:
        return []

    # Tách giữ delimiter: . ? ! hoặc newline
    tokens = re.split(r"([.!?][\"“”']*|\n+)", text)

    units = []

    for i in range(0, len(tokens), 2):
        body = tokens[i].strip()
        delim = tokens[i + 1] if i + 1 < len(tokens) else ""

        if not body:
            continue
                      
        if delim.startswith("\n"):
            break_type = "newline"
            end_punc = "."
        elif delim.startswith("."):
            break_type = "period"
            end_punc = delim
        elif delim.startswith("?"):
            break_type = "question"
            end_punc = delim
        elif delim.startswith("!"):
            break_type = "exclaim"
            end_punc = delim
        else:
            break_type = "end"
            end_punc = "."            

        units.append(
            {
                "text": body + end_punc,
                "break_type": break_type,
            }
        )

    chunks = []

    for unit in units:
        sentence = unit["text"]
        sentence_break_type = unit["break_type"]

        # tách theo dấu phẩy, giữ dấu phẩy ở cuối part trước
        parts = re.findall(r"[^,]+,?", sentence)

        current = ""

        for part in parts:
            part = part.strip()
            if not part:
                continue

            candidate = (current + " " + part).strip() if current else part

            if current and count_words(candidate) > max_words:
                # chỉ tách theo dấu phẩy nếu current đủ dài
                if count_words(current) >= min_soft_words:
                    chunks.append(
                        {
                            "text": current.strip(),
                            "break_type": "comma" if current.endswith(",") else "soft",
                        }
                    )
                    current = part
                else:
                    current = candidate

                # nếu part vẫn quá dài thì cắt cứng
                while count_words(current) > hard_max_words:
                    hard_parts = split_long_by_words(current, hard_max_words)
                    for hp in hard_parts[:-1]:
                        chunks.append(
                            {
                                "text": hp.strip(),
                                "break_type": "hard",
                            }
                        )
                    current = hard_parts[-1]

            else:
                current = candidate

                # không có dấu phẩy quá lâu thì cắt cứng
                while count_words(current) > hard_max_words:
                    hard_parts = split_long_by_words(current, hard_max_words)
                    for hp in hard_parts[:-1]:
                        chunks.append(
                            {
                                "text": hp.strip(),
                                "break_type": "hard",
                            }
                        )
                    current = hard_parts[-1]

        if current:
            chunks.append(
                {
                    "text": current.strip(),
                    "break_type": sentence_break_type,
                }
            )

    # thêm pause_after
    out = []
    for item in chunks:
        text = item["text"].strip()
        if not text:
            continue

        break_type = item["break_type"]
        out.append(
            {
                "text": text,
                "break_type": break_type,
                "pause_after": PAUSE_BY_BREAK_TYPE.get(break_type, 0.15),
            }
        )
    def merge_lonely_quote_meta(items):
        merged = []

        for item in items:
            text = item["text"].strip()

            if re.fullmatch(r'["“”\'’)\]\}\.!?,;:]+', text):
                if merged:
                    merged[-1]["text"] = merged[-1]["text"].rstrip() + text
                    merged[-1]["break_type"] = item.get(
                        "break_type",
                        merged[-1].get("break_type", "soft"),
                    )
                    merged[-1]["pause_after"] = item.get(
                        "pause_after",
                        merged[-1].get("pause_after", 0.15),
                    )
                else:
                    merged.append(item)
            else:
                merged.append(item)

        return merged

    out = merge_lonely_quote_meta(out)
    return out

def split_sentences_vi(
    raw_text: str,
    max_sentences: int = 1,
    max_words: int = 28,
    hard_max_words: int = 36,
) -> List[str]:
    items = split_sentences_vi_with_meta(
        raw_text=raw_text,
        max_words=max_words,
        hard_max_words=hard_max_words,
    )
    chunks = [x["text"] for x in items]
    chunks = merge_lonely_quotes_vi(chunks)
    return chunks


# =========================
# OLD API
# =========================


def split_sentence(text, min_len=10, language_str="EN"):
    if language_str in ["EN", "FR", "ES", "SP"]:
        sentences = split_sentences_latin(text, min_len=min_len)
    elif language_str == "VI":
        sentences = split_sentences_vi(text)
    else:
        sentences = split_sentences_zh(text, min_len=min_len)
    return sentences


# =========================
# LATIN / ZH OLD CODE
# =========================


def split_sentences_latin(text, min_len=10):
    text = re.sub("[。！？；]", ".", text)
    text = re.sub("[，]", ",", text)
    text = re.sub("[“”]", '"', text)
    text = re.sub("[‘’]", "'", text)
    text = re.sub(r"[\<\>\(\)\[\]\"\«\»]+", "", text)
    return [item.strip() for item in txtsplit(text, 256, 512) if item.strip()]


def split_sentences_zh(text, min_len=10):
    text = re.sub("[。！？；]", ".", text)
    text = re.sub("[，]", ",", text)
    text = re.sub("[\n\t ]+", " ", text)
    text = re.sub("([,.!?;])", r"\1 $#!", text)

    sentences = [s.strip() for s in text.split("$#!")]
    if len(sentences) and len(sentences[-1]) == 0:
        del sentences[-1]

    new_sentences = []
    new_sent = []
    count_len = 0

    for ind, sent in enumerate(sentences):
        new_sent.append(sent)
        count_len += len(sent)

        if count_len > min_len or ind == len(sentences) - 1:
            count_len = 0
            new_sentences.append(" ".join(new_sent))
            new_sent = []

    return merge_short_sentences_zh(new_sentences)


def merge_short_sentences_zh(sens):
    sens_out = []

    for s in sens:
        if len(sens_out) > 0 and len(sens_out[-1]) <= 2:
            sens_out[-1] = sens_out[-1] + " " + s
        else:
            sens_out.append(s)

    try:
        if len(sens_out[-1]) <= 2:
            sens_out[-2] = sens_out[-2] + " " + sens_out[-1]
            sens_out.pop(-1)
    except Exception:
        pass

    return sens_out


def txtsplit(text, desired_length=100, max_length=200):
    text = re.sub(r"\n\n+", "\n", text)
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r'[""]', '"', text)
    text = re.sub(r"([,.?!])", r"\1 ", text)
    text = re.sub(r"\s+", " ", text)

    rv = []
    in_quote = False
    current = ""
    split_pos = []
    pos = -1
    end_pos = len(text) - 1

    def seek(delta):
        nonlocal pos, in_quote, current

        is_neg = delta < 0

        for _ in range(abs(delta)):
            if is_neg:
                pos -= 1
                current = current[:-1]
            else:
                pos += 1
                current += text[pos]

            if text[pos] == '"':
                in_quote = not in_quote

        return text[pos]

    def peek(delta):
        p = pos + delta
        return text[p] if p < end_pos and p >= 0 else ""

    def commit():
        nonlocal rv, current, split_pos
        rv.append(current)
        current = ""
        split_pos = []

    while pos < end_pos:
        c = seek(1)

        if len(current) >= max_length:
            if len(split_pos) > 0 and len(current) > (desired_length / 2):
                d = pos - split_pos[-1]
                seek(-d)
            else:
                while c not in "!?.\n " and pos > 0 and len(current) > desired_length:
                    c = seek(-1)

            commit()

        elif not in_quote and (c in "!?\n" or (c in ".," and peek(1) in "\n ")):
            while (
                pos < len(text) - 1 and len(current) < max_length and peek(1) in "!?."
            ):
                c = seek(1)

            split_pos.append(pos)

            if len(current) >= desired_length:
                commit()

        elif in_quote and peek(1) == '"' and peek(2) in "\n ":
            seek(2)
            split_pos.append(pos)

    rv.append(current)

    rv = [s.strip() for s in rv]
    rv = [s for s in rv if len(s) > 0 and not re.match(r"^[\s\.,;:!?]*$", s)]

    return rv


if __name__ == "__main__":
    vi_text = """Hắn im lặng.

Nàng nói, ta không sao, thật đấy, nhưng sắc mặt lại trắng bệch."""

    print("OLD:")
    print(split_sentence(vi_text, language_str="VI"))

    print("\nWITH META:")
    for x in split_sentences_vi_with_meta(vi_text):
        print(x)
