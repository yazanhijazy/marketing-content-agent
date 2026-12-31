# 31 Dec 2026 · weekly progress and acceptance evidence
## Follow-up — Arabic caption revision
The original demo1 v2 → v3 changed 127 to 136 code points and kept three sentences. The stored note matches the request. Calls 14–17 show analysis, revision-ar, revision-en and review. Historical raw payloads were not logged. The full-copy prompt treated all JSON as untrusted instructions and only schema validation ran. Unrequested changes included ar.plan, en.caption and en.headline1.

Run `python live_revision.py` with Ollama running. This uses the original synthetic v2 fixture in temporary SQLite and the Flask route. It observes real outgoing requests and raw replies, verifies the note, two sentences, shorter length, cover, 80 lined pages, messaging CTA, exact saved response, unchanged other fields and pending status. On 31 Dec 12:54 UTC it passed in 37.257 s. Local Qwen3 1.7b revision-ar-caption prompt v3 took 7671 ms (360/44 tokens), review v2 took 29453 ms (729/196). No API fee. Actual caption:

> دفتر ورقي بغلاف أزرق و80 صفحة مسطّرة. راسلنا للتفاصيل. #ورق_الفجر #طلاب_الجامعة

Four offline unittest groups passed, including rejection of unchanged, three-sentence and missing-fact responses. Targeted Arabic two-sentence requests get up to three attempts. Checks use punctuation and common Arabic wording, not general semantic verification. Other requests still use the full-copy path. No campaign data changed in these tests.

## Initial run
Local only. See calls.json for the 13 observed Ollama calls, including failed output (6148 input, 3532 output tokens as reported, no API fees, hardware/electricity unknown). Qwen3 1.7b 8f68893c685c on CPU, Moondream 55fc3abd3867. Prompt v1 at ac952ae. Demo1 Arabic hit 1200 tokens after 174563 ms and JSON parsing failed. No version saved from this attempt. Retried with v2 explicit JSON skeleton and repetition penalty. Demo2 first generation used v1. Both have two stored versions each. V1 is model output. V2 is an explicit editorial rewrite via POST edit and a fresh Qwen review, not Qwen regeneration. Scripts demo_edit.py and edit_paper.py apply these specific corrections to original demo2 and demo1 respectively. Do not apply blindly to different generations. All versions pending. No external publication.

Moondream test via vision_test.py (synthetic 2592-byte PNG) identified a blue notebook with spiral binding on white. Incorrectly inferred blank pages from a closed cover. Reference observations are not evidence for invisible properties. Tested model and reference processing independently of the two text briefs.

## Editorial audit of original generated fields
P pass, R revise. Accuracy covers stated facts and constraints, relevance covers audience and objective, tone includes readability, format covers field and platform. This is assistant evaluation, not human sign-off.

|Brand / language / field|Accuracy|Relevance|Tone|Format|Finding|
|---|---|---|---|---|---|
|Dawn AR caption|R|R|R|P|Wrong brand hashtag and malformed مساحةك|
|Dawn AR description|P|R|R|P|Correct page count, awkward school reference for university audience|
|Dawn AR CTA|R|R|R|R|Invented URL and leaked instruction, remove both|
|Dawn EN caption|R|P|P|R|Reliability unverified, missing hashtags|
|Dawn EN description|R|P|R|P|Durable and affordable unsupported|
|Dawn EN day5|R|R|R|P|Free consultation never offered|
|Satr AR headline1|P|P|R|R|Replace 2 ساعة with ساعتان and avoid implied outcome|
|Satr AR CTA|P|R|R|P|Requests workshop instead of agenda|
|Satr AR plan|R|R|R|R|Ideal method unsupported, days 1 and 7 identical|
|Satr EN headline1|P|P|P|P|Duration, language and audience explicit|
|Satr EN CTA|P|P|P|P|Direct agenda request|
|Satr EN plan|P|R|R|R|Days 1 and 5 repeat|

Edits remove unverified offers and links, align both languages to the same goals, vary all seven days, add Instagram hashtags and use a professional opening question on LinkedIn. Model audit itself can overgeneralize. Check wording manually.

## Verification and open work
Three unittest groups passed with temporary SQLite, including mocked timeout, permission, injection patterns, invalid data, version conflicts, checklist and approved-only downloads. Synthetic fixtures only for tests. Live edit endpoints returned both IDs. HTTP 200 for home, JS and CSS, node syntax check passed. Browser control host unavailable so no visual or click-through verification. AI revise and regenerate success paths not exercised live. Image upload via browser unverified. Next steps are browser walkthrough, human review and 3–5 minute demo. Git history local only, remote delivery pending authorization. No weekly submission sent.
