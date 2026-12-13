import csv
import os
import re

import joblib
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline


st.set_page_config(
    page_title="منصة الذكاء الاصطناعي المتقدمة (الإصدار 12)",
    page_icon="🛡️",
    layout="wide",
)


def clean_arabic_text(text):
    """تنظيف وتوحيد النصوص العربية لرفع كفاءة المعالجة."""
    if not isinstance(text, str):
        return ""

    text = re.sub(r"[\u0617-\u061A\u064B-\u0652]", "", text)
    text = re.sub(r"[إأآا]", "ا", text)
    text = re.sub(r"ة", "ه", text)
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


class ProWebTextLearningAI:
    def __init__(
        self,
        model_name="Gemini Pro Master AI",
        filename="pro_web_brain.pkl",
        csv_filename="ai_training_data.csv",
    ):
        self.model_name = model_name
        self.filename = filename
        self.csv_filename = csv_filename
        self.model = make_pipeline(
            TfidfVectorizer(),
            LogisticRegression(random_state=42),
        )
        self.X_train = []
        self.y_train = []

        self.load_safe_data()
        self.train_model()

    def load_safe_data(self):
        """تحميل آمن للبيانات مع استرداد تلقائي عند تعطل الملفات."""
        try:
            if os.path.exists(self.csv_filename):
                self.load_from_csv()
            elif os.path.exists(self.filename):
                data = joblib.load(self.filename)
                self.X_train = data.get("X", [])
                self.y_train = list(data.get("y", []))

            if len(self.X_train) == 0:
                self.set_default_data()
        except Exception:
            self.set_default_data()

    def set_default_data(self):
        """تعيين عينات افتراضية عند عدم توفر بيانات سابقة."""
        self.X_train = [
            "مرحباً كيف حالك؟ ساعدني من فضلك",
            "هذا الرد سيء جداً وغير مفيد",
            "أريد شرح مفصل عن لغة البرمجة بايثون",
            "إجابة غير دقيقة ومليئة بالأخطاء",
            "رائع جداً، شكراً لك على هذه المساعدة القيمة",
        ]
        self.y_train = [1, 0, 1, 0, 1]
        self.export_to_csv()

    def train_model(self):
        """إعادة تدريب النموذج بعد تنظيف النصوص."""
        if len(self.X_train) == 0:
            return

        cleaned_X = [clean_arabic_text(text) for text in self.X_train]
        labels = np.array(self.y_train)

        if len(set(labels)) < 2:
            return

        try:
            self.model.fit(cleaned_X, labels)
        except Exception:
            pass

    def predict_response(self, text_query):
        """التنبؤ ومعالجة النص المدخل أولاً."""
        cleaned_query = clean_arabic_text(text_query)
        if not hasattr(self.model, "classes_"):
            label = int(self.y_train[0]) if self.y_train else 1
            return label, 100.0

        prediction = self.model.predict([cleaned_query])[0]
        probabilities = self.model.predict_proba([cleaned_query])[0]
        confidence = max(probabilities) * 100
        return prediction, confidence

    def get_top_features(self, n=5):
        """استخراج أهم الكلمات المؤثرة في القرارات الإيجابية والسلبية."""
        try:
            vectorizer = self.model.named_steps["tfidfvectorizer"]
            classifier = self.model.named_steps["logisticregression"]
            feature_names = vectorizer.get_feature_names_out()
            coefficients = classifier.coef_[0]

            top_positive_indices = coefficients.argsort()[-n:][::-1]
            top_negative_indices = coefficients.argsort()[:n]

            top_positive = [feature_names[i] for i in top_positive_indices]
            top_negative = [feature_names[i] for i in top_negative_indices]
            return top_positive, top_negative
        except Exception:
            return [], []

    def learn_and_save(self, text_query, actual_rating):
        """إضافة بيانات جديدة للذاكرة وتحديث الملفات."""
        self.X_train.append(text_query)
        self.y_train.append(actual_rating)
        self.train_model()

        try:
            joblib.dump(
                {"X": self.X_train, "y": np.array(self.y_train)},
                self.filename,
            )
            self.export_to_csv()
        except Exception:
            pass

    def delete_sample(self, index):
        """حذف عينة وإعادة تدريب النموذج وتحديث الملفات."""
        if 0 <= index < len(self.X_train):
            del self.X_train[index]
            del self.y_train[index]
            self.train_model()

            try:
                joblib.dump(
                    {"X": self.X_train, "y": np.array(self.y_train)},
                    self.filename,
                )
                self.export_to_csv()
            except Exception:
                pass
            return True
        return False

    def export_to_csv(self):
        """تصدير الذاكرة إلى ملف CSV."""
        try:
            with open(
                self.csv_filename,
                mode="w",
                encoding="utf-8-sig",
                newline="",
            ) as file:
                writer = csv.writer(file)
                writer.writerow(["Query_Text", "Rating_Label"])
                for text, label in zip(self.X_train, self.y_train):
                    writer.writerow([text, label])
        except Exception:
            pass

    def load_from_csv(self):
        """تحميل الذاكرة من ملف CSV."""
        self.X_train = []
        self.y_train = []
        with open(
            self.csv_filename,
            mode="r",
            encoding="utf-8-sig",
        ) as file:
            reader = csv.DictReader(file)
            for row in reader:
                self.X_train.append(row["Query_Text"])
                self.y_train.append(int(row["Rating_Label"]))


