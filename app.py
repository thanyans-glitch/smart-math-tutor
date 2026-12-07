# -*- coding: utf-8 -*-
import random, uuid
from pathlib import Path
from datetime import datetime
import pandas as pd
import streamlit as st

DATA = Path(__file__).with_name("student_records.csv")
GUESS, SLIP, LEARN, THRESHOLD = 0.25, 0.10, 0.20, 0.80

SKILLS = {
"place": {"name":"القيمة المنزلية","remedy":"استخدمي مكعبات العشرات والآحاد. مثّلي ٢٧ بعشرتين وسبع وحدات، ثم فككيه إلى ٢٠ + ٧.",
"qs":[
("في العدد ٢٧، كم عشرة؟",["٢","٧","٢٧","٩"],"٢","الرقم ٢ في منزلة العشرات؛ لذلك يحتوي العدد على عشرتين.",{"٧":"خلط محتمل بين الآحاد والعشرات.","٢٧":"عدم التمييز بين العدد كله وعدد العشرات.","٩":"عدم وضوح مفهوم العشرات."}),
("ما قيمة الرقم ٥ في العدد ٥٣؟",["٥","٣","٥٠","٥٣"],"٥٠","الرقم ٥ في منزلة العشرات، وقيمته ٥٠.",{"٥":"ذكر الرقم بدلاً من قيمته المنزلية.","٣":"خلط بين قيمة العشرات والآحاد.","٥٣":"عدم التمييز بين قيمة الرقم والعدد كله."})]},
"add0":{"name":"الجمع دون إعادة التجميع","remedy":"رتّبي العددين عمودياً؛ الآحاد تحت الآحاد والعشرات تحت العشرات. اجمعي الآحاد ثم العشرات، واستخدمي المكعبات عند الحاجة.",
"qs":[
("ما ناتج ٢٣ + ١٤؟",["٣٧","٢٧","٤٧","٣٦"],"٣٧","٣ + ٤ = ٧ آحاد، و٢ + ١ = ٣ عشرات؛ الناتج ٣٧.",{"٢٧":"خطأ محتمل في جمع العشرات.","٤٧":"خطأ محتمل في القيمة المنزلية.","٣٦":"خطأ حسابي في جمع الآحاد."}),
("ما ناتج ٣٢ + ٢٥؟",["٥٧","٥٥","٦٧","٥٢"],"٥٧","٢ + ٥ = ٧، و٣ + ٢ = ٥ عشرات؛ الناتج ٥٧.",{"٥٥":"خطأ محتمل في جمع الآحاد.","٦٧":"خطأ محتمل في جمع العشرات.","٥٢":"إهمال إحدى خطوات الجمع."})]},
"add1":{"name":"الجمع مع إعادة التجميع","remedy":"مثّلي الآحاد بمكعبات. عندما يصبح لدينا ١٠ آحاد، استبدليها بعشرة واحدة وأضيفيها إلى العشرات.",
"qs":[
("ما ناتج ٢٧ + ١٥؟",["٤٢","٣٢","٤١","٤٣"],"٤٢","٧ + ٥ = ١٢؛ نكتب ٢ ونعيد تجميع عشرة. ثم ٢ + ١ + ١ = ٤ عشرات؛ الناتج ٤٢.",{"٣٢":"قد يكون الطالب جمع الآحاد ولم يضف العشرة المعاد تجميعها.","٤١":"خطأ محتمل في تسجيل الآحاد.","٤٣":"خطأ محتمل في حساب الآحاد أو إعادة التجميع."}),
("ما ناتج ٣٨ + ٢٤؟",["٦٢","٥٢","٥١","٦١"],"٦٢","٨ + ٤ = ١٢؛ نكتب ٢ ونعيد تجميع عشرة. ثم ٣ + ٢ + ١ = ٦ عشرات؛ الناتج ٦٢.",{"٥٢":"عدم إضافة العشرة الناتجة عن إعادة التجميع.","٥١":"خطأ محتمل في جمع العشرات أو الآحاد.","٦١":"خطأ محتمل في كتابة الآحاد."})]},
"sub0":{"name":"الطرح دون الاستلاف","remedy":"مثّلي العدد بمكعبات العشرات والآحاد. اطرحي الآحاد أولاً ثم العشرات، وعدّي ما تبقى.",
"qs":[
("ما ناتج ٤٦ − ٢٣؟",["٢٣","٣٣","٢٢","٢٤"],"٢٣","٦ − ٣ = ٣ آحاد، و٤ − ٢ = ٢ عشرات؛ الناتج ٢٣.",{"٣٣":"خطأ محتمل في طرح العشرات.","٢٢":"خطأ محتمل في طرح الآحاد.","٢٤":"خطأ حسابي في إحدى المنزِلَتين."}),
("ما ناتج ٥٨ − ٢٦؟",["٣٢","٣٨","٣١","٤٢"],"٣٢","٨ − ٦ = ٢، و٥ − ٢ = ٣؛ الناتج ٣٢.",{"٣٨":"خطأ محتمل في طرح الآحاد.","٣١":"خطأ محتمل في إحدى المنزِلَتين.","٤٢":"خطأ محتمل في طرح العشرات."})]},
"sub1":{"name":"الطرح مع الاستلاف","remedy":"وضّحي أن العشرة الواحدة يمكن استبدالها بـ١٠ آحاد. فكّي عشرة إلى عشرة آحاد، ثم اطرحي الآحاد وأكملي طرح العشرات.",
"qs":[
("ما ناتج ٤٢ − ١٧؟",["٢٥","٣٥","٢٩","٢٦"],"٢٥","نستبدل عشرة بـ١٠ آحاد، فتصبح ١٢ − ٧ = ٥، ثم ٣ − ١ = ٢؛ الناتج ٢٥.",{"٣٥":"عدم إنقاص عشرة من العشرات بعد الاستلاف.","٢٩":"طرح الآحاد بطريقة غير صحيحة.","٢٦":"خطأ في حساب الآحاد بعد الاستلاف."}),
("ما ناتج ٥١ − ٢٦؟",["٢٥","٣٥","٢٤","٢٦"],"٢٥","نستبدل عشرة من ٥ عشرات بعشرة آحاد: ١١ − ٦ = ٥، ويتبقى ٤ عشرات؛ ٤ − ٢ = ٢. الناتج ٢٥.",{"٣٥":"عدم إنقاص العشرات بعد الاستلاف.","٢٤":"خطأ محتمل في طرح الآحاد.","٢٦":"عدم إتقان إحدى خطوات الاستلاف."})]}
}

