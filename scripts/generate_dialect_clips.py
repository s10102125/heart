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
phrases["nan-TW"].update({"首頁":"siú-ia̍h","返回":"tńg-khì","我的帳號":"góa ê tiùⁿ-hō","今日健康任務":"kin-á-ji̍t kiān-khong jīm-bū","今天要做的事":"kin-á-ji̍t beh chò ê tāi-chì","查看任務":"khòaⁿ jīm-bū","每週關懷":"múi chiu koan-hoâi","分享回憶":"hun-hióng hoê-ek","新增家人":"sin-cheng ka-jîn","家人稱呼":"ka-jîn chheng-ho͘","儲存聯絡人":"chûn liân-lo̍k-lâng","LINE 問候":"LINE būn-hāu","開啟家人的 LINE":"khui ka-jîn ê LINE","查看就醫紀錄":"khòaⁿ chiū-i kì-lo̍k","新增健康提醒":"sin-cheng kiān-khong thê-chhíng","提醒類型":"thê-chhíng lūi-hêng","提醒內容":"thê-chhíng lāi-iông","日期":"ji̍t-kî","提醒時間":"thê-chhíng sî-kan","儲存提醒":"chûn thê-chhíng","健康數值紀錄":"kiān-khong sò͘-ti̍t kì-lo̍k","血糖數值":"hiat-thn̂g sò͘-ti̍t","舒張壓":"su-tiuⁿ-ap","儲存紀錄":"chûn kì-lo̍k","歷史紀錄":"le̍k-sú kì-lo̍k","新增就醫紀錄":"sin-cheng chiū-i kì-lo̍k","看診日期":"khòaⁿ-chín ji̍t-kî","醫院或診所":"i-īⁿ he̍k chín-só͘","科別":"kho-pia̍t","醫師叮囑":"i-su teng-chiok","儲存就醫紀錄":"chûn chiū-i kì-lo̍k","安全求助":"an-choân kiû-chō͘","需要真人幫忙":"su-iàu chin-lâng pang-bâng","照護者電話":"chiàu-hō͘-chiá tiān-oē","朗讀今日健康任務":"lóng-tho̍k kin-á-ji̍t kiān-khong jīm-bū","健康關懷":"kiān-khong koan-hoâi","登出":"teng-chhut","分享給家人":"hun-hióng hō͘ ka-jîn","已開啟功能":"í khui-khe kong-lêng","說完了，停止錄音":"kóng liáu--ah, thêng lio̍k-im","輔助設定":"hú-chō͘ siat-tēng","放大文字":"hòng-tōa bûn-jī","長者極簡模式":"tiúⁿ-chiá ki̍k-kán bô͘-sek","開啟點選朗讀":"khui tiám-soán lóng-tho̍k","關閉點選朗讀":"koaiⁿ tiám-soán lóng-tho̍k","停止朗讀":"thêng lóng-tho̍k","儲存":"chûn","取消":"chhú-siau","完成":"oân-sêng"})
phrases["hak-TW"].update({"首頁":"su ieu","返回":"zon hi","我的帳號":"ngai ge zong ho","今日健康任務":"gim ngid gien kong ngim vu","今天要做的事":"gim ngid oi zo ge sii","查看任務":"kon ngim vu","每週關懷":"mui ziu guan fai","分享回憶":"fun hiong fui id","新增家人":"sin zen ga ngin","家人稱呼":"ga ngin cang fu","儲存聯絡人":"cun lien log ngin","LINE 問候":"LINE mun heu","開啟家人的 LINE":"hoi ga ngin ge LINE","查看就醫紀錄":"kon ciu i gi liug","新增健康提醒":"sin zen gien kong ti cin","提醒類型":"ti cin lui hin","提醒內容":"ti cin nui iung","日期":"ngid ki","提醒時間":"ti cin sii gien","儲存提醒":"cun ti cin","健康數值紀錄":"gien kong su ciid gi liug","血糖數值":"hied tong su ciid","舒張壓":"su zong ab","儲存紀錄":"cun gi liug","歷史紀錄":"lid sii gi liug","新增就醫紀錄":"sin zen ciu i gi liug","看診日期":"kon zin ngid ki","醫院或診所":"i ien fak zin so","科別":"ko pied","醫師叮囑":"i sii den zug","儲存就醫紀錄":"cun ciu i gi liug","安全求助":"on qien kiu cu","需要真人幫忙":"si ieu zin ngin bong mong","照護者電話":"zeu fu za tien fa","朗讀今日健康任務":"long tug gim ngid gien kong ngim vu","健康關懷":"gien kong guan fai","登出":"den cud","分享給家人":"fun hiong bun ga ngin","已開啟功能":"i hoi ki gung nen","說完了，停止錄音":"gong teu e, tin liug im","輔助設定":"fu cu sed tin","放大文字":"fong tai vun sii","長者極簡模式":"zong za kid gan mo siid","開啟點選朗讀":"hoi diam sien long tug","關閉點選朗讀":"guan diam sien long tug","停止朗讀":"tin long tug","儲存":"cun","取消":"ci siau","完成":"van siin"})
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
for lang, clips in out.items():
    folder = pathlib.Path("dialect") / lang
    folder.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for i, (label, data) in enumerate(clips.items()):
        filename = f"{i:03d}.wav"
        (folder / filename).write_bytes(base64.b64decode(data))
        manifest[label] = f"dialect/{lang}/{filename}"
    (folder / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