@st.cache_resource
def get_ai_instance():
    return ProWebTextLearningAI()


ai = get_ai_instance()


# --- الشريط الجانبي للإحصائيات وسجل الذاكرة الذكي ---
st.sidebar.header("🛡️ لوحة التحكم الآمنة v12")
total_samples = len(ai.X_train)

if total_samples > 0 and len(set(ai.y_train)) >= 2:
    cleaned_X = [clean_arabic_text(text) for text in ai.X_train]
    try:
        current_accuracy = ai.model.score(cleaned_X, np.array(ai.y_train)) * 100
    except Exception:
        current_accuracy = 0.0
else:
    current_accuracy = 0.0

st.sidebar.metric(label="إجمالي العينات المتعلمة", value=f"{total_samples} نص")
st.sidebar.metric(label="دقة النموذج الحالية", value=f"{current_accuracy:.1f}%")

st.sidebar.markdown("---")
st.sidebar.subheader("📥 تصدير تقرير المنصة")
if total_samples > 0:
    report_df = pd.DataFrame(
        {
            "النص": ai.X_train,
            "التصنيف": [
                "ممتاز (1)" if label == 1 else "سيء (0)"
                for label in ai.y_train
            ],
        }
    )
    report_csv = report_df.to_csv(index=False, encoding="utf-8-sig")
    st.sidebar.download_button(
        label="📄 تحميل تقرير الذاكرة الشامل",
        data=report_csv,
        file_name="ai_system_report_v12.csv",
        mime="text/csv",
    )

st.sidebar.markdown("---")
st.sidebar.subheader("🗑️ إدارة وتنظيف الذاكرة الحية")

if total_samples > 0:
    sample_options = [
        f"[{i}] {text[:30]}... ({'ممتاز' if label == 1 else 'سيء'})"
        for i, (text, label) in enumerate(zip(ai.X_train, ai.y_train))
    ]
    selected_to_delete = st.sidebar.selectbox(
        "اختر العينة المراد حذفها:",
        options=range(len(sample_options)),
        format_func=lambda index: sample_options[index],
    )

    if st.sidebar.button("❌ حذف العينة المحددة"):
        if ai.delete_sample(selected_to_delete):
            st.sidebar.success("تم حذف العينة وتحديث الذاكرة بنجاح!")
            st.rerun()

st.sidebar.markdown("---")
if st.sidebar.checkbox("📁 عرض سجل التدريب كجدول تفاعلي"):
    st.sidebar.subheader("سجل الذاكرة الحالي:")
    df_history = pd.DataFrame(
        {
            "م": list(range(len(ai.X_train))),
            "النص": ai.X_train,
            "التقييم": [
                "ممتاز (1)" if label == 1 else "سيء (0)"
                for label in ai.y_train
            ],
        }
    )
    st.sidebar.dataframe(df_history, use_container_width=True)


