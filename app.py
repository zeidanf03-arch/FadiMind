import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="FadiMind — لوحة التطبيقات والبيانات",
    layout="wide",
)

st.title("FadiMind — مساحة التطبيقات والبيانات")
st.caption("نقطة انطلاق محلية وتفاعلية مرتبطة بسير العمل على GitHub.")

col1, col2 = st.columns([2, 1])

with col1:
    task_title = st.text_input(
        "اسم المهمة أو الفكرة الحالية",
        placeholder="مثال: تنظيم بيانات المشروع أو اختبار نموذج تصنيف",
    )
    notes = st.text_area(
        "ملاحظات أو خطوات التنفيذ",
        placeholder="اكتب خطواتك هنا لتنظيمها ومراجعتها قبل الرفع...",
        height=120,
    )

with col2:
    stage = st.selectbox(
        "مرحلة العمل",
        ["تجهيز وفكرة", "تجربة محلية", "مراجعة وتوثيق", "جاهز للرفع (main)"],
    )
    priority = st.select_slider(
        "الأولوية",
        options=["منخفضة", "متوسطة", "عالية"],
        value="عالية",
    )

if st.button("إضافة إلى سجل الجلسة", type="primary"):
    if task_title.strip():
        if "tasks" not in st.session_state:
            st.session_state.tasks = []
        st.session_state.tasks.append(
            {
                "العنوان": task_title.strip(),
                "المرحلة": stage,
                "الأولوية": priority,
                "الملاحظات": notes.strip() or "—",
            }
        )
        st.success("تمت إضافة العنصر إلى سجل الجلسة الحالية.")
    else:
        st.warning("يرجى إدخال عنوان للمهمة أو الفكرة أولاً.")

st.divider()
st.subheader("سجل الجلسة الحالي")

if st.session_state.get("tasks"):
    df = pd.DataFrame(st.session_state.tasks)
    st.dataframe(df, use_container_width=True)
else:
    st.info("لا توجد عناصر مضافة بعد في هذه الجلسة. ابدأ بإضافة فكرة أو خطوة من الأعلى.")
