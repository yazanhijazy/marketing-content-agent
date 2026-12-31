"""Apply transparent editorial corrections through the local API. Never approve."""
import json,re,urllib.request as http
host="http://127.0.0.1:5053"
def edit(cid,ar,en):
    state=json.load(http.urlopen(host+"/state"))
    row=next(v for v in state["versions"] if v["campaign"]==cid)
    assert row["v"]==1 and not row["approved"]
    copy=row["body"]["copy"]
    for lang,items in [("ar",ar),("en",en)]:
        assert len(items)==12
        copy[lang].update(zip(["caption","description","headline1","headline2","cta"],items[:5]))
        copy[lang]["plan"]={f"day{i}":t for i,t in enumerate(items[5:],1)}
    token=re.search('name="token" content="([^"]+)"',http.urlopen(host).read().decode())[1]
    req=http.Request(host+"/campaign/"+cid+"/edit",json.dumps(dict(version=1,copy=copy)).encode(),
                     {"Content-Type":"application/json","X-Studio":token})
    print(http.urlopen(req,timeout=240).read())

if __name__=="__main__":
    edit("demo2",[
    "ما أول ما تبحث عنه في تقرير فريقك؟ في استوديو سطر، ندعو قادة الفرق إلى ورشة كتابة التقارير بالعربية. راسلنا لطلب جدول الورشة.",
    "ورشة عبر الإنترنت لقادة الفرق حول كتابة التقارير بالعربية، مدتها ساعتان.",
    "ساعتان مع كتابة التقارير بالعربية","ورشة لقادة الفرق حول كتابة التقارير","راسلنا لطلب جدول الورشة.",
    "اسأل قادة الفرق عن أصعب جزء في كتابة التقرير.","عرّف بورشة استوديو سطر وبجمهورها.","اطرح سؤالًا عن المعلومات التي يحتاجها قارئ التقرير.","انشر استطلاعًا عن طول تقارير الفرق.","اذكر أن الورشة تُعقد عبر الإنترنت لمدة ساعتين.","ادعُ المتابعين لمشاركة سؤال عن الكتابة بالعربية.","اختم الأسبوع بدعوة لطلب جدول الورشة."],[
    "What do you look for first in a team report? Satr Studio invites team leads to a workshop on writing reports in Arabic. Message us for the agenda.",
    "A two-hour online workshop for team leads on writing reports in Arabic.",
    "Two hours on writing reports in Arabic","A report writing workshop for team leads","Message us for the workshop agenda.",
    "Ask team leads which part of writing a report is hardest.","Introduce Satr Studio’s workshop and intended audience.","Ask what information report readers need.","Poll readers on the length of team reports.","Highlight the two-hour online format.","Invite questions about writing in Arabic.","Close the week with an invitation to request the agenda."])