# --- الواجهة الرئيسية بتصميم التبويبات المتقدمة ---
st.title("🛡️ منصة الذكاء الاصطناعي المتقدمة (الإصدار 12 الاستثنائي)")
st.markdown(
    "نظام ويب احترافي مستقر ومحمي بالكامل لمعالجة النصوص العربية والتعلم النشط الفوري."
)

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "💬 التفاعل الفردي والتعلم",
        "📁 التحليل الجماعي (CSV)",
        "📈 لوحة التحليلات و(XAI)",
        "🤖 المساعد الذكي (AI Coach)",
        "🔍 البحث المتقدم في الذاكرة",
    ]
)

# --- التبويب الأول: الاستعلام الفردي والتعلم ---
with tab1:
    st.subheader("اختبار النصوص والتحسين اليدوي")
    user_query = st.text_input("أدخل النص أو السؤال لاختبار تنبؤ النموذج:")

    if user_query:
        prediction, confidence = ai.predict_response(user_query)
        result_text = "ممتاز ومقبول (1)" if prediction == 1 else "يحتاج تحسين (0)"

        st.info(f"**توقع النموذج:** {result_text}")
        st.progress(int(confidence))
        st.caption(
            f"نسبة ثقة النموذج في القرار: **{confidence:.1f}%** "
            f"(النص بعد التنظيف اللغوي: *{clean_arabic_text(user_query)}*)"
        )

        st.markdown("---")
        st.write("🔄 **تغذية راجعة لتحسين الذكاء الاصطناعي:**")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("👍 تقييم إيجابي (ممتاز 1)"):
                ai.learn_and_save(user_query, 1)
                st.success("تم استيعاب التقييم وتحديث خوارزمية النموذج بنجاح! 🚀")
                st.rerun()

        with col2:
            if st.button("👎 تقييم سلبي (سيء 0)"):
                ai.learn_and_save(user_query, 0)
                st.warning("تم تسجيل التقييم السلبي وضبط وزن الذاكرة بنجاح! 📉")
                st.rerun()

# --- التبويب الثاني: التحليل الجماعي للملفات ---
with tab2:
    st.subheader("تحليل ملفات النصوص دفعة واحدة")
    st.markdown(
        "قم برفع ملف `CSV` يحتوي على عمود يضم النصوص لكي يقوم النموذج "
        "بتصنيفها جميعاً فوراً."
    )

    uploaded_file = st.file_uploader("اختر ملف CSV للتحليل", type=["csv"])

    if uploaded_file is not None:
        try:
            df_batch = pd.read_csv(uploaded_file)
            st.write("معاينة البيانات المرفوعة:", df_batch.head())

            text_column = st.selectbox(
                "حدد العمود الذي يحتوي على النصوص في الملف:",
                df_batch.columns,
            )

            if st.button("🚀 بدء التحليل الجماعي"):
                predictions = []
                confidences = []

                with st.spinner("جاري معالجة وتحليل النصوص..."):
                    for text in df_batch[text_column]:
                        pred, conf = ai.predict_response(str(text))
                        predictions.append(
                            "ممتاز (1)" if pred == 1 else "يحتاج تحسين (0)"
                        )
                        confidences.append(f"{conf:.1f}%")

                df_batch["التوقع_الذكي"] = predictions
                df_batch["نسبة_الثقة"] = confidences

                st.success("تم الانتهاء من التحليل الجماعي بنجاح! 🎉")
                st.dataframe(df_batch, use_container_width=True)

                csv_output = df_batch.to_csv(index=False, encoding="utf-8-sig")
                st.download_button(
                    label="📥 تنزيل النتائج كملف CSV جديد",
                    data=csv_output,
                    file_name="ai_batch_results.csv",
                    mime="text/csv",
                )
        except Exception as e:
            st.error(f"حدث خطأ أثناء قراءة الملف: {e}")

