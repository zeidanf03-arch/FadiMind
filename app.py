import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="FadiMind — مساحة التطبيقات والبيانات",
    layout="wide",
)

st.title("FadiMind — مساحة التطبيقات والبيانات")
st.caption("أداة عملية لتنظيم خطوات العمل واستكشاف ملفات البيانات محلياً.")

tab1, tab2 = st.tabs(["سجل المهام والخطوات", "مستكشف البيانات (CSV / Excel)"])

with tab1:
    col1, col2 = st.columns([2, 1])

    with col1:
        task_title = st.text_input(
            "اسم المهمة أو الفكرة الحالية",
            placeholder="مثال: تنظيف الأعمدة أو اختبار نموذج تصنيف",
        )
        notes = st.text_area(
            "ملاحظات أو خطوات التنفيذ",
            placeholder="اكتب خطواتك هنا لتنظيمها ومراجعتها قبل الرفع...",
            height=110,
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
    if st.session_state.get("tasks"):
        st.dataframe(pd.DataFrame(st.session_state.tasks), use_container_width=True)
    else:
        st.info("لا توجد عناصر مضافة بعد في هذه الجلسة.")

with tab2:
    uploaded_file = st.file_uploader(
        "ارفع ملف بيانات (CSV أو XLSX)",
        type=["csv", "xlsx"],
    )

    if uploaded_file is not None:
        if uploaded_file.name.lower().endswith(".csv"):
            df_data = pd.read_csv(uploaded_file)
        else:
            df_data = pd.read_excel(uploaded_file)

        m1, m2, m3 = st.columns(3)
        m1.metric("عدد الصفوف", f"{len(df_data):,}")
        m2.metric("عدد الأعمدة", f"{len(df_data.columns):,}")
        m3.metric("القيم المفقودة", f"{int(df_data.isna().sum().sum()):,}")

        search_term = st.text_input(
            "بحث سريع داخل البيانات",
            placeholder="اكتب كلمة للبحث في أي عمود نصي...",
        )

        filtered_df = df_data
        if search_term.strip():
            mask = df_data.astype(str).apply(
                lambda col: col.str.contains(search_term.strip(), case=False, na=False)
            )
            filtered_df = df_data[mask.any(axis=1)]

        st.dataframe(filtered_df, use_container_width=True)
        csv_data = filtered_df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="تحميل النتائج المفلترة (CSV)",
            data=csv_data,
            file_name="filtered_data.csv",
            mime="text/csv",
        )
    else:
        st.info("ارفع ملف CSV أو Excel لمعاينة عدد الصفوف والأعمدة والبحث السريع داخله.")
