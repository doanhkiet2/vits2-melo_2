# import torch
# from transformers import AutoTokenizer, AutoModelForMaskedLM
# import sys

# # ! Đây là mô hình phân biệt chữ hoa, chữ thường
# model_id = "vinai/phobert-base-v2"
# tokenizer = AutoTokenizer.from_pretrained(model_id)
# model = AutoModelForMaskedLM.from_pretrained(model_id)


# def get_bert_feature(text, word2ph, device="cpu"):
#     if (
#         sys.platform == "darwin"
#         and torch.backends.mps.is_available()
#         and device == "cpu"
#     ):
#         device = "mps"
#     elif not torch.cuda.is_available():
#         device = "cpu"

#     model.to(device)

#     with torch.no_grad():
#         inputs = tokenizer(text, return_tensors="pt")

#         for i in inputs:
#             inputs[i] = inputs[i].to(device)
#         res = model(**inputs, output_hidden_states=True)
#         res = torch.cat(res["hidden_states"][-3:-2], -1)[0].cpu()

#     assert inputs["input_ids"].shape[-1] == len(
#         word2ph
#     ), f"{inputs['input_ids'].shape[-1]} != {len(word2ph)}"
    
#     word2phone = word2ph
#     phone_level_feature = []
#     for i in range(len(word2phone)):
#         repeat_feature = res[i].repeat(word2phone[i], 1)
#         phone_level_feature.append(repeat_feature)

#     phone_level_feature = torch.cat(phone_level_feature, dim=0)

#     return phone_level_feature.T


import sys
import torch
from transformers import AutoTokenizer, AutoModelForMaskedLM

# ! Đây là mô hình phân biệt chữ hoa, chữ thường
model_id = "vinai/phobert-base-v2"
tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForMaskedLM.from_pretrained(model_id)
model.eval()

_CURRENT_DEVICE = None


def _resolve_device(device="cpu"):
    if (
        sys.platform == "darwin"
        and torch.backends.mps.is_available()
        and (device is None or device == "cpu")
    ):
        return "mps"
    if device is None or not torch.cuda.is_available():
        return "cpu"
    return device


def _ensure_model_device(device):
    global _CURRENT_DEVICE
    dev = _resolve_device(device)
    if _CURRENT_DEVICE != dev:
        model.to(dev)
        model.eval()
        _CURRENT_DEVICE = dev
    return dev


def get_bert_feature(text, word2ph, device="cpu"):
    dev = _ensure_model_device(device)

    with torch.no_grad():
        inputs = tokenizer(text, return_tensors="pt")
        for i in inputs:
            inputs[i] = inputs[i].to(dev)
        res = model(**inputs, output_hidden_states=True)
        res = torch.cat(res["hidden_states"][-3:-2], -1)[0].cpu()

    assert inputs["input_ids"].shape[-1] == len(
        word2ph
    ), f"{inputs['input_ids'].shape[-1]} != {len(word2ph)}"

    phone_level_feature = []
    for i in range(len(word2ph)):
        repeat_feature = res[i].repeat(word2ph[i], 1)
        phone_level_feature.append(repeat_feature)

    phone_level_feature = torch.cat(phone_level_feature, dim=0)
    return phone_level_feature.T


def get_bert_feature_batch(texts, word2phs, device="cuda", batch_size=64):
    """
    Chạy PhoBERT theo batch. Trả về list các tensor [hidden_dim, total_phones]
    trên CPU (cùng định dạng với get_bert_feature).
    """
    if not texts:
        return []

    dev = _ensure_model_device(device)
    outputs = []

    for start in range(0, len(texts), batch_size):
        t_chunk = texts[start : start + batch_size]
        w_chunk = word2phs[start : start + batch_size]

        with torch.no_grad():
            inputs = tokenizer(
                t_chunk,
                return_tensors="pt",
                padding=True,
                truncation=False,
            )
            attn_mask = inputs["attention_mask"]
            inputs_dev = {k: v.to(dev) for k, v in inputs.items()}
            res = model(**inputs_dev, output_hidden_states=True)
            hidden = torch.cat(res["hidden_states"][-3:-2], -1).cpu()

        for b in range(len(t_chunk)):
            seq_len = int(attn_mask[b].sum().item())
            word2ph = w_chunk[b]
            assert seq_len == len(
                word2ph
            ), f"[idx={start+b}] seq_len {seq_len} != len(word2ph) {len(word2ph)}"

            res_b = hidden[b, :seq_len]
            phone_level_feature = []
            for i in range(len(word2ph)):
                phone_level_feature.append(res_b[i].repeat(word2ph[i], 1))
            phone_level_feature = torch.cat(phone_level_feature, dim=0)
            outputs.append(phone_level_feature.T)

    return outputs