# --- التبويب الثالث: لوحة التحليلات وتفسير النموذج (XAI) ---
with tab3:
    st.subheader("📈 التحليلات البصرية وتقارير الأداء المتقدمة")

    if total_samples > 0:
        labels_mapped = [
            "ممتاز (1)" if label == 1 else "سيء (0)"
            for label in ai.y_train
        ]
        df_chart = pd.DataFrame({"التقييم": labels_mapped})
        chart_data = df_chart["التقييم"].value_counts()

        col_c1, col_c2 = st.columns(2)
        with col_c1:
            st.write("### توزيع التقييمات في الذاكرة")
            st.bar_chart(chart_data)

        with col_c2:
            st.write("### إحصائيات سريعة للنموذج")
            positive_count = ai.y_train.count(1)
            negative_count = ai.y_train.count(0)
            st.metric(
                label="عدد العينات الإيجابية (1)",
                value=positive_count,
            )
            st.metric(
                label="عدد العينات السلبية (0)",
                value=negative_count,
            )
            st.metric(
                label="نسبة الكفاءة التدريبية",
                value=f"{current_accuracy:.1f}%",
            )

        st.markdown("---")
        st.subheader("🔍 تفسير النموذج والكلمات المفتاحية المؤثرة (Explainable AI)")

        top_pos, top_neg = ai.get_top_features(n=5)

        col_f1, col_f2 = st.columns(2)
        with col_f1:
            st.info("🟢 **أهم الكلمات الداعمة للتقييم الإيجابي (1):**")
            if top_pos:
                for word in top_pos:
                    st.write(f"- {word}")
            else:
                st.write("لا توجد بيانات كافية بعد.")

        with col_f2:
            st.warning("🔴 **أهم الكلمات الداعمة للتقييم السلبي (0):**")
            if top_neg:
                for word in top_neg:
                    st.write(f"- {word}")
            else:
                st.write("لا توجد بيانات كافية بعد.")
    else:
        st.info("لا توجد بيانات كافية لعرض التحليلات حالياً.")

# --- التبويب الرابع: المساعد الذكي (AI Coach) ---
with tab4:
    st.subheader("🤖 المساعد الذكي لتحسين أداء النموذج")
    if total_samples < 8:
        st.warning("⚠️ **توصية:** الذاكرة تحتاج لعينات أكثر لضمان استقرار التنبؤات.")
    else:
        st.success("✨ **حالة الذاكرة:** ممتازة ومستقرة تماماً للتدريب!")

    st.markdown("### 💡 حقن عينات تدريبية سريعة:")
    col_s1, col_s2 = st.columns(2)
    with col_s1:
        if st.button("➕ إضافة جملة إيجابية مقترحة"):
            ai.learn_and_save("منصة رائعة جداً وسريعة الاستجابة", 1)
            st.success("تمت الإضافة بنجاح! 🚀")
            st.rerun()
    with col_s2:
        if st.button("➕ إضافة جملة سلبية مقترحة"):
            ai.learn_and_save("النظام بطيء ولا يفتح بانتظام", 0)
            st.success("تمت الإضافة بنجاح! 📉")
            st.rerun()

# --- التبويب الخامس: البحث المتقدم في الذاكرة ---
with tab5:
    st.subheader("🔍 محرك البحث الذكي في سجل العينات")
    search_keyword = st.text_input("ابحث عن كلمة داخل الذاكرة الحية:")

    if search_keyword:
        filtered_texts = []
        filtered_labels = []
        for text, label in zip(ai.X_train, ai.y_train):
            if search_keyword.lower() in text.lower():
                filtered_texts.append(text)
                filtered_labels.append(
                    "ممتاز (1)" if label == 1 else "سيء (0)"
                )

        if filtered_texts:
            st.success(f"تم العثور على {len(filtered_texts)} نتيجة تطابق بحثك:")
            df_search = pd.DataFrame(
                {
                    "النص المطابق": filtered_texts,
                    "التصنيف": filtered_labels,
                }
            )
            st.dataframe(df_search, use_container_width=True)
        else:
            st.warning("لم يتم العثور على نتائج تطابق بحثك في الذاكرة الحالية.")
    else:
        st.info(
            "اكتب أي كلمة مفتاحية في حقل البحث أعلاه "
            "لاستعراض العينات المتعلقة بها فوراً."
        )