def bkt(p, correct):
    if correct:
        a, b = p*(1-SLIP), p*(1-SLIP)+(1-p)*GUESS
    else:
        a, b = p*SLIP, p*SLIP+(1-p)*(1-GUESS)
    post = a/b if b else p
    return post+(1-post)*LEARN

def init():
    defaults = {"started":False,"done":False,"name":"","sid":"","p":{k:.5 for k in SKILLS},
    "asked":{k:0 for k in SKILLS},"correct":{k:0 for k in SKILLS},
    "errors":{k:[] for k in SKILLS},"used":{k:[] for k in SKILLS},
    "q":None,"skill":None,"num":0,"feedback":None,"saved":False}
    for k,v in defaults.items():
        if k not in st.session_state: st.session_state[k]=v

def reset():
    for k in list(st.session_state.keys()): del st.session_state[k]
    init()

def next_q():
    available=[k for k in SKILLS if st.session_state.asked[k]<2]
    if not available:
        st.session_state.done=True; st.session_state.q=None; return
    key=min(available,key=lambda x:st.session_state.p[x])
    choices=[i for i in range(2) if i not in st.session_state.used[key]]
    i=random.choice(choices)
    st.session_state.used[key].append(i)
    st.session_state.skill=key
    st.session_state.q=SKILLS[key]["qs"][i]

def save():
    if st.session_state.saved: return
    rows=[]
    for k,v in SKILLS.items():
        n=st.session_state.asked[k]
        if n:
            score=st.session_state.p[k]*100
            rows.append({"session_id":st.session_state.sid,"date":datetime.now().strftime("%Y-%m-%d %H:%M"),
            "student":st.session_state.name,"skill":v["name"],"mastery":round(score,1),
            "correct":st.session_state.correct[k],"questions":n,
            "errors":" | ".join(st.session_state.errors[k]),
            "status":"متقن مبدئياً" if score>=THRESHOLD*100 else "يحتاج إلى دعم"})
    if rows:
        new=pd.DataFrame(rows)
        if DATA.exists(): new=pd.concat([pd.read_csv(DATA),new],ignore_index=True)
        new.to_csv(DATA,index=False,encoding="utf-8-sig")
    st.session_state.saved=True

