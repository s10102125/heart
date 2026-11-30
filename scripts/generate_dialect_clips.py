"""Generate experimental non-commercial UI clips using Meta MMS.
Romanizations are draft and require native-speaker review before production."""
import json, base64, io, wave, pathlib
import numpy as np
import torch
from transformers import VitsModel, AutoTokenizer

phrases = {
 "nan-TW": {"首頁":"siú-ia̍h","今天":"kin-á-ji̍t","家人":"ka-jîn","聯絡家人":"liân-lo̍k ka-jîn","撥打電話":"phah tiān-oē","健康":"kiān-khong","健康提醒":"kiān-khong thê-chhíng","就醫紀錄":"chiū-i kì-lo̍k","就醫":"chiū-i","我的":"góa ê","需要幫忙":"su-iàu pang-bâng","聯絡照護者":"liân-lo̍k chiàu-hō͘-chiá","按一下，用說的":"àn chi̍t ē, ēng kóng ê","編輯":"pian-chi̍p","刪除":"san-tû"},
 "hak-TW": {"首頁":"sú-ya̍p","今天":"kîm-ngit","家人":"vû-hâ-ngìn","聯絡家人":"lièn-lo̍k vû-hâ-ngìn","撥打電話":"tá thièn-fa","健康":"khien-không","健康提醒":"khien-không thì-sén","就醫紀錄":"chhiu-yî ki-liu̍k","就醫":"chhiu-yî","我的":"ngài ke","需要幫忙":"sî-yau pông-mòng","聯絡照護者":"lièn-lo̍k chau-fu-chá","按一下，用說的":"on it ha","編輯":"piên-chi̍p","刪除":"sân-chhù"}
}
out={}
for lang, items in phrases.items():
    repo = "facebook/mms-tts-" + ("nan" if lang=="nan-TW" else "hak")
    tok = AutoTokenizer.from_pretrained(repo)
    model = VitsModel.from_pretrained(repo).eval()
    out[lang]={}
    for label, text in items.items():
        torch.manual_seed(42)
        with torch.inference_mode():
            samples=model(**tok(text,return_tensors="pt")).waveform.squeeze().numpy()
        pcm=(np.clip(samples,-1,1)*32767).astype("<i2")
        buf=io.BytesIO()
        with wave.open(buf,"wb") as w:
            w.setnchannels(1);w.setsampwidth(2);w.setframerate(model.config.sampling_rate);w.writeframes(pcm.tobytes())
        out[lang][label]=base64.b64encode(buf.getvalue()).decode()
    del model
pathlib.Path("dialect-clips.json").write_text(json.dumps(out,ensure_ascii=False),encoding="utf-8")