def student():
    st.markdown("<div class='hero'><h1>🧠 المعلم الرياضي الذكي</h1><p>تعلّم، جرّب، واكتشف قدراتك الرياضية!</p></div>",unsafe_allow_html=True)
    if not st.session_state.started:
        st.subheader("مرحباً بك أيها البطل 🌟")
        with st.form("start"):
            name=st.text_input("اسم الطالب")
            go=st.form_submit_button("ابدأ التحدي 🚀",use_container_width=True)
        if go:
            if not name.strip(): st.warning("اكتب اسم الطالب أولاً.")
            else:
                st.session_state.name=name.strip(); st.session_state.sid=str(uuid.uuid4())[:8]
                st.session_state.started=True; next_q(); st.rerun()
        st.info("يتضمن التحدي أسئلة في القيمة المنزلية والجمع والطرح.")
        return
    if st.session_state.done:
        save()
        st.success(f"أحسنت يا {st.session_state.name}! أكملت التحدي 🎉")
        st.metric("الإجابات الصحيحة",sum(st.session_state.correct.values()),"من ١٠ أسئلة")
        rows=[{"المهارة":v["name"],"مؤشر الإتقان":f"{st.session_state.p[k]*100:.0f}%","الحالة":"متقن مبدئياً" if st.session_state.p[k]>=THRESHOLD else "يحتاج إلى تدريب"} for k,v in SKILLS.items()]
        st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
        st.info("تذكّر: التدريب يجعلنا أفضل كل يوم. اطلب مساعدة معلمك في المهارات التي تحتاج إلى تدريب.")
        if st.button("بدء جلسة جديدة",type="primary"): reset(); st.rerun()
        return
    key=st.session_state.skill; q=st.session_state.q
    st.progress(st.session_state.num/10,text=f"السؤال {st.session_state.num+1} من ١٠")
    st.subheader("🌱 "+SKILLS[key]["name"])
    st.markdown(f"## {q[0]}")
    selected=st.radio("اختر الإجابة",q[1],index=None,horizontal=True)
    if st.button("تحقق من إجابتي",type="primary",disabled=selected is None,use_container_width=True):
        correct=selected==q[2]; st.session_state.asked[key]+=1
        st.session_state.p[key]=bkt(st.session_state.p[key],correct)
        if correct:
            st.session_state.correct[key]+=1
            st.session_state.feedback=("ok","أحسنت! ⭐",q[3])
        else:
            diag=q[4].get(selected,"تحتاج هذه المهارة إلى مزيد من التدريب.")
            st.session_state.errors[key].append(diag)
            st.session_state.feedback=("no","محاولة جيدة، لنتعلم من الخطأ 🌷",diag+"\n\n"+q[3]+"\n\nالمعالجة: "+SKILLS[key]["remedy"])
        st.session_state.num+=1; next_q(); st.rerun()
    if st.session_state.feedback:
        typ,title,msg=st.session_state.feedback
        (st.success if typ=="ok" else st.warning)(f"**{title}**\n\n{msg}")
    with st.expander("تلميح"): st.write("فكّر في الآحاد والعشرات. يمكنك رسم مكعبات أو مجموعات من عشرة.")

def teacher():
    st.markdown("<div class='hero'><h1>📊 لوحة تحكم المعلم</h1><p>تحليل الأداء وتحديد المهارات التي تحتاج إلى دعم</p></div>",unsafe_allow_html=True)
    if not DATA.exists():
        st.info("لا توجد تقارير بعد. أكمل جلسة من واجهة الطالب أولاً.")
        return
    df=pd.read_csv(DATA)
    if df.empty: st.info("لا توجد بيانات."); return
    a,b,c=st.columns(3)
    a.metric("عدد الجلسات",df.session_id.nunique())
    b.metric("عدد الطلاب",df.student.nunique())
    c.metric("متوسط الإتقان",f"{df.mastery.mean():.1f}%")
    names=["كل الطلاب"]+sorted(df.student.dropna().astype(str).unique())
    chosen=st.selectbox("تصفية حسب الطالب",names)
    view=df if chosen=="كل الطلاب" else df[df.student==chosen]
    st.subheader("متوسط الإتقان حسب المهارة")
    chart=view.groupby("skill")["mastery"].mean().sort_values()
    st.bar_chart(chart)
    st.subheader("نقاط الضعف والتوصيات")
    weak=view[view.mastery<THRESHOLD*100]
    if weak.empty: st.success("لا توجد مهارات دون حد الإتقان المحدد في البيانات المعروضة.")
    else: st.dataframe(weak[["date","student","skill","mastery","status","errors"]],use_container_width=True,hide_index=True)
    st.subheader("سجل النتائج")
    st.dataframe(view.sort_values("date",ascending=False),use_container_width=True,hide_index=True)
    st.download_button("تنزيل التقرير بصيغة CSV",view.to_csv(index=False).encode("utf-8-sig"),
                       "تقرير_المعلم_الرياضي.csv","text/csv",use_container_width=True)
    st.caption("مؤشر الإتقان تقدير خوارزمي أولي، وليس درجة مدرسية أو تشخيصاً نهائياً.")

def main():
    st.set_page_config(page_title="المعلم الرياضي الذكي",page_icon="🧠",layout="wide")
    init()
    st.markdown("""<style>
    .block-container{max-width:1100px;padding-top:1.5rem}
    .hero{padding:1.2rem 1.5rem;border-radius:18px;background:linear-gradient(120deg,#e7f1ff,#effaf3);border:1px solid #d8e7f5;margin-bottom:1rem}
    h1,h2,h3,p,label{ text-align:right }
    </style>""",unsafe_allow_html=True)
    st.sidebar.title("المعلم الرياضي الذكي")
    page=st.sidebar.radio("اختاري الواجهة",["واجهة الطالب","لوحة المعلم"])
    st.sidebar.divider()
    st.sidebar.markdown("**المهارات المستهدفة**")
    for v in SKILLS.values(): st.sidebar.write("• "+v["name"])
    if page=="واجهة الطالب": student()
    else: teacher()

if __name__=="__main__": main()
